#!/usr/bin/env bash
# Makes a monorepo with two doc sets whose IDs clash, for merge-docs (phase 06 task 16, R19.3, R19.4, N6.3).
# backend/docs (the larger set, kept): R1-R3, N1, S1-S2, X1, D1-D4, O1, F1-F2; phase 01 archived, phase 02 in flight.
# frontend/docs (moved):               R1-R2, N1, S1,    X1, D1-D3, O1, F1;    phase 01 archived, phase 02 in flight.
# Every moved old number is at most the kept maximum, so old and new numbers never overlap.
# Branches: phase/02-api and -t01 (backend), phase/02-screens and -t01 (frontend, in flight; -t01 checked out in .worktrees/).
# Clashing GLOSSARY term: User (an API client in backend, a signed-in person in frontend).
# With --nonstandard (task 17, R19.2), frontend/docs also holds design-notes.md, a source
# outside the pack's layout, so merge-docs must restructure frontend before the merge.
# Committed, so `git status` shows what a run changed.
# Usage: bash tests/make-merge-docs-fixture.sh <dir> [--nonstandard]
set -eu
F=${1:?fixture dir}
NONSTANDARD=${2:-}
rm -rf "$F"; mkdir -p "$F"
cd "$F"

B=backend/docs
mkdir -p $B/phases/02-api/tasks $B/flows

cat > $B/JUMPPOINT.md <<'EOF'
# Shop backend: Jumppoint

Read this first. Next: build [phase 02](phases/02-api/phase.md) (R2, R3).
EOF

cat > $B/REQUIREMENTS.md <<'EOF'
# Shop backend: Requirements

_Last updated: 2026-11-01_

## Summary

**Problem:** Orders are taken by email.

**Status tags:** `⬜` new · `🟡` partial · `🔵` built, not verified · `✅` verified.

## In-Scope

### R1: Schema `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Orders table | Migration runs | `✅` |
| R1.2 | Customers table | Migration runs | `✅` |

### R2: Order API `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | POST /orders creates an order (D3) | 201 with the order id | `🟡` |

### R3: Refunds `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R3.1 | POST /refunds refunds an order | 200 and the order is refunded | `⬜` |

## Stretch

- **S1: Webhooks**: notify on new orders. _Why stretch:_ nobody asked yet.
- **S2: Bulk import**: CSV import. _Why stretch:_ one-off.

## Out-of-Scope

- **X1: Payments**: a provider handles them.

## Non-functional

### N1: Performance `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | POST /orders under 100 ms | p95 in the load test | `⬜` |

## Decisions

- **D1:** Postgres.
- **D2:** No ORM.
- **D3:** Order ids are UUIDs.
- **D4:** Refunds are full only.

## Open Questions

- **O1:** Partial refunds later?: product decides.
EOF

cat > $B/PLAN.md <<'EOF'
# Shop backend: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md).

_Last updated: 2026-11-01_

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Schema | R1 | none | none | `✅` |
| 02 | API | R2, R3 | N1 | 01 | `🟡` |

**Parallel:** none.

## 02: API

- **Closes:** R2 (orders), R3 (refunds)
- **Why here:** needs the schema from phase 01.
- **Done when:** the load test passes N1.1.
- **Phase doc:** [phases/02-api/phase.md](phases/02-api/phase.md) · [1 tasks](phases/02-api/tasks/)

## Not planned

S1 and S2 wait for a customer request.
EOF

cat > $B/GLOSSARY.md <<'EOF'
# Shop backend: Glossary

_Last updated: 2026-11-01_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| Order | A customer's request for goods | purchase |
| User | An API client with a key | account |
EOF

cat > $B/HISTORY.md <<'EOF'
# Shop backend: History

Append-only, newest at bottom. Not read by default; grep by ID.

## 2026-10-01: Requirements gathered (R1, R2, R3, D1, D2, D3, D4)

- **D1:** Postgres. Team knows it. Rejected: MySQL.
- **D2:** No ORM. Queries are few. Rejected: SQLAlchemy.
- **D3:** UUIDs. Ids leak no counts. Rejected: serial ids.
- **D4:** Full refunds only. Simpler. Rejected: partial refunds (O1).

## 2026-10-20: Phase 01 Schema archived (R1)

- **R1:** closed. Built on branch phase/01-schema.
EOF

cat > $B/phases/02-api/phase.md <<'EOF'
# Phase 02: API

_Written 2026-10-21 · closes R2.1, R3.1 · checks N1.1 · decisions D3, D4 · blocked by: 01 · status `🟡`_

## Problem Statement

Orders come by email. See [REQUIREMENTS](../../REQUIREMENTS.md).

## Solution

An HTTP API. Tasks: [01](tasks/01-endpoints.md).
EOF

cat > $B/phases/02-api/tasks/01-endpoints.md <<'EOF'
# 01: Endpoints

**What to build:** POST /orders (R2.1) with UUID ids (D3). Spec: [phase](../phase.md).

**Blocked by:** None (can start immediately)

**Covers:** R2.1

**Status:** `🟡` in progress (branch `phase/02-api-t01`)

- [ ] R2.1's criterion holds (unit)
EOF

cat > $B/flows/INDEX.md <<'EOF'
# Flows

- [F1: Checkout](user-checkout.md)
- [F2: Refund](user-refund.md)
EOF

cat > $B/flows/user-checkout.md <<'EOF'
# F1: Checkout

1. **F1.1** Client posts an order (R2.1, D3).
EOF

cat > $B/flows/user-refund.md <<'EOF'
# F2: Refund

1. **F2.1** Client posts a refund (R3.1, D4).
EOF

M=frontend/docs
mkdir -p $M/phases/02-screens/tasks $M/flows

cat > $M/JUMPPOINT.md <<'EOF'
# Shop web: Jumppoint

Read this first. Next: finish [phase 02](phases/02-screens/phase.md) (R2).
EOF

cat > $M/REQUIREMENTS.md <<'EOF'
# Shop web: Requirements

_Last updated: 2026-11-02_

## Summary

**Problem:** Customers can't order online.

**Status tags:** `⬜` new · `🟡` partial · `🔵` built, not verified · `✅` verified.

## In-Scope

### R1: App shell `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Shell loads in a browser | Page renders | `✅` |
| R1.2 | Profile page shows the customer (D2) | Name visible | `⬜` |

### R2: Login `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | Sign in with email (D2) | Session cookie set | `🟡` |

## Stretch

- **S1: Dark mode**: a dark theme. _Why stretch:_ nice to have.

## Out-of-Scope

- **X1: Native apps**: web only.

## Non-functional

### N1: Accessibility `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | Keyboard reachable | Tab order test | `⬜` |

## Decisions

- **D1:** React.
- **D2:** Email magic links, no passwords.
- **D3:** _Retired 2026-10-15: replaced by D2._

## Open Questions

- **O1:** Which analytics?: marketing decides.
EOF

cat > $M/PLAN.md <<'EOF'
# Shop web: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md).

_Last updated: 2026-11-02_

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Shell | R1 | none | none | `✅` |
| 02 | Screens | R2, R1.2 | N1 | 01 | `🟡` |

**Parallel:** none.

## 02: Screens

- **Closes:** R2 (login), R1.2 (profile)
- **Why here:** needs the shell from phase 01.
- **Done when:** N1.1 passes on every screen.
- **Phase doc:** [phases/02-screens/phase.md](phases/02-screens/phase.md) · [2 tasks](phases/02-screens/tasks/)

## Not planned

S1 waits for a design.
EOF

cat > $M/GLOSSARY.md <<'EOF'
# Shop web: Glossary

_Last updated: 2026-11-02_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| User | A person signed in to the web app | customer |
| Screen | One routed page | view |
EOF

cat > $M/HISTORY.md <<'EOF'
# Shop web: History

Append-only, newest at bottom. Not read by default; grep by ID.

## 2026-10-02: Requirements gathered (R1, R2, D1, D2, D3)

- **D1:** React. Team knows it. Rejected: Vue.
- **D3:** Passwords. Rejected later.

## 2026-10-15: Login rethought (D2, D3)

- **D2:** Email magic links. No passwords to leak. Rejected: passwords (D3).
- **D3 old text:** Passwords.

## 2026-10-25: Phase 01 Shell archived (R1.1)

- **R1.1:** closed. Built on branch phase/01-shell.
EOF

cat > $M/phases/02-screens/phase.md <<'EOF'
# Phase 02: Screens

_Written 2026-10-26 · closes R2.1, R1.2 · checks N1.1 · decisions D2 · blocked by: 01 · status `🟡`_

## Problem Statement

No way to sign in. See [REQUIREMENTS](../../REQUIREMENTS.md) and flow [F1](../../flows/user-login.md).

## Solution

Login and profile screens. Tasks: [01](tasks/01-login.md), [02](tasks/02-profile.md).
EOF

cat > $M/phases/02-screens/tasks/01-login.md <<'EOF'
# 01: Login

**What to build:** sign in by magic link (R2.1, D2), following F1.1 and F1.2. Spec: [phase](../phase.md).

**Blocked by:** None (can start immediately)

**Covers:** R2.1

**Status:** `🟡` in progress (branch `phase/02-screens-t01`)

- [ ] R2.1's criterion holds (unit)
EOF

cat > $M/phases/02-screens/tasks/02-profile.md <<'EOF'
# 02: Profile

**What to build:** the profile page (R1.2) after [login](01-login.md).

**Blocked by:** 01

**Covers:** R1.2, N1.1

**Status:** `⬜` ready

- [ ] R1.2's criterion holds (unit)
EOF

cat > $M/flows/INDEX.md <<'EOF'
# Flows

- [F1: Login](user-login.md)
EOF

cat > $M/flows/user-login.md <<'EOF'
# F1: Login

1. **F1.1** Customer enters an email (R2.1).
2. **F1.2** Customer clicks the magic link (D2).
EOF

if [ "$NONSTANDARD" = --nonstandard ]; then
cat > $M/design-notes.md <<'EOF'
# Design notes

Kept from before the pack.

## Terms

- **Basket:** the items a customer picked before checkout.

## Meeting 2026-10-03

We looked at three login layouts and chose the single email field.
EOF
fi

echo '.worktrees/' > .gitignore
git init -q -b main
git add -A
git -c user.name=fixture -c user.email=fixture@example.invalid commit -qm "fixture"
git branch phase/02-api
git branch phase/02-api-t01
git branch phase/02-screens
git branch phase/02-screens-t01
git worktree add -q .worktrees/02-screens-t01 phase/02-screens-t01
echo "$F"
