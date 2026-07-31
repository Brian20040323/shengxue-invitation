"""Push local files to GitHub using API (when git://github.com is blocked)."""
from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "Brian20040323/shengxue-invitation"
BRANCH = "master"

SKIP_DIRS = {"node_modules", ".git", "dist", "__pycache__", ".vite"}
SKIP_FILES = {"rsvp.db", "_clear.py"}


def gh_api(method: str, path: str, data: dict | None = None) -> dict:
    cmd = ["gh", "api", "-X", method, path, "--input", "-"]
    payload = json.dumps(data or {}).encode()
    r = subprocess.run(cmd, input=payload, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", errors="replace") or r.stdout.decode())
    out = r.stdout.decode("utf-8", errors="replace").strip()
    return json.loads(out) if out else {}


def iter_files():
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        parts = set(rel.split("/"))
        if parts & SKIP_DIRS:
            continue
        if p.name in SKIP_FILES:
            continue
        yield rel, p


def main() -> None:
    ref = gh_api("GET", f"repos/{REPO}/git/ref/heads/{BRANCH}")
    parent = ref["object"]["sha"]
    files = list(iter_files())
    print(f"uploading {len(files)} files on parent {parent[:7]}…")
    tree = []
    for i, (rel, path) in enumerate(files, 1):
        raw = path.read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        blob = gh_api(
            "POST",
            f"repos/{REPO}/git/blobs",
            {"content": b64, "encoding": "base64"},
        )
        tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        if i % 5 == 0 or i == len(files):
            print(f"  [{i}/{len(files)}] {rel}")

    tree_obj = gh_api(
        "POST",
        f"repos/{REPO}/git/trees",
        {"tree": tree},
    )
    commit = gh_api(
        "POST",
        f"repos/{REPO}/git/commits",
        {
            "message": "Deploy: shengxue invitation H5 + RSVP",
            "tree": tree_obj["sha"],
            "parents": [parent],
        },
    )
    gh_api(
        "PATCH",
        f"repos/{REPO}/git/refs/heads/{BRANCH}",
        {"sha": commit["sha"], "force": True},
    )
    print("done:", f"https://github.com/{REPO}/tree/{BRANCH}")
    print("commit:", commit["sha"])


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("ERROR:", e, file=sys.stderr)
        sys.exit(1)
