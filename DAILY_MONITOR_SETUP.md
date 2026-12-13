# SafeZone 6-Hour Health Report

**Purpose:** Email a production status summary **every six hours** (around **01:00, 07:00, 13:00 and 19:00 IST**) using GitHub Actions and Resend. No Vercel or database write access is required.

## What it checks

1. `https://safezone.sukhad.online/` — HTTP 200
2. `https://safezone.sukhad.online/map` — HTTP 200
3. `https://safezone.sukhad.online/login` — HTTP 200
4. `https://safezone.sukhad.online/api/health` — JSON status `ok`
5. PostgreSQL — `/api/health` reports `checks.database = up`
6. Upstash Redis — `/api/health` reports `checks.redis = up`
7. HTTPS certificate validity and days remaining (warning under 14 days)
8. Latest **completed** run of `.github/workflows/ci.yml` on `main` — success or warning

Endpoints are retried once after a short pause. Each email contains the individual results and timing of the web requests. The runner also writes `health-report.json` as a workflow artifact (retained 14 days).

## Setup in GitHub (required)

On the repo, go to **Settings → Secrets and variables → Actions**:

Under **Repository secrets**, create:

| Secret name | Value |
|---|---|
| `MONITOR_RESEND_API_KEY` | A Resend API key with permission to send email. Copy from Resend; it is **not** automatically imported from Vercel. |
| `MONITOR_EMAIL_TO` | Your private destination email address. |

Under **Repository variables**, create:

| Variable name | Example |
|---|---|
| `MONITOR_EMAIL_FROM` | `SafeZone Monitor <status@sukhad.online>` |

**Sender must use a domain verified in your Resend account.** For initial testing, Resend's `onboarding@resend.dev` sender may only allow messages to your Resend account email. Do not put the API key in the repository, workflow YAML, or screenshots.

You **do not** need to create a GitHub PAT. The built-in `GITHUB_TOKEN` is granted `actions: read` to inspect the latest CI workflow.

## Enable and test

1. Merge the monitoring branch/PR into **main** (scheduled workflows run from the default branch).
2. Go to **Actions → SafeZone Health Report (Every 6 Hours)**.
3. Click **Run workflow**, select `main`, and click **Run workflow**.
4. Open the job log and inspect the eight checks. Check your mailbox (and spam folder).
5. Future runs are scheduled at **01:30, 07:30, 13:30 and 19:30 UTC**, corresponding to **07:00, 13:00, 19:00 and 01:00 IST**. GitHub may delay or skip scheduled jobs under load; the timing isn't guaranteed.

If the website or database is down, the job reports **DOWN** and attempts to email you anyway. If only the last CI failed, the email is **WARNING**. A missing or rejected Resend credential fails the job so you can inspect Actions. Resend accepting a send request does not guarantee inbox delivery; check Resend's email event logs for delivery status.

## Notes

- Checks are **read only**. They don't create reports, call SOS, access accounts, trigger email/SMS to trusted contacts, or execute the retention job.
- This does not perform automated uptime monitoring every minute, check every API route, or verify that emergency messages reach recipients.
- For immediate outage notification, supplement this with a continuous uptime monitoring service. Six-hourly checks provide four snapshots per day, not continuous monitoring.
- To change the time or frequency, edit the cron expression in `.github/workflows/daily-health-report.yml` (UTC).
- The JSON report is automatically uploaded as an Actions artifact; do not add sensitive data to the checks.

## GitHub Desktop sync after the automated commit

If these files are committed directly to `main` from ChatGPT, your local GitHub Desktop checkout may display **Pull origin**. Before pulling, commit or safely back up unrelated uncommitted Phase 4 work. Then select **Fetch origin → Pull origin** and resolve any conflicts. Do not discard local changes to synchronize.