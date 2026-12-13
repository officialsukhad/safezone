#!/usr/bin/env python3
"""Email on GitHub pushes (including PR merges), or on manual test dispatch.

Uses stdlib + Resend API. One notification per push, not per individual commit.
Doesn't alter repository content, CI, or production infrastructure.
"""

from __future__ import annotations

import html
import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def env(name: str) -> str:
    return os.environ.get(name, "").strip()


def json_get(url: str, token: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "SafeZone-Activity-Notifier/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=12) as response:
        return json.load(response)


def read_event() -> dict[str, Any]:
    path = env("GITHUB_EVENT_PATH")
    if not path:
        return {}
    try:
        obj = json.loads(Path(path).read_text(encoding="utf-8"))
        return obj if isinstance(obj, dict) else {}
    except (OSError, ValueError) as exc:
        raise RuntimeError(f"Could not read GitHub event payload: {type(exc).__name__}") from exc


def find_merged_pr(repo: str, sha: str, branch: str, token: str) -> dict[str, Any] | None:
    if not token or not sha or len(sha) != 40:
        return None
    url = (f"https://api.github.com/repos/{repo}/commits/{quote(sha, safe='')}"
           "/pulls?per_page=30")
    try:
        prs = json_get(url, token)
        if not isinstance(prs, list):
            return None
        for pr in prs:
            if (pr.get("merged_at") and pr.get("merge_commit_sha") == sha
                    and pr.get("base", {}).get("ref") == branch):
                return pr
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
        # Push notifications remain operational even when PR metadata is unavailable.
        print(f"::warning::PR lookup unavailable: {type(exc).__name__}")
    return None


def safe_url(url: str) -> str:
    return html.escape(url, quote=True)


def create_message() -> dict[str, str]:
    event_name = env("GITHUB_EVENT_NAME")
    event = read_event()
    repo = env("GITHUB_REPOSITORY")
    if not repo or "/" not in repo:
        raise RuntimeError("GITHUB_REPOSITORY is missing or malformed")
    actor = env("GITHUB_ACTOR") or "GitHub user"
    repo_link = f"https://github.com/{repo}"
    when = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M IST")

    if event_name == "workflow_dispatch":
        kind, title = "TEST", "Manual repository activity email test"
        branch = env("GITHUB_REF_NAME") or "main"
        action_detail = "This is a manual test. No commit or merge was required."
        lines = []
        link = f"{repo_link}/actions/workflows/repository-activity-email.yml"
    elif event_name == "push":
        ref = str(event.get("ref") or env("GITHUB_REF"))
        if not ref.startswith("refs/heads/"):
            raise RuntimeError("Not a branch push; nothing to notify")
        if event.get("deleted"):
            raise RuntimeError("Deleted branch; no commit notification needed")
        branch = ref.removeprefix("refs/heads/")
        sha = str(event.get("after") or env("GITHUB_SHA"))
        raw_commits = event.get("commits") or []
        if not isinstance(raw_commits, list):
            raw_commits = []
        n = event.get("distinct_size")
        total = n if isinstance(n, int) and n >= 0 else len(raw_commits)
        if total == 0 and isinstance(event.get("head_commit"), dict):
            total = 1
            raw_commits = [event["head_commit"]]
        pr = find_merged_pr(repo, sha, branch, env("GH_TOKEN"))
        if pr:
            kind = "MERGED"
            number = pr.get("number")
            title = f"PR #{number} merged into {branch}"
            action_detail = (f"Pull request: {pr.get('title', 'Untitled')}\n"
                             f"Merged by: {pr.get('merged_by', {}).get('login') or actor}\n"
                             f"Merged commit: {sha[:10]}")
            link = str(pr.get("html_url") or f"{repo_link}/pulls")
        else:
            kind = "PUSH"
            title = f"{total} commit{'s' if total != 1 else ''} pushed to {branch}"
            action_detail = f"Latest commit: {sha[:10]}"
            link = f"{repo_link}/commit/{sha}" if len(sha) == 40 else repo_link
        lines = []
        for c in raw_commits[-10:]:
            commit_id = str(c.get("id") or c.get("sha") or "")
            message = str(c.get("message") or "(no commit message)").splitlines()[0][:240]
            author = c.get("author") or {}
            author_name = author.get("username") or author.get("name") or "Unknown"
            lines.append(f"{commit_id[:7]} · {message} — {author_name}")
        if len(raw_commits) > 10:
            lines.append(f"... and {len(raw_commits) - 10} more commits")
    else:
        raise RuntimeError(f"Unsupported event: {event_name!r}")

    subject = f"[SafeZone] {kind}: {title}"[:250]
    text_body = (f"SafeZone repository activity\n\n{title}\n"
                 f"Repository: {repo}\nBranch: {branch}\nActor: {actor}\n"
                 f"Time: {when}\n{action_detail}\n\n"
                 + ("Commits:\n" + "\n".join(lines) + "\n\n" if lines else "")
                 + f"View on GitHub: {link}\n")
    list_html = ("<ul>" + "".join(f"<li>{html.escape(line)}</li>" for line in lines) + "</ul>") if lines else ""
    html_body = ("<div style='font-family:Arial,sans-serif;max-width:700px;margin:auto;color:#111827'>"
                 "<h2>SafeZone · Repository Activity</h2>"
                 f"<h3>{html.escape(title)}</h3>"
                 f"<p><strong>Repository:</strong> {html.escape(repo)}<br>"
                 f"<strong>Branch:</strong> {html.escape(branch)}<br>"
                 f"<strong>Actor:</strong> {html.escape(actor)}<br>"
                 f"<strong>Time:</strong> {html.escape(when)}</p>"
                 f"<p style='white-space:pre-line'>{html.escape(action_detail)}</p>"
                 f"{list_html}<p><a href='{safe_url(link)}'>Open on GitHub</a></p>"
                 "<p style='font-size:12px;color:#6b7280'>Triggered by a push to GitHub, not a local commit. "
                 "One notification is sent per push, including PR merges.</p></div>")
    return {"subject": subject, "text": text_body, "html": html_body}


def send_email(message: dict[str, str]) -> bool:
    key = env("MONITOR_RESEND_API_KEY")
    recipient = env("MONITOR_EMAIL_TO")
    sender = env("MONITOR_EMAIL_FROM")
    missing = [name for name, value in (
        ("MONITOR_RESEND_API_KEY", key),
        ("MONITOR_EMAIL_TO", recipient),
        ("MONITOR_EMAIL_FROM", sender),
    ) if not value]
    if missing:
        print("::error::Missing GitHub Actions configuration: " + ", ".join(missing))
        return False
    payload = {"from": sender, "to": [recipient], **message}
    req = Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "SafeZone-Activity-Notifier/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(req, timeout=12) as response:
            if 200 <= response.status < 300:
                print("Resend accepted the repository activity email.")
                return True
            print(f"::error::Resend returned HTTP {response.status}")
    except HTTPError as exc:
        print(f"::error::Resend returned HTTP {exc.code}. Check sender domain and API key.")
    except (URLError, OSError, TimeoutError) as exc:
        print(f"::error::Email API request failed: {type(exc).__name__}")
    return False


def main() -> int:
    message = create_message()
    print(f"Notification: {message['subject']}")
    summary_path = env("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as summary:
            summary.write(f"## {message['subject']}\n\n")
            summary.write("Email delivery attempt via Resend. See step logs for result.\n")
    return 0 if send_email(message) else 1


if __name__ == "__main__":
    sys.exit(main())

