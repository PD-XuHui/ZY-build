# -*- coding: utf-8 -*-
"""周四晚新增素材快照 / 人群画像 / 直播场次 → SQLite（幂等，不覆盖旧快照）。

示例：
  python scripts/ingest_weekly.py --snapshot-id 20261231-0020 \
    --collected-at "2026-12-31 00:20" --window-start "2026-12-01 00:00:00" \
    --window-end "2026-12-30 23:59:59" \
    --material-csv inbox/2026-12-31/素材跑量_30天_20261231.csv \
    --audience-csv inbox/2026-12-31/素材人群画像_30天_20261231.csv \
    --review-json inbox/2026-12-31/review_data.json \
    --live-csv inbox/2026-12-31/直播场次_近30天_20261231.csv

只读 / 写 SQLite，不触碰千川后台。
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import connect, init_schema, seed_accounts, upsert_batch, sha256_file, parse_num


def gf(x):
    v = parse_num(x)
    return None if v is None else float(v)


def gi(x):
    v = parse_num(x)
    return None if v is None else int(round(v))


def read_rows(path):
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def upsert(conn, table, data, pk_cols):
    cols = list(data.keys())
    placeholders = ",".join("?" for _ in cols)
    updates = ",".join(f"{c}=excluded.{c}" for c in cols if c not in pk_cols)
    sql = (f"INSERT INTO {table} ({','.join(cols)}) VALUES ({placeholders}) "
           f"ON CONFLICT({','.join(pk_cols)}) DO UPDATE SET {updates}")
    conn.execute(sql, [data[c] for c in cols])


def need(rows, cols, label):
    if not rows:
        raise SystemExit(f"{label}: 0 rows")
    missing = [c for c in cols if c not in rows[0]]
    if missing:
        raise SystemExit(f"{label}: missing columns -> {missing}")
    print(f"{label}: {len(rows)} rows, columns ok")


def ingest_material(conn, args):
    rows = read_rows(Path(args.material_csv))
    need(rows, ["序号", "素材ID", "标题", "组别", "判定", "建议处置", "依据",
                "消耗(元)", "展现次数", "点击次数", "点击率(%)", "3秒播放率(%)",
                "成交订单数", "成交金额(元)", "整体ROI", "1小时净成交ROI",
                "转化率_订单÷点击(%)", "订单成本(元)", "点击单价(元)", "千次展现成本(元)"], "material csv")
    review = {}
    if args.review_json and Path(args.review_json).exists():
        j = json.loads(Path(args.review_json).read_text(encoding="utf-8"))
        review = {str(m.get("id")): m for m in j.get("materials", [])}

    upsert_batch(conn, args.snapshot_id, "qianchuan_material", args.collected_at,
                 args.window_start, args.window_end,
                 args.scope or "零外DD 创始人账号；不含官方号",
                 args.material_csv, len(rows), sha256_file(Path(args.material_csv)),
                 args.note or "周四入库")

    for r in rows:
        mid = r["素材ID"].strip()
        upsert(conn, "materials", {
            "material_id": mid, "seq_no": gi(r["序号"]),
            "title": r["标题"].strip(), "group_label": r["组别"].strip(),
            "status": "active", "compliance_status": "unknown",
        }, ["material_id"])
        upsert(conn, "material_snapshots", {
            "snapshot_id": args.snapshot_id, "material_id": mid, "batch_id": args.snapshot_id,
            "spend": gf(r["消耗(元)"]), "impressions": gi(r["展现次数"]), "clicks": gi(r["点击次数"]),
            "ctr_pct": gf(r["点击率(%)"]), "s3_pct": gf(r["3秒播放率(%)"]),
            "orders": gi(r["成交订单数"]), "gmv": gf(r["成交金额(元)"]),
            "roi_overall": gf(r["整体ROI"]), "roi_1h": gf(r["1小时净成交ROI"]),
            "cvr_pct": gf(r["转化率_订单÷点击(%)"]), "cost_per_order": gf(r["订单成本(元)"]),
            "cpc": gf(r["点击单价(元)"]), "cpm": gf(r["千次展现成本(元)"]),
        }, ["snapshot_id", "material_id"])
        m = review.get(mid, {})
        upsert(conn, "material_verdicts", {
            "snapshot_id": args.snapshot_id, "material_id": mid,
            "verdict": r["判定"].strip(), "disposition": r["建议处置"].strip(),
            "reason": r["依据"].strip(),
            "match_judgment": (r.get("画像匹配判断") or "").strip() or None,
            "match_note": m.get("match_note"),
            "audience_coverage_pct": gf(r.get("画像覆盖率(%)")),
            "age_31_50_pct": gf(r.get("31-50岁曝光占比(%)")),
            "female_pct": gf(r.get("女性曝光占比(%)")),
            "reviewed_at": args.collected_at,
        }, ["snapshot_id", "material_id"])

    print("snapshot inserted:", args.snapshot_id, "| verdicts:", len(rows))


def ingest_audience(conn, args):
    if not args.audience_csv:
        print("audience: skipped")
        return
    rows = read_rows(Path(args.audience_csv))
    need(rows, ["素材ID", "维度", "分类", "曝光(平台可识别口径)", "点击", "成交金额(元)"], "audience csv")
    for r in rows:
        upsert(conn, "material_audience", {
            "snapshot_id": args.snapshot_id, "material_id": r["素材ID"].strip(),
            "dimension": r["维度"].strip(), "category": r["分类"].strip(),
            "exposure": gi(r["曝光(平台可识别口径)"]), "clicks": gi(r["点击"]),
            "gmv": gf(r["成交金额(元)"]),
        }, ["snapshot_id", "material_id", "dimension", "category"])
    print("audience rows:", len(rows))


LIVE_COLS = [
    ("session_date", "日期", str),
    ("duration_min", "时长(分钟)", int),
    ("exposure_people", "直播间曝光人数", int), ("exposure_times", "直播间曝光次数", int),
    ("watch_people", "直播间观看人数", int), ("watch_times", "直播间观看次数", int),
    ("entry_rate_people_pct", "进房率%(人数)", float),
    ("exposure_watch_rate_times_pct", "曝光-观看率%(次数)", float),
    ("peak_online", "最高在线人数", int), ("avg_online", "平均在线人数", float),
    ("avg_stay_min", "人均观看时长(分钟)", float), ("comments", "评论次数", int),
    ("interaction_rate_pct", "观看-互动率%(人数)", float), ("new_fans", "新增粉丝数", int),
    ("follow_rate_pct", "观看-关注率%(人数)", float),
    ("paid_exposure_times", "付费流量渠道曝光次数", int),
    ("paid_exposure_share_pct", "付费曝光占比%", float),
    ("product_exposure_people", "商品曝光人数", int),
    ("product_click_people", "商品点击人数", int),
    ("product_ctr_people_pct", "商品曝光-点击率%(人数)", float),
    ("watch_to_order_rate_people_pct", "观看-成交率%(人数)", float),
    ("buyers", "直播间成交人数", int), ("orders", "直播间成交订单数", int),
    ("gmv", "直播间成交金额(元)", float), ("user_pay", "直播间用户支付金额(元)", float),
    ("ad_spend", "投放消耗(店铺被投,元)", float),
    ("gpm", "千次观看用户支付金额(元)", float),
    ("refund_amount", "退款金额(元)", float), ("net_gmv", "净成交金额(元)", float),
    ("refund_rate_1h", "1小时退款率", float), ("first_order_rate_pct", "首购率%", float),
]


def ingest_live(conn, args):
    if not args.live_csv:
        print("live: skipped")
        return
    rows = read_rows(Path(args.live_csv))
    need(rows, ["日期", "开播-结束", "直播间曝光人数", "直播间观看人数", "进房率%(人数)", "人均观看时长(分钟)"], "live csv")
    batch_id = "live-" + args.snapshot_id
    upsert_batch(conn, batch_id, "compass_live", args.collected_at,
                 None, None, "零外DD 创始人账号", args.live_csv, len(rows),
                 sha256_file(Path(args.live_csv)), "weekly live data")
    n = 0
    for r in rows:
        date = r["日期"].strip()
        period = r["开播-结束"].strip()
        start, _, end = period.partition("-")
        data = {
            "session_id": "DD-" + date.replace("-", "") + "-" + start.replace(":", ""),
            "account_id": "zeroout_dd", "session_date": date,
            "start_time": start.strip(), "end_time": end.strip() or None,
            "source_batch_id": batch_id,
        }
        for key, col, typ in LIVE_COLS:
            v = gf(r[col]) if typ is float else (gi(r[col]) if typ is int else r[col].strip())
            data[key] = v
        upsert(conn, "live_sessions", data, ["session_id"])
        n += 1
    print("live sessions upserted:", n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot-id", required=True)
    ap.add_argument("--collected-at", default=datetime.now().strftime("%Y-%m-%d %H:%M"))
    ap.add_argument("--window-start", required=True)
    ap.add_argument("--window-end", required=True)
    ap.add_argument("--material-csv", required=True)
    ap.add_argument("--audience-csv", default="")
    ap.add_argument("--review-json", default="")
    ap.add_argument("--live-csv", default="")
    ap.add_argument("--scope", default="零外DD 创始人账号；不含官方号")
    ap.add_argument("--note", default="周四晚入库")
    args = ap.parse_args()

    # 必须先有旧 snapshot 才允许追加，避免把第一次初始化混进来
    conn = connect()
    init_schema(conn)
    seed_accounts(conn)
    if args.snapshot_id[:8] <= "20261224":
        print("WARNING: snapshot id looks like old; use a new id (e.g. 20261231-0020)")
    ingest_material(conn, args)
    ingest_audience(conn, args)
    ingest_live(conn, args)
    conn.commit()
    conn.close()
    print("done. Next: python scripts/validate.py ; python scripts/weekly_report.py --date YYYY-MM-DD")


if __name__ == "__main__":
    main()
