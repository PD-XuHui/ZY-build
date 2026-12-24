# -*- coding: utf-8 -*-
"""罗盘「直播概览 → 下载明细」55 列 xlsx → live_sessions（单场/多场，幂等）。

用法：
  python scripts/ingest_live_overview.py \
    --xlsx inbox/2026-12-24/罗盘直播概览明细_20261224.xlsx \
    --date 2026-12-24 \
    --extras-json inbox/2026-12-24/罗盘直播详情页_补充字段_20261224.json \
    --batch-id compass_live-20261224 --collected-at "2026-12-24 21:26"

注：
- 只取 主播昵称 == 零外DD 的行（官方号 / 其他合作主播不取）。
- 55 列里没有的 互动率 / 关注率 / 付费曝光 / 首购率 从直播详情页补（extras-json）。
- ad_spend = 取 投放消耗(店铺绑定) 与 投放消耗(店铺被投) 中非零者（今天绑定=26.70，被投=0；
  千川 12-24 整体消耗=26.70 与绑定一致）；两个原始字段另存。
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import connect, init_schema, seed_accounts, upsert_batch, sha256_file


def num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "").replace("%", "").replace("¥", "").replace("￥", "")
    if s in ("", "-", "--", "—", "None", "nan"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def pct100(v):
    """xlsx 里的 0.4268 -> 42.68（我们库里用百分数 0-100）。"""
    x = num(v)
    return None if x is None else round(x * 100, 2)


def parse_dt(v):
    if isinstance(v, datetime):
        return v
    s = str(v).strip().replace("/", "-")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            pass
    raise ValueError("cannot parse dt: %r" % (v,))


def upsert(conn, table, data, pk_cols):
    cols = list(data.keys())
    ph = ",".join("?" for _ in cols)
    upd = ",".join(f"{c}=excluded.{c}" for c in cols if c not in pk_cols)
    conn.execute(
        f"INSERT INTO {table} ({','.join(cols)}) VALUES ({ph}) "
        f"ON CONFLICT({','.join(pk_cols)}) DO UPDATE SET {upd}",
        [data[c] for c in cols],
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--date", required=True, help="YYYY-MM-DD")
    ap.add_argument("--extras-json", default="")
    ap.add_argument("--batch-id", default="")
    ap.add_argument("--collected-at", default=datetime.now().strftime("%Y-%m-%d %H:%M"))
    ap.add_argument("--note", default="罗盘直播概览 55 列导出；只取零外DD")
    args = ap.parse_args()

    batch_id = args.batch_id or "compass_live-" + args.date.replace("-", "")
    extras = json.loads(Path(args.extras_json).read_text(encoding="utf-8")) if args.extras_json else {}

    wb = openpyxl.load_workbook(args.xlsx, data_only=True, read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    header = [str(c).strip() if c is not None else "" for c in rows[0]]
    idx = {h: i for i, h in enumerate(header)}
    need = ["主播昵称", "直播开始时间", "直播结束时间", "直播时长(分钟)",
            "直播间曝光人数", "直播间曝光次数", "直播间观看人数", "直播间观看次数",
            "最高在线人数", "平均在线人数", "人均观看时长(分钟)", "评论次数",
            "新增粉丝数", "直播间商品曝光人数", "直播间商品点击人数",
            "直播间成交订单数", "直播间成交金额", "直播间用户支付金额",
            "直播间成交人数", "直播间退款金额", "投放消耗(店铺绑定)", "投放消耗(店铺被投)",
            "净成交金额", "1小时退款率", "商品曝光-点击率(人数)", "观看-成交率(人数)"]
    missing = [x for x in need if x not in idx]
    if missing:
        raise SystemExit("xlsx missing columns: " + str(missing))

    def g(r, name):
        return r[idx[name]]

    target = None
    for r in rows[1:]:
        if not r or r[idx["主播昵称"]] != "零外DD":
            continue
        st = parse_dt(g(r, "直播开始时间"))
        if st.date().isoformat() == args.date:
            target = (r, st)
            break
    if not target:
        raise SystemExit(f"no 零外DD session on {args.date} in {args.xlsx}")
    r, st = target
    et = parse_dt(g(r, "直播结束时间"))

    watch_people = num(g(r, "直播间观看人数"))
    exposure_people = num(g(r, "直播间曝光人数"))
    watch_times = num(g(r, "直播间观看次数"))
    exposure_times = num(g(r, "直播间曝光次数"))
    user_pay = num(g(r, "直播间用户支付金额"))
    bound, invested = num(g(r, "投放消耗(店铺绑定)")), num(g(r, "投放消耗(店铺被投)"))

    data = {
        "session_id": "DD-" + st.strftime("%Y%m%d-%H%M"),
        "live_room_id": extras.get("live_room_id"),
        "account_id": "zeroout_dd",
        "session_date": args.date,
        "start_time": st.strftime("%H:%M"),
        "end_time": et.strftime("%H:%M"),
        "duration_min": int(num(g(r, "直播时长(分钟)")) or 0),
        "exposure_people": int(exposure_people) if exposure_people is not None else None,
        "exposure_times": int(exposure_times) if exposure_times is not None else None,
        "watch_people": int(watch_people) if watch_people is not None else None,
        "watch_times": int(watch_times) if watch_times is not None else None,
        "entry_rate_people_pct": round(watch_people / exposure_people * 100, 2) if exposure_people else None,
        "exposure_watch_rate_times_pct": round(watch_times / exposure_times * 100, 2) if exposure_times else None,
        "peak_online": int(num(g(r, "最高在线人数")) or 0) if num(g(r, "最高在线人数")) is not None else None,
        "avg_online": num(g(r, "平均在线人数")),
        "avg_stay_min": num(g(r, "人均观看时长(分钟)")),
        "comments": int(num(g(r, "评论次数")) or 0) if num(g(r, "评论次数")) is not None else None,
        "interaction_rate_pct": extras.get("interaction_rate_pct"),
        "new_fans": int(num(g(r, "新增粉丝数")) or 0) if num(g(r, "新增粉丝数")) is not None else None,
        "follow_rate_pct": extras.get("follow_rate_pct"),
        "paid_exposure_times": extras.get("paid_exposure_times"),
        "paid_exposure_share_pct": round(extras["paid_exposure_times"] / exposure_times * 100, 2) if extras.get("paid_exposure_times") is not None and exposure_times else None,
        "product_exposure_people": int(num(g(r, "直播间商品曝光人数")) or 0) if num(g(r, "直播间商品曝光人数")) is not None else None,
        "product_click_people": int(num(g(r, "直播间商品点击人数")) or 0) if num(g(r, "直播间商品点击人数")) is not None else None,
        "product_ctr_people_pct": pct100(g(r, "商品曝光-点击率(人数)")),
        "watch_to_order_rate_people_pct": pct100(g(r, "观看-成交率(人数)")),
        "buyers": int(num(g(r, "直播间成交人数")) or 0) if num(g(r, "直播间成交人数")) is not None else None,
        "orders": int(num(g(r, "直播间成交订单数")) or 0) if num(g(r, "直播间成交订单数")) is not None else None,
        "gmv": num(g(r, "直播间成交金额")),
        "user_pay": user_pay,
        "ad_spend": bound if bound else invested,
        "ad_spend_shop_bound": bound,
        "ad_spend_shop_invested": invested,
        "gpm": round(user_pay / watch_times * 1000, 2) if user_pay is not None and watch_times else None,
        "refund_amount": num(g(r, "直播间退款金额")) or 0.0,
        "net_gmv": num(g(r, "净成交金额")),
        "refund_rate_1h": num(g(r, "1小时退款率")),
        "first_order_rate_pct": extras.get("first_order_rate_pct"),
        "source_batch_id": batch_id,
        "note": args.note,
    }

    conn = connect()
    init_schema(conn)
    seed_accounts(conn)
    upsert_batch(conn, batch_id, "compass_live", args.collected_at, args.date, args.date,
                 "零外DD 创始人账号", args.xlsx, 1, sha256_file(Path(args.xlsx)), args.note)
    upsert(conn, "live_sessions", data, ["session_id"])
    conn.commit()
    conn.close()
    print("inserted live session:", data["session_id"])
    for k in ["session_date", "start_time", "end_time", "duration_min", "exposure_people", "exposure_times",
              "watch_people", "watch_times", "buyers", "orders", "gmv", "ad_spend", "refund_amount", "comments"]:
        print(" ", k, "=", data[k])


if __name__ == "__main__":
    main()
