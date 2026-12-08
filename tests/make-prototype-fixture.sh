#!/usr/bin/env bash
# Builds a throwaway project for a prototype run (phase 06 task 13): git-initialised,
# with docs/REQUIREMENTS.md (two decisions), docs/HISTORY.md, docs/GLOSSARY.md, no .gitignore.
# With --web (phase 06 task 14), also a tiny static web app: app/index.html lists the tasks,
# served by `npm run dev` (python's http.server on app/), for a UI prototype run.
# Usage: bash tests/make-prototype-fixture.sh <dir> [--web]
set -eu
F=$1
WEB=${2:-}
mkdir -p "$F/docs"
cd "$F"
git init -q
git config user.name fixture
git config user.email fixture@example.invalid

cat > docs/REQUIREMENTS.md <<'EOF'
# Tasklist: Requirements

_Last updated: 2026-12-01_

## In-Scope

### R1: Tasks `⬜`

| ID | Requirement | Acceptance criterion | Status |
|---|---|---|---|
| R1.1 | A task moves between open, done and archived | Each move is shown in the list | `⬜` |

## Stretch

_None._

## Out-of-Scope

_None._

## Non-functional

_None._

## Decisions

- **D1:** Tasks live in memory; no backend yet.
- **D2:** One list per user.

## Open Questions

_None._
EOF

cat > docs/HISTORY.md <<'EOF'
# Tasklist: History

## 2026-12-01: Requirements gathered (R1, D1, D2)

- **D1:** Tasks live in memory. Keeps the first version small. Rejected: a SQLite file.
- **D2:** One list per user. Nobody asked for more. Rejected: many lists.
EOF

cat > docs/GLOSSARY.md <<'EOF'
# Tasklist: Glossary

_Last updated: 2026-12-01_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| Task | One item on the list, open, done or archived | todo |
EOF

if [ "$WEB" = --web ]; then
  mkdir -p app
  cat > package.json <<'EOF2'
{
  "name": "tasklist",
  "private": true,
  "scripts": { "dev": "python3 -m http.server 5173 -d app" }
}
EOF2
  cat > app/index.html <<'EOF2'
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Tasklist</title><link rel="stylesheet" href="style.css"></head>
<body>
  <header><h1>Tasklist</h1></header>
  <main><ul id="tasks"></ul></main>
  <script src="tasks.js"></script>
  <script>
    document.getElementById('tasks').innerHTML =
      TASKS.map(t => `<li class="${t.state}">${t.title} <small>${t.state}</small></li>`).join('');
  </script>
</body>
</html>
EOF2
  cat > app/tasks.js <<'EOF2'
// In-memory tasks (D1). Shared by every page.
const TASKS = [
  { title: 'Buy milk', state: 'open' },
  { title: 'Call the plumber', state: 'open' },
  { title: 'File taxes', state: 'done' },
  { title: 'Old shopping list', state: 'archived' },
];
EOF2
  cat > app/style.css <<'EOF2'
body { font-family: sans-serif; margin: 2rem; }
EOF2
fi

git add -A
git commit -qm "fixture: tasklist docs"
