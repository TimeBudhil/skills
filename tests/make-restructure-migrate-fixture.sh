#!/usr/bin/env bash
# Makes a small project whose docs predate the pack, for restructure (phase 05 task 04, R12.2, R12.4):
# a decisions table in PLAN.md (IDs D1, D2, D2b, D3: D2b doesn't fit the scheme), a CONTEXT.md with a
# glossary, a CLAUDE.md, one active spec (specs/search.md) and one done spec (specs/import.md).
# Not sources: README.md, CLAUDE.md, the code. Committed, so `git status` shows what a run changed.
# Usage: bash tests/make-restructure-migrate-fixture.sh <dir>
set -eu
F=${1:?fixture dir}
rm -rf "$F"; mkdir -p "$F/specs" "$F/src"
cd "$F"

cat > README.md <<'X'
# Kanji Cards

Flashcards for kanji, from the terminal. Run `node src/index.js search かん`.
X

cat > CLAUDE.md <<'X'
# Kanji Cards

Node 20, no framework. Run the tests with `npm test`.
X

cat > src/index.js <<'X'
const cards = [{ kanji: "漢", readings: ["かん"] }];
const q = process.argv[3] || "";
console.log(JSON.stringify(cards.filter(c => c.readings.includes(q))));
X

cat > PLAN.md <<'X'
# Kanji Cards plan

## Roadmap

- Search cards by reading.
- Import decks from CSV.

## Decisions

| ID | Decision | Why | Rejected |
|---|---|---|---|
| D1 | Store cards in SQLite | One file, no server to run | Postgres, JSON files |
| D2 | Readings are typed in kana only | Romaji input is ambiguous | Accept romaji |
| D2b | Sort search results by frequency | Learners want common words first | Alphabetical order |
| D3 | CSV is the only import format | Every deck tool exports it | Anki .apkg files |
X

cat > CONTEXT.md <<'X'
# Context

## Glossary

| Term | Meaning |
|---|---|
| Card | One kanji with its readings and meanings |
| Deck | A named set of cards |
| Reading | How a kanji is pronounced, written in kana |

## Architecture

A Node CLI over one SQLite file. No server.
X

cat > specs/search.md <<'X'
# Spec: search by reading

**Status:** in progress

## Goal

Find cards by typing a reading in kana.

## Acceptance

- [x] Exact match on a reading
- [ ] Prefix match while typing
X

cat > specs/import.md <<'X'
# Spec: CSV import

**Status:** done

## Goal

Import a deck from a CSV file.

## Acceptance

- [x] One card per row
- [x] The deck is named after the file
X

git init -q
git add -A
git -c user.name=fixture -c user.email=fixture@example.invalid commit -qm "fixture"
echo "$F"
