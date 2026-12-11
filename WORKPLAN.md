# SafeZone — Master Work Plan (Phases 1–8)

**Project:** SafeZone — Community Safety, Incident Reporting & Emergency Coordination  
**Repository:** https://github.com/officialsukhad/safezone  
**Application:** https://safezone.sukhad.online  
**Document:** Product requirements, architecture, feature inventory, phased implementation, and release acceptance criteria  
**Roadmap target:** Complete eight-phase platform, subject to approved external integrations and security review  
**Last roadmap review:** December 2026

> [!IMPORTANT]
> **Safety and current status:** SafeZone is under development and **is not an operational emergency-response or police-dispatch service**. Present functionality must never imply that police or trusted contacts have received or acknowledged an alert unless independently confirmed. For emergencies in India, call **112**. This file describes both implemented capabilities and the **intended final product**. Planned features are not claims of current availability.

---

## 1. Executive summary

SafeZone is a mobile-first, privacy-aware safety platform that helps people:

1. Understand **community-reported area-level safety concerns** without revealing individual reporters' exact locations.
2. Submit and track reports about harassment, stalking, assault, poor lighting, isolated places, or other concerns.
3. Trigger a **consent-based SOS flow** and temporarily share their live position with trusted contacts.
4. Where a **real, independently verified police partnership** exists, have authorized departments triage cases, acknowledge referrals, and coordinate response; otherwise show an explicit **not connected** status.
5. Optionally compare suggested walking routes using community risk signals, with clear uncertainty and safety disclaimers.
6. Control their own data, location-sharing permissions, and notification preferences.

The product has **four principal audiences**: citizens, trusted-contact recipients, authorized police personnel, and SafeZone platform administrators/moderators.

### Product principles

- **Privacy first:** Hide individual report coordinates and notes from public maps; grant precise SOS access only to specifically authorized parties.
- **Consent first:** Obtain affirmative, verifiable recipient consent before sending emergency-looking messages.
- **Never promise rescue:** Separate SOS saved, notification queued, provider accepted, delivered, acknowledged, and response assigned.
- **Least privilege:** Enforce authorization in server code *and* database policies; verify department scope before showing police cases.
- **Fail safely:** Unavailable services should never show false success. Provide a prominent direct emergency-call fallback.
- **Incremental delivery:** Preserve existing accounts/data, introduce reviewed additive migrations, and ship each phase behind a release gate.
- **Accessible and practical:** Mobile-first, WCAG-oriented interfaces that work under reduced bandwidth and provide clear error states.

---

## 2. Verified progress vs final scope

| Phase | Version target | Subject | Status at last verification | Completion gate |
| --- | --- | --- | --- | --- |
| 1 | v0.1.x | Foundation, hosting, PostGIS, Redis, CI | **Previously deployed** | Reliable infrastructure and restricted database access |
| 2 | v0.2.x | Authentication, verification, roles | **Previously deployed** | Account, session and authorization tests |
| 3 | v0.3.x | Reporting, heatmap, private reports | **Previously deployed** | Privacy-threshold reporting and map workflow |
| 4 | v0.4.x | SOS, contacts, temporary location, notifications | **Local build and UI verified; integrations/production rollout not confirmed** | Consent, real delivery, expiration and failure testing |
| 5 | v0.5.x | Verified police operations and integrations | **Planned** | Authorized department pilot and explicit acknowledgments |
| 6 | v0.6.x | Moderation, anti-abuse, analytics | **Planned** | Abuse-resistant, accountable moderation and insights |
| 7 | v0.7.x | Safer routing, walk-with-me, multilingual PWA | **Planned** | Route/UX/accessibility tests and accurate safety claims |
| 8 | v1.0 candidate | Security, privacy, performance and launch readiness | **Planned** | Independent review, drills, recovery and go/no-go |

**Repository distinction:** The GitHub `main` branch inspected during planning contained Phase 3 application code and related planning documents; Phase 4 source was previously tested in the local Windows working tree. Verify the actual branch and deployment before updating these statuses. A feature shown in an offline presentation demo is **not evidence that the production feature is implemented**.

**Last user-confirmed Phase 4 check:** ESLint passed; TypeScript passed; **28/28 Vitest unit tests** passed; Next.js production build passed; `npm audit --omit=dev` reported **0 vulnerabilities at that time**. Phase 4 migration (`0003_sos.sql`) and database check also passed locally. These are not substitutes for runtime integration, security, or operational tests.

---

## 3. Scope of the completed platform (target-state feature inventory)

### 3.1 Citizen experience

- Secure sign-up, verification, sign-in and account recovery; optionally Google login with separate vetted OAuth configuration.
- Profile, security settings, session management, notification preferences, data export and account deletion requests.
- MapLibre-based map with zoom/pan, current-location permission, manual coordinate selection, legend, category/time filters, area polygons and a risk overlay.
- Incident submission: category, perceived severity, day/night, optional private note, optional anonymous public attribution.
- Private **My Reports** history with submission time, status, edit/appeal workflow where appropriate, and privacy-aware moderation feedback.
- Public risk overlay built from **aggregated geohash zones**, not identifiable incident locations.
- A clear warning that missing map colors mean **insufficient data**, not proof an area is safe.
- SOS countdown and cancellation; one active session per user; local GPS permission; clear start/stop/mark-safe controls.
- Trusted-contact invitation, phone ownership verification, recipient consent, revocation and notification preferences.
- Short-lived tracking links with access revocation and strict data minimization.
- Status timeline distinguishing internal recording, provider delivery and real acknowledgment; never silently label a message as read.
- Optional PWA, walk-with-me safety check-ins, safer-route suggestions and multilingual UI.

### 3.2 Trusted-contact experience

- Accept an invitation after consent and phone verification; reject or revoke at any time.
- View only the specifically shared SOS session, for a limited period and only with a valid capability.
- Follow permitted location updates; see timestamp and freshness (including offline/stale warnings).
- Receive consented SMS/approved WhatsApp or browser notifications where configured.
- Acknowledge receipt to the sender where supported; an acknowledgment must reflect real action, not just provider acceptance.
- Links expire and become unusable immediately when the owner ends sharing or revokes access.

### 3.3 Verified police experience (only after authorized onboarding)

- Department verification by a platform admin using real organizational contacts; **no self-declared police access**.
- Department-specific users and roles: officer, dispatcher, department admin; platform-admin authority remains separate.
- Private case queue, urgency, jurisdiction, response SLA visibility and status history.
- View only authorized incident/SOS referrals and the minimum necessary location data.
- Accept/reject/acknowledge referrals, add case notes, assign patrol units and update outcomes.
- Department-scoped webhooks/API integration with signing, replay protection, revocable credentials, retries and audit history.
- Explicit unacknowledged/failed delivery escalation; the user-facing UI must never confuse transport acceptance with police dispatch.
- Operations dashboard showing active cases, overdue acknowledgments, assignments and audit events.

### 3.4 Platform admin and moderator experience

- Secure role management, verified department onboarding, officer invitations, suspension and revocation.
- Report moderation queue, case evidence review within strict purpose limitation, appeals and accountable decisions.
- Spam/duplicate/fraud indicators, suspicious account patterns, reputation and independent-reporter analysis.
- Risk-zone transparency and metrics without exposing personally identifying or precise data.
- Notification delivery troubleshooting, retention monitoring, abuse reporting, incident response and system configuration.
- Privacy request queue, user data exports/deletions, audit search and security incident workflow.

### 3.5 Out of scope unless independently approved

- Guaranteed rescue, automated 112 dispatch, dispatch to unverified police, or promises of an officer response.
- Public exposure of exact location trails, contact phone numbers, private report notes or raw user identifiers.
- Automated crime prediction or claims that an algorithm can certify a route as safe.
- Always-on background phone tracking in a web browser (OS/browser limitations apply).
- Unreviewed facial recognition, surveillance, public naming of alleged offenders or unaudited identity scoring.

---

## 4. Technology and target architecture

| Layer | Technology / design |
| --- | --- |
| Frontend | Next.js 16 App Router, React, TypeScript, Tailwind CSS, accessible reusable UI components |
| Runtime | Vercel Functions; region near the database; Node.js runtime where required |
| Identity | Better Auth, Argon2id, secure sessions, email verification, role-based server authorization |
| Email | Resend for account-related emails; production-verified sender/domain |
| Data | Supabase PostgreSQL + PostGIS; Drizzle ORM with additive SQL migrations |
| Database security | Restricted `safezone_app` runtime role, RLS, least-privilege SQL grants, separate migration owner |
| Map | MapLibre GL JS, MapTiler tiles (or a reviewed alternative), PostGIS geospatial aggregation |
| Caching and throttling | Upstash Redis REST with atomic rate limits |
| Background deliveries | Upstash QStash with signed callbacks, idempotency keys, retry policies and audit records |
| SMS / WhatsApp | Twilio Verify and Messaging; region-specific compliance and explicit consent; optional approved WhatsApp template |
| Browser notifications | VAPID Web Push, opt-in service worker, browser-dependent delivery |
| Realtime | Authenticated SSE/polling, or separately reviewed private realtime infrastructure; no public raw SOS stream |
| Testing | ESLint, TypeScript, Vitest, Playwright, SQL smoke tests, integration/security/abuse tests |
| CI/CD | GitHub Actions, GitHub Desktop PR workflow, Vercel staging/production deployments |
| Monitoring (target) | Structured redacted logs, uptime, error monitoring, alerts, audit trail, dashboards |

### Data flow (target)

```mermaid
flowchart TD
    CIT[Citizen browser / PWA] --> APP[Next.js App + API on Vercel]
    TC[Trusted contact] --> APP
    ADM[Admin / verified police staff] --> APP
    APP --> AUTH[Better Auth + server authorization]
    APP --> PG[(Supabase PostgreSQL + PostGIS)]
    APP --> REDIS[(Upstash Redis)]
    CIT --> MAP[MapLibre / tile provider]
    APP --> QUEUE[QStash signed job queue]
    QUEUE --> WORKER[Signed notification handler]
    WORKER --> MSG[Twilio / approved channels]
    WORKER --> PUSH[Web Push]
    APP -. only approved, verified integrations .-> POLICE[Police departmental API / webhook]
    APP --> OBS[Monitoring + redacted audit]
```

> `Police departmental API / webhook` is an **approval-dependent target**, not a currently verified connection.

---

## 5. Phase 1 — Platform foundation (v0.1.x)

**Goal:** Deploy the application safely and establish repeatable development and database practices.

### Delivered / verified previously

- [x] Next.js App Router TypeScript foundation, responsive styling and common UI conventions.
- [x] Vercel deployment connected to GitHub and custom domain `safezone.sukhad.online`.
- [x] Supabase Postgres with PostGIS and a restricted application role.
- [x] Drizzle migrations and schema journal; starting migration `0000_foundation.sql`.
- [x] Upstash Redis REST for cache/rate-limit infrastructure.
- [x] Health endpoint checking database and Redis availability.
- [x] GitHub Actions CI for code quality and disposable PostGIS smoke tests.
- [x] Security headers/CSP foundations, environment templates and basic documentation.

### Ongoing maintenance

- [ ] Keep Node/runtime/provider versions patched after testing.
- [ ] Validate environment isolation, database backups and recovery procedures.
- [ ] Keep deployment, health, and dependency alerts operational.

**Gate:** `npm run check`, `npm run db:check`, CI and `/api/health` must pass against their intended environments.

## 6. Phase 2 — Identity, verification and roles (v0.2.x)

**Goal:** Authenticate users without public role escalation and ensure authorized access to private records.

### Delivered / verified previously

- [x] Email/password and username login via Better Auth.
- [x] Argon2id password hashing, email verification, reset/recovery and session revocation.
- [x] Resend-based transactional account emails.
- [x] Additional migration `0001_auth.sql` for auth storage, permissions and invitation paths.
- [x] User/police/admin role boundaries and admin-controlled police invitations.
- [x] Redis-based authentication rate limiting and audit-oriented role handling.
- [x] Optional Google OAuth code path, gated behind explicit provider settings.

### Remaining hardening

- [ ] Full cross-role access-control regression tests and session/device management UX.
- [ ] Audit role elevation, invitation expiry and email-provider failure behavior.
- [ ] Independent OAuth setup and verification if Google login is enabled.

**Gate:** Signup → verify → login → reset → logout works; an ordinary user cannot self-assign police/admin privileges.

## 7. Phase 3 — Community reporting and privacy-safe risk map (v0.3.x)

**Goal:** Let users report concerns and see only sufficiently corroborated **area-level** patterns.

### Delivered / verified previously

- [x] Additive migration `0002_reporting.sql` for protected report writes, aggregation and retention.
- [x] MapLibre map with tiles, GPS/manual location, pin selection and filters.
- [x] Input validation for coordinates, severity, category, note and day/night context.
- [x] Private incident reporting and `/my-reports` history.
- [x] Geohash-6 zone aggregation with polygons and risk-map overlay.
- [x] **At least three distinct verified reporters** required for a zone/filter to appear publicly.
- [x] Rate limits: per-account/IP throttling and six-hour same-account/same-zone duplicate guard.
- [x] 14-day report-risk half-life; reports older than 90 days excluded and scheduled purge designed.
- [x] No precise report coordinates, raw notes or user identities in public zone responses.

### Follow-up verification

- [ ] Verify public zones become visible only at the threshold using isolated synthetic users in development data.
- [ ] Test category/day-night filter isolation and rapid report/delete/rejection behavior.
- [ ] Confirm scheduled purge runs in production and never deletes unexpected data.
- [ ] Add map legends, uncertainty explanations and accessibility checks.

**Risk algorithm currently documented:** severity weights `uneasy=1`, `threatened=3`, `dangerous=6`, decaying by `0.5^(age_days/14)`; public bands: low <4, medium 4–<9, high 9–<18, critical >=18. These figures are **subjective community-report indicators**, not crime probabilities.

**Gate:** No public zone from a single reporter, no leakage of private points, and all filters/rate limits/retention tests pass.

## 8. Phase 4 — SOS, trusted contacts, sharing and notifications (v0.4.x)

**Goal:** Support a user-controlled emergency-sharing workflow with consented recipients and reliable failure reporting.

### Local implementation last verified

- [x] Additive migration `0003_sos.sql` applied locally without resetting Phase 1–3 data.
- [x] Five-second SOS countdown, cancellation, authenticated/idempotent alert creation and mark-safe flow.
- [x] Contact management (up to five), encryption and one-time invitation capability.
- [x] Recipient phone ownership verification plus consent flow designed with Twilio Verify.
- [x] Short-lived tracking URL capability and owner-controlled sharing termination.
- [x] Owner-scoped SOS status events; browser-driven location updates while session is active.
- [x] Optional signed QStash job route, Twilio messaging and Web Push scaffolding.
- [x] Local lint/typecheck/unit/build verification (28 tests passed on last reported run).

### Still required to complete Phase 4

- [ ] Review local uncommitted Phase 4 changes against the latest GitHub `main` without overwriting them.
- [ ] Rotate the previously exposed SOS encryption key **if no encrypted live data depends on it**; otherwise design an explicit re-encryption migration.
- [ ] Provision isolated development/staging resources and apply migration to the correct environment.
- [ ] Deploy Phase 4 to Vercel with `SOS_CONTACT_DELIVERY_ENABLED=false` and verify authenticated `/sos` and `/contacts` flows.
- [ ] Configure a Twilio Verify service and test phone ownership + recipient consent with consenting test numbers.
- [ ] Configure a compliant Twilio Messaging Service, sender rules, opt-out process and regional regulatory requirements.
- [ ] Configure QStash token/signing keys and signed callback with end-to-end retry/duplicate/failure tests.
- [ ] Test delivery acknowledgments correctly: queued ≠ accepted ≠ delivered ≠ read/acknowledged.
- [ ] Validate share-link expiration, revocation, location freshness, one-active-SOS constraint and cross-user isolation.
- [ ] Verify purge of expired sessions/location history and failure/recovery behavior.
- [ ] Optionally configure and test VAPID Web Push on supported browsers.
- [ ] Complete safe supervised release review before turning on real contact delivery.

**Known product limits:** Browser location may stop when tab/device sleeps. SMS provider success doesn't prove human receipt. **No official police notification** is implemented in Phase 4.

**Gate:** A consenting recipient can verify, get a test alert, access only authorized time-limited tracking, and lose access after the sender ends sharing. Failure statuses are truthful, audit-backed, and tested.

## 9. Phase 5 — Verified police operations (v0.5.x, PLANNED)

**Goal:** Enable real **authorized** departmental case workflows; no simulated response may be presented as official dispatch.

### Required implementation

- [ ] Verify departments out of band; store `pending/verified/suspended` status and jurisdiction.
- [ ] Separate department member roles (`officer`, `dispatcher`, `department_admin`) and platform administrators.
- [ ] Admin-only officer onboarding, approval, removal, role revocation, session invalidation and audit.
- [ ] Private `/police` case queue, case detail, filters, urgency, notes, assignment and timeline.
- [ ] Department-scoped cases; optional safe referral rules for SOS and incident reports, with lawful basis/consent controls.
- [ ] Distinguish `recorded`, `queued`, `endpoint_accepted`, `department_acknowledged`, `response_assigned`, `resolved`.
- [ ] Department API credentials: hashed, scoped, expiring, rotatable and revocable.
- [ ] Approved HTTPS endpoints and HMAC-SHA256-signed webhooks with timestamp, event ID and replay protection.
- [ ] Durable jobs, exponential backoff, deduplication, failure visibility and reconciliation of acknowledgments.
- [ ] Patrol assignment lifecycle and cross-department permission boundaries.
- [ ] Append-only audit trail for access, referral, approval, assignment, changes and API usage.
- [ ] Controlled tests with an authorized real partner; clearly labeled simulator for environments without one.

### Proposed schema / endpoints (to confirm against Phase 4)

- Proposed additive migration `drizzle/0004_police.sql` (not created/approved yet).
- Extend existing `police_departments` / `police_memberships` as necessary rather than blindly adding duplicates.
- Candidate tables: `police_cases`, `police_assignments`, `police_acknowledgments`, `police_delivery_attempts`, `police_webhook_endpoints`, and department audit/credential tables (only after schema reconciliation).
- Candidate routes: `/police`, `/police/cases/[id]`, `/api/v1/police/cases`, `/api/v1/police/acknowledgments`, and signed notification/acknowledgment handlers.

**External blocker:** Written permission and a vetted API/callback process from an actual department. Without that, Phase 5 can be code-complete for a sandbox but **cannot be declared operationally integrated**.

**Gate:** An unauthorized department cannot see another department's cases; real acknowledgment provenance is checked; escalation handles nonresponse; a supervised approved departmental pilot passes.

## 10. Phase 6 — Moderation, abuse prevention, trust and analytics (v0.6.x, PLANNED)

**Goal:** Protect the quality of community signals and provide useful metrics without creating surveillance or exposing reporters.

- [ ] Report-review queue: pending/approved/rejected/appealed with reasons, staff ownership and timelines.
- [ ] Spam/automation/brigading protections; per-user and per-device patterns where justified and privacy-reviewed.
- [ ] Duplicate and coordinated-report signals; **three accounts must not automatically imply three independent people**.
- [ ] Evidence handling policy: restrict access, scan uploads if any, encrypt at rest, log access, expire material; avoid speculative public accusations.
- [ ] Fair moderation workflows with appeals, reviewer separation on sensitive decisions and abuse complaints.
- [ ] Transparent reputation model with documented criteria, reviewable flags and anti-discrimination safeguards.
- [ ] Safer aggregate calculations that discount rejected, duplicate or abuse-confirmed reports; backfill/recalculate affected zones.
- [ ] Admin dashboards for report volume, category/zone trends, moderation backlog, false-report indicators and retention jobs.
- [ ] Department analytics only for assigned jurisdiction and lawful use; avoid raw GPS and individual movement metrics.
- [ ] Scheduled aggregate reports with privacy thresholds and minimum group sizes.
- [ ] Dedicated abuse/security incident workflow and audit-ready moderator activity records.

**Gate:** Red-team abuse scenarios fail safely; moderation decisions are reversible/auditable; public aggregations preserve minimum group privacy and don't leak identities.

## 11. Phase 7 — Routing, walk-with-me, accessibility and PWA (v0.7.x, PLANNED)

**Goal:** Improve practical usefulness while clearly communicating the uncertainty of crowd-reported risk.

- [ ] Approved routing provider/engine for legal walkable roads and paths; respect service quotas and map licensing.
- [ ] Route alternatives balancing travel time/distance, accessibility and coarse **community-reported** risk indicators.
- [ ] Explain route rationale and estimated travel time; label missing data as unknown, not safe.
- [ ] Don't lead users through prohibited or unsafe infrastructure solely to avoid a colored zone.
- [ ] Destination/search, trip details, route preview and opt-in periodic trip check-ins.
- [ ] Walk-with-me temporary session with explicit friend consent, share expiry, stop control and missed check-in notices.
- [ ] Mobile-first PWA installability, icons, manifest, offline shell, update strategy and push-permission UX.
- [ ] Graceful low-connectivity experience; queued **non-emergency** actions only where safe; never promise an offline SOS was delivered.
- [ ] Accessibility review: keyboard navigation, readable map alternatives, focus, contrast, touch targets and screen reader flows.
- [ ] Internationalization starting with English and Hindi (and further languages based on real review/translation quality).
- [ ] Battery/data-saving options; no surprise background tracking or persistent monitoring by default.

**Gate:** Users understand route uncertainty and permissions; comparative routing works on approved data; check-in failures are explicit; accessibility and device tests pass.

## 12. Phase 8 — Security, privacy, reliability and launch readiness (v1.0 candidate, PLANNED)

**Goal:** Move from a feature-complete prototype to a trustworthy, maintainable system with explicit operational limits.

### Security and privacy

- [ ] Independent architecture/security review, threat model and penetration test of public/authorized endpoints.
- [ ] Test IDOR, CSRF, XSS, SSRF, SQL injection, role escalation, cross-department data access, replay and queue spoofing.
- [ ] Secrets inventory, key rotation, no production keys in Preview/PR builds, protected contributor workflows and dependency scanning.
- [ ] Encrypt sensitive contact/location data and verify key-backup, controlled rotation and incident recovery.
- [ ] Data minimization, lawful purpose/consent, retention schedules, deletion/export workflows and third-party processing review.
- [ ] Review applicable Indian privacy and messaging requirements (including DPDP rules as applicable) with qualified counsel; document consent/opt-out.
- [ ] Publish a clear privacy policy, terms, incident-reporting guidance and non-emergency-service disclaimer.

### Reliability and operations

- [ ] Define realistic availability/latency/error objectives based on real provider limits; don't state unmeasured guarantees.
- [ ] Set up request/error metrics, uptime checks, signed-job failures, message-delivery status and retention-job monitoring.
- [ ] Verify idempotent retry paths, dead-letter/reconciliation procedures, alert escalation and no false-positive success.
- [ ] Load/soak tests for reporting, maps, SOS creation, temporary share lookup and department queues.
- [ ] Postgres backups, point-in-time recovery where available, restore drills and documented RPO/RTO targets.
- [ ] Disaster recovery runbook, incident escalation contacts, provider outage fallback and rollback rehearsals.
- [ ] Production-vs-staging resource isolation; guarded migrations, branch protection and CI/CD release approval.
- [ ] End-to-end authorized pilot exercises, including contact opt-out, unavailable GPS, missing consent, queue outage, police no-answer, recovery and GDPR/DPDP-style data requests where applicable.
- [ ] UX review with real users and accessibility audits; fix critical usability gaps.
- [ ] Final go/no-go signoff based on independently observed evidence; if any emergency integration is absent, disable it and clearly disclose the limitation.

**Gate:** Critical security findings resolved, privacy checks signed off, backups/restores tested, operational runbooks approved and pilot evidence retained. **Feature completeness alone does not authorize public emergency-service claims.**

---

## 13. Final user journeys — acceptance scenarios

| Scenario | Expected observable behavior | Failure / privacy requirement |
| --- | --- | --- |
| New citizen | Signs up, verifies email, signs in, manages profile | Invalid/expired tokens rejected; user cannot select privileged role |
| Community report | Selects a location, reports category/severity/time, sees own entry | Raw coordinates and note never exposed on public zone API |
| Risk overlay | Sees color-coded polygons for sufficiently corroborated zones | Fewer than three distinct verified reporters yields no public zone |
| Filters | Filters map by category/time; can refresh and inspect legend | No risk data interpreted as confirmed safety |
| SOS cancel | Starts countdown, cancels before submission | No alert or external contact notification sent |
| SOS start | Explicitly confirms, GPS acquired, one active alert recorded | If network/GPS fails, show failure and 112 fallback; never claim dispatch |
| Contact opt-in | Contact verifies number, gives explicit consent | No notifications to unverified/unconsenting numbers |
| Contact sharing | Receives limited-time tracking and freshness status | No access after expiry/revocation/mark-safe; no public SOS map data |
| Notification | Shows queued, attempted, accepted, delivered/failed if provider proves it | Provider acceptance never shown as human acknowledgment |
| Police (approved only) | Verified dispatcher acknowledges case, assigns patrol and records status | Department boundaries strictly enforced; unintegrated service says not connected |
| Moderation | Moderator reviews, rejects or reinstates report, with reason and audit | Reporter identity protected; no covert public de-anonymization |
| Routing | Compares permissible paths with uncertainty explanation | No route labeled guaranteed safe; outage falls back gracefully |
| Data rights | User requests export/deletion; status and completion recorded | Sensitive data removed within documented policy; audit exceptions minimized |

---

## 14. Target API / route catalog

These are **logical targets**; paths labeled *proposed* must be finalized during implementation rather than treated as existing endpoints.

| Feature | Current or target path | Status context |
| --- | --- | --- |
| Login / signup / reset | `/login`, `/signup`, `/forgot-password`, `/reset-password` | Implemented in Phase 2 |
| Better Auth handlers | `/api/auth/[...all]` | Implemented in Phase 2 |
| Health | `/api/health` | Implemented in Phase 1 |
| Public map | `/map`, `/api/v1/zones` | Implemented in Phase 3 |
| Report submission and history | `/api/v1/reports`, `/api/v1/reports/me`, `/my-reports` | Implemented in Phase 3 |
| Retention | `/api/internal/retention` | Implemented, production execution must be monitored |
| SOS | `/sos`, `/api/v1/sos`, `/api/v1/sos/safe`, `/api/v1/sos/location` | Phase 4 local |
| Trusted contacts | `/contacts`, `/contacts/confirm`, `/api/v1/contacts` | Phase 4 local |
| Contact tracking | `/track`, `/api/v1/sos/track` | Phase 4 local |
| Internal alert jobs | `/api/jobs/sos-notify` | Phase 4 local, externally disabled by default |
| Police console | `/police`, `/police/cases/[id]` | Phase 5 proposed |
| Police case API | `/api/v1/police/cases` | Phase 5 proposed |
| Moderation + analytics | `/admin/moderation`, `/admin/analytics` | Phase 6 proposed |
| Route and trip controls | `/routes`, `/walk-with-me` | Phase 7 proposed |
| Privacy settings | `/account/privacy`, `/api/v1/privacy/requests` | Phase 8 proposed |

**API conventions:** Zod input validation, authenticated ownership, role/jurisdiction scopes, size limits, idempotency for mutating/retryable operations, meaningful failure statuses, CSRF/origin checks where appropriate, and no personal coordinates or secrets in logs.

---

## 15. Data model and migration strategy

### Already established logical entities

`users`, Better Auth `session/account/verification`, `police_departments`, `police_memberships`, `police_invites`, `zones`, `reports`, `report_confirmations`, `trusted_contacts`, `sos_alerts`, `sos_location_updates`, `push_subscriptions`, `patrols`, `police_api_keys`, `webhook_endpoints`, `webhook_deliveries`, `audit_logs`, `privacy_requests`.

**Important:** Some schema tables were introduced early as structural groundwork; their existence **does not mean their end-user feature or departmental integration is operational**.

### Migration milestones

| Migration | Purpose | Status |
| --- | --- | --- |
| `0000_foundation.sql` | Initial PostGIS and safety-data/RLS foundation | Existing |
| `0001_auth.sql` | Identity, permissions and invitations | Existing |
| `0002_reporting.sql` | Report aggregation and retention | Existing |
| `0003_sos.sql` | SOS, consent, sharing, delivery tracking | Locally applied; verify branch/deployment |
| `0004_police.sql` | Departmental workflows and scoped integration | Proposed only |
| Later numbered migrations | Moderation, route/trip data, privacy/observability additions | Design after reviewing actual schema |

### Non-negotiable database rules

- No destructive reset of live Supabase data to apply a new phase.
- Restrict runtime to `safezone_app`; run migration-owner credentials only from a trusted local machine/guarded CI, **never in Vercel**.
- Use parametrized SQL, PostGIS in the configured schema, RLS and controlled `SECURITY DEFINER` functions where needed.
- Test read/write isolation for owner, admin and cross-department access.
- Use versioned migrations and tested backups before any schema change.
- Keep development/staging/production databases, Redis, auth secrets and messaging credentials separate.

---

## 16. Environment variable groups

**Do not place actual credentials in Git.** Maintain `.env.example` with placeholders and update it as phases add integrations.

| Group | Variables / configuration | Notes |
| --- | --- | --- |
| Core DB | `DATABASE_URL` | Restricted pooled app connection only |
| Migration | `DATABASE_MIGRATION_URL` | Trusted workstation/CI only; never Vercel |
| Redis | `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` | Separate per environment |
| Identity | `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL` | Separate secrets per environment; approved exact origins |
| Email | `RESEND_API_KEY`, `EMAIL_FROM` | Disabled or sandboxed in untrusted previews |
| Map | `NEXT_PUBLIC_MAPTILER_KEY` | Browser-visible, restrict provider origin and usage |
| URL / logs | `NEXT_PUBLIC_APP_URL`, `LOG_LEVEL` | Review deployment-specific values |
| Retention | `CRON_SECRET` | Server-only, scheduled job verified |
| Optional OAuth | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `NEXT_PUBLIC_GOOGLE_LOGIN_ENABLED` | Only approved callbacks/origins |
| SOS crypto | `SOS_ENCRYPTION_KEY` | Secret backup and managed rotation |
| Contact safety | `SOS_CONTACT_DELIVERY_ENABLED`, `SOS_PHONE_VERIFY_ENABLED` | Default `false`; deliberate activation only |
| Jobs | `QSTASH_TOKEN`, `QSTASH_CURRENT_SIGNING_KEY`, `QSTASH_NEXT_SIGNING_KEY`, `SOS_JOB_BASE_URL` | Signed job callbacks, deployment-specific URLs |
| SMS / Verify | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_VERIFY_SERVICE_SID`, `TWILIO_MESSAGING_SERVICE_SID` | Never enable in public PR previews |
| Push | `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, `VAPID_SUBJECT`, `NEXT_PUBLIC_VAPID_PUBLIC_KEY` | Public vs private values distinct |
| Police integration | Approved department endpoints, credentials/signing-key references | Only when verified and documented in Phase 5 |

**Previews:** Use isolated Supabase/Redis, dummy/disabled outbound messaging, separate secrets and contributor deployment approval. A Vercel Preview uses an optimized production build; do not assume `NODE_ENV=production` means an authorized Production deployment.

---

## 17. Quality, security and release process

### Required checks for every phase

```bash
npm install
npm run lint
npm run typecheck
npm test
npm run build
npm run check
npm audit --omit=dev
npm run db:check
```

Run the SQL migration/integration tests against a **disposable PostGIS environment**; run browser/Playwright end-to-end tests against isolated credentials. Do not run migrations automatically during Vercel builds.

### Pull request and deployment rules

1. Create a feature branch; keep `main` deployable. Use GitHub Desktop for file review, commits, pushing and opening PRs.
2. Ensure each PR includes tests, migrations if applicable, documentation changes and a rollback note.
3. Require successful GitHub Actions quality/database jobs; don't expose production credentials to fork PR builds.
4. Apply migrations to staging first, then review permissions and data integrity.
5. Deploy with risky integrations **disabled**, test in staging, then use controlled feature activation if approved.
6. Review Vercel deployment logs, application health, required endpoints and audit trails.
7. Preserve a tested rollback path; disable external sends before reverting incompatible schema/features.

### Minimum verification matrix

| Area | Tests |
| --- | --- |
| Auth | Signup/verify/reset, brute-force limit, session revocation, OAuth restrictions |
| Reporting | Validation, deduplication, bounds, RLS, privacy threshold, map filters |
| SOS | Cancel, creation idempotency, GPS denial, stale location, stop, expiry |
| Contacts | Consent/OTP, opt-out, wrong-token and replay denial, cross-user isolation |
| Delivery | Fake/no provider, signed QStash, retry, duplicate, rejected/expired provider callbacks |
| Police | Unauthorized/other-department denial, HMAC signing, replay, genuine acknowledgment |
| Moderation | Reporter privacy, approvals, appeals, anti-brigading, audit trail |
| Routing | Missing map/route data, uncertainty, accessibility, legal pedestrian paths |
| Privacy | Data export/delete, retention, encryption rotation, logs without secrets |
| Operations | Dependency outages, backup restore, failover, load, alerts and incident drills |

---

## 18. Metrics and operational goals (targets, not present guarantees)

Track these through authenticated, privacy-minimizing telemetry; set numerical SLOs **only after baseline measurements and owner review**.

- Percentage of successful sign-ins and verifications.
- Rate of legitimate report submission, report moderation and zone refresh failures.
- Age of risk-map data and percentage of zones hidden under privacy thresholds.
- SOS creation success/failure rate and timestamp of the latest successful browser location update.
- Contact opt-in rate; queue-to-provider latency; delivered/failed/acknowledged percentages **separately**.
- Time to authorized department acknowledgment **only where official integration exists**.
- Duplicate notification and failed webhook/cron job counts.
- DB pool utilization, Redis outage frequency, Vercel error/latency and retention-job success.
- Data export/deletion request completion, security incidents and audit coverage.
- Accessibility testing outcomes, mobile usability and support feedback.

Never report numbers about “rescues,” “police reached,” or “safe routes” unless independently evidenced and correctly defined.

---

## 19. Main risks, dependencies and mitigations

| Risk | Mitigation / decision |
| --- | --- |
| Unverified police partnership | Keep connection disabled; sandbox demo must be marked simulated |
| User trusts an uncorroborated map | Minimum reporter threshold, uncertainty labels, separate user alerts |
| Abusive reporting or coordinated accounts | Rate limiting, moderation, appeals and abuse-resistant independence checks |
| Contact messaging without permission | Recipient OTP + consent, opt-out and clear enabled/disabled controls |
| Provider accepts message but no human receives it | Distinct states, callbacks, failure alerts, acknowledgment and escalation |
| Browser GPS stops in background | Stale-location indicators, explicit fallback, no guaranteed live tracking claims |
| Production secrets leak through PR previews | Fork protection, isolated Preview credentials, restricted CI builds |
| Accidental production data modification | Separate development DB, restricted role, migration review and backup |
| Stored sensitive location beyond retention | Automated purge, monitoring, deletion tests and minimum necessary data |
| Legal or carrier messaging restrictions | Region-specific compliance and consent review before launch |
| Loss of encryption key | Secure secret backup, rotation strategy and decrypt/re-encrypt runbook |
| Vercel, Redis, Supabase or messaging outage | Fail-closed behavior, observability, rollback and direct 112 fallback |

---

## 20. Final definition of done (SafeZone v1.0)

SafeZone may be described as **feature-complete** when all selected target features are implemented, tested, documented and enabled only within their authorized boundaries.

- [ ] Phases 1–8 features and migration history are present in the release branch.
- [ ] All user roles have a documented permission matrix, test coverage and accessible mobile UX.
- [ ] Reporting, aggregation, privacy thresholds, moderation and retention work in production.
- [ ] SOS/contacts/notification workflows have real consenting-user integration tests and accurate delivery states.
- [ ] Police workflows are either **officially verified and operationally tested**, or prominently **disabled and labeled not connected**.
- [ ] Route guidance and walk-with-me explain limits and don't claim guaranteed safety.
- [ ] GDPR/DPDP-related obligations as applicable, privacy controls and deletion/export processes have been reviewed.
- [ ] CI, SQL smoke, browser E2E, security and load tests are passing with reviewable evidence.
- [ ] Production/Preview secrets, database permissions and authorized hosts have been audited.
- [ ] Backups, restore drills, monitoring, incidents, escalation and rollback procedures have been exercised.
- [ ] User documentation, admin operations manual, privacy policy, limitations and support process are current.
- [ ] The release owner signs off explicitly on the launch audience and which emergency-related functions are enabled.

**Two separate milestones must never be conflated:**

1. **Software v1.0 candidate:** All features function in a safely isolated test environment with a simulated police connector if needed.
2. **Operational emergency-integration launch:** Real approved departments, tested communications and acknowledgments, compliance, monitoring, staffing and incident-response arrangements are in place.

Meeting milestone 1 does **not** authorize claiming milestone 2.

---

## 21. Documentation to maintain

| File | Purpose |
| --- | --- |
| `README.md` | Public overview, current verified features, setup and links |
| `WORKPLAN.md` | This master vision, roadmap, gates and final acceptance criteria |
| `PHASE1_CHANGES.md` … `PHASE4_CHANGES.md` | Historical or in-progress implementation details |
| `PHASE5_CHANGES.md` | Proposed verified-police integration plan |
| `PHASE6_CHANGES.md` … `PHASE8_CHANGES.md` | Create as each future phase is designed/implemented |
| `.env.example` | Safe variable names and placeholders, never real secrets |
| `SECURITY.md` *(planned)* | Reporting vulnerabilities, disclosure expectations and response contacts |
| `PRIVACY.md` *(planned)* | Data collection, consent, retention and user rights |
| `docs/architecture.md` *(planned)* | Diagrams, trust boundaries, decision records and integrations |
| `docs/runbooks/` *(planned)* | Deploy, rotate, respond, back up, restore and roll back |

### Updating this plan

After every verified release, update the version/status table, mark accepted checkboxes, link the relevant PR/migration/test evidence, and move proposed behavior into the implemented feature list. Do **not** mark tasks complete based only on mock UI, code compilation, or a passing unit test.

---

*SafeZone — building community risk awareness and privacy-conscious safety coordination, with transparent limits and verifiable integrations.*
