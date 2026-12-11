# SafeZone — Phase 5 Changes & Implementation Plan

**Planned release:** `v0.5.0`  
**Phase:** 5 of 8 — Police operations and verified departmental integration  
**Status:** **PLANNED — NOT IMPLEMENTED**  
**Baseline:** SafeZone v0.4.0 (Phase 4 local build passed; external contact notifications and production rollout still require verification)

> [!IMPORTANT]
> **This document describes proposed Phase 5 changes, not completed features.** SafeZone currently has no verified police-dispatch connection. Never display “Police notified”, “Officer dispatched”, or “Help is on the way” without a real, auditable acknowledgment from an authorized department. For actual emergencies in India, call **112**.

## 1. Goal

Build a private, auditable workflow for **verified police departments** to receive approved incidents and SOS referrals, triage them, assign patrols, and acknowledge updates. Preserve existing citizen authentication, reporting, community risk map, and Phase 4 SOS/trusted-contact functionality.

**Do not replace Phases 1–4.** Implement Phase 5 through additive migrations, new server endpoints, role-scoped pages, and tests.

## 2. Proposed changes

### 2.1 Verified department onboarding

- Create police-department records with an explicit verification state: `pending`, `verified`, `suspended`.
- Department verification must be performed **out of band** by an authorized administrator using an official organizational contact. A self-entered department name or email domain is **not sufficient**.
- Admins invite officers into a specific verified department; there is **no public police signup**.
- Support department membership roles such as `dispatcher`, `officer`, and `department_admin`, distinct from platform administrators.
- Log invitation, approval, suspension, and role changes.

### 2.2 Private police dashboard

- Proposed route: `/police` (available only to authorized officers of a verified department).
- Department-scoped incident queue with urgency, status, time, limited location and acknowledgement state.
- Case details with notes, assignments, event timeline, and controlled location disclosure.
- Patrol assignment workflow: `unassigned` → `assigned` → `responding` → `resolved` / `closed`.
- Filters for urgency, status, assignment, and assigned geographic jurisdiction.
- Responsive UI with accessible controls and clear loading/error states.

### 2.3 Incident/SOS referral controls

- Define **which** reports or SOS events may be referred to a department, by whom, and under what policy or consent basis.
- Keep reports and exact SOS coordinates private by default; never place private SOS data on the public map.
- Protect location and contact details with least-privilege authorization, short retention, and audit logs.
- If no verified police integration is enabled, the UI must explicitly show **“Police notification not configured.”**
- Citizen-visible status must distinguish `recorded`, `queued`, `delivery_attempted`, `delivered_to_endpoint`, `acknowledged_by_department`, and `response_assigned`.

### 2.4 Secure departmental API and webhooks

- Issue **department-scoped API credentials** only to verified organizations; store hashed API keys, never plaintext keys in the database.
- Support key expiration, rotation, revocation, and usage auditing.
- Sign outbound webhooks with HMAC-SHA256, include a timestamp and unique event ID, and verify the destination against an approved allowlist.
- Reject stale or replayed inbound acknowledgements; require department identity and correlation to the original event.
- Use durable queued delivery and exponential retries; treat delivery as **at least once** and make handlers idempotent.
- Record attempt IDs, response codes, failures, retry counts, and acknowledgment timestamps.
- **HTTP 200 from a webhook destination is transport acceptance, not proof that police responded.**

### 2.5 Dispatch and patrol workflow

- Store who accepted a case, who assigned it, and every status transition.
- Require a verified dispatcher/department admin to assign a patrol unit.
- Support acknowledgment/rejection with an explicit reason and a timestamp.
- Prevent cross-department reassignment and access without documented authorization.
- Define escalation paths for undelivered, unacknowledged, and stale events; show these as operational failures, not successes.

### 2.6 Audit, security, and privacy

- Append-only audit events for record access, acknowledgments, assignments, status changes, credential operations, and failures.
- Redact sensitive PII and exact coordinates from routine logs and analytics.
- Enforce authorization **both in API handlers and PostgreSQL/RLS**, including department membership and jurisdiction checks.
- Apply per-department rate limits and action-specific permissions.
- Add retention and deletion policy for police case data; document any lawful preservation exceptions.
- Require explicit review before allowing an official department to depend operationally on the platform.

## 3. Proposed data model (additive migration)

**Suggested new migration:** `drizzle/0004_police.sql` (**create only during implementation**).

Potential tables (names may change when reviewing the Phase 4 schema):

| Table | Purpose |
| --- | --- |
| `police_departments` | Verified department identity, status and jurisdiction |
| `police_department_memberships` | Officer membership and scoped roles |
| `police_cases` | Department-specific incident/SOS referrals and case status |
| `police_assignments` | Patrol assignments and officer actions |
| `police_api_credentials` | Hashed keys, scopes, expiration and revocation |
| `police_webhook_endpoints` | Approved destination, signing-key reference and state |
| `police_delivery_attempts` | Attempt result, retry metadata and correlation IDs |
| `police_acknowledgments` | Explicit departmental acknowledgement and provenance |
| `police_audit_events` | Immutable access/action history |

Do not execute an unreviewed migration against the shared production Supabase database. First review the actual existing table names, indexes, foreign keys and RLS policies.

## 4. Proposed routes and components

These are **design targets**, not current application routes.

| Route / module | Purpose |
| --- | --- |
| `src/app/police/page.tsx` | Authorized department dashboard |
| `src/app/police/cases/[id]/page.tsx` | Case details and actions |
| `src/app/admin/departments/page.tsx` | Official department verification and membership |
| `src/app/api/v1/police/cases/route.ts` | Department-scoped queue |
| `src/app/api/v1/police/cases/[id]/route.ts` | Read/triage/update an authorized case |
| `src/app/api/v1/police/assignments/route.ts` | Patrol assignments |
| `src/app/api/v1/police/acknowledgments/route.ts` | Signed/authorized acknowledgments |
| `src/app/api/jobs/police-notify/route.ts` | Signature-protected outbound job handler |
| `src/lib/police/` | Authorization, signing, scopes, state transitions and audit |
| `tests/unit/police-*.test.ts` | Authorization, signing and lifecycle unit tests |
| `tests/sql/police-isolation.sql` | Cross-department isolation checks |

Reuse the existing Better Auth identity, Drizzle/PostGIS database, Upstash Redis, QStash patterns, Vercel runtime, and GitHub Actions where appropriate. No permanent custom server should be required.

## 5. External prerequisites

- **A real department's documented approval** and verified operational contact details. No official police integration is assumed or provided by default.
- Approved HTTPS webhook endpoint or documented departmental API contract.
- Written rules for permitted event types, jurisdiction boundaries, acknowledgment semantics, retention, and incidents outside service hours.
- Independent security/privacy review and an agreed escalation/failure procedure before any real use.

Until these are available, Phase 5 may be demonstrated with a **clearly labeled simulated police connector** in a separate development environment. Mock responses must never be represented as real dispatch.

## 6. Development and deployment order

1. **Finish Phase 4 release gate:** review local Git changes, merge the outstanding remote commit safely, verify `npm run check`, deploy with contact delivery disabled, then test consent/Twilio/QStash in controlled conditions.
2. Review existing Phase 4 schema, police-role permissions and SOS privacy boundaries.
3. Implement additive Phase 5 database migration and RLS policies in a development database.
4. Build verified department onboarding and officer invitations.
5. Implement a department-scoped dashboard, case timeline and patrol assignments.
6. Build scoped API key issuance, HMAC-signed webhooks, replay protection and delivery/acknowledgment reconciliation.
7. Add tests for cross-department denial, unauthorized assignments, expired keys, replay attacks, retries, revocation and retention.
8. Pilot with an approved department and documented test cases; keep police delivery disabled outside that pilot.
9. Deploy to Vercel after CI, database, privacy and operational sign-off.

## 7. Release acceptance checklist

- [ ] Phase 4 integration/rollout prerequisites have been reviewed and closed.
- [ ] Police departments are verified before enabling any operational access.
- [ ] No public police signup or role escalation is possible.
- [ ] An officer from Department A cannot read or modify Department B's cases.
- [ ] Private SOS locations are never exposed through the public map API.
- [ ] API keys are hashed, scoped, revocable, and never included in logs.
- [ ] Webhook messages have valid signatures, timestamps, replay protection and idempotency.
- [ ] Transport delivery and human/department acknowledgment are recorded separately.
- [ ] Patrol assignment permissions and status transitions are tested.
- [ ] Failed, delayed, and unacknowledged events remain visibly unresolved.
- [ ] Audit logs, data retention, and access revocation are tested.
- [ ] `npm run check`, `npm run db:check`, CI and approved SQL security tests pass.
- [ ] A controlled, authorized end-to-end pilot succeeds before any real-world dispatch claims.

## 8. Out of scope for Phase 5

- Community moderation and abuse reputation system (Phase 6).
- Safer route ranking, walk-with-me and multilingual PWA (Phase 7).
- Full operational, legal and external security sign-off for public launch (Phase 8).
- Any claim that SafeZone is officially connected to police without an actual agreement and integration.

---

**Repository:** [officialsukhad/safezone](https://github.com/officialsukhad/safezone)  
**Production application:** [safezone.sukhad.online](https://safezone.sukhad.online)  
**Document type:** Planning / proposed changes; update this file as code lands, marking each item implemented only after it is verified.
