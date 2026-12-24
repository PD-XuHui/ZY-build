# -*- coding: utf-8 -*-
"""零外数据中台 · 入库后校验（有 FAIL 则 exit 1）。"""
from __future__ import annotations

import csv
import io
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import REPO, DB_PATH

CHECKS = []


def check(name, actual, expected):
    ok = (abs(actual - expected) < 0.011) if isinstance(expected, float) else (actual == expected)
    CHECKS.append((ok, name, actual, expected))
    print(("PASS " if ok else "FAIL ") + f"{name}: {actual!r} (expect {expected!r})")


def read_rows(path):
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    q = lambda sql, p=(): conn.execute(sql, p).fetchone()

    check("sqlite integrity", q("PRAGMA integrity_check")[0], "ok")
    check("sqlite foreign_key violations", len(conn.execute("PRAGMA foreign_key_check").fetchall()), 0)

    # 快照
    new = q("""SELECT COUNT(*) n, ROUND(SUM(spend),2) sp, SUM(impressions) imp, SUM(clicks) clk,
                      SUM(orders) od, ROUND(SUM(gmv),2) gm, ROUND(SUM(gmv)/SUM(spend),2) roi
               FROM material_snapshots WHERE snapshot_id='20261224-0020'""")
    check("new snapshot materials", new["n"], 15)
    check("new snapshot spend", new["sp"], 568.63)
    check("new snapshot impressions", new["imp"], 3955)
    check("new snapshot clicks", new["clk"], 499)
    check("new snapshot orders", new["od"], 7)
    check("new snapshot gmv", new["gm"], 329.30)
    check("new snapshot ROI", new["roi"], 0.58)

    old = q("""SELECT COUNT(*) n, ROUND(SUM(spend),2) sp, SUM(orders) od, ROUND(SUM(gmv),2) gm
               FROM material_snapshots WHERE snapshot_id='20261223-0038'""")
    check("old snapshot materials", old["n"], 15)
    check("old snapshot spend", old["sp"], 409.34)
    check("old snapshot orders", old["od"], 5)
    check("old snapshot gmv", old["gm"], 229.50)

    # 与 CSV 原始合计对账（不依赖硬编码）
    rows = read_rows(REPO / "零外品牌-素材五维与10条脚本_v0.1" / "数据" / "素材跑量_30天_20261224.csv")
    check("csv new spend sum", round(sum(float(r["消耗(元)"]) for r in rows), 2), 568.63)
    check("csv new order sum", sum(int(r["成交订单数"]) for r in rows), 7)
    check("csv new gmv sum", round(sum(float(r["成交金额(元)"]) for r in rows), 2), 329.30)

    # 判定
    vd = {r["verdict"]: r["n"] for r in conn.execute(
        "SELECT verdict, COUNT(*) n FROM material_verdicts WHERE snapshot_id='20261224-0020' GROUP BY verdict")}
    check("verdict total", sum(vd.values()), 15)
    check("verdict 不合格", vd.get("不合格", 0), 10)
    check("verdict 观察", vd.get("观察", 0), 2)
    check("verdict 样本不足", vd.get("样本不足", 0), 3)
    check("verdict 可放量合格", vd.get("可放量合格", 0), 0)

    # 人群画像
    aud = q("SELECT COUNT(*) n, COUNT(DISTINCT material_id) m FROM material_audience WHERE snapshot_id='20261224-0020'")
    check("audience rows", aud["n"], 1217)
    check("audience materials", aud["m"], 15)
    audrows = read_rows(REPO / "零外品牌-素材五维与10条脚本_v0.1" / "数据" / "素材人群画像_30天_20261224.csv")
    check("audience csv rows", len(audrows), 1217)

    # 直播
    live = q("""SELECT COUNT(*) n, SUM(exposure_people) ep, SUM(watch_people) wp,
                       SUM(buyers) b, SUM(orders) o, ROUND(SUM(gmv),2) gm,
                       ROUND(SUM(ad_spend),2) sp, ROUND(SUM(refund_amount),2) rf
                FROM live_sessions""")
    check("live sessions", live["n"], 11)
    check("live exposure people", live["ep"], 10136)
    check("live watch people", live["wp"], 1727)
    check("live buyers", live["b"], 30)
    check("live orders", live["o"], 31)
    check("live gmv", live["gm"], 1142.40)
    check("live ad spend", live["sp"], 723.85)
    check("live refund", live["rf"], 159.60)

    # 内容
    check("content topics", q("SELECT COUNT(*) n FROM content_topics")["n"], 21)
    check("content scripts", q("SELECT COUNT(*) n FROM content_scripts")["n"], 14)
    check("latest view count", q("SELECT COUNT(*) n FROM v_latest_material_snapshot")["n"], 15)

    failed = [c for c in CHECKS if not c[0]]
    print(f"\n{len(CHECKS) - len(failed)}/{len(CHECKS)} passed")
    if failed:
        print("FAILED:")
        for _, name, actual, expected in failed:
            print(" ", name, actual, expected)
        sys.exit(1)
    conn.close()


if __name__ == "__main__":
    main()
