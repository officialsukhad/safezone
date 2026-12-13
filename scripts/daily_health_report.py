#!/usr/bin/env python3
"""Read-only SafeZone production checks and a six-hourly email report via Resend.

Python 3.12 stdlib only; configured via GitHub Actions secrets and variables.
Does not modify SafeZone data, trigger SOS, or invoke the retention endpoint.
"""

from __future__ import annotations

import html
import json
import os
import socket
import ssl
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

BASE = os.getenv("SAFEZONE_BASE_URL", "https://safezone.sukhad.online").rstrip("/")
REPO = os.getenv("GITHUB_REPOSITORY", "officialsukhad/safezone")
REPORT_PATH = Path("health-report.json")
TIMEOUT = 12


def result(name: str, status: str, detail: str, url: str = "", latency_ms: int | None = None) -> dict[str, Any]:
    return {"name": name, "status": status, "detail": detail, "url": url, "latency_ms": latency_ms}


def http_get(url: str, *, token: str = "", retries: int = 2) -> tuple[int, bytes, int | None, str]:
    headers = {"User-Agent": "SafeZone-Health-Monitor/1.1", "Accept": "application/json, text/html;q=0.9, */*;q=0.5"}
    if token:
        headers.update({"Authorization": f"Bearer {token}", "X-GitHub-Api-Version": "2022-11-28"})
    error = ""
    for attempt in range(retries):
        started = time.monotonic()
        try:
            with urlopen(Request(url, headers=headers), timeout=TIMEOUT) as response:
                body = response.read(256_000)
                ms = round((time.monotonic() - started) * 1000)
                final_url = urlparse(response.url)
                if final_url.scheme != "https":
                    return 0, b"", ms, "Redirected to an insecure (non-HTTPS) URL"
                if url.startswith(BASE) and final_url.hostname != urlparse(BASE).hostname:
                    return 0, b"", ms, "Redirected away from the SafeZone domain"
                return response.status, body, ms, ""
        except HTTPError as exc:
            ms = round((time.monotonic() - started) * 1000)
            body = exc.read(256_000)
            if exc.code < 500 or attempt + 1 == retries:
                return exc.code, body, ms, ""
            error = f"HTTP {exc.code}"
        except (OSError, URLError, TimeoutError) as exc:
            error = f"Request error: {type(exc).__name__}"
            if attempt + 1 == retries:
                return 0, b"", None, error
        if attempt + 1 < retries:
            time.sleep(3)
    return 0, b"", None, error or "Request failed"


def page_check(label: str, path: str) -> dict[str, Any]:
    url = BASE + path
    status, _body, ms, error = http_get(url)
    if status == 200:
        return result(label, "PASS", f"HTTP 200 · {ms} ms", url, ms)
    return result(label, "FAIL", error or f"HTTP {status}", url, ms)


def dependency_checks() -> list[dict[str, Any]]:
    url = BASE + "/api/health"
    http_status, body, latency, error = http_get(url)
    try:
        data = json.loads(body)
        if not isinstance(data, dict):
            data = {}
    except (ValueError, UnicodeError):
        data = {}
    checks = data.get("checks", {}) if isinstance(data.get("checks"), dict) else {}
    api_ok = http_status == 200 and data.get("status") == "ok" and checks.get("database") == "up" and checks.get("redis") == "up"
    out = [result("Health endpoint", "PASS" if api_ok else "FAIL",
                  f"HTTP {http_status} · {latency} ms" if api_ok else error or f"HTTP {http_status}; status={data.get('status', 'unknown')}", url, latency)]
    for service in ("database", "redis"):
        state = checks.get(service, "unknown")
        out.append(result("PostgreSQL" if service == "database" else "Upstash Redis",
                          "PASS" if state == "up" else "FAIL",
                          "Reported up" if state == "up" else f"Reported {state}; service unavailable or health API unreachable", url))
    return out


def tls_check() -> dict[str, Any]:
    hostname = urlparse(BASE).hostname or ""
    url = BASE
    try:
        with socket.create_connection((hostname, 443), timeout=TIMEOUT) as raw:
            with ssl.create_default_context().wrap_socket(raw, server_hostname=hostname) as conn:
                cert = conn.getpeercert()
        expiry_string = cert.get("notAfter")
        if not expiry_string:
            return result("HTTPS certificate", "WARN", "No certificate expiration date returned", url)
        expiry_ts = ssl.cert_time_to_seconds(expiry_string)
        days_left = (expiry_ts - time.time()) / 86400
        detail = f"TLS valid · expires in {days_left:.0f} days ({datetime.fromtimestamp(expiry_ts, timezone.utc).strftime('%d %b %Y')})"
        return result("HTTPS certificate", "WARN" if days_left < 14 else "PASS", detail, url)
    except (OSError, ssl.SSLError, ValueError) as exc:
        return result("HTTPS certificate", "FAIL", f"TLS connection/certificate error: {type(exc).__name__}", url)


def ci_check() -> dict[str, Any]:
    url = f"https://github.com/{REPO}/actions/workflows/ci.yml"
    token = os.getenv("GH_TOKEN", "")
    if not token:
        return result("Latest CI", "WARN", "GitHub token unavailable", url)
    api = f"https://api.github.com/repos/{REPO}/actions/workflows/ci.yml/runs?branch=main&status=completed&per_page=1"
    status, body, _latency, error = http_get(api, token=token)
    if status != 200:
        return result("Latest CI", "WARN", error or f"GitHub API returned HTTP {status}", url)
    try:
        runs = json.loads(body).get("workflow_runs", [])
        if not runs:
            return result("Latest CI", "WARN", "No completed CI runs found on main", url)
        run = runs[0]
        conclusion = run.get("conclusion", "unknown")
        completed = (run.get("updated_at") or "")[:10]
        head = (run.get("head_sha") or "")[:7]
        detail = f"Latest completed run: {conclusion} · {completed} · {head}"
        return result("Latest CI", "PASS" if conclusion == "success" else "WARN", detail, run.get("html_url") or url)
    except (ValueError, TypeError, KeyError, AttributeError):
        return result("Latest CI", "WARN", "Could not interpret GitHub CI response", url)


def overall(checks: list[dict[str, Any]]) -> str:
    if any(item["status"] == "FAIL" for item in checks):
        return "DOWN"
    if any(item["status"] == "WARN" for item in checks):
        return "WARNING"
    return "HEALTHY"


def build_email(checks: list[dict[str, Any]], status: str, timestamp: datetime) -> dict[str, str]:
    date_text = timestamp.strftime("%d %b %Y, %I:%M %p IST")
    label = {"HEALTHY": "✅ HEALTHY", "WARNING": "⚠️ WARNING", "DOWN": "🔴 ATTENTION NEEDED"}[status]
    rows = []
    text_lines = [f"SafeZone 6-hour status report — {label}", f"Checked: {date_text}", ""]
    for item in checks:
        symbol = {"PASS": "✅", "WARN": "⚠️", "FAIL": "❌"}[item["status"]]
        name = str(item["name"])
        detail = str(item["detail"])
        url = str(item.get("url", ""))
        text_lines.append(f"{symbol} {name}: {detail}")
        link = f'<a href="{html.escape(url, quote=True)}">Details</a>' if url else ""
        rows.append("<tr><td style='padding:10px;border-bottom:1px solid #e5e7eb'>" +
                    f"{html.escape(name)}</td><td style='padding:10px;border-bottom:1px solid #e5e7eb'>{symbol} {item['status']}</td>" +
                    f"<td style='padding:10px;border-bottom:1px solid #e5e7eb'>{html.escape(detail)} {link}</td></tr>")
    html_body = ("<div style='font-family:Arial,sans-serif;max-width:780px;margin:auto;color:#111827'>"
                 "<h2 style='margin-bottom:8px'>SafeZone · 6-Hour Health Report</h2>"
                 f"<p style='font-size:19px'><strong>{label}</strong></p>"
                 f"<p style='color:#6b7280'>Checked: {html.escape(date_text)}</p>"
                 "<table style='width:100%;border-collapse:collapse;text-align:left'>"
                 "<thead><tr><th>Check</th><th>Status</th><th>Details</th></tr></thead><tbody>" +
                 "".join(rows) + "</tbody></table>"
                 "<p style='color:#6b7280;font-size:12px;margin-top:24px'>This is a point-in-time check."
                 " It cannot guarantee 24/7 uptime or confirm emergency notification delivery.</p></div>")
    return {"subject": f"[SafeZone] {label} — {timestamp.strftime('%d %b %Y, %I:%M %p IST')}",
            "text": "\n".join(text_lines), "html": html_body}


def send_email(email: dict[str, str]) -> tuple[bool, str]:
    api_key = os.getenv("MONITOR_RESEND_API_KEY", "").strip()
    recipient = os.getenv("MONITOR_EMAIL_TO", "").strip()
    sender = os.getenv("MONITOR_EMAIL_FROM", "").strip()
    missing = [name for name, value in (("MONITOR_RESEND_API_KEY", api_key), ("MONITOR_EMAIL_TO", recipient), ("MONITOR_EMAIL_FROM", sender)) if not value]
    if missing:
        return False, "Missing GitHub Actions secrets/variable: " + ", ".join(missing)
    payload = {"from": sender, "to": [recipient], **email}
    req = Request("https://api.resend.com/emails", data=json.dumps(payload).encode("utf-8"),
                  headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "User-Agent": "SafeZone-Health-Monitor/1.1"},
                  method="POST")
    try:
        with urlopen(req, timeout=TIMEOUT) as response:
            if 200 <= response.status < 300:
                return True, "Resend accepted the email request"
            return False, f"Resend returned HTTP {response.status}"
    except HTTPError as exc:
        return False, f"Resend returned HTTP {exc.code}; check sender domain and API key"
    except (OSError, URLError, TimeoutError) as exc:
        return False, f"Email delivery request failed: {type(exc).__name__}"


def main() -> int:
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    checks = [page_check("Homepage", "/"), page_check("Risk map", "/map"),
              page_check("Login page", "/login")]
    checks.extend(dependency_checks())
    checks.append(tls_check())
    checks.append(ci_check())
    state = overall(checks)
    report = {"checked_at": now.isoformat(), "overall_status": state, "checks": checks}
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [f"SafeZone: {state} ({now.strftime('%Y-%m-%d %H:%M IST')})"]
    for item in checks:
        lines.append(f"{item['status']:4} | {item['name']}: {item['detail']}")
    print("\n".join(lines))
    summary_path = os.getenv("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(f"## SafeZone 6-hour monitor — {state}\n\n")
            handle.write("| Check | Status | Detail |\n|---|---|---|\n")
            for item in checks:
                handle.write(f"| {item['name']} | {item['status']} | {str(item['detail']).replace('|','/')} |\n")
    sent, message = send_email(build_email(checks, state, now))
    print(("Email: " if sent else "::error::Email: ") + message)
    return 0 if sent and state != "DOWN" else 1


if __name__ == "__main__":
    sys.exit(main())
