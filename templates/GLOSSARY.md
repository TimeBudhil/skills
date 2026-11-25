# GLOSSARY.md template

## Rules

- **Path:** see `CONVENTIONS.md` in this folder.
- **Written by:** grill-requirements, which adds every domain term the interview used. Later skills add a term the first time they introduce one, and fix a meaning when the user corrects it.
- **Read by:** every skill that writes prose for the project (phase docs, tasks, skills' summaries), whole, so they use the same words. Keep it short enough to read whole.
- **Budget:** one row per term; each meaning one line of at most about 20 words. If it passes about 60 rows, drop generic terms no reader would misread.
- **What counts as a term:** a word or phrase with a meaning specific to this project: its domain nouns (a "Booking", a "Ledger"), roles, states, and the names of the project's own parts. Not general tech words ("API", "database") unless the project gives them a narrower meaning.
- **Headings:** the `##` heading and the table header below are fixed. Write them exactly. Rows are sorted alphabetically by term.
- **Avoid column:** synonyms that mean the same thing and shouldn't be used, so every doc uses one word. Leave it empty when there are none.
- **Updating:** edit the row in place. A term that's no longer used is deleted (terms carry no ID, so nothing points at them). Update the `_Last updated_` date on every change.

## Skeleton

```markdown
# <Project name>: Glossary

_Last updated: <YYYY-MM-DD>_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| <term> | <one-line meaning, in the project's own words> | <synonyms not to use, or empty> |
```
