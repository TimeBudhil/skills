# Non-functional checklist

Walk each area. For each one, ask the probe questions that apply, offer a recommended concrete bar, and turn the answers into testable requirements. Skip an area only when it clearly doesn't apply (a CLI tool with no network has no meaningful "availability" bar); record the skip with a reason.

## Performance
- Response time for the key actions? (e.g. "page interactive < 2s on 4G", "API p95 < 300ms")
- Expected load: users, requests/sec, data volume now and in a year?
- Any heavy operations (search, reports, uploads) needing their own bar?

## Security & privacy
- Who can see or change what? Roles and permissions.
- What sensitive data is stored (passwords, PII, payment, health)? How is it protected at rest and in transit?
- Auth method, session length, rate limiting on login.
- Any legal/compliance needs (GDPR, HIPAA, COPPA, SOC 2)?

## Reliability & availability
- Acceptable downtime? (e.g. "99.5% monthly uptime", "fine if down overnight")
- What happens on failure: retries, graceful errors, no data loss?
- Backups: how often, how fast to restore?

## Accessibility
- Target standard (e.g. WCAG 2.1 AA)?
- Keyboard navigation, screen readers, color contrast, text scaling.

## Compatibility & platforms
- Browsers, OS versions, devices, screen sizes.
- Offline support? Required integrations or APIs?
- Internationalization: languages, time zones, currencies.

## Usability
- Who's the least experienced user, and what must they do unaided?
- Any task that must finish within N steps or N seconds?

## Maintainability & operability
- Test coverage expectations, CI, code standards.
- Logging, monitoring, alerting: how do you find out something broke?
- Deployment: how often, how, and who does it?

## Scalability
- Growth expected? What must keep working at 10× load?

## Cost
- Hosting/infra budget per month? Paid third-party services allowed?

## Data
- Retention: how long is data kept, and can users delete theirs?
- Import/export or migration from an existing system?
