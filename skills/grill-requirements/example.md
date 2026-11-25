# Example output

A filled-in `REQUIREMENTS.md` for a small existing codebase (a book-club web app with login already built). Match this level of detail: every In-Scope and Non-functional row has a concrete, checkable criterion; every Out-of-Scope item has a reason; unresolved items sit in Open Questions with O-ids; every choice between real alternatives is a one-line D-id.

---

```markdown
# Shelfmates: Requirements

_Last updated: 2026-11-02_

## Summary

**Problem:** Small book clubs coordinate in group chats, so the current book, meeting dates, and discussion notes get lost in the scroll.
**Users:** Members of private book clubs (5–20 people), mostly on phones, checking in a few times a month.
**Success looks like:** A club runs three consecutive meetings using only Shelfmates for scheduling and picking books.
**Constraints:** Solo developer, launch by 2027-02-01, existing Next.js + Postgres codebase, hosting under $20/month.

**Status tags:** `⬜` new · `🟡` partial · `🔵` built, not verified · `✅` verified.

## In-Scope

### R1: Accounts `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Sign up and log in with email + password | New user can register, log out, and log back in | `✅` |
| R1.2 | Reset password via emailed link | Link arrives within 1 min and expires after 1 hour | `⬜` |
| R1.3 | Edit display name and avatar | Changes appear on all club pages after save | `🟡`: name only, no avatar upload |

### R2: Clubs `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | Create a club; creator becomes its admin | Creator sees admin controls; others don't | `⬜` |
| R2.2 | Invite members by shareable link | Link joins a logged-in user to the club in one click | `⬜` |
| R2.3 | Admin can remove a member | Removed member loses access on next page load | `⬜` |

### R3: Book selection `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R3.1 | Any member can nominate a book by title/author | Nomination appears in the club's list immediately | `⬜` |
| R3.2 | Members vote once per round; admin closes the vote | Second vote by same member replaces the first; closed vote sets the current book | `⬜` |

### R4: Meetings `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R4.1 | Admin schedules a meeting (date, time, location or link) | Meeting shows on club page in each viewer's local time zone | `⬜` |
| R4.2 | Members RSVP yes/no/maybe | RSVP counts update without page reload | `⬜` |

## Stretch

- **S1: Book cover lookup**: auto-fill cover and page count from Open Library. _Why stretch:_ nice polish, manual entry works fine.
- **S2: Discussion threads per book**: _Why stretch:_ clubs already discuss in person; revisit after launch.
- **S3: Calendar export (.ics)**: _Why stretch:_ low effort but not needed for the success metric.

## Out-of-Scope

- **X1: Native mobile apps**: responsive web covers phone use; no budget for app stores.
- **X2: Public/discoverable clubs**: product is for private groups; discovery adds moderation burden.
- **X3: Payments or dues**: clubs handle money elsewhere.
- **X4: Social login (Google/Apple)**: email login already exists and is enough for launch.

## Non-functional

### N1: Performance `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | Club page loads fast on phones | Largest Contentful Paint < 2.5s on simulated 4G (Lighthouse mobile) | `⬜` |

### N2: Security & privacy `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N2.1 | Club content visible to members only | Non-member requesting a club URL gets 404 | `⬜` |
| N2.2 | Passwords hashed with a slow hash | Stored passwords use bcrypt/argon2; none in logs | `⬜` |
| N2.3 | Login rate-limited | 6th failed attempt within 15 min from one IP is blocked | `⬜` |

### N3: Accessibility `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N3.1 | Meets WCAG 2.1 AA on core pages | axe scan shows zero serious/critical issues on club, vote, and meeting pages | `⬜` |

### N4: Cost `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N4.1 | Hosting stays within budget | Monthly bill ≤ $20 at 50 clubs | `⬜` |

_Skipped areas:_ Scalability: 50 clubs is the year-one ceiling; Internationalization: English-only launch; Reliability: brief downtime acceptable, covered by host defaults.

## Decisions

- **D1:** Keep the existing Next.js + Postgres stack; no rewrite.
- **D2:** Responsive web only; no native apps (see X1).
- **D3:** Voting is one vote per member per round, closed by the admin.

## Open Questions

- **O1:** Should non-admins be able to schedule meetings?: owner decides; affects R4.1 permissions.
- **O2:** Email provider for R1.2 (Resend vs. SES)?: blocks password reset work.
```
