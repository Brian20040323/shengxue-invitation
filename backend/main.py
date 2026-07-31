"""升学宴电子邀请函 RSVP 后端（同域托管前端 dist）"""
from __future__ import annotations

import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.base import BaseHTTPMiddleware

from github_persist import enabled as gh_enabled
from github_persist import load_rsvps as gh_load
from github_persist import save_rsvps as gh_save

DB_PATH = Path(__file__).resolve().parent / "rsvp.db"
FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
ADMIN_TOKEN = os.environ.get("INVITE_ADMIN_TOKEN", "peng2026")
TZ_CN = timezone(timedelta(hours=8))

OG_TITLE = "升学宴邀请函"
OG_DESC = "彭豪桢 · 2026北舞校考专业全国第一 · 八月九日 · 东直门蜂巢剧场 · 诚邀莅临"
# 中文路径嵌入链接（IRI）；HTTP 层会百分号编码，服务端 unquote 后仍可打开
INVITE_PATH = "/升学宴邀请函"
ADMIN_PATH = "/后台管理系统"
INVITE_LABEL = "升学宴邀请函"
ADMIN_LABEL = "后台管理系统"
INVITE_ALIASES = ("/", "/invite", "/升学宴邀请函")
ADMIN_ALIASES = ("/admin", "/admin.html", "/后台管理", "/后台管理系统")

app = FastAPI(title="升学宴 RSVP API", version="1.2.0")
app.add_middleware(GZipMiddleware, minimum_size=500)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CacheStaticMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        path = request.url.path
        if path.startswith(("/assets/", "/images/")):
            response.headers["Cache-Control"] = "public, max-age=604800, immutable"
        elif path in INVITE_ALIASES + ADMIN_ALIASES or path.endswith(".html"):
            response.headers["Cache-Control"] = "no-cache"
        return response


app.add_middleware(CacheStaticMiddleware)


class RsvpCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    guests: int = Field(default=1, ge=1)


class RsvpAdminCreate(RsvpCreate):
    token: str = Field(min_length=1)


def require_token(token: str) -> None:
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="invalid token")


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS rsvps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT DEFAULT '',
                guests INTEGER DEFAULT 1,
                message TEXT DEFAULT '',
                attending INTEGER DEFAULT 1,
                created_at TEXT NOT NULL
            )
            """
        )


def now_cn() -> str:
    return datetime.now(TZ_CN).isoformat()


def row_public(r: sqlite3.Row) -> dict:
    return {
        "id": r["id"],
        "name": r["name"],
        "guests": r["guests"],
        "created_at": r["created_at"],
    }


def dump_rsvps() -> list[dict]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, name, guests, created_at FROM rsvps ORDER BY id ASC"
        ).fetchall()
    return [row_public(r) for r in rows]


def restore_from_github() -> None:
    """Free Render disk is ephemeral — pull durable copy from GitHub when configured."""
    if not gh_enabled():
        return
    try:
        items, _sha = gh_load()
    except Exception as exc:  # noqa: BLE001 — startup must not crash
        print(f"[rsvp] github load skipped: {exc}")
        return
    with get_db() as conn:
        conn.execute("DELETE FROM rsvps")
        max_id = 0
        for item in items:
            iid = int(item["id"])
            max_id = max(max_id, iid)
            conn.execute(
                """
                INSERT INTO rsvps (id, name, phone, guests, message, attending, created_at)
                VALUES (?, ?, '', ?, '', 1, ?)
                """,
                (
                    iid,
                    str(item["name"]),
                    int(item.get("guests") or 1),
                    str(item.get("created_at") or now_cn()),
                ),
            )
        seq = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='sqlite_sequence'"
        ).fetchone()
        if seq:
            conn.execute("DELETE FROM sqlite_sequence WHERE name='rsvps'")
            if max_id:
                conn.execute(
                    "INSERT INTO sqlite_sequence(name, seq) VALUES('rsvps', ?)",
                    (max_id,),
                )
    print(f"[rsvp] restored {len(items)} rows from GitHub")


def sync_to_github() -> None:
    if not gh_enabled():
        return
    items = dump_rsvps()
    try:
        _cur, sha = gh_load()
        gh_save(items, sha)
    except Exception as exc:  # noqa: BLE001
        print(f"[rsvp] github sync failed: {exc}")


def public_base(request: Request) -> str:
    """优先使用反代/隧道传入的外网主机，保证分享卡片图用绝对地址。"""
    proto = request.headers.get("x-forwarded-proto") or request.url.scheme
    host = request.headers.get("x-forwarded-host") or request.headers.get("host")
    if not host:
        host = request.url.netloc
    return f"{proto}://{host}".rstrip("/")


def render_index_html(request: Request) -> str:
    path = FRONTEND_DIST / "index.html"
    html = path.read_text(encoding="utf-8")
    base = public_base(request)
    image = f"{base}/images/share-card.png"
    page = f"{base}{INVITE_PATH}"
    og_block = f"""
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{page}" />
    <meta property="og:title" content="{OG_TITLE}" />
    <meta property="og:description" content="{OG_DESC}" />
    <meta property="og:image" content="{image}" />
    <meta property="og:image:width" content="1080" />
    <meta property="og:image:height" content="1080" />
    <meta property="og:site_name" content="升学宴邀请函" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{OG_TITLE}" />
    <meta name="twitter:description" content="{OG_DESC}" />
    <meta name="twitter:image" content="{image}" />
    <meta itemprop="name" content="{OG_TITLE}" />
    <meta itemprop="description" content="{OG_DESC}" />
    <meta itemprop="image" content="{image}" />
"""
    # 去掉构建产物里相对路径的 og/twitter，换成绝对地址
    html = re.sub(
        r"\s*<!-- 链接分享卡片[\s\S]*?<meta name=\"twitter:image\"[^>]*>\s*",
        "\n",
        html,
        count=1,
    )
    html = re.sub(
        r"(<meta property=\"og:[^\"]+\"[^>]*>\s*)+",
        "",
        html,
    )
    html = re.sub(
        r"(<meta name=\"twitter:[^\"]+\"[^>]*>\s*)+",
        "",
        html,
    )
    if "<head>" in html:
        html = html.replace("<head>", f"<head>\n{og_block}", 1)
    else:
        html = og_block + html
    return html


@app.on_event("startup")
def startup():
    init_db()
    restore_from_github()


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "frontend": FRONTEND_DIST.exists(),
        "persist": "github" if gh_enabled() else "ephemeral",
    }


@app.post("/api/rsvp")
def create_rsvp(body: RsvpCreate):
    guests = max(1, int(body.guests))
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO rsvps (name, phone, guests, message, attending, created_at)
            VALUES (?, '', ?, '', 1, ?)
            """,
            (body.name.strip(), guests, now_cn()),
        )
        new_id = cur.lastrowid
    sync_to_github()
    return {"ok": True, "id": new_id}


@app.post("/api/rsvp/admin")
def admin_create_rsvp(body: RsvpAdminCreate):
    require_token(body.token)
    guests = max(1, int(body.guests))
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO rsvps (name, phone, guests, message, attending, created_at)
            VALUES (?, '', ?, '', 1, ?)
            """,
            (body.name.strip(), guests, now_cn()),
        )
        new_id = cur.lastrowid
    sync_to_github()
    return {"ok": True, "id": new_id}


@app.delete("/api/rsvp/{rsvp_id}")
def delete_rsvp(rsvp_id: int, token: str = Query(default="")):
    require_token(token)
    with get_db() as conn:
        cur = conn.execute("DELETE FROM rsvps WHERE id = ?", (rsvp_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="not found")
    sync_to_github()
    return {"ok": True}


@app.get("/api/rsvp/stats")
def rsvp_stats(token: str = ""):
    require_token(token)
    with get_db() as conn:
        rows = conn.execute("SELECT guests FROM rsvps").fetchall()
    return {
        "total_replies": len(rows),
        "expected_guests": sum(r["guests"] for r in rows),
    }


@app.get("/api/rsvp/list")
def rsvp_list(token: str = ""):
    require_token(token)
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, name, guests, created_at FROM rsvps ORDER BY id DESC"
        ).fetchall()
    return [row_public(r) for r in rows]


# ── 同域托管前端 ──
if FRONTEND_DIST.is_dir():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    images_dir = FRONTEND_DIST / "images"
    if images_dir.is_dir():
        app.mount("/images", StaticFiles(directory=images_dir), name="images")

    @app.get("/")
    @app.get("/invite")
    @app.get("/升学宴邀请函")
    def index(request: Request):
        return HTMLResponse(render_index_html(request))

    @app.get("/admin")
    @app.get("/admin.html")
    @app.get("/后台管理")
    @app.get("/后台管理系统")
    def admin_page():
        path = FRONTEND_DIST / "admin.html"
        if not path.exists():
            raise HTTPException(status_code=404, detail="admin.html missing")
        return FileResponse(path)

    @app.get("/favicon.ico")
    def favicon():
        return Response(status_code=204)

    @app.get("/{full_path:path}")
    def spa_fallback(full_path: str, request: Request):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="not found")
        from urllib.parse import unquote

        decoded = unquote(full_path).rstrip("/")
        if decoded in ("升学宴邀请函", "invite"):
            return HTMLResponse(render_index_html(request))
        if decoded in ("后台管理", "后台管理系统", "admin"):
            path = FRONTEND_DIST / "admin.html"
            if path.exists():
                return FileResponse(path)
        candidate = FRONTEND_DIST / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return HTMLResponse(render_index_html(request))
