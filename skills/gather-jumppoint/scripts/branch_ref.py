#!/usr/bin/env python3
"""Names the ref gather-jumppoint reads a branch from (R10.3, D61).

Usage, from the project root (the folder that holds docs/): branch_ref.py BRANCH

Prints the local branch's ref, else the remote-tracking ref with `(last fetched copy)`.
Exit 3, naming the branch, when there is no such branch or it has no docs/JUMPPOINT.md.
Read-only: it never fetches or checks out.
"""
import subprocess
import sys

JUMPPOINT = "docs/JUMPPOINT.md"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def find(branch):
    """The exact ref for `branch`: local first, then origin's, then any other remote's."""
    remotes = sorted(git("remote").stdout.split(), key=lambda r: r != "origin")
    refs = [f"refs/heads/{branch}", *(f"refs/remotes/{r}/{branch}" for r in remotes),
            f"refs/remotes/{branch}"]
    return next((r for r in refs if git("show-ref", "--verify", "--quiet", r).returncode == 0), None)


def main(branch):
    ref = find(branch)
    if not ref:
        print(f"unknown branch {branch}: not a local branch or a fetched remote branch")
        return 3
    if git("cat-file", "-e", f"{ref}:./{JUMPPOINT}").returncode != 0:
        print(f"no {JUMPPOINT} on branch {branch}")
        return 3
    print(ref + (" (last fetched copy)" if ref.startswith("refs/remotes/") else ""))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: branch_ref.py BRANCH")
    sys.exit(main(sys.argv[1]))
