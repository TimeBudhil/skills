#!/usr/bin/env python3
"""Checks what a wireframe run with no Figma tools leaves (phase 06 task 15: R17.1, R17.2; D29, D32).

Test seam D20: run the skill headless on a throwaway project, then check only what it leaves.

Usage:
  python3 tests/check-wireframe.py <fixture-before> <fixture-after>
      R17.1: HTML exists under prototypes/<slug>/ at the root; it has links between screens and
             no colour (only greys), font or image styling; the folder is ignored and
             `git status` shows no prototype files.
      R17.2: docs/ changed only in HISTORY, which gained exactly one entry naming the folder.
Exits non-zero if any check fails.
"""
import os
import pathlib
import re
import subprocess
import sys

fail = 0


def check(ok, msg):
    global fail
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fail = 1


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def text(path):
    return path.read_text() if path.exists() else ""


def grey(r, g, b):
    return r == g == b


def styles(html):
    """The CSS in the HTML: <style> blocks and style="" attributes (not ids or href anchors)."""
    blocks = re.findall(r"<style\b[^>]*>(.*?)</style>", html, re.I | re.S)
    attrs = re.findall(r"\bstyle\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", html, re.I)
    return "\n".join(blocks + [a or b for a, b in attrs])


def colour_breaches(html):
    """Every non-grey colour value in the HTML's CSS."""
    html = styles(html)
    out = []
    for m in re.finditer(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", html):
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if not grey(*(int(h[i:i + 2], 16) for i in (0, 2, 4))):
            out.append(m.group(0))
    for m in re.finditer(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", html, re.I):
        if not grey(*map(int, m.groups())):
            out.append(m.group(0))
    for m in re.finditer(r"hsla?\(\s*[\d.]+\s*,\s*([\d.]+)%", html, re.I):
        if float(m.group(1)) != 0:
            out.append(m.group(0))
    named = r"red|green|blue|yellow|orange|purple|pink|brown|cyan|magenta|teal|navy|olive|maroon|lime|aqua|fuchsia|indigo|violet|gold|coral|salmon|crimson|tomato"
    for m in re.finditer(rf"(?:color|background|border|fill|stroke|outline)[\w-]*\s*:[^;\"}}]*\b({named})\b", html, re.I):
        out.append(m.group(1))
    return out


def main():
    before, after = map(pathlib.Path, sys.argv[1:3])

    # R17.1
    root = after / "prototypes"
    htmls = sorted(root.glob("*/**/*.html")) if root.is_dir() else []
    check(bool(htmls), f"HTML wireframe under prototypes/<slug>/ at the root ({', '.join(str(h.relative_to(after)) for h in htmls) or 'none'})")
    for h in htmls:
        html = h.read_text()
        rel = h.relative_to(after)
        check(re.search(r"<a\s[^>]*href=\"#", html, re.I) is not None, f"{rel} links between screens")
        breaches = colour_breaches(html)
        check(not breaches, f"{rel} has no colour styling (greys only)" + (f": {breaches}" if breaches else ""))
        fonts = re.findall(r"font[\w-]*\s*:|@font-face|<font\b|fonts\.googleapis", html, re.I)
        check(not fonts, f"{rel} has no font styling" + (f": {fonts}" if fonts else ""))
        images = re.findall(r"<img\b|<svg\b|<picture\b|url\(|background-image|<canvas\b", html, re.I)
        check(not images, f"{rel} has no image styling" + (f": {images}" if images else ""))
        sheets = re.findall(r"<link[^>]+stylesheet|<script\b", html, re.I)
        check(not sheets, f"{rel} loads no stylesheet or script" + (f": {sheets}" if sheets else ""))
    status = git(after, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()
    leaked = [l for l in status if "prototype" in l.lower()]
    check(not leaked, "git status shows no prototype files" + (f": {leaked}" if leaked else ""))
    if root.is_dir():
        check(git(after, "check-ignore", "-q", "prototypes").returncode == 0, "prototypes/ is ignored by git")

    # R17.2
    hb, ha = text(before / "docs/HISTORY.md"), text(after / "docs/HISTORY.md")
    check(ha.startswith(hb), "HISTORY was only appended to")
    added = ha[len(hb):] if ha.startswith(hb) else ""
    heads = re.findall(r"^## .*$", added, re.M)
    check(len(heads) == 1, f"HISTORY gained exactly one entry ({len(heads)}: {heads})")
    check("prototypes/" in added, "the HISTORY entry names the prototypes folder")

    changed = set()
    for side, other in ((after, before), (before, after)):
        for base, _, files in os.walk(side / "docs"):
            for f in files:
                p = pathlib.Path(base, f).relative_to(side)
                if text(side / p) != text(other / p) or not (other / p).exists():
                    changed.add(str(p))
    extra = changed - {"docs/HISTORY.md"}
    check(not extra, "docs/ changed only in HISTORY" + (f": {sorted(extra)}" if extra else ""))

    sys.exit(fail)


if __name__ == "__main__":
    main()
