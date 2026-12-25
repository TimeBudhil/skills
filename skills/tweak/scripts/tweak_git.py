#!/usr/bin/env python3
"""tweak_git: tweak's branch and worktree moves (D56). Stdlib only.

  start <name>                 branch `tweak/<slug>` from HEAD, in `.worktrees/tweak-<slug>`
  diff <slug>                  what the branch changed since it started, and what is uncommitted
  accept <slug>                merge the branch into the one it started from, then remove it
  reject <slug> [--discard P…] remove the branch and worktree; prints the commit to recover it
  keep <slug> "<request>"      record what was asked and why, for a later window to pick up
  list                         the tweaks still open

A slug already in use gets a number (`x`, `x-2`, ...). A detached HEAD, a repository with no
commits and a folder outside Git are refused.

The user's checkout changes only through accept's merge. accept and reject act only on a
branch this script made (it marks them in the branch's git config), and neither a merge
nor a checkout is ever forced. Exit codes: 0 done; 1 error; 2 refused.
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Cross-skill, as the pack's other scripts do it: implement-phase owns how `.worktrees/`
# is kept out of `git status`, and the attribution check.
SHARED = os.path.join(HERE, "..", "..", "implement-phase", "scripts")
sys.path.insert(0, SHARED)
sys.dont_write_bytecode = True  # no __pycache__ in the plugin folder
import phase_git  # noqa: E402

PREFIX = "tweak/"
NO_SUBMODULES = ("submodules are not covered: the tweak's worktree doesn't check them out, "
                 "and nothing inside one is changed")
IN_SUBMODULE = ("this is a submodule, and a tweak covers only its own repository: "
                "the outer repository (not covered) keeps its old pointer to it")


class Refused(Exception):
    pass


def git(*args, cwd=None, ok=(0,)):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd,
                       capture_output=True, text=True, errors="replace")
    if r.returncode not in ok:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def out(*args, cwd=None):
    return git(*args, cwd=cwd).stdout.strip()


def names(*args, cwd=None):
    """A NUL-separated list from git (pass -z)."""
    return [n for n in git(*args, cwd=cwd).stdout.split("\0") if n]


def rev(ref, cwd=None):
    return git("rev-parse", "--verify", "-q", ref + "^{commit}", cwd=cwd, ok=(0, 1, 128)).stdout.strip() or None


def current_branch(cwd):
    return git("symbolic-ref", "--short", "-q", "HEAD", cwd=cwd, ok=(0, 1)).stdout.strip() or None


def uncommitted(cwd):
    """Modified, staged, deleted and untracked paths, from the checkout's root."""
    entries = names("status", "--porcelain", "-z", "-uall", "--no-renames", cwd=cwd)
    return sorted(e[3:] for e in entries)


def same(a, b):
    return os.path.realpath(a) == os.path.realpath(b)


def worktrees():
    """{path: branch or None} for every registered worktree."""
    found, path = {}, None
    for line in out("worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            path = os.path.realpath(line[len("worktree "):])
            found[path] = None
        elif line.startswith("branch refs/heads/"):
            found[path] = line[len("branch refs/heads/"):]
    return found


def config(branch, key):
    return git("config", "--local", f"branch.{branch}.{key}", ok=(0, 1)).stdout.strip() or None


class Tweak:
    """A branch `start` made, read back from the marks it left in the branch's config."""

    def __init__(self, name):
        self.slug = name[len(PREFIX):] if name.startswith(PREFIX) else name
        self.branch = PREFIX + self.slug
        self.into, self.base, self.checkout, self.worktree = (
            config(self.branch, k) for k in ("tweakInto", "tweakBase", "tweakCheckout", "tweakWorktree"))
        self.tip = rev("refs/heads/" + self.branch)
        if not (self.into and self.base and self.checkout and self.worktree and self.tip):
            raise Refused(f"{self.branch} was not made by tweak (or is gone); nothing was changed")

    def has_worktree(self):
        """True when its worktree is there; refused when it now holds something else."""
        registered = worktrees()
        path = os.path.realpath(self.worktree)
        elsewhere = [p for p, b in registered.items() if b == self.branch and p != path]
        if elsewhere:
            raise Refused(f"{self.branch} is checked out in {', '.join(elsewhere)}; switch that off first")
        if path not in registered or not os.path.isdir(path):
            return False
        if registered[path] != self.branch:
            raise Refused(f"{self.worktree} is on {registered[path] or 'a detached HEAD'}, not {self.branch}; "
                          f"nothing was changed")
        return True

    def diff_base(self):
        """Its starting commit, or later: what the target gained and the branch then merged
        isn't the tweak's."""
        r = git("merge-base", self.tip, "refs/heads/" + self.into, ok=(0, 1, 128))
        found = r.stdout.strip()
        if found and git("merge-base", "--is-ancestor", self.base, found, ok=(0, 1)).returncode == 0:
            return found
        return self.base


# ---- start ------------------------------------------------------------------------

def cmd_start(a):
    r = git("rev-parse", "--show-toplevel", ok=(0, 128))
    if r.returncode:
        raise Refused("not a git repository (or not inside its files); tweak needs one")
    checkout = r.stdout.strip()
    if not rev("HEAD"):
        raise Refused("this repository has no commits yet; commit first")
    into = current_branch(checkout)
    if not into:
        raise Refused("HEAD is detached, so there is no branch to merge back into; "
                      "switch to a branch first")
    submodule = bool(out("rev-parse", "--show-superproject-working-tree"))
    gitdir, common = (out("rev-parse", "--path-format=absolute", f) for f in ("--git-dir", "--git-common-dir"))
    root = checkout if same(gitdir, common) else next(iter(worktrees()))
    stem = re.sub(r"[^a-z0-9]+", "-", a.name.lower()).strip("-")[:40].strip("-") or "change"
    registered, slug, n = worktrees(), stem, 1
    while True:
        path = os.path.join(os.path.realpath(root), phase_git.WORKTREES, "tweak-" + slug)
        if not (rev("refs/heads/" + PREFIX + slug) or os.path.lexists(path) or path in registered):
            break
        n += 1
        slug = f"{stem}-{n}"
    branch, base, dirty = PREFIX + slug, rev("HEAD"), uncommitted(checkout)
    phase_git.exclude_worktrees()
    try:
        git("worktree", "add", "-q", "-b", branch, path, base)
    except RuntimeError:
        if rev("refs/heads/" + branch) == base:  # the branch was made, the checkout failed
            git("worktree", "remove", "--force", path, ok=(0, 1, 128))
            git("branch", "-D", branch, ok=(0, 1))
        raise
    for key, value in (("tweakInto", into), ("tweakBase", base), ("tweakCheckout", checkout),
                       ("tweakWorktree", path)):
        git("config", "--local", f"branch.{branch}.{key}", value)
    print(f"tweak: {slug}\nbranch: {branch}\ninto: {into}\nbase: {base}\nworktree: {path}")
    for p in dirty:
        print(f"uncommitted: {p}")
    if os.path.exists(os.path.join(checkout, ".gitmodules")):
        print(f"note: {NO_SUBMODULES}")
    if submodule:
        print(f"note: {IN_SUBMODULE}")


# ---- diff and list ----------------------------------------------------------------

def cmd_diff(a):
    t = Tweak(a.slug)
    base = t.diff_base()
    print(f"branch: {t.branch}\ninto: {t.into}\nworktree: {t.worktree}\ncommit: {t.tip}")
    if config(t.branch, "tweakRequest"):
        print(f"request: {config(t.branch, 'tweakRequest')}")
    print(f"command: git diff {base} {t.tip}")
    for p in names("diff", "--name-only", "--no-renames", "-z", base, t.tip):
        print(f"changed: {p}")
    if t.has_worktree():
        for p in uncommitted(t.worktree):
            print(f"worktree uncommitted: {p}")
    if os.path.isdir(t.checkout):
        for p in uncommitted(t.checkout):
            print(f"checkout uncommitted: {p}")
    print()
    sys.stdout.write(git("diff", "--no-color", "--no-ext-diff", "--no-textconv", base, t.tip).stdout)


def cmd_list(a):
    found = []
    for branch in out("for-each-ref", "--format=%(refname:short)", "refs/heads/" + PREFIX).split():
        try:
            t = Tweak(branch)
        except Refused:
            continue
        found.append(f"{branch} into {t.into} worktree {t.worktree}")
        if config(branch, "tweakRequest"):
            found.append(f"  request: {config(branch, 'tweakRequest')}")
    print("\n".join(found) or "none")


def cmd_keep(a):
    t = Tweak(a.slug)
    git("config", "--local", f"branch.{t.branch}.tweakRequest", " ".join(a.request.split()))
    print(f"kept: {t.branch}\nworktree: {t.worktree}\ncommit: {t.tip}")


# ---- accept -----------------------------------------------------------------------

def refuse(t, reason, paths=()):
    listed = "".join(f"\n  {p}" for p in paths)
    raise Refused(f"{reason}; nothing was changed and {t.branch} is kept{listed}")


def in_the_way(checkout, added):
    """Paths the merge would create where something of the user's already is, ignored files
    included: a plain `git merge` overwrites an ignored file without a word."""
    tracked = set(names("ls-files", "-z", cwd=checkout))
    found = set()
    for path in added:
        parts = path.split("/")
        for i in range(1, len(parts)):
            parent = "/".join(parts[:i])
            full = os.path.join(checkout, parent)
            if (os.path.islink(full) or os.path.isfile(full)) and parent not in tracked:
                found.add(parent)
        full = os.path.join(checkout, path)
        if not os.path.lexists(full) or path in tracked:
            continue
        if os.path.isdir(full) and not os.path.islink(full):
            if not names("ls-files", "-z", "--others", "--", path, cwd=checkout):
                continue  # a tracked folder the merge turns into a file
        found.add(path)
    return sorted(found)


def check_merge(t):
    """Every reason to refuse, checked before anything changes."""
    if not os.path.isdir(t.checkout):
        refuse(t, f"the checkout the tweak started from is gone ({t.checkout})")
    on = current_branch(t.checkout)
    if on != t.into:
        refuse(t, f"{t.checkout} is now on {on or 'a detached HEAD'}, not {t.into}, "
                  f"where the tweak started; switch back to accept")
    for head in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD"):
        if rev(head, cwd=t.checkout):
            refuse(t, f"{t.checkout} is in the middle of another merge, cherry-pick or revert")
    if t.has_worktree():
        loose = uncommitted(t.worktree)
        if loose:
            refuse(t, f"the tweak's worktree {t.worktree} has uncommitted changes", loose)
    if t.tip == t.base:
        refuse(t, "there is nothing to merge: no commit on the branch")
    r = git("merge-tree", "--write-tree", "--name-only", "--no-messages", "-z", "HEAD", t.tip,
            cwd=t.checkout, ok=(0, 1))
    tree, *conflicts = [n for n in r.stdout.split("\0") if n]
    if r.returncode:
        refuse(t, f"merging would conflict with what is on {t.into} now", conflicts)
    diff = ("diff", "--name-only", "--no-renames", "-z")
    touched = set(names(*diff, "HEAD", tree, cwd=t.checkout))
    hidden = {e[2:] for e in names("ls-files", "-v", "-z", cwd=t.checkout)
              if (e[0].islower() or e[0] == "S") and os.path.lexists(os.path.join(t.checkout, e[2:]))}
    blocked = touched & (set(uncommitted(t.checkout)) | hidden)
    blocked |= set(in_the_way(t.checkout, names(*diff, "--diff-filter=A", "HEAD", tree, cwd=t.checkout)))
    if blocked:
        refuse(t, "the merge would touch files with uncommitted or untracked changes", sorted(blocked))
    # A required filter that fails midway leaves files deleted, so run each one first.
    for p in names(*diff, "--diff-filter=d", "HEAD", tree, cwd=t.checkout):
        r = subprocess.run(["git", "cat-file", "--filters", f"{tree}:{p}"], cwd=t.checkout, capture_output=True)
        entry = git("ls-tree", tree, "--", p, cwd=t.checkout).stdout
        if r.returncode and not entry.startswith("160000"):  # a submodule pointer has no blob
            refuse(t, "a Git filter fails on a file the merge would write", [p])
    if git("merge-base", "--is-ancestor", "HEAD", t.tip, cwd=t.checkout, ok=(0, 1)).returncode:
        staged = names("diff", "--cached", "--name-only", "-z", cwd=t.checkout)
        if staged:
            refuse(t, f"{t.into} has moved on, and a merge commit can't be made over staged changes", staged)


def strip_attribution(t):
    """The branch is unpushed: Claude author and trailer marks come off its commits (D44, D46)."""
    r = subprocess.run([sys.executable, os.path.join(SHARED, "check_attribution.py"),
                        "--branch", t.branch, "--base", t.diff_base()],
                       cwd=t.checkout, capture_output=True, text=True)
    if r.returncode == 1:
        refuse(t, r.stderr.strip())
    if r.stdout.strip() != "clean":
        print(r.stdout.strip())
    t.tip = rev("refs/heads/" + t.branch)


def cmd_accept(a):
    t = Tweak(a.slug)
    check_merge(t)
    strip_attribution(t)
    before, loose = rev("HEAD", cwd=t.checkout), uncommitted(t.checkout)
    r = subprocess.run(["git", "merge", "--ff", "--no-squash", "--commit", "--no-autostash",
                        "--no-overwrite-ignore", "--no-edit", "-m", f"Merge tweak: {t.slug}", t.branch],
                       cwd=t.checkout, capture_output=True, text=True, errors="replace")
    if r.returncode:
        if rev("MERGE_HEAD", cwd=t.checkout):
            git("merge", "--abort", cwd=t.checkout)
        if rev("HEAD", cwd=t.checkout) != before:
            raise RuntimeError(f"git merge failed but HEAD moved: {r.stderr.strip()}")
        why = f"git would not merge: {r.stderr.strip() or r.stdout.strip()}"
        left = sorted(set(uncommitted(t.checkout)) - set(loose))
        if left:
            raise Refused(f"{why}\nGit stopped partway and left these changed; they had no uncommitted "
                          f"work before, and {t.branch} is kept: {', '.join(left)}")
        refuse(t, why)
    head = rev("HEAD", cwd=t.checkout)
    how = "fast-forward" if head == t.tip else "merge commit"
    print(f"merged: {t.branch} into {t.into} ({how}) {head}")
    if t.has_worktree():
        r = git("worktree", "remove", t.worktree, cwd=t.checkout, ok=(0, 1, 128))
        if r.returncode:
            print(f"left: the worktree and {t.branch} ({r.stderr.strip()})")
            return
    r = git("branch", "-d", t.branch, cwd=t.checkout, ok=(0, 1, 128))
    if r.returncode:
        print(f"left: {t.branch} ({r.stderr.strip()})")
        return
    print("removed: the tweak's branch and worktree")


# ---- reject -----------------------------------------------------------------------

def cmd_reject(a):
    t = Tweak(a.slug)
    there = t.has_worktree()
    loose = uncommitted(t.worktree) if there else []
    unknown = [p for p in loose if p not in a.discard]
    if unknown:
        refuse(t, f"{t.worktree} has uncommitted changes the user hasn't been told about "
                  f"(tell them, then name each with --discard)", unknown)
    if there:
        git("worktree", "remove", *(["--force"] if loose else []), t.worktree)
    elif os.path.realpath(t.worktree) in worktrees():
        git("worktree", "remove", t.worktree, ok=(0, 1, 128))  # its folder is already gone
    git("branch", "-D", t.branch)
    print(f"commit: {t.tip}\nrecover: git branch {t.branch} {t.tip}")
    print("removed: the tweak's branch and worktree")


# ---- main -------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("start").add_argument("name")
    for command in ("diff", "accept", "reject"):
        p = sub.add_parser(command)
        p.add_argument("slug")
        if command == "reject":
            p.add_argument("--discard", nargs="+", default=[], metavar="PATH")
    p = sub.add_parser("keep")
    p.add_argument("slug")
    p.add_argument("request")
    sub.add_parser("list")
    a = ap.parse_args(argv)
    try:
        if a.command != "start" and git("rev-parse", "--git-dir", ok=(0, 128)).returncode:
            raise Refused("not a git repository")
        {"start": cmd_start, "diff": cmd_diff, "accept": cmd_accept,
         "reject": cmd_reject, "keep": cmd_keep, "list": cmd_list}[a.command](a)
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    except RuntimeError as e:
        print(f"tweak_git: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
