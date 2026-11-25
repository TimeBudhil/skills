# HISTORY.md template

## Rules

- **Path, IDs and the entry shape:** see `CONVENTIONS.md` in this folder (§ HISTORY entries). This template doesn't restate them.
- **Written by:** grill-requirements on a first run (the file, plus one entry for the decisions it recorded). After that, any skill that adds or revises a D-id, retires an ID, closes an O-id or archives a phase appends one entry.
- **Read by:** nobody by default. Skills grep it by ID (`grep -n 'D4' docs/HISTORY.md`) to find a why or an old text. Never read it whole.
- **Budget:** none for the file. One entry per session or event; one line per ID touched.
- **Creating:** write the skeleton below once, with the title, the preamble line and the first entry. Never rewrite the file after that.
- **Appending:** add new entries at the bottom without opening the file, e.g. a shell append (`cat >> docs/HISTORY.md <<'EOF'` … `EOF`), starting with a blank line. To check what's already there (the highest D-id used, whether an ID has an entry), grep; don't read.
- **Entry kinds:** most entries record decisions and changed IDs (the skeleton's entry). A phase archive is also an entry in the same shape, headed `## YYYY-MM-DD: Phase NN <Name> archived (<R-ids closed>)`; its lines are set by `CONVENTIONS.md` § Archiving a phase.
- **Never edit or delete** an existing entry. A correction is a new entry.
- **Next free ID:** HISTORY keeps retired and closed IDs after REQUIREMENTS drops their text, so grep both files before numbering a new D, O or other ID.

## Skeleton

```markdown
# <Project name>: History

Append-only, newest at bottom. Not read by default; grep by ID.

## <YYYY-MM-DD>: <what happened> (<IDs touched>)

- **<ID>:** <what changed>. <why>. Rejected: <alternatives considered>.
- **<ID> old text:** <the text it replaced, when something was replaced>
```
