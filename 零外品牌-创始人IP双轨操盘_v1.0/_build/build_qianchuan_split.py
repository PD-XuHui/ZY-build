# -*- coding: utf-8 -*-
"""Split the mixed 2026-12-23 Qianchuan snapshot into founder-only, official-account DB and reference data.

The capture was read-only from the logged-in Qianchuan UI. This script does not touch the ads UI.
User confirmation (2026-12-23): 零外DD is the founder's own account.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
BASE = HERE / "数据附件" / "千川_20261223"
FOUNDER = BASE / "创始人账号_零外DD"
OFFICIAL = BASE / "官方号_独立数据库"
REF = BASE / "全账户参考_非IP考核"
MIXED = REF / "全账户_含官方号_原始读数_20261223.json"

old = json.loads(MIXED.read_text(encoding="utf-8"))

# 1) Founder-only summary: do not carry account-wide / official-account figures into it.
founder_summary = {
    "scope": "founder_only",
    "owner_confirmation": "用户于2026-12-23确认：零外DD是创始人本人的账号。",
    "account": old["account"],
    "source": old["source"],
    "captured_at": old["captured_at"],
    "read_only": True,
    "date_range": old["date_range"],
    "note": "本摘要仅包含零外DD直播计划（ID 1883995880078411）的数据。官方号、全账户数据已独立归档，不纳入本文件考核口径。",
    "zero_wai_dd_plan": old["zero_wai_dd_plan"],
    "platform_notice": old["platform_notice"],
    "compliance_flags": old["compliance_flags"],
    "official_account_note": "官方号数据见 ../官方号_独立数据库/；全账户数据见 ../全账户参考_非IP考核/。两者均不参与创始人IP考核。",
}

# 1h net was too early. The raw 30-day daily file also has settled windows; aggregate them here.
daily_path = FOUNDER / "零外DD直播计划_30天日数据_20261124-20261223.csv"
with daily_path.open(encoding="utf-8-sig") as f:
    daily_rows = list(csv.DictReader(f))


def _n(s: str) -> float:
    return float((s or "0").replace(",", "").replace("%", "").strip() or 0)


spend = sum(_n(r["整体消耗(元)"]) for r in daily_rows)
gmv = sum(_n(r["整体成交金额(元)"]) for r in daily_rows)
orders = sum(_n(r["整体成交订单数"]) for r in daily_rows)
net1h = sum(_n(r["1小时净成交金额(元)"]) for r in daily_rows)
net1h_orders = sum(_n(r["1小时净成交订单数"]) for r in daily_rows)
settled7d = sum(_n(r["7日结算金额(元)"]) for r in daily_rows)
settled7d_orders = sum(_n(r["7日结算订单数"]) for r in daily_rows)


def _settled_block(threshold: int | None) -> dict:
    rs = [r for r in daily_rows if threshold is None or _n(r["整体消耗(元)"]) >= threshold]
    s = sum(_n(r["整体消耗(元)"]) for r in rs)
    g = sum(_n(r["整体成交金额(元)"]) for r in rs)
    o = sum(_n(r["整体成交订单数"]) for r in rs)
    p7 = sum(_n(r["7日结算金额(元)"]) for r in rs)
    return {
        "days": len(rs) if threshold is not None else None,
        "整体支付ROI": round(g / s, 2) if s else 0,
        "7日结算ROI": round(p7 / s, 2) if s else 0,
        "整体消耗_元": round(s, 2), "整体成交金额_元": round(g, 2),
        "整体成交订单数": int(o), "7日结算金额_元": round(p7, 2),
    }


founder_summary["settlement_summary"] = {
    "note": "原始30天日数据中的7日/14日/30日/90日结算字段在本快照同值；以7日结算为主口径。1小时净成交不是终局。",
    "整体支付": {"消耗_元": round(spend, 2), "成交金额_元": round(gmv, 2), "订单数": int(orders), "ROI": round(gmv / spend, 2)},
    "1小时净成交": {"金额_元": round(net1h, 2), "订单数": int(net1h_orders), "ROI": round(net1h / spend, 2)},
    "7日结算": {
        "金额_元": round(settled7d, 2), "订单数": int(settled7d_orders),
        "ROI": round(settled7d / spend, 2),
        "GMV结算率": round(settled7d / gmv * 100, 2),
        "订单结算率": round(settled7d_orders / orders * 100, 2),
        "结算订单成本_元": round(spend / settled7d_orders, 2),
    },
    "口径差": {"整体GMV与7日结算差_元": round(gmv - settled7d, 2), "1h净成交与7日结算差_元": round(net1h - settled7d, 2)},
    "日耗_ge_50": _settled_block(50),
    "日耗_ge_100": _settled_block(100),
}
(FOUNDER / "零外DD_创始人账号_数据摘要.json").write_text(
    json.dumps(founder_summary, ensure_ascii=False, indent=2), encoding="utf-8"
)

# 2) Official account: an independent, small SQLite database (and a human-readable CSV export).
db_path = OFFICIAL / "零外品牌官方号_千川_独立数据库_20261223.sqlite"
if db_path.exists():
    db_path.unlink()

con = sqlite3.connect(db_path)
cur = con.cursor()
cur.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
meta = {
    "scope": "official_account_only",
    "account_name": "零外品牌官方账号",
    "source": "巨量千川后台只读界面（ego 已登录会话）",
    "captured_at": "2026-12-23 00:38–00:47 +08:00",
    "date_range": "2026-11-24 至 2026-12-23",
    "note": "独立归档，不参与创始人IP考核。当前仅有30天汇总：推直播间计划1行 + 推商品汇总1行；暂无逐日/素材明细。",
    "separation": "官方号数据以本独立SQLite文件单独存储；创始人账号零外DD见 ../创始人账号_零外DD/",
}
cur.executemany("INSERT INTO meta(key,value) VALUES(?,?)", meta.items())

cur.execute(
    """CREATE TABLE official_live_plan_30d (
    account_name TEXT, plan_status TEXT, status_note TEXT, daily_budget_yuan REAL, net1h_roi_target REAL,
    refund_window TEXT, spend_30d REAL, gmv_30d REAL, orders_30d INTEGER, roi_30d REAL,
    cost_per_order_30d REAL, user_paid_30d REAL, net1h_roi REAL, net1h_gmv REAL,
    net1h_orders INTEGER, net1h_cost_per_order REAL, net1h_user_paid REAL,
    net1h_settlement_rate REAL, refund1h_rate REAL, source TEXT)"""
)
cur.execute(
    "INSERT INTO official_live_plan_30d VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
    (
        "零外品牌官方账号", "已暂停", "手动暂停", 80000, 3.59, "1小时净成交",
        3909.41, 1765.70, 43, 0.45, 90.92, 1284.69, 0.39, 1536.20, 38, 102.88,
        1138.48, 0.87, 0.13, "全域投放→推直播间计划列表，日期2026-11-24~2026-12-23",
    ),
)

cur.execute(
    """CREATE TABLE official_product_30d (
    account_name TEXT, channel TEXT, spend_30d REAL, orders_30d INTEGER, gmv_30d REAL,
    roi_30d REAL, cost_per_order_30d REAL, source TEXT, note TEXT)"""
)
cur.execute(
    "INSERT INTO official_product_30d VALUES (?,?,?,?,?,?,?,?,?)",
    (
        "零外品牌官方账号", "推商品", 3900.36, 158, 5859.70, 1.50, 24.69,
        "全域投放→推商品汇总，日期2026-11-24~2026-12-23",
        "页面显示投放抖音号为零外品牌官方账号；未取得逐日/计划明细和1小时净成交拆分",
    ),
)
con.commit()
con.close()

with (OFFICIAL / "官方号_30天已知数据.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "数据块", "账号/抖音号", "投放状态", "日预算(元)", "目标ROI", "30天消耗(元)", "30天成交金额(元)",
        "30天订单数", "整体ROI", "成交订单成本(元)", "30天1小时净成交ROI", "30天1小时净成交金额(元)",
        "30天1小时净成交订单数", "30天1小时退款率", "说明",
    ])
    w.writerow(["推直播间", "零外品牌官方账号", "已暂停·手动暂停", 80000, 3.59, 3909.41, 1765.70, 43, 0.45, 90.92, 0.39, 1536.20, 38, "13.00%", "独立归档，不参与创始人IP考核"])
    w.writerow(["推商品", "零外品牌官方账号", "未记录", "", "", 3900.36, 5859.70, 158, 1.50, 24.69, "", "", "", "", "页面显示投放抖音号为零外品牌官方账号；无逐日明细"])

print("founder summary:", FOUNDER / "零外DD_创始人账号_数据摘要.json")
print("official db:", db_path)
