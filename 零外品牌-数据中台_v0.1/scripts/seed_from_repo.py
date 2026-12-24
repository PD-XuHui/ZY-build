# -*- coding: utf-8 -*-
"""把仓库已有的历史数据灌入零外数据中台。

数据源（全部已存在于仓库，只读）：
  1) 2026-12-24 00:20 新素材快照：15 条素材 + 1,217 行人群画像 + 判定
  2) 2026-12-23 00:38 旧素材快照：15 条（用于算 delta）
  3) 罗盘直播场次：11 场（11-23 ～ 12-22）
  4) 内容体系：21 条母题、10 条新脚本
运行： python scripts/seed_from_repo.py
可重复运行（幂等）；旧数据不改，新快照用新 snapshot_id 追加。
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import REPO, connect, init_schema, seed_accounts, upsert_batch, sha256_file, parse_num

SNAP_OLD = "20261223-0038"
SNAP_NEW = "20261224-0020"
LIVE_BATCH = "compass_live-20261223"

NEW_MAT = REPO / "零外品牌-素材五维与10条脚本_v0.1" / "数据" / "素材跑量_30天_20261224.csv"
NEW_AUD = REPO / "零外品牌-素材五维与10条脚本_v0.1" / "数据" / "素材人群画像_30天_20261224.csv"
REVIEW_JSON = REPO / "零外品牌-素材五维与10条脚本_v0.1" / "数据" / "review_data.json"
OLD_MAT = (REPO / "零外品牌-创始人IP双轨操盘_v1.0" / "数据附件" / "千川_20261223" /
           "创始人账号_零外DD" / "零外DD直播计划_视频素材15条.csv")
LIVE = REPO / "零外品牌-直播投放_v0.1" / "数据" / "直播场次_近30天_整理.csv"
TOPICS_MD = REPO / "零外品牌-DD素材内容体系_v0.1" / "02-母题库_v0.1.md"
SCRIPTS_MD = REPO / "零外品牌-素材五维与10条脚本_v0.1" / "10条素材脚本_拍摄版.md"


def read_rows(path):
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def gf(x):
    v = parse_num(x)
    return None if v is None else float(v)


def gi(x):
    v = parse_num(x)
    return None if v is None else int(round(v))


def upsert(conn, table, data, pk_cols):
    cols = list(data.keys())
    placeholders = ",".join("?" for _ in cols)
    updates = ",".join(f"{c}=excluded.{c}" for c in cols if c not in pk_cols)
    sql = (f"INSERT INTO {table} ({','.join(cols)}) VALUES ({placeholders}) "
           f"ON CONFLICT({','.join(pk_cols)}) DO UPDATE SET {updates}")
    conn.execute(sql, [data[c] for c in cols])


def seed_batches(conn):
    upsert_batch(conn, SNAP_OLD, "qianchuan_material", "2026-12-23 00:38",
                 "2026-11-24 00:00:00", "2026-12-23 00:38:00",
                 "零外DD 创始人账号；不含官方号；旧快照（12-23 00:38）",
                 OLD_MAT, 15, sha256_file(OLD_MAT),
                 "旧快照；补齐 12-23 全天后的数字以新快照为准")
    upsert_batch(conn, SNAP_NEW, "qianchuan_material", "2026-12-24 00:20",
                 "2026-11-24 00:00:00", "2026-12-23 23:59:59",
                 "零外DD 创始人账号；不含官方号；新快照 12-24 00:20–00:31",
                 NEW_MAT, 15, sha256_file(NEW_MAT),
                 "新快照：15 条素材 + 3 秒 / 人群画像 / 判定；补齐 12-23 全天")
    upsert_batch(conn, LIVE_BATCH, "compass_live", "2026-12-23",
                 "2026-11-23", "2026-12-22", "零外DD 创始人账号；11 场",
                 LIVE, 11, sha256_file(LIVE), "罗盘直播场次整理（11 场）")
    upsert_batch(conn, "repo_topics-v0.1", "repo_doc", "2026-12-23",
                 None, None, "内容体系 02 母题库 v0.1", TOPICS_MD, 21,
                 sha256_file(TOPICS_MD), "21 条母题（15 对标 + 6 事实延伸）")
    upsert_batch(conn, "repo_scripts-10-v0.1", "repo_doc", "2026-12-24",
                 None, None, "10 条新素材脚本 拍摄版", SCRIPTS_MD, 10,
                 sha256_file(SCRIPTS_MD), "R01–R10；S-05 另计")


def seed_topics(conn):
    text = TOPICS_MD.read_text(encoding="utf-8")
    n = 0
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue
        tid = cells[0].replace("*", "").strip()
        if not re.fullmatch(r"S-\d{2}", tid):
            continue
        upsert(conn, "content_topics", {
            "topic_id": tid,
            "title": cells[2].replace("**", "").strip(),
            "track": cells[1].replace("**", "").strip(),
            "evidence_summary": cells[3].replace("**", "").strip(),
            "status": cells[4].replace("**", "").strip(),
            "priority": cells[5].replace("**", "").strip(),
            "source": "02-母题库_v0.1.md",
        }, ["topic_id"])
        n += 1
    print(f"topics seeded: {n}")


def seed_scripts(conn):
    text = SCRIPTS_MD.read_text(encoding="utf-8")
    ms = list(re.finditer(r"^## (R\d{2}) · (S-\d{2}) · (.+)$", text, flags=re.M))
    n = 0
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        block = text[m.end():end]
        track_m = re.search(r"\*\*轨道\*\*：\s*([AB])", block)
        dur_m = re.search(r"时长\*\*：\s*([0-9]+(?:\s*[–\-—~]\s*[0-9]+)?\s*秒)", block)
        aud_m = re.search(r"\*\*对谁说话（本轮假设）\*\*：\s*(.+)", block)
        upsert(conn, "content_scripts", {
            "script_id": m.group(1),
            "topic_id": m.group(2),
            "track": track_m.group(1) if track_m else None,
            "title": m.group(3).strip(),
            "duration": (dur_m.group(1).strip() if dur_m else None),
            "audience_hypothesis": (aud_m.group(1).strip() if aud_m else None),
            "status": "草稿·待合规",
            "source_file": "10条素材脚本_拍摄版.md",
        }, ["script_id"])
        n += 1
    # S-05 的 2A+2B（单独文件，另计；不占 R01–R10）
    for sid, track in [("S-05-A-V1", "A"), ("S-05-A-V2", "A"),
                       ("S-05-B-V1", "B"), ("S-05-B-V2", "B")]:
        upsert(conn, "content_scripts", {
            "script_id": sid, "topic_id": "S-05", "track": track,
            "title": "没有自己的工厂，怎么负责？", "duration": None,
            "audience_hypothesis": None, "status": "已写脚本·待合规",
            "source_file": "05-脚本_S-05_没有自己的工厂_怎么负责_v0.1.md",
        }, ["script_id"])
    print(f"scripts seeded: {n} + 4 (S-05)")


def seed_materials(conn):
    # ---- old snapshot: 12-23 00:38；字段较少（没有 3 秒） ----
    n_old = 0
    for r in read_rows(OLD_MAT):
        mid = r["素材ID"].strip()
        created = (r.get("创建时间") or "").split("\n")[0].strip()
        upsert(conn, "materials", {
            "material_id": mid,
            "seq_no": gi(r.get("序号")),
            "title": r["标题"].strip(),
            "group_label": None,
            "first_seen_date": created or None,
            "status": "active",
            "compliance_status": "unknown",
            "note": "旧快照 12-23 00:38",
        }, ["material_id"])
        spend, impr, clk = gf(r["整体消耗(元)"]), gi(r["展现次数"]), gi(r["点击次数"])
        cpc = (spend / clk) if spend is not None and clk else None
        cpm = (spend / impr * 1000) if spend is not None and impr else None
        upsert(conn, "material_snapshots", {
            "snapshot_id": SNAP_OLD, "material_id": mid, "batch_id": SNAP_OLD,
            "spend": spend, "impressions": impr, "clicks": clk,
            "ctr_pct": gf(r["点击率"]), "s3_pct": None,
            "orders": gi(r["成交订单数"]), "gmv": gf(r["成交金额(元)"]),
            "roi_overall": gf(r["整体支付ROI"]), "roi_1h": gf(r["1小时净成交ROI"]),
            "cvr_pct": gf(r["转化率"]), "cost_per_order": gf(r["成交订单成本(元)"]),
            "cpc": cpc, "cpm": cpm,
        }, ["snapshot_id", "material_id"])
        n_old += 1
    print(f"old snapshot seeded: {n_old}")

    # ---- new snapshot: 12-24 00:20；完整 28 列 ----
    review = json.loads(REVIEW_JSON.read_text(encoding="utf-8"))
    match_note = {str(m["id"]): m.get("match_note", "") for m in review.get("materials", [])}
    n_new = 0
    for r in read_rows(NEW_MAT):
        mid = r["素材ID"].strip()
        upsert(conn, "materials", {
            "material_id": mid,
            "seq_no": gi(r["序号"]),
            "title": r["标题"].strip(),
            "group_label": r["组别"].strip(),
            "status": "active",
            "compliance_status": "unknown",
        }, ["material_id"])
        upsert(conn, "material_snapshots", {
            "snapshot_id": SNAP_NEW, "material_id": mid, "batch_id": SNAP_NEW,
            "spend": gf(r["消耗(元)"]), "impressions": gi(r["展现次数"]),
            "clicks": gi(r["点击次数"]), "ctr_pct": gf(r["点击率(%)"]),
            "s3_pct": gf(r["3秒播放率(%)"]), "orders": gi(r["成交订单数"]),
            "gmv": gf(r["成交金额(元)"]), "roi_overall": gf(r["整体ROI"]),
            "roi_1h": gf(r["1小时净成交ROI"]), "cvr_pct": gf(r["转化率_订单÷点击(%)"]),
            "cost_per_order": gf(r["订单成本(元)"]), "cpc": gf(r["点击单价(元)"]),
            "cpm": gf(r["千次展现成本(元)"]),
        }, ["snapshot_id", "material_id"])
        upsert(conn, "material_verdicts", {
            "snapshot_id": SNAP_NEW, "material_id": mid,
            "verdict": r["判定"].strip(), "disposition": r["建议处置"].strip(),
            "reason": r["依据"].strip(),
            "match_judgment": r["画像匹配判断"].strip(),
            "match_note": match_note.get(mid, ""),
            "audience_coverage_pct": gf(r["画像覆盖率(%)"]),
            "age_31_50_pct": gf(r["31-50岁曝光占比(%)"]),
            "female_pct": gf(r["女性曝光占比(%)"]),
            "reviewed_at": "2026-12-24 00:20",
        }, ["snapshot_id", "material_id"])
        n_new += 1
    print(f"new snapshot seeded: {n_new}; verdicts: {n_new}")


def seed_audience(conn):
    # 新快照的人群画像：1217 行
    n = 0
    for r in read_rows(NEW_AUD):
        upsert(conn, "material_audience", {
            "snapshot_id": SNAP_NEW,
            "material_id": r["素材ID"].strip(),
            "dimension": r["维度"].strip(),
            "category": r["分类"].strip(),
            "exposure": gi(r["曝光(平台可识别口径)"]),
            "clicks": gi(r["点击"]),
            "gmv": gf(r["成交金额(元)"]),
        }, ["snapshot_id", "material_id", "dimension", "category"])
        n += 1
    print(f"audience seeded: {n}")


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


def seed_live(conn):
    n = 0
    for r in read_rows(LIVE):
        date = r["日期"].strip()
        period = r["开播-结束"].strip()
        start, _, end = period.partition("-")
        data = {
            "session_id": "DD-" + date.replace("-", "") + "-" + start.replace(":", ""),
            "account_id": "zeroout_dd", "session_date": date,
            "start_time": start.strip(), "end_time": end.strip() or None,
            "source_batch_id": LIVE_BATCH,
        }
        for key, col, typ in LIVE_COLS:
            if col is None:
                continue
            v = gf(r[col]) if typ is float else (gi(r[col]) if typ is int else r[col].strip())
            data[key] = v
        upsert(conn, "live_sessions", data, ["session_id"])
        n += 1
    print(f"live sessions seeded: {n}")


def seed_gaps(conn):
    gaps = [
        ("material_7d_settlement", "素材级 7 日结算没有拆到素材；整体 ROI 不是利润", "不能判「可放量合格」", "open", None),
        ("breakeven_roi_cacmax", "完整成本 / 保本 ROI / CAC_max 未提供", "经济闸不能全过", "open", None),
        ("material_daily_granularity", "素材只有 30 天累计快照，没有逐日；只能做快照对比", "不能看单日素材趋势", "open", None),
    ]
    for code, desc, impact, status, owner in gaps:
        conn.execute(
            """INSERT INTO data_gaps(gap_code, description, impact, status, owner)
               VALUES (?,?,?,?,?)
               ON CONFLICT(gap_code) DO UPDATE SET description=excluded.description,
                 impact=excluded.impact, status=excluded.status, owner=excluded.owner""",
            (code, desc, impact, status, owner),
        )


def main():
    conn = connect()
    init_schema(conn)
    seed_accounts(conn)
    seed_batches(conn)
    seed_topics(conn)
    seed_scripts(conn)
    seed_materials(conn)
    seed_audience(conn)
    seed_live(conn)
    seed_gaps(conn)
    conn.commit()
    print("committed.")
    conn.close()


if __name__ == "__main__":
    main()
