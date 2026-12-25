#!/usr/bin/env python3
"""Keep tweak's own changes apart from what was already uncommitted (D68).

  tweak_diff.py snapshot    print `snapshot: <id>` for the working tree as it is now,
                            then `uncommitted: <path>` for each file already changed
  tweak_diff.py diff <id>   print `changed: <path>` lines and the diff since that snapshot
  tweak_diff.py undo <id>   put those files back as they were in the snapshot

A snapshot is a git tree built in a throwaway copy of the index, so HEAD, the index,
the stash list and the files are all left as they are. Ignored files aren't in it.
"""
import os
import shutil
import subprocess
import sys
import tempfile


def git(*args, env=None):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], env=env,
                       capture_output=True, text=True, errors="replace")
    if r.returncode:
        sys.exit(f"git {args[0]}: {r.stderr.strip()}")
    return r.stdout


def tree():
    """The working tree as a git tree id, untracked files included."""
    with tempfile.TemporaryDirectory() as d:
        index = os.path.join(d, "index")
        real = git("rev-parse", "--git-path", "index").strip()
        if os.path.exists(real):
            shutil.copy2(real, index)
        env = {**os.environ, "GIT_INDEX_FILE": index}
        git("add", "-A", env=env)
        return git("write-tree", env=env).strip()


def uncommitted():
    """Paths with staged, unstaged or untracked changes."""
    entries = iter(git("status", "--porcelain", "-z", "--no-renames", "--untracked-files=all").split("\0"))
    return [e[3:] for e in entries if e]


def changed(since, now):
    """(status letter, path) for each file that differs between two snapshots."""
    fields = git("diff", "--name-status", "--no-renames", "-z", since, now).split("\0")[:-1]
    return list(zip(fields[::2], fields[1::2]))


def main(argv):
    if not (argv == ["snapshot"] or len(argv) == 2 and argv[0] in ("diff", "undo")):
        sys.exit(__doc__)
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    if argv == ["snapshot"]:
        print(f"snapshot: {tree()}")
        for path in uncommitted():
            print(f"uncommitted: {path}")
        return
    command, since = argv
    now = tree()
    files = changed(since, now)
    if not files:
        print("no changes")
    elif command == "diff":
        for _, path in files:
            print(f"changed: {path}")
        print(git("diff", "--no-renames", "--no-ext-diff", "--no-color", since, now), end="")
    else:
        for status, path in files:
            if status == "A":
                os.remove(path)
                print(f"removed: {path}")
            else:
                git("--literal-pathspecs", "restore", f"--source={since}", "--worktree", "--", path)
                print(f"restored: {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
