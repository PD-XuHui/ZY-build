# -*- coding: utf-8 -*-
"""零外数据中台 · 公共函数（只用标准库）。"""
from __future__ import annotations

import hashlib
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
DB_PATH = ROOT / "数据" / "zeroout_ops.sqlite"
SCHEMA_PATH = ROOT / "schema.sql"


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.execute("INSERT OR REPLACE INTO meta(key, value) VALUES ('schema_version', '0.1')")
    conn.commit()


def parse_num(value):
    """从 '12.3%' / '1,234' / '-' / '' 得到 float 或 None。"""
    if value is None:
        return None
    s = str(value).strip().replace(",", "").replace("%", "").replace("¥", "").replace("￥", "")
    if s in ("", "-", "--", "—", "None", "无数据"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def upsert_batch(conn, batch_id, source, collected_at, window_start=None, window_end=None,
                 scope=None, file_path=None, row_count=None, checksum=None, note=None):
    conn.execute(
        """INSERT INTO ingest_batches(batch_id, source, collected_at, window_start, window_end,
                                       scope, file_path, row_count, checksum, note)
           VALUES (?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(batch_id) DO UPDATE SET
             collected_at=excluded.collected_at, window_start=excluded.window_start,
             window_end=excluded.window_end, scope=excluded.scope, file_path=excluded.file_path,
             row_count=excluded.row_count, checksum=excluded.checksum, note=excluded.note""",
        (batch_id, source, collected_at, window_start, window_end, scope,
         str(file_path) if file_path else None, row_count, checksum, note),
    )


def seed_accounts(conn):
    conn.execute(
        """INSERT OR IGNORE INTO accounts(account_id, platform, display_name, handle, role, is_ip_eval, note)
           VALUES ('zeroout_dd','douyin','零外DD','dtx951101','创始人本人账号',1,
                   '只用于创始人IP考核；官方号不混算')"""
    )
    conn.execute(
        """INSERT OR IGNORE INTO accounts(account_id, platform, display_name, handle, role, is_ip_eval, note)
           VALUES ('zeroout_official','douyin','零外品牌官方账号','22628945481','官方号',0,
                   '另库存放；不进入创始人IP考核与周报')"""
    )
    conn.commit()


def table_counts(conn):
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    out = {}
    for r in rows:
        out[r["name"]] = conn.execute(f'SELECT COUNT(*) AS n FROM "{r["name"]}"').fetchone()["n"]
    return out


def clean(s):
    return re.sub(r"\s+", " ", (s or "").strip())
