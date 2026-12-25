"""D20 seam check for to-phase-doc (R5.1, R5.2, R5.3, N1.3).

Runs on a fixture project after a to-phase-doc run and checks only the docs it left.

Usage:
  python3 tests/check-phase-doc.py FIXTURE NN [NN ...]
      [--transcript RUN.jsonl]   also check REQUIREMENTS was only grepped or read by section (N1.3)
      [--compare HANDWRITTEN.md] report structural differences from a hand-written phase doc
      [--new-d-after 20]         some D-id above D20 is now in REQUIREMENTS, has a HISTORY line and is used by a written doc (R5.3)
      [--refused NN]             phase NN (done in PLAN) got no phase.md
Templates are read from this repo (the script's parent folder). Exits non-zero on any failure.
"""
import argparse, glob, json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = r'`(⬜|🟡|🔵|✅)`'
fails = []
def bad(m): fails.append(m); print('FAIL ', m)
def ok(m): print('PASS ', m)

def template_headings():
    t = open(os.path.join(REPO, 'templates', 'PHASE.md')).read()
    sk = re.search(r'```markdown\n(.*?)\n```', t, re.S).group(1)
    return [l for l in sk.splitlines() if l.startswith('## ')]

def template_testing_labels():
    t = open(os.path.join(REPO, 'templates', 'PHASE.md')).read()
    sk = re.search(r'```markdown\n(.*?)\n```', t, re.S).group(1)
    return testing_labels(sk)

def testing_labels(doc):
    td = re.search(r'## Testing Decisions\n(.*?)\n## ', doc, re.S)
    return re.findall(r'^- \*\*([^*]+):\*\*', td.group(1), re.M) if td else []

def ids(text, p):
    """R7 / R7.1 / N3.2 / D10 style IDs with prefix p, as a set."""
    return set(re.findall(r'\b' + p + r'\d+(?:\.\d+)?\b', text))

def behaviours_wrong(doc):
    """The lines of the Behaviours section that break R5.4: it is `_None._` alone, or list
    items that each name an R-id. Prose and group labels between the items are let through."""
    m = re.search(r'^## Behaviours\n(.*?)(?=^## |\Z)', doc, re.M | re.S)
    lines = [l.strip() for l in m.group(1).splitlines() if l.strip()] if m else []
    if lines == ['_None._']:
        return []
    items = [l for l in lines if re.match(r'([-*+]|\d+\.) ', l)]
    if not items:
        return lines or ['empty or missing section']
    return [l for l in lines if l == '_None._' or (l in items and not ids(l, 'R'))]

def plan_row(fx, nn):
    for l in open(os.path.join(fx, 'docs', 'PLAN.md')):
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) >= 6 and c[0] == nn:
            return c
    return None

def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')

def meta_field(meta, label):
    m = re.search(label + r' ([^·_]+)', meta)
    return m.group(1).strip() if m else ''

def check_phase(fx, nn, reqs):
    row = plan_row(fx, nn)
    if not row:
        bad(f'{nn}: no PLAN row'); return None
    path = os.path.join(fx, 'docs', 'phases', f'{nn}-{slug(row[1])}', 'phase.md')
    if not os.path.exists(path):
        bad(f'{nn}: {os.path.relpath(path, fx)} written (folder slug from PLAN name)'); return None
    ok(f'{nn}: {os.path.relpath(path, fx)} written')
    doc = open(path).read()
    lines = doc.splitlines()
    want = template_headings()
    got = [l for l in lines if l.startswith('## ')]
    (ok if got == want else bad)(f'{nn}: ## headings are the template\'s, in order (got {got})')
    (ok if lines[0] == f'# Phase {nn}: {row[1]}' else bad)(f'{nn}: title is "# Phase {nn}: {row[1]}" (got "{lines[0]}")')
    meta = lines[2] if len(lines) > 2 else ''
    mre = re.compile(r'^_Written \d{4}-\d\d-\d\d · closes [^·]+ · checks [^·]+ · decisions [^·]+ · blocked by: [^·]+'
                     r'( · can run in parallel with [^·]+)? · status ' + TAG + '_$')
    (ok if mre.match(meta) else bad)(f'{nn}: meta line shape')
    closes, checks, decs = (ids(meta_field(meta, k), p) for k, p in (('closes', 'R'), ('checks', 'N'), ('decisions', 'D')))
    (ok if closes == ids(row[2], 'R') else bad)(f'{nn}: closes {sorted(closes)} == PLAN {sorted(ids(row[2], "R"))}')
    (ok if checks == ids(row[3], 'N') else bad)(f'{nn}: checks {sorted(checks)} == PLAN {sorted(ids(row[3], "N"))}')
    blk = meta_field(meta, 'blocked by:')
    (ok if set(re.findall(r'\d\d', blk)) == set(re.findall(r'\d\d', row[4])) else bad)(f'{nn}: blocked by "{blk}" matches PLAN "{row[4]}"')
    # Every D-id named anywhere in the doc is a live D line in REQUIREMENTS, and the meta line lists them all.
    live = {d for d, t in re.findall(r'^- \*\*(D\d+):\*\* (.*)$', reqs, re.M) if not t.startswith('_Retired')}
    named = ids(doc, 'D')
    (ok if named and named <= live else bad)(f'{nn}: every D-id named is a live REQUIREMENTS decision (unknown: {sorted(named - live)})')
    (ok if named <= decs else bad)(f'{nn}: meta decisions list every D-id used (missing: {sorted(named - decs)})')
    # Every R child named is a real row of a closed capability (no invented IDs).
    rows = set(re.findall(r'^\| (R\d+\.\d+) \|', reqs, re.M))
    kids = {r for r in ids(doc, 'R') if '.' in r and r.split('.')[0] in closes}
    (ok if kids <= rows else bad)(f'{nn}: R children named exist in REQUIREMENTS (unknown: {sorted(kids - rows)})')
    tl, wl = testing_labels(doc), template_testing_labels()
    (ok if tl == wl else bad)(f'{nn}: Testing Decisions labels are the template\'s (got {tl}, want {wl})')
    wrong = behaviours_wrong(doc)
    (ok if not wrong else bad)(f'{nn}: Behaviours is _None._ or lines that each name an R-id (wrong: {wrong})')
    (ok if not re.search(r'```', doc) else bad)(f'{nn}: no code blocks in the phase doc')
    return doc

def struct(doc):
    """Headings, meta field labels and the bold labels under Testing Decisions."""
    lines = doc.splitlines()
    meta = [f.strip().split(' ')[0] for f in lines[2].strip('_').split('·')] if len(lines) > 2 else []
    return {'headings': [l for l in lines if l.startswith('#')][1:], 'meta': meta, 'testing labels': testing_labels(doc)}

def compare(doc, hand):
    h, g = struct(open(hand).read()), struct(doc)
    # Report only: a difference is a prompt to fix the template or the skill, judged by a person.
    for k in h:
        print(('SAME ' if h[k] == g[k] else 'DIFF ') + f'compare {k}: generated {g[k]} vs hand-written {h[k]}')
    hd, gd = ids(open(hand).read(), 'D'), ids(doc, 'D')
    print(f'INFO  D-ids hand-written only: {sorted(hd - gd)}; generated only: {sorted(gd - hd)}')

def check_transcript(path):
    """N1.3: REQUIREMENTS.md is never read whole (Read with no offset/limit, or cat/less of the whole file)."""
    whole, grepped = [], 0
    for l in open(path):
        try: e = json.loads(l)
        except ValueError: continue
        msg = e.get('message') if isinstance(e, dict) else None
        content = msg.get('content') if isinstance(msg, dict) else None
        for c in content if isinstance(content, list) else []:
            if not isinstance(c, dict) or c.get('type') != 'tool_use': continue
            i = c.get('input', {})
            if c['name'] == 'Grep' and str(i.get('path', '')).endswith('REQUIREMENTS.md'): grepped += 1
            if c['name'] == 'Read' and str(i.get('file_path', '')).endswith('REQUIREMENTS.md'):
                if not (i.get('offset') or i.get('limit')): whole.append('Read ' + i['file_path'])
            if c['name'] == 'Bash' and 'REQUIREMENTS' in i.get('command', ''):
                cmd = i['command']
                if re.search(r'\b(cat|less|more|head|tail)\b[^|;&]*REQUIREMENTS\.md', cmd) and not re.search(r'\b(head|tail) -n? ?\d', cmd):
                    whole.append(cmd)
                else: grepped += 1
    (ok if not whole else bad)(f'N1.3: REQUIREMENTS never read whole ({grepped} grep/section reads; whole reads: {whole})')

def main():
    a = argparse.ArgumentParser()
    a.add_argument('fixture'); a.add_argument('phases', nargs='+')
    a.add_argument('--transcript'); a.add_argument('--compare'); a.add_argument('--new-d-after', type=int)
    a.add_argument('--refused', action='append', default=[])
    o = a.parse_args()
    reqs = open(os.path.join(o.fixture, 'docs', 'REQUIREMENTS.md')).read()
    docs = [check_phase(o.fixture, nn, reqs) for nn in o.phases]
    if o.compare and docs[0]: compare(docs[0], o.compare)
    if o.transcript: check_transcript(o.transcript)
    if o.new_d_after is not None:
        new = sorted({d for d in re.findall(r'^- \*\*(D\d+):\*\* ', reqs, re.M) if int(d[1:]) > o.new_d_after})
        (ok if new else bad)(f'R5.3: new D-id above D{o.new_d_after} in REQUIREMENTS ({new})')
        hist = open(os.path.join(o.fixture, 'docs', 'HISTORY.md')).read()
        for d in new:
            n = len(re.findall(r'^- \*\*' + d + r'\b', hist, re.M))
            (ok if n == 1 else bad)(f'R5.3: {d} greps to one HISTORY entry line ({n})')
            (ok if any(d in (x or '') for x in docs) else bad)(f'R5.3: a written phase doc uses {d}')
    for nn in o.refused:
        found = glob.glob(os.path.join(o.fixture, 'docs', 'phases', nn + '-*', 'phase.md'))
        (ok if not found else bad)(f'{nn}: done phase refused, no phase.md written ({found})')
    print(f'\n{len(fails)} failed' if fails else '\nall passed')
    sys.exit(1 if fails else 0)

main()
