# SafeZone repository activity email

A separate GitHub Actions workflow emails repository updates using the **same three GitHub Actions configuration values** as the existing six-hour health report.

## When an email is sent

- A commit or batch of commits is **pushed** to any branch of `officialsukhad/safezone`.
- A pull request is **merged** into a branch, which creates a push event. The workflow attempts to identify the merged PR and include its title and link. **There is one email per push, not separate emails for both the PR merge and its push.**
- You manually start **SafeZone Repository Activity Email** from the Actions tab to send a test notification.

A commit that remains only on someone's laptop does not produce an email until it is pushed. Fork pushes do not trigger the base repository's workflow. GitHub Actions may skip workflow runs caused by changes pushed with the repository's built-in `GITHUB_TOKEN`; use GitHub's documentation on event recursion.

## Configuration (already used by the health monitor)

In **Settings → Secrets and variables → Actions**:

| Type | Name | Value |
|---|---|---|
| Secret | `MONITOR_RESEND_API_KEY` | Resend API key |
| Secret | `MONITOR_EMAIL_TO` | Your destination email |
| Variable | `MONITOR_EMAIL_FROM` | Verified sender, e.g. `SafeZone Monitor <monitor@your-verified-domain.com>` |

The workflow **does not need any new secrets** and does not use Vercel credentials.

## How to test

1. Open **Actions → SafeZone Repository Activity Email**.
2. Click **Run workflow** and select `main`.
3. Inspect the logs for `Resend accepted the repository activity email`.
4. Check the inbox and spam folder.
5. Push a normal commit via GitHub Desktop or merge a test PR. You should receive an activity email with a GitHub link.

## Limitations and privacy

- **One email per GitHub push**, which can contain several commits. It is not one email per individual commit within a batch.
- A PR merge is detected by comparing the resulting push commit to GitHub's PR merge metadata. If PR lookup is temporarily unavailable, it still sends the push email.
- Email provider acceptance is not proof of inbox delivery.
- The script sends commit subject lines, author names, and PR title to your configured mailbox. Avoid placing secrets in commit messages or PR titles.
- No deployment, database, or app code is changed.
- This workflow is independent of `.github/workflows/daily-health-report.yml` and your existing CI pipeline.