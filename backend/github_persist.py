"""Persist RSVPs to GitHub so free Render redeploys/sleep do not wipe data."""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from typing import Any

GITHUB_TOKEN = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
GITHUB_REPO = os.environ.get("GITHUB_REPO", "Brian20040323/shengxue-invitation").strip()
RSVP_FILE = os.environ.get("GITHUB_RSVP_PATH", "data/rsvps.json").strip()
API = "https://api.github.com"


def enabled() -> bool:
    return bool(GITHUB_TOKEN and GITHUB_REPO)


def _headers() -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "shengxue-invitation",
    }


def _request(method: str, url: str, body: dict | None = None) -> tuple[int, dict | list | None]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=_headers(), method=method)
    if body is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            payload = {"message": raw}
        return e.code, payload


def load_rsvps() -> tuple[list[dict[str, Any]], str | None]:
    """Return (items, sha). Missing file => ([], None)."""
    if not enabled():
        return [], None
    url = f"{API}/repos/{GITHUB_REPO}/contents/{RSVP_FILE}"
    code, payload = _request("GET", url)
    if code == 404:
        return [], None
    if code != 200 or not isinstance(payload, dict):
        raise RuntimeError(f"github load failed: {code} {payload}")
    content = base64.b64decode(payload.get("content", "")).decode("utf-8")
    items = json.loads(content) if content.strip() else []
    if not isinstance(items, list):
        items = []
    return items, payload.get("sha")


def save_rsvps(items: list[dict[str, Any]], sha: str | None) -> str | None:
    """Write items to GitHub. Returns new sha. Retries on 409."""
    if not enabled():
        return None
    body = {
        "message": "chore: sync rsvp data",
        "content": base64.b64encode(
            json.dumps(items, ensure_ascii=False, indent=2).encode("utf-8")
        ).decode("ascii"),
        "branch": "main",
    }
    if sha:
        body["sha"] = sha
    url = f"{API}/repos/{GITHUB_REPO}/contents/{RSVP_FILE}"
    last_err: Any = None
    for _ in range(5):
        code, payload = _request("PUT", url, body)
        if code in (200, 201) and isinstance(payload, dict):
            content = payload.get("content") or {}
            return content.get("sha")
        if code == 409:
            fresh, fresh_sha = load_rsvps()
            # caller should merge; here just refresh sha and retry same items
            body["sha"] = fresh_sha
            last_err = payload
            continue
        last_err = payload
        break
    raise RuntimeError(f"github save failed: {last_err}")


def push_with_retry(build_items) -> list[dict[str, Any]]:
    """Load → mutate via build_items(current) → save, retry on conflict."""
    if not enabled():
        return build_items([])
    last: list[dict[str, Any]] = []
    for _ in range(5):
        current, sha = load_rsvps()
        last = build_items(current)
        try:
            save_rsvps(last, sha)
            return last
        except RuntimeError:
            continue
    return last
