#!/usr/bin/env python3
"""check_attribution: find and strip Claude attribution from a branch's commits. Stdlib only.

A commit is flagged (D44) when its author or committer is Claude/Anthropic, or its
message has a `Co-Authored-By: Claude` trailer or a "Generated with Claude Code" line.
Flagged commits not yet on any remote-tracking branch are rewritten (D46): those lines
are dropped and author and committer are reset to the user's git identity
(user.name / user.email). Every later unpushed commit is recreated on top with its own
authorship, dates and tree unchanged. Commits already on a remote are only listed,
never rewritten (N6.5). Run it by hand, or from implement-phase before it pushes (D45).

  check_attribution.py [--branch NAME] [--base REV]

  --branch  the branch to check (default: the current branch)
  --base    scan only REV..branch (default: the branch's whole history)

Output: one line per flagged commit, `cleaned <old> -> <new> (<reasons>) <subject>` or
`pushed <hash> (<reasons>) <subject>`, or `clean` when nothing is flagged.
Exit codes: 0 no flagged commit left; 1 error; 2 flagged commits remain on the remote.
"""
import argparse
import collections
import os
import re
import subprocess
import sys

CLAUDE_ID = re.compile(r"claude|anthropic", re.I)
TRAILER = re.compile(r"^\s*co-authored-by:\s*.*(claude|anthropic)", re.I)
GENERATED = re.compile(r"generated with \[?claude code", re.I)
# One commit as `git log` reports it; each field is read from the format code beside it.
Commit = collections.namedtuple("Commit", [
    "hash", "parents", "tree", "author_name", "author_email", "author_date",
    "committer_name", "committer_email", "committer_date", "message"])
FORMAT = ["%H", "%P", "%T", "%an", "%ae", "%ad", "%cn", "%ce", "%cd", "%B"]


class Error(Exception):
    pass


def git(*args, env=None, stdin=None):
    r = subprocess.run(["git", *args], capture_output=True, text=True, env=env, input=stdin)
    if r.returncode:
        raise Error(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def commits(rev_range):
    """The range's commits, parents before children."""
    out = git("log", "--reverse", "--topo-order", "--date=raw",
              "--format=" + "%x1f".join(FORMAT) + "%x1e", *rev_range)
    rows = []
    for rec in out.split("\x1e"):
        rec = rec.lstrip("\n")
        if not rec:
            continue
        fields = rec.split("\x1f")
        fields[1] = fields[1].split()
        rows.append(Commit(*fields))
    return rows


def reasons(c):
    found = []
    if CLAUDE_ID.search(c.author_name + " " + c.author_email):
        found.append("author")
    if CLAUDE_ID.search(c.committer_name + " " + c.committer_email):
        found.append("committer")
    lines = c.message.splitlines()
    if any(TRAILER.search(l) for l in lines):
        found.append("trailer")
    if any(GENERATED.search(l) for l in lines):
        found.append("generated")
    return found


def strip_message(message):
    kept = [l for l in message.splitlines() if not (TRAILER.search(l) or GENERATED.search(l))]
    text = "\n".join(kept)
    text = re.sub(r"\n{3,}", "\n\n", text).strip("\n")
    return text + "\n"


def subject(c):
    return (c.message.splitlines() or [""])[0]


def user_identity():
    try:
        name = git("config", "user.name").strip()
        email = git("config", "user.email").strip()
    except Error:
        raise Error("set git config user.name and user.email first")
    return name, email


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--branch")
    ap.add_argument("--base")
    args = ap.parse_args(argv)
    try:
        git("rev-parse", "--git-dir")
        branch = args.branch or git("symbolic-ref", "--short", "HEAD").strip()
        ref = f"refs/heads/{branch}"
        tip = git("rev-parse", "--verify", ref).strip()
        scan = commits([f"{args.base}..{tip}" if args.base else tip])
        unpushed = {c.hash for c in commits([tip, "--not", "--remotes"])}
        identity = None
        mapping = {}  # old hash -> new hash, for every recreated commit
        report = []
        remain = False
        for c in scan:
            why = reasons(c)
            moved = any(p in mapping for p in c.parents)
            if c.hash not in unpushed:
                if why:
                    remain = True
                    report.append(f"pushed {c.hash} ({', '.join(why)}) {subject(c)}")
                continue
            if not why and not moved:
                continue
            env = dict(os.environ, GIT_AUTHOR_NAME=c.author_name, GIT_AUTHOR_EMAIL=c.author_email,
                       GIT_AUTHOR_DATE=c.author_date, GIT_COMMITTER_NAME=c.committer_name,
                       GIT_COMMITTER_EMAIL=c.committer_email, GIT_COMMITTER_DATE=c.committer_date)
            message = c.message
            if why:
                identity = identity or user_identity()
                env.update(GIT_AUTHOR_NAME=identity[0], GIT_AUTHOR_EMAIL=identity[1],
                           GIT_COMMITTER_NAME=identity[0], GIT_COMMITTER_EMAIL=identity[1])
                message = strip_message(message)
            parents = []
            for p in c.parents:
                parents += ["-p", mapping.get(p, p)]
            new = git("commit-tree", c.tree, *parents, env=env, stdin=message).strip()
            mapping[c.hash] = new
            if why:
                report.append(f"cleaned {c.hash} -> {new} ({', '.join(why)}) {subject(c)}")
        if tip in mapping:
            git("update-ref", "-m", "check_attribution: strip Claude attribution",
                ref, mapping[tip], tip)
        print("\n".join(report) if report else "clean")
        return 2 if remain else 0
    except Error as e:
        print(f"check_attribution: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
