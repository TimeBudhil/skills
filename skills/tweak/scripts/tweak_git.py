#!/usr/bin/env python3
"""tweak_git: tweak's branch and worktree moves (D56). Stdlib only.

  start <name>                  branch `tweak/<slug>` from HEAD, in `.worktrees/tweak-<slug>`
  diff <slug>                   what the branch changes, the commit shown, what is uncommitted
  ready <slug> <commit> [--docs]  bring that commit up to date with the user's branch, in the
                                tweak's worktree; --docs when accepting will write docs
  accept <slug> <commit> [--discard P…]  fast-forward the user's branch; only the pack's docs
                                may follow <commit>
  reject <slug> [--discard P…]  remove the branch and worktree; prints the commit to recover it
  keep <slug> "<request>"       record what was asked and why, for a later window to pick up
  list                          the tweaks still open

The user's checkout changes only through accept's fast-forward. Only a branch this script made
(marked in its git config) is acted on. A slug already in use gets a number (`x`, `x-2`, ...).
A detached HEAD, a repository with no commits, a folder outside Git and a branch named `tweak`
are refused. Exit codes: 0 done; 1 error; 2 refused.
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Cross-skill, as the pack's other scripts do it: implement-phase owns how `.worktrees/`
# is kept out of `git status`, and what counts as a Claude mark on a commit.
sys.path.insert(0, os.path.join(HERE, "..", "..", "implement-phase", "scripts"))
sys.dont_write_bytecode = True  # no __pycache__ in the plugin folder
import check_attribution  # noqa: E402
import phase_git  # noqa: E402

PREFIX = "tweak/"
HEADS = "refs/heads/"
# A diff that no user setting (diff.relative, a submodule's `ignore`) can cut short.
DIFF = ("-c", "diff.relative=false", "diff", "--no-relative", "--ignore-submodules=none",
        "--no-color", "--no-ext-diff", "--no-textconv", "--submodule=short")
NAMES = (*DIFF, "--name-only", "--no-renames", "-z")
# The pack's own files under docs/; anything else there is ordinary code.
PACK = ("REQUIREMENTS.md", "HISTORY.md", "GLOSSARY.md", "PLAN.md", "phases/")
NO_SUBMODULES = ("submodules are not covered: the tweak's worktree doesn't check them out, "
                 "and nothing inside one is changed")
IN_SUBMODULE = ("this is a submodule, and a tweak covers only its own repository: "
                "the outer repository (not covered) keeps its old pointer to it")
THEIRS = ("Commit or move them, then run this again: that is the user's to do, so never restore "
          "or discard their files for them.")


class Refused(Exception):
    pass


def git(*args, cwd=None, ok=(0,), stdin=None):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd, input=stdin,
                       capture_output=True, text=True, errors="replace")
    if ok is not None and r.returncode not in ok:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def out(*args, cwd=None):
    return git(*args, cwd=cwd).stdout.strip()


def names(*args, cwd=None):
    """A NUL-separated list from git (pass -z)."""
    return [n for n in git(*args, cwd=cwd).stdout.split("\0") if n]


def rev(ref, cwd=None):
    """The commit of a hash or a full ref name; a short name could mean a tag."""
    return git("rev-parse", "--verify", "-q", ref + "^{commit}", cwd=cwd, ok=(0, 1, 128)).stdout.strip() or None


def is_ancestor(a, b):
    return git("merge-base", "--is-ancestor", a, b, ok=(0, 1)).returncode == 0


def current_branch(cwd):
    ref = git("symbolic-ref", "-q", "HEAD", cwd=cwd, ok=(0, 1)).stdout.strip()
    return ref[len(HEADS):] if ref.startswith(HEADS) else None


def status(cwd, *flags):
    return names("status", "--porcelain", "-z", "--no-renames", "--ignore-submodules=none", *flags, cwd=cwd)


def uncommitted(cwd):
    """Modified, staged, deleted and untracked paths, from the checkout's root."""
    return sorted(e[3:] for e in status(cwd, "-uall"))


def ignored(cwd):
    """Ignored files, a wholly ignored folder as one entry."""
    return sorted(e[3:] for e in status(cwd, "--ignored", "-unormal") if e.startswith("!! "))


def same(a, b):
    return os.path.realpath(a) == os.path.realpath(b)


def stamped(checkout, path):
    """`<blob or gone> <path>`: a file as it is now."""
    full = os.path.join(checkout, path)
    blob = out("hash-object", "--no-filters", "--", full) if os.path.isfile(full) else "gone"
    return f"{blob} {path}"


def worktrees():
    """{path: branch or None} for every registered worktree."""
    found, path = {}, None
    for line in out("worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            path = os.path.realpath(line[len("worktree "):])
            found[path] = None
        elif line.startswith("branch " + HEADS):
            found[path] = line[len("branch " + HEADS):]
    return found


def config(branch, key, every=False):
    r = git("config", "--local", "--get-all" if every else "--get", f"branch.{branch}.{key}", ok=(0, 1))
    return r.stdout.splitlines() if every else r.stdout.strip() or None


def marked(revisions):
    """`<hash> (<marks>) <subject>` for each commit carrying a Claude author or trailer (D44).
    The user's own Git identity is never a mark, even when their name is Claude."""
    mine = tuple(git("config", key, ok=(0, 1)).stdout.strip() for key in ("user.name", "user.email"))
    found = []
    for c in check_attribution.commits([revisions]):
        own = {role for role, who in (("author", (c.author_name, c.author_email)),
                                      ("committer", (c.committer_name, c.committer_email)))
               if who == mine and not mine[1].endswith("@anthropic.com")}
        why = [r for r in check_attribution.reasons(c) if r not in own]
        if why:
            found.append(f"{c.hash[:10]} ({', '.join(why)}) {check_attribution.subject(c)}")
    return found


class Tweak:
    """A branch `start` made, read back from the marks it left in the branch's config."""

    def __init__(self, name):
        self.slug = name[len(PREFIX):] if name.startswith(PREFIX) else name
        self.branch = PREFIX + self.slug
        self.into, self.base, self.checkout, self.worktree, self.docs = (
            config(self.branch, "tweak" + k) for k in ("Into", "Base", "Checkout", "Worktree", "Docs"))
        self.tip = rev(HEADS + self.branch)
        if not (self.into and self.base and self.checkout and self.worktree and self.docs and self.tip):
            raise Refused(f"{self.branch} was not made by tweak (or is gone); nothing was changed")
        self.into_ref = HEADS + self.into

    def pack(self):
        return [f"{self.docs}/{name}" for name in PACK]

    def in_pack(self, path):
        return any(path.startswith(p) if p.endswith("/") else path == p for p in self.pack())

    def remember(self):
        """Record what of the user's branch the tweak now carries, for when the reflog is gone."""
        found = git("merge-base", self.tip, self.into_ref, ok=(0, 1, 128)).stdout.strip()
        if found and found != self.base and found not in config(self.branch, "tweakTook", every=True):
            git("config", "--local", "--add", f"branch.{self.branch}.tweakTook", found)

    def refuse(self, reason, paths=(), advice=""):
        listed = "".join(f"\n  {p}" for p in paths)
        raise Refused(f"{reason}; nothing was changed and {self.branch} is kept{listed}"
                      + (f"\n{advice}" if advice else ""))

    def has_worktree(self):
        """True when its worktree is there; refused when it now holds something else."""
        registered = worktrees()
        path = os.path.realpath(self.worktree)
        elsewhere = [p for p, b in registered.items() if b == self.branch and p != path]
        if elsewhere:
            self.refuse(f"{self.branch} is checked out in {', '.join(elsewhere)}; switch that off first")
        if path not in registered or not os.path.isdir(path):
            return False
        if registered[path] != self.branch:
            self.refuse(f"{self.worktree} is on {registered[path] or 'a detached HEAD'}, not {self.branch}")
        return True

    def rewritten(self):
        """Why merging would undo the user's rewrite, or None: the branch carries a commit that
        was on the user's branch (its start, one it took in, or one the reflog remembers) and isn't now."""
        head = rev(self.into_ref)
        if not head:
            return None
        carried = set(out("rev-list", f"{head}..{self.tip}").split())
        past = out("log", "-g", "--format=%H", self.into_ref).split()
        gone = git("rev-list", "--ignore-missing", "--stdin", stdin="\n".join([*past, "^" + head]) + "\n")
        took = config(self.branch, "tweakTook", every=True)
        dropped = carried & {self.base, *took, *gone.stdout.split()}
        if not dropped:
            return None
        return (f"`{self.into}` was rewritten since this tweak started: an amend, reset or rebase dropped "
                f"commit {sorted(dropped)[0][:10]}, which the tweak carries, so merging it would bring "
                f"back what was removed")

    def rewrite_advice(self):
        return (f"Offer to redo the change from `{self.into}` as it is now (a new tweak; reject this one "
                f"only if the user says so), keep it, or reject it. Never merge it by hand.")

    def shown_base(self):
        """What the diff starts from: the starting commit, or what of the user's it has since taken in."""
        if not rev(self.into_ref) or self.rewritten():
            return self.base
        return git("merge-base", self.tip, self.into_ref, ok=(0, 1)).stdout.strip() or self.base

    def docs_written(self):
        found = out("rev-list", "--no-merges", "--abbrev-commit", "--abbrev=10",
                    f"{rev(self.into_ref) or self.base}..{self.tip}", "--",
                    *(":(top)" + p for p in self.pack()))
        return " ".join(found.split()) or "no"


# ---- start ------------------------------------------------------------------------

def docs_folder(checkout):
    """The docs/ of the project tweak is run from: the nearest folder up that has
    REQUIREMENTS, else the current one; relative to the checkout."""
    top, here = os.path.realpath(checkout), os.path.realpath(os.getcwd())
    found = here
    while found != top and not os.path.isfile(os.path.join(found, "docs", "REQUIREMENTS.md")):
        found = os.path.dirname(found)
    if not os.path.isfile(os.path.join(found, "docs", "REQUIREMENTS.md")):
        found = here
    return os.path.relpath(os.path.join(found, "docs"), top)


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
    if rev(HEADS + PREFIX.rstrip("/")):
        raise Refused("you have a branch named `tweak`, and git can't make `tweak/...` branches beside it; "
                      "rename it (`git branch -m tweak <new name>`) and try again")
    submodule = bool(out("rev-parse", "--show-superproject-working-tree"))
    gitdir, common = (out("rev-parse", "--path-format=absolute", f) for f in ("--git-dir", "--git-common-dir"))
    root = checkout if same(gitdir, common) else next(iter(worktrees()))
    stem = re.sub(r"[^a-z0-9]+", "-", a.name.lower()).strip("-")[:40].strip("-") or "change"
    registered, slug, n = worktrees(), stem, 1
    while True:
        path = os.path.join(os.path.realpath(root), phase_git.WORKTREES, "tweak-" + slug)
        if not (rev(HEADS + PREFIX + slug) or os.path.lexists(path) or path in registered):
            break
        n += 1
        slug = f"{stem}-{n}"
    branch, base, dirty = PREFIX + slug, rev("HEAD"), uncommitted(checkout)
    docs = docs_folder(checkout)
    phase_git.exclude_worktrees()
    try:
        git("worktree", "add", "-q", "-b", branch, path, base)
    except RuntimeError:
        if rev(HEADS + branch) == base:  # the branch was made, the checkout failed
            git("worktree", "remove", "--force", path, ok=None)
            git("branch", "-D", branch, ok=None)
        raise
    for key, value in (("Into", into), ("Base", base), ("Checkout", checkout), ("Worktree", path),
                       ("Docs", docs)):
        git("config", "--local", f"branch.{branch}.tweak{key}", value)
    for p in ignored(path):  # a checkout hook's: not work done in the tweak
        git("config", "--local", "--add", f"branch.{branch}.tweakIgnored", p)
    print(f"tweak: {slug}\nbranch: {branch}\ninto: {into}\nbase: {base}\nworktree: {path}\n"
          f"docs: {os.path.join(path, docs)}")
    for p in dirty:
        print(f"uncommitted: {p}")
    if os.path.exists(os.path.join(checkout, ".gitmodules")):
        print(f"note: {NO_SUBMODULES}")
    if submodule:
        print(f"note: {IN_SUBMODULE}")


# ---- diff, list and keep ----------------------------------------------------------

def cmd_diff(a):
    t = Tweak(a.slug)
    base, why = t.shown_base(), t.rewritten()
    if not why:
        t.remember()
    print(f"branch: {t.branch}\ninto: {t.into}\nworktree: {t.worktree}\n"
          f"docs: {os.path.join(t.worktree, t.docs)}")
    if config(t.branch, "tweakRequest"):
        print(f"request: {config(t.branch, 'tweakRequest')}")
    print(f"commit: {t.tip}\ncommand: git diff --no-relative --ignore-submodules=none {base} {t.tip}")
    if why:
        print(f"rewritten: {why}. {t.rewrite_advice()}")
    for p in names(*NAMES, base, t.tip):
        print(f"changed: {p}")
    print(f"docs written: {t.docs_written()}")
    for line in marked(f"{base}..{t.tip}"):
        print(f"claude marks: {line} (have the agent rewrite it before asking)")
    if t.has_worktree():
        for p in uncommitted(t.worktree):
            print(f"worktree uncommitted: {p}")
        for p in ignored(t.worktree):
            print(f"worktree ignored: {p}")
    if os.path.isdir(t.checkout):
        for p in uncommitted(t.checkout):
            print(f"checkout uncommitted: {p}")
    print()
    sys.stdout.write(git(*DIFF, base, t.tip).stdout)


def cmd_list(a):
    found = []
    for ref in out("for-each-ref", "--format=%(refname)", HEADS + PREFIX).split():
        try:
            t = Tweak(ref[len(HEADS):])
        except Refused:
            continue
        found.append(f"{t.branch} into {t.into} worktree {t.worktree}")
        if config(t.branch, "tweakRequest"):
            found.append(f"  request: {config(t.branch, 'tweakRequest')}")
    print("\n".join(found) or "none")


def cmd_keep(a):
    t = Tweak(a.slug)
    git("config", "--local", f"branch.{t.branch}.tweakRequest", " ".join(a.request.split()))
    print(f"kept: {t.branch}\nworktree: {t.worktree}\ncommit: {t.tip}")


# ---- ready and accept -------------------------------------------------------------

def checked(t, commit):
    """What ready and accept both need before anything changes; returns the shown commit."""
    shown = rev(commit)
    if not (shown and len(commit) >= 7 and shown.startswith(commit)):
        t.refuse(f"{commit} is not a commit; pass the hash `diff` or `ready` printed")
    if not os.path.isdir(t.checkout):
        t.refuse(f"the checkout the tweak started from is gone ({t.checkout})")
    on = current_branch(t.checkout)
    if on != t.into:
        t.refuse(f"{t.checkout} is now on {on or 'a detached HEAD'}, not {t.into}, where the tweak started",
                 advice=f"Switch back to {t.into}, then run this again.")
    why = t.rewritten()
    if why:
        t.refuse(why, advice=t.rewrite_advice())
    for head in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD"):
        if rev(head, cwd=t.checkout):
            t.refuse(f"{t.checkout} is in the middle of another merge, cherry-pick or revert")
    if not t.has_worktree():
        t.refuse("its worktree is gone",
                 advice=f"Bring it back: git worktree add -f \"{t.worktree}\" {t.branch}")
    loose = uncommitted(t.worktree)
    if loose:
        t.refuse(f"the tweak's worktree {t.worktree} has uncommitted changes", loose,
                 "Have the agent commit or remove them, then run diff again.")
    if t.tip == t.base:
        t.refuse("there is nothing to merge: no commit on the branch")
    return shown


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


def check_checkout(t, tree, docs=False):
    """Refuse when moving the checkout to `tree` would touch or break something of the user's."""
    touched = set(names(*NAMES, "HEAD", tree, cwd=t.checkout))
    loose = set(uncommitted(t.checkout))
    hidden = {e[2:] for e in names("ls-files", "-v", "-z", cwd=t.checkout)
              if (e[0].islower() or e[0] == "S") and os.path.lexists(os.path.join(t.checkout, e[2:]))}
    key = f"branch.{t.branch}.tweakLeft"
    left = [p for p in sorted(loose) if stamped(t.checkout, p) in config(t.branch, "tweakLeft", every=True)]
    if left:
        t.refuse(f"an earlier accept stopped partway and left these changed: {', '.join(left)}",
                 advice="They are not the user's edits, so don't commit them. Once what made Git fail (a "
                        "filter, say) is fixed, and on the user's yes, `git restore --source=HEAD --staged "
                        "--worktree -- <file>` puts a tracked one back; a new one can be deleted.")
    git("config", "--local", "--unset-all", key, ok=None)
    blocked = touched & (loose | hidden)
    blocked |= set(in_the_way(t.checkout, names(*NAMES, "--diff-filter=A", "HEAD", tree, cwd=t.checkout)))
    if docs:
        blocked |= {p for p in loose if t.in_pack(p)}
    if blocked:
        t.refuse("the merge would touch files with uncommitted or untracked changes", sorted(blocked), THEIRS)


def change(t, old, new):
    """The change outside the pack's docs, byte for byte but for line numbers and blob ids."""
    diff = subprocess.run(["git", *DIFF, "--binary", "--no-renames", old, new, "--", ":(top)",
                           *(":(exclude,top)" + p for p in t.pack())], capture_output=True, check=True).stdout
    return re.sub(rb"(?m)^(index|@@) [^\n]*", rb"\1", diff)


def cmd_ready(a):
    t = Tweak(a.slug)
    shown = checked(t, a.commit)
    if t.tip != shown:
        t.refuse(f"the branch has commits after {shown[:10]}, the one shown",
                 advice="Run diff again and show the user what it prints now.")
    head = rev(t.into_ref)
    r = git("merge-tree", "--write-tree", "--name-only", "--no-messages", "-z", head, t.tip, ok=(0, 1))
    tree, *conflicts = [n for n in r.stdout.split("\0") if n]
    if r.returncode:
        advice = (f"Have the agent merge {t.into} into the branch in {t.worktree} and resolve these, "
                  f"then run diff and ask the user again.")
        if any(t.in_pack(p) for p in conflicts):
            advice += (" That includes editing the pack's files under docs/, keeping both sides' entries; an ID both "
                       "added goes to the tweak's row as the next free one, in REQUIREMENTS and HISTORY.")
        t.refuse(f"merging {t.into} would conflict", conflicts, advice)
    check_checkout(t, tree, a.docs)
    new = int(out("rev-list", "--count", f"{t.tip}..{head}"))
    differs = False
    if new:
        before = change(t, out("merge-base", head, t.tip), t.tip)
        r = git("merge", "--no-ff", "--no-squash", "--commit", "--no-autostash", "--no-edit",
                "-m", f"Merge {t.into} into {t.branch}", head, cwd=t.worktree, ok=None)
        if r.returncode:
            if rev("MERGE_HEAD", cwd=t.worktree):
                git("merge", "--abort", cwd=t.worktree)
            t.refuse(f"git would not merge {t.into} into the tweak: {r.stderr.strip() or r.stdout.strip()}")
        t.tip = rev(HEADS + t.branch)
        differs = change(t, head, t.tip) != before
        t.remember()
    print(f"ready: {t.tip}\nnew commits: {f'{new} merged from {t.into}' if new else 'none'}\n"
          f"differs: {'yes' if differs else 'no'}\ndocs written: {t.docs_written()}")
    for p in ignored(t.worktree):
        print(f"worktree ignored: {p}")
    if new:
        print(f"next: rerun the tests in {t.worktree}. If they fail, or differs is yes, run diff and "
              f"ask the user again.")


def step_out(t):
    """Run git from outside the worktree about to be removed."""
    os.chdir(t.checkout if os.path.isdir(t.checkout)
             else out("rev-parse", "--path-format=absolute", "--git-common-dir"))


def check_ignored(t, told):
    at_start = config(t.branch, "tweakIgnored", every=True)
    new = [p for p in ignored(t.worktree) if p not in at_start and p not in told]
    if new:
        t.refuse(f"{t.worktree} holds ignored files made since it started, and removing it deletes them", new,
                 "Tell the user; on their yes, run this again with --discard and each path.")


def remove_worktree(t, force=False):
    """None when removed, else git's reason. Git wants --force for a checked-out submodule; that is
    safe on a clean worktree whose submodule pointers the tweak didn't move."""
    for p in ignored(t.worktree):
        print(f"deleting ignored: {p}")
    links = {e.split("\t", 1)[1] for e in names("ls-files", "-s", "-z", cwd=t.worktree) if e.startswith("160000")}
    checked_out = any(os.path.exists(os.path.join(t.worktree, p, ".git")) for p in links)
    moved = links & set(names(*NAMES, t.shown_base(), t.tip))
    sys.stdout.flush()
    r = git("worktree", "remove", *(["--force"] if force or (checked_out and not moved) else []),
            t.worktree, ok=None)
    return r.stderr.strip() if r.returncode else None


def cmd_accept(a):
    t = Tweak(a.slug)
    step_out(t)
    shown = checked(t, a.commit)
    again = "Run diff, then ready, again."
    if not is_ancestor(shown, t.tip):
        t.refuse(f"{shown[:10]} is no longer on the branch",
                 advice="Run diff, show the user what it prints now and ask again.")
    later = out("rev-list", f"{shown}..{t.tip}").split()
    merges = out("rev-list", "--merges", f"{shown}..{t.tip}").split()
    # Porcelain diff: diff-tree lets a submodule's `ignore = all` hide a moved pointer.
    other = {p for c in later if c not in merges for p in names(*NAMES, c + "^", c) if not t.in_pack(p)}
    if merges or other:
        t.refuse(f"commits after {shown[:10]}, the one shown, change more than the pack's docs", sorted(other),
                 "Run diff, show the user what it prints now and ask again.")
    head = rev(t.into_ref)
    if not is_ancestor(head, t.tip):
        t.refuse(f"{t.into} has new commits", advice=again)
    found = marked(f"{head}..{t.tip}")
    if found:
        t.refuse("commits carry Claude marks", found, "Rewrite their messages or author, then run diff again.")
    check_checkout(t, t.tip)
    check_ignored(t, a.discard)
    loose = uncommitted(t.checkout)
    r = git("merge", "--ff-only", "--no-autostash", "--no-overwrite-ignore", t.tip, cwd=t.checkout, ok=None)
    if rev(t.into_ref) != t.tip or r.returncode:
        why = f"git would not merge: {r.stderr.strip() or r.stdout.strip()}"
        left = sorted(set(uncommitted(t.checkout)) - set(loose))
        if left:
            for path in left:
                git("config", "--local", "--add", f"branch.{t.branch}.tweakLeft", stamped(t.checkout, path))
            raise Refused(f"{why}\nGit stopped partway and left these changed; they had no uncommitted "
                          f"work before, and {t.branch} is kept: {', '.join(left)}")
        t.refuse(why)
    print(f"merged: {t.branch} into {t.into} (fast-forward) {t.tip}")
    why = remove_worktree(t)
    if why is None:
        r = git("branch", "-d", t.branch, cwd=t.checkout, ok=None)
        why = r.stderr.strip() if r.returncode else None
    if why is None:
        print("removed: the tweak's branch and worktree")
    else:
        print(f"left: {t.branch} and maybe its worktree ({' '.join(why.split())}). The merge is done. To remove them: "
              f"git worktree remove \"{t.worktree}\" && git branch -d {t.branch}")


# ---- reject -----------------------------------------------------------------------

def cmd_reject(a):
    t = Tweak(a.slug)
    step_out(t)
    there = t.has_worktree()
    loose = uncommitted(t.worktree) if there else []
    unknown = [p for p in loose if p not in a.discard]
    if unknown:
        t.refuse(f"{t.worktree} has uncommitted changes the user hasn't been told about", unknown,
                 "Tell the user; on their yes, run this again with --discard and each path.")
    if there:
        check_ignored(t, a.discard)
    print(f"commit: {t.tip}\nrecover: git branch {t.branch} {t.tip}")
    if there:
        why = remove_worktree(t, force=bool(loose))
        if why:
            raise RuntimeError(f"nothing was removed, the tweak is kept: {why}")
    elif os.path.realpath(t.worktree) in worktrees():
        git("worktree", "remove", t.worktree, ok=None)  # its folder is already gone
    git("branch", "-D", t.branch)
    print("removed: the tweak's branch and worktree")


# ---- main -------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("start").add_argument("name")
    for command in ("diff", "ready", "accept", "reject", "keep"):
        p = sub.add_parser(command)
        p.add_argument("slug")
        if command in ("ready", "accept"):
            p.add_argument("commit")
        if command == "ready":
            p.add_argument("--docs", action="store_true")
        if command in ("accept", "reject"):
            p.add_argument("--discard", nargs="+", default=[], metavar="PATH")
        if command == "keep":
            p.add_argument("request")
    sub.add_parser("list")
    a = ap.parse_args(argv)
    try:
        if a.command != "start" and git("rev-parse", "--git-dir", ok=(0, 128)).returncode:
            raise Refused("not a git repository")
        {"start": cmd_start, "diff": cmd_diff, "ready": cmd_ready, "accept": cmd_accept,
         "reject": cmd_reject, "keep": cmd_keep, "list": cmd_list}[a.command](a)
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    except (RuntimeError, check_attribution.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
