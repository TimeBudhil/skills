#!/usr/bin/env python3
"""Keep tweak's own changes apart from what was already uncommitted (D68).

  tweak_diff.py snapshot    print `snapshot: <id>` for the working tree as it is now,
                            then `uncommitted: <path>` for each file already changed
  tweak_diff.py diff <id>   print `finished: <id2>` for the tree as it is now, then
                            `changed: <path>` lines and the diff since the snapshot
  tweak_diff.py undo <id> <id2> [--leave <path> ...]
                            put the files that changed between the two back as they
                            were in the snapshot. A file changed since <id2>, or named
                            by --leave, or that can't be restored without losing
                            something else is left and named, and the exit code is 2.
                            A --leave path is as printed, absolute, or starting with
                            ./ or ../ from the current folder. One that matches no
                            changed file is refused (exit 1) and nothing is changed.

A snapshot is a git tree built in a throwaway copy of the index, so HEAD, the index,
the stash list and the files are all left as they are. The tree holds each file's bytes
as they are on disk, with no line-ending or other conversion, and includes files marked
skip-worktree or assume-unchanged, so `undo` gives back exactly what was there. Ignored files and nested
repositories aren't in it, only their paths: whatever was there is never deleted,
and an ignored file's contents are never printed.
"""
import os
import shutil
import stat
import subprocess
import sys
import tempfile


def git(*args, env=None, stdin=None, ok=(0,), errors="replace"):
    r = subprocess.run(["git", "-c", "core.quotePath=false", "-c", "core.safecrlf=false", *args],
                       env=env, input=stdin, capture_output=True, text=True, errors=errors)
    if r.returncode not in ok:
        sys.exit(f"git {args[0]}: {r.stderr.strip()}")
    return r.stdout


def contents(tree_id, path):
    """A file's bytes as the tree holds them."""
    return subprocess.run(["git", "cat-file", "blob", f"{tree_id}:{path}"],
                          capture_output=True, check=True).stdout


def status(*args, env=None):
    """`git status` entries as (two-letter code, path)."""
    out = git("status", "--porcelain", "-z", "--no-renames", "--untracked-files=all", *args, env=env)
    return [(e[:2], e[3:]) for e in out.split("\0") if e]


def entries(env=None):
    """The index as {path: (mode, blob id)}."""
    out = git("ls-files", "-s", "-z", env=env, errors="surrogateescape")
    found = {}
    for entry in out.split("\0")[:-1]:
        meta, path = entry.split("\t", 1)
        found[path] = tuple(meta.split()[:2])
    return found


def as_on_disk(env):
    """Make the throwaway index hold each file as it is on disk.

    `git add` converts line endings and runs filters, and passes over files marked
    skip-worktree or assume-unchanged, so every entry is read again here.
    """
    index, found, files = entries(env), {}, []
    for path, (mode, blob) in index.items():
        if mode == "160000":
            continue
        try:
            st = os.lstat(path)
        except (FileNotFoundError, NotADirectoryError):
            st = None
        if st is None or stat.S_ISDIR(st.st_mode):
            found[path] = ("0", "0" * len(blob))  # drops the entry
        elif stat.S_ISLNK(st.st_mode):
            found[path] = ("120000", git("hash-object", "-w", "--stdin", stdin=os.readlink(path),
                                         errors="surrogateescape").strip())
        else:
            if not mode.startswith("100"):
                mode = "100755" if st.st_mode & stat.S_IXUSR else "100644"
            files.append((path, mode))
    for at in range(0, len(files), 500):
        batch = files[at:at + 500]
        blobs = git("hash-object", "-w", "--no-filters", "--", *[p for p, _ in batch],
                    errors="surrogateescape").split()
        found.update({path: (mode, blob) for (path, mode), blob in zip(batch, blobs)})
    changes = "".join(f"{mode} {blob}\t{path}\0" for path, (mode, blob) in found.items()
                      if (mode, blob) != index[path])
    if changes:
        git("update-index", "-z", "--index-info", env=env, stdin=changes, errors="surrogateescape")


def hidden_changes():
    """Changed files that `git status` passes over: skip-worktree and assume-unchanged ones."""
    index, found = entries(), []
    for entry in git("ls-files", "-v", "-z", errors="surrogateescape").split("\0")[:-1]:
        tag, path = entry[0], entry[2:]
        sparse = tag.upper() == "S"
        if not (sparse or tag.islower()) or index[path][0] not in ("100644", "100755"):
            continue
        if not os.path.isfile(path):
            if not sparse:  # a sparse checkout leaves these out on purpose
                found.append(path)
        elif git("hash-object", "--", path, errors="surrogateescape").strip() != index[path][1]:
            found.append(path)
    return found


def tree(since=None):
    """(tree id, nested repositories) for the working tree, untracked files included.

    With `since`, every file of that tree is followed even if an ignore rule now covers it.
    """
    with tempfile.TemporaryDirectory() as d:
        index = os.path.join(d, "index")
        env = {**os.environ, "GIT_INDEX_FILE": index}
        real = git("rev-parse", "--git-path", "index").strip()
        if since:  # from an empty index, so no flag or cached state of the real one is carried
            git("read-tree", since, env=env)
        elif os.path.exists(real):
            shutil.copy2(real, index)
        # With every other untracked folder expanded, a trailing slash is a nested repo.
        nested = [p for code, p in status(env=env) if code == "??" and p.endswith("/")]
        git("add", "-A", "--", ".", *[f":(exclude,literal){p}" for p in nested], env=env)
        as_on_disk(env)
        return git("write-tree", env=env).strip(), nested


def ignored():
    """Ignored paths. A folder that is itself ignored is one entry ending in `/`."""
    return [p for code, p in status("--ignored=matching") if code == "!!"]


def new_ignored(files, since, existed):
    """Paths an ignore rule the tweak changed now hides, made after the snapshot.

    A folder that already held something is never called new: the new files in it are.
    """
    if not any(os.path.basename(p) == ".gitignore" for p in files):
        return []
    known = set(git("ls-tree", "-r", "--name-only", "-z", since).split("\0"))
    found = []
    for path in ignored():
        if path.endswith("/") and any(p.startswith(path) for p in known | existed):
            inside = git("--literal-pathspecs", "ls-files", "-z", "--others", "--ignored",
                         "--exclude-standard", "--", path)
            found += [p for p in inside.split("\0") if p]
        else:
            found.append(path)
    return [p for p in found if p not in known and not covers(existed, p)]


def covers(paths, path):
    """Was `path` one of `paths`, inside one of those folders, or a folder holding one?"""
    parts = path.split("/")
    return (path in paths or any("/".join(parts[:i]) + "/" in paths for i in range(1, len(parts) + 1))
            or any(p.startswith(path + "/") for p in paths))


def changed(since, now):
    """{path: (status letter, is a submodule)} for the files that differ between two trees."""
    fields = git("diff", "--raw", "--no-renames", "--no-abbrev", "-z", since, now).split("\0")[:-1]
    return {path: (meta.split()[-1], "160000" in meta) for meta, path in zip(fields[::2], fields[1::2])}


def diff(then, record, existed):
    now, nested = tree(then)
    files = changed(then, now)
    # check-ignore exits 1 when nothing matches, and never reports a tracked file.
    hidden = set(git("check-ignore", "-z", "--stdin", stdin="".join(p + "\0" for p in files),
                     ok=(0, 1)).split("\0")) if files else set()
    hidden |= {p for p in files if covers(existed, p)}
    lines = [f"not shown: {p} (ignored)" for p in sorted(hidden - {""})]
    lines += [f"not shown: {p} (ignored, new)" for p in new_ignored(files, then, existed)]
    lines += [f"not shown: {p} (nested repository)" for p in nested if not covers(existed, p)]
    shown = [p for p in files if p not in hidden]
    print(f"finished: {now}.{record}")
    if not shown and not lines:
        print("no changes")
    for path in shown:
        print(f"changed: {path}")
    for line in lines:
        print(line)
    if shown:
        print(git("--literal-pathspecs", "diff", "--no-renames", "--no-ext-diff", "--no-color",
                  then, now, "--", *shown), end="")


def ancestors(path):
    parts = path.split("/")
    return ["/".join(parts[:i]) for i in range(1, len(parts))]


def is_dir(path):
    return os.path.isdir(path) and not os.path.islink(path)


def plan(then, finished, existed, leave):
    """(to remove, to restore, kept, {left path: why}), worked out before anything is changed."""
    now, nested = tree(then)
    edited, since_then = changed(then, finished), changed(finished, now)
    unknown = sorted(p for p, path in leave.items() if path not in edited and path not in since_then)
    if unknown:
        sys.exit(f"undo: nothing changed. --leave matches no changed file: {', '.join(unknown)}")
    leave = set(leave.values())
    differs = changed(then, now)
    remove, restore, kept, left = [], [], [], {}
    for path, (letter, submodule) in edited.items():
        if covers(existed, path):
            kept.append(path)
        elif path in since_then or path in leave:
            if path in differs:
                left[path] = "changed since the agent finished"
        elif submodule:
            left[path] = "submodule"
        elif letter != "A":
            restore.append(path)
        elif any(os.path.islink(a) for a in ancestors(path)) or is_dir(path):
            left[path] = "no longer the file the agent left"
        elif os.path.lexists(path):
            remove.append(path)

    def blocked(path):
        """Why restoring `path` would lose or overwrite something, or None."""
        for a in ancestors(path):
            if os.path.lexists(a) and not is_dir(a) and a not in remove:
                return f"{a} is in the way"
        if is_dir(path):
            for folder, dirs, names in os.walk(path):
                links = [n for n in dirs if os.path.islink(os.path.join(folder, n))]
                for name in names + links:
                    if os.path.join(folder, name) not in remove:
                        return f"it is now a folder holding {os.path.join(folder, name)}"
        return None

    for path in list(restore):
        why = blocked(path)
        if why:
            restore.remove(path)
            left[path] = why
    for path in nested:
        if not covers(existed, path):
            left[path] = "nested repository, never deleted"
    for path in new_ignored(edited, then, existed):
        left[path] = "new ignored file"
    return remove, restore, kept, left


def from_root(path, root, cwd):
    """A --leave path as git names it. A bare path is already from the root, as printed;
    an absolute one, or one starting ./ or ../, is resolved first."""
    if os.path.isabs(path) or path.split("/")[0] in (".", ".."):
        full = os.path.normpath(os.path.join(cwd, path))
        folder, name = os.path.split(full)
        return os.path.relpath(os.path.join(os.path.realpath(folder), name), root)
    return os.path.normpath(path)


def undo(then, finished, existed, leave):
    remove, restore, kept, left = plan(then, finished, existed, leave)
    for path in kept:
        print(f"kept: {path} (ignored or a nested repository at the snapshot)")
    for path in remove:
        os.remove(path)
        print(f"removed: {path}")
    for path in restore:
        if is_dir(path):  # only empty folders are left in it
            for folder, _, _ in os.walk(path, topdown=False):
                os.rmdir(folder)
        git("--literal-pathspecs", "restore", "--ignore-skip-worktree-bits", f"--source={then}",
            "--worktree", "--", path)
        if not os.path.islink(path):  # restore converts line endings; put the exact bytes back
            with open(path, "wb") as f:
                f.write(contents(then, path))
        print(f"restored: {path}")
    for path, why in left.items():
        print(f"left: {path} ({why})")
    if not (remove or restore or left):
        print("no changes")
    return 2 if left else 0


def main(argv):
    command, *args = argv or [None]
    leave = []
    if command == "undo" and "--leave" in args:
        at = args.index("--leave")
        args, leave = args[:at], [a for a in args[at + 1:] if a != "--leave"]
        if not leave:
            sys.exit("undo: nothing changed. --leave needs at least one path")
    if {"snapshot": 0, "diff": 1, "undo": 2}.get(command) != len(args):
        sys.exit(__doc__)
    cwd = os.getcwd()
    root = git("rev-parse", "--show-toplevel").strip()
    os.chdir(root)
    if command == "snapshot":
        now, nested = tree()
        paths = git("hash-object", "-w", "--stdin", stdin="".join(p + "\0" for p in ignored() + nested))
        print(f"snapshot: {now}.{paths.strip()}")
        listed = [path for _, path in status()]
        for path in listed + [p for p in hidden_changes() if p not in listed]:
            print(f"uncommitted: {path}")
        return 0
    # An id is `<tree>.<record of the ignored and nested paths at the snapshot>`.
    (then, record), *finished = [a.split(".", 1) if "." in a else (a, "") for a in args]
    existed = set(git("cat-file", "blob", record).split("\0")) - {""}
    if command == "diff":
        diff(then, record, existed)
        return 0
    return undo(then, finished[0][0], existed, {p: from_root(p, root, cwd) for p in leave})


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
