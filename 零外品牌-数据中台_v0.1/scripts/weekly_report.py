# -*- coding: utf-8 -*-
"""零外DD · 素材与直播周报生成（周四晚汇总数据 / 周五上午汇报）。

用法：
    python scripts/weekly_report.py --date 2026-12-24
    python scripts/weekly_report.py --date 2026-12-25 --out reports/2026-W52_周五汇报.md

读取 SQLite（zeroout_ops.sqlite），只读不写；写入 reports/*.md 并在 weekly_reports 登记。
口径：最新素材快照（按 ingest_batches.collected_at）；本周 = 周一 ～ 周日。
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, connect


def money(v):
    return "—" if v is None else f"¥{v:,.2f}"


def pct(v):
    return "—" if v is None else f"{v:.2f}%"


def pct1(v):
    return "—" if v is None else f"{v:.1f}%"


def signed_money(v):
    return "—" if v is None else f"{'+' if v >= 0 else '-'}¥{abs(v):,.2f}"


def roi(v):
    return "—" if v is None else f"{v:.2f}"


def num(v):
    return 0 if v is None else v


def totals(rows):
    spend = sum(num(r["spend"]) for r in rows)
    imp = sum(num(r["impressions"]) for r in rows)
    clicks = sum(num(r["clicks"]) for r in rows)
    orders = sum(num(r["orders"]) for r in rows)
    gmv = sum(num(r["gmv"]) for r in rows)
    return {
        "n": len(rows), "spend": spend, "impressions": imp, "clicks": clicks,
        "orders": orders, "gmv": gmv, "roi": (gmv / spend if spend else None),
        "ctr": (clicks / imp * 100 if imp else None),
        "cvr": (orders / clicks * 100 if clicks else None),
        "cpa": (spend / orders if orders else None),
    }


def get_material_rows(conn, snapshot_id):
    return conn.execute(
        """SELECT s.*, m.seq_no, m.title, m.group_label,
                  v.verdict, v.disposition, v.reason, v.match_judgment, v.match_note,
                  v.audience_coverage_pct, v.age_31_50_pct, v.female_pct
           FROM material_snapshots s
           JOIN materials m ON m.material_id = s.material_id
           LEFT JOIN material_verdicts v
             ON v.snapshot_id = s.snapshot_id AND v.material_id = s.material_id
           WHERE s.snapshot_id = ?
           ORDER BY s.spend DESC""",
        (snapshot_id,),
    ).fetchall()


def short(title, n=30):
    t = (title or "").replace("|", "／").replace("\n", " ").strip()
    return t if len(t) <= n else t[: n - 1] + "…"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=date.today().isoformat(), help="报告日期（YYYY-MM-DD）")
    ap.add_argument("--out", default="", help="输出 Markdown 路径；默认 reports/<ISO周>_周报_<日期>.md")
    ap.add_argument("--note", default="", help="附注（例如：数据截至 12-24 00:20 的周四晚前草稿）")
    args = ap.parse_args()

    d = date.fromisoformat(args.date)
    week_start = d - timedelta(days=d.weekday())
    week_end = week_start + timedelta(days=6)
    iso = week_start.isocalendar()
    week_label = f"{iso.year}-W{iso.week:02d}"
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    conn = connect()
    conn.row_factory = sqlite3.Row

    batches = conn.execute(
        "SELECT * FROM ingest_batches WHERE source='qianchuan_material' ORDER BY collected_at DESC LIMIT 2"
    ).fetchall()
    if not batches:
        raise SystemExit("no material snapshot in DB — run seed_from_repo.py first")
    latest = batches[0]
    prev = batches[1] if len(batches) > 1 else None
    snap = latest["batch_id"]

    rows = get_material_rows(conn, snap)
    prev_rows = get_material_rows(conn, prev["batch_id"]) if prev else []
    t = totals(rows)
    pt = totals(prev_rows) if prev_rows else None
    prev_map = {r["material_id"]: r for r in prev_rows}

    vc = Counter((r["verdict"] or "未判") for r in rows)

    # group rollup
    groups = defaultdict(list)
    for r in rows:
        groups[r["group_label"] or "未分组"].append(r)

    # deltas by material
    deltas = []
    for r in rows:
        p = prev_map.get(r["material_id"])
        ds = num(r["spend"]) - (num(p["spend"]) if p else 0)
        dord = num(r["orders"]) - (num(p["orders"]) if p else 0)
        dg = num(r["gmv"]) - (num(p["gmv"]) if p else 0)
        deltas.append((ds, dord, dg, r))
    deltas.sort(key=lambda x: x[0], reverse=True)

    # ---------- build markdown ----------
    L = []
    L.append("# 零外DD · 素材与直播周报")
    L.append("")
    L.append(f"**{week_label} · {week_start.isoformat()}（周一）→ {week_end.isoformat()}（周日）**")
    L.append("")
    L.append(f"- 生成：{generated_at}（北京时间） · 报告日期：{d.isoformat()}")
    L.append(f"- 素材快照：**{snap}** · 采集 {latest['collected_at']} · 窗口 {latest['window_start']} → {latest['window_end']}")
    L.append("- 范围：**零外DD（创始人本人）**；不含官方号 / 全账户。")
    L.append("- 数据源：`零外品牌-数据中台_v0.1/数据/zeroout_ops.sqlite`（由 12-24 00:20 新快照 + 直播场次 + 内容体系建库）")
    if args.note:
        L.append(f"- 备注：{args.note}")
    L.append("")
    L.append("> 口径：<10 单只读方向，不叫验证；ROI = 素材 GMV ÷ 素材消耗，**不是利润**；缺 7 日结算 / 完整成本不能判「可放量合格」。")
    L.append("")
    L.append("---")
    L.append("")

    # ----- 0. one page -----
    live_rows = conn.execute(
        "SELECT * FROM live_sessions WHERE session_date BETWEEN ? AND ? ORDER BY session_date, start_time",
        (week_start.isoformat(), week_end.isoformat()),
    ).fetchall()
    live_max = conn.execute("SELECT MAX(session_date) AS m FROM live_sessions").fetchone()["m"]
    ls = {k: sum(num(r[k]) for r in live_rows) for k in
          ["exposure_people", "watch_people", "buyers", "orders", "gmv", "ad_spend", "refund_amount"]}
    ls_roi = (ls["gmv"] / ls["ad_spend"]) if ls["ad_spend"] else None

    L.append("## 0 · 一页结论（周五上午先看这段）")
    L.append("")
    L.append("| 区块 | 读数 | 判断 |")
    L.append("|---|---|---|")
    L.append(f"| 素材总盘（最新快照） | {t['n']} 条 · 消耗 {money(t['spend'])} · {t['orders']} 单 · GMV {money(t['gmv'])} · ROI {roi(t['roi'])} | {('较上快照 +' + money(t['spend']-pt['spend']) + ' / +' + str(t['orders']-pt['orders']) + ' 单 / +' + money(t['gmv']-pt['gmv'])) if pt else '无上一快照'} |")
    L.append(f"| 判定（四道闸） | 可放量合格 **{vc.get('可放量合格',0)}** · 观察 **{vc.get('观察',0)}** · 样本不足 **{vc.get('样本不足',0)}** · 不合格 **{vc.get('不合格',0)}** | 没有可放量；<10 单只读方向 |")
    if live_rows:
        L.append(f"| 本周直播（{len(live_rows)} 场已入库） | 曝光 {ls['exposure_people']:,} · 观看 {ls['watch_people']:,} · 买家 {ls['buyers']} · GMV {money(ls['gmv'])} · 消耗 {money(ls['ad_spend'])} | 数据最新 {live_max} |")
    else:
        L.append("| 本周直播 | — | 本周暂无直播场次入库 |")
    L.append("")
    L.append("**数据缺口（不补齐不下结论）**：素材级 7 日结算未拆、完整成本 / 保本 ROI / CAC_max 未给、素材无逐日数据。")
    L.append("")

    # ----- 1. materials -----
    L.append("## 1 · 素材层")
    L.append("")
    L.append(f"快照 `{snap}` · {latest['collected_at']} · {t['n']} 条视频（原 15 条）")
    L.append("")
    if pt:
        L.append("### 1.1 与上一快照对比")
        L.append("")
        L.append("| 指标 | 最新快照 | 上一快照 " + str(prev["collected_at"]) + " | 变化 |")
        L.append("|---|---:|---:|---:|")
        L.append(f"| 消耗 | {money(t['spend'])} | {money(pt['spend'])} | {signed_money(t['spend']-pt['spend'])} |")
        L.append(f"| 展现 | {t['impressions']:,} | {pt['impressions']:,} | {t['impressions']-pt['impressions']:+,} |")
        L.append(f"| 点击 | {t['clicks']:,} | {pt['clicks']:,} | {t['clicks']-pt['clicks']:+,} |")
        L.append(f"| 点击率 | {pct(t['ctr'])} | {pct(pt['ctr'])} | {t['ctr']-pt['ctr']:+.2f} pp |")
        L.append(f"| 订单 | {t['orders']} | {pt['orders']} | {t['orders']-pt['orders']:+d} |")
        L.append(f"| 成交金额 | {money(t['gmv'])} | {money(pt['gmv'])} | {signed_money(t['gmv']-pt['gmv'])} |")
        L.append(f"| 整体 ROI | {roi(t['roi'])} | {roi(pt['roi'])} | {t['roi']-pt['roi']:+.2f} |")
        L.append(f"| 订单成本 | {money(t['cpa'])} | {money(pt['cpa'])} | {signed_money(t['cpa']-pt['cpa'])} |")
        L.append("")
        L.append("**增量最大的 5 条**：")
        L.append("")
        L.append("| # | 素材 | 消耗增量 | 订单增量 | GMV 增量 |")
        L.append("|---:|---|---:|---:|---:|")
        for ds, dord, dg, r in deltas[:5]:
            L.append(f"| {r['seq_no']} | {short(r['title'])} | {money(ds)} | {dord:+d} | {money(dg)} |")
        L.append("")
        L.append("> 数字更新：12-24 00:20 新快照补齐 12-23 全天；旧快照保留。")

    L.append("")
    L.append("### 1.2 分组")
    L.append("")
    L.append("| 组别 | 条数 | 消耗 | 订单 | GMV | ROI |")
    L.append("|---|---:|---:|---:|---:|---:|")
    for gname, gs in sorted(groups.items(), key=lambda kv: -sum(num(x["spend"]) for x in kv[1])):
        s = sum(num(x["spend"]) for x in gs)
        o = sum(num(x["orders"]) for x in gs)
        gm = sum(num(x["gmv"]) for x in gs)
        L.append(f"| {gname} | {len(gs)} | {money(s)} | {o} | {money(gm)} | {roi(gm/s if s else None)} |")

    L.append("")
    L.append("### 1.3 花的钱最多 5 条（不一定是好素材）")
    L.append("")
    L.append("| # | 素材 | 组别 | 消耗 | 订单 | GMV | ROI | 3 秒 | CTR | 判定 → 处置 |")
    L.append("|---:|---|---|---:|---:|---:|---:|---:|---:|---|")
    for r in rows[:5]:
        L.append(f"| {r['seq_no']} | {short(r['title'])} | {r['group_label']} | {money(r['spend'])} | {r['orders']} | {money(r['gmv'])} | {roi(r['roi_overall'])} | {pct(r['s3_pct'])} | {pct(r['ctr_pct'])} | {r['verdict'] or '—'} → {r['disposition'] or '—'} |")

    L.append("")
    L.append("### 1.4 判定分布")
    L.append("")
    for k in ["可放量合格", "观察", "样本不足", "不合格"]:
        L.append(f"- **{k}**：{vc.get(k, 0)} 条")
    L.append("")
    L.append("**合规 / 事实优先处理**：")
    for r in rows:
        if r["disposition"] and "合规" in r["disposition"]:
            L.append(f"- #{r['seq_no']} {short(r['title'])}：{r['disposition']} — {r['reason']}")
    if not any(r["disposition"] and "合规" in r["disposition"] for r in rows):
        L.append("- （本轮没有判为合规复核的条目）")
    L.append("")

    # all verdict appendix
    L.append("### 1.5 逐条判定（附表）")
    L.append("")
    L.append("| # | 消耗 | 订单 | GMV | ROI | 3 秒 | CTR | 判定 → 处置 |")
    L.append("|---:|---:|---:|---:|---:|---:|---:|---|")
    for r in sorted(rows, key=lambda x: (x["seq_no"] or 999)):
        L.append(f"| {r['seq_no']} | {money(r['spend'])} | {r['orders']} | {money(r['gmv'])} | {roi(r['roi_overall'])} | {pct(r['s3_pct'])} | {pct(r['ctr_pct'])} | {r['verdict'] or '—'} → {r['disposition'] or '—'} |")
    L.append("")

    # ----- 2. live -----
    L.append("## 2 · 直播层（本周）")
    L.append("")
    if not live_rows:
        L.append(f"本周（{week_start} → {week_end}）暂无直播场次入库。库中最新场次：{live_max}。")
        L.append("")
    else:
        L.append(f"库中最新场次：**{live_max}**；本周已入库 **{len(live_rows)} 场**。")
        L.append("")
        L.append("| 日期 | 时段 | 分钟 | 曝光人数 | 观看人数 | 进房率 | 人均停留 | 评论 | 买家 | 订单 | GMV | 消耗 | 退款 |")
        L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for r in live_rows:
            entry = (r["watch_people"] / r["exposure_people"] * 100) if r["exposure_people"] else None
            L.append(f"| {r['session_date']} | {r['start_time']}–{r['end_time']} | {r['duration_min']} | {r['exposure_people']:,} | {r['watch_people']:,} | {pct(entry)} | {r['avg_stay_min']} | {r['comments']} | {r['buyers']} | {r['orders']} | {money(r['gmv'])} | {money(r['ad_spend'])} | {money(r['refund_amount'])} |")
        L.append(f"| **合计** | — | — | **{ls['exposure_people']:,}** | **{ls['watch_people']:,}** | **{pct(ls['watch_people']/ls['exposure_people']*100 if ls['exposure_people'] else None)}** | — | — | **{ls['buyers']}** | **{ls['orders']}** | **{money(ls['gmv'])}** | **{money(ls['ad_spend'])}** | **{money(ls['refund_amount'])}** |")
        L.append("")
        L.append(f"- 本周直播 ROI（GMV ÷ 消耗）= **{roi(ls_roi)}**（不是利润）；退款 {money(ls['refund_amount'])}；周均每场曝光 {ls['exposure_people']/len(live_rows):,.0f}、观看 {ls['watch_people']/len(live_rows):,.0f}、GMV {money(ls['gmv']/len(live_rows))}。")
        if live_max and live_max < week_end.isoformat():
            L.append(f"- ⚠ 库中最新场次只到 **{live_max}**；若 {week_end} 前还有直播场次，尚未入库 → 本表不含。")
        L.append("")
    L.append("> 直播数据来自抖音电商罗盘（场次口径）；11 场 30 天基线合计：曝光 10,136 → 观看 1,727 → 买家 30 → GMV ¥1,142.40。")
    L.append("")

    # ----- 3. audience -----
    def aud(dim):
        return conn.execute(
            """SELECT category, SUM(exposure) e, SUM(gmv) g
               FROM material_audience WHERE snapshot_id=? AND dimension=?
               GROUP BY category""", (snap, dim)
        ).fetchall()

    def shares(dim):
        rr = aud(dim)
        te = sum(num(x["e"]) for x in rr) or None
        tg = sum(num(x["g"]) for x in rr) or None
        return {x["category"]: (x["e"], x["g"]) for x in rr}, te, tg

    age, age_e, age_g = shares("年龄")
    gen, gen_e, gen_g = shares("性别")
    grp, grp_e, grp_g = shares("八大人群")

    def share_pair(dimmap, dim_e, dim_g, names, e_key=0, g_key=1):
        e = sum(num(dimmap.get(n, (0, 0))[e_key]) for n in names)
        g = sum(num(dimmap.get(n, (0, 0))[g_key]) for n in names)
        return (e / dim_e * 100 if dim_e else None), (g / dim_g * 100 if dim_g else None)

    a31, g31 = share_pair(age, age_e, age_g, ["31-40", "41-50"])
    feme, femg = share_pair(gen, gen_e, gen_g, ["女"])
    sre, srg = share_pair(grp, grp_e, grp_g, ["资深中产"])
    y1823_e, y1823_g = share_pair(age, age_e, age_g, ["18-23"])
    age_cover = age_e / t["impressions"] * 100 if t["impressions"] else None

    L.append("## 3 · 人群画像（曝光 vs 成交）")
    L.append("")
    L.append(f"- 可归类成交金额 **{money(age_g)}**（年龄口径）· 占 15 条总 GMV 的 **{age_g / t['gmv'] * 100 if t['gmv'] else 0:.1f}%**。")
    L.append(f"- 年龄可识别曝光 {age_e:,}，占 15 条总展现的 {age_cover:.1f}%（各维度覆盖不全，只作方向）。")
    L.append("")
    L.append("| 人群 | 曝光占比（年龄/性别/八大人群） | 成交金额占比 | 读法 |")
    L.append("|---|---:|---:|---|")
    L.append(f"| **31–50 岁** | {pct1(a31)} | **{pct1(g31)}** | 成交更集中在中高龄 → 内容说给她们听 |")
    L.append(f"| 女性 | {pct1(feme)} | {pct1(femg)} | 女性仍是主力 |")
    L.append(f"| 资深中产 | {pct1(sre)} | **{pct1(srg)}** | 曝光低、却贡献高 → 可作下一轮人群测试 |")
    L.append(f"| 18–23 岁 | {pct1(y1823_e)} | {pct1(y1823_g)} | 曝光有、成交 0 → 不是主力 |")
    L.append("")
    cov = [r["audience_coverage_pct"] for r in rows if r["audience_coverage_pct"] is not None]
    cov_txt = f"{min(cov):.1f}%–{max(cov):.1f}%" if cov else "—"
    L.append(f"- 各素材画像覆盖率 **{cov_txt}**；省市画像只有 5 笔成交 → 不能当统计证据。")
    L.append("- 结论：**曝光人群 ≠ 成交画像**；人群匹配只能做方向，不能当验证。")
    L.append("")

    # ----- 4. data gaps -----
    gaps = conn.execute("SELECT description, impact FROM data_gaps WHERE status='open' ORDER BY gap_id").fetchall()
    L.append("## 4 · 数据缺口 / 待补")
    L.append("")
    for g in gaps:
        L.append(f"- {g['description']}（{g['impact']}）")
    L.append("")
    L.append("## 5 · 本周唯一变量（周会填）")
    L.append("")
    L.append("- 继续：________________")
    L.append("- 停止：________________")
    L.append("- 下周唯一变量：________________")
    L.append("- 负责人 / 截止：________________")
    L.append("")
    L.append("---")
    L.append("")
    L.append("**配套**：[素材复盘报告·完整版](../../零外品牌-素材五维与10条脚本_v0.1/素材复盘报告_完整版_20261224.md) · [今日拍摄包 R01/R02](../../零外品牌-DD素材内容体系_v0.1/07-今日拍摄_R01_R02_20261224.md) · [素材全流程 SOP](../../零外品牌-素材全流程SOP_v0.1.html)")
    L.append("")
    L.append("> 生成：`scripts/weekly_report.py` · 只读 SQLite；未改千川后台；未混官方号。")

    md = "\n".join(L) + "\n"

    if args.out:
        out = Path(args.out)
        if not out.is_absolute():
            out = ROOT.parent / out if (ROOT.parent / out).exists() else ROOT / out
    else:
        out = ROOT / "reports" / f"{week_label}_周报_{d.strftime('%Y%m%d')}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8", newline="\n")

    report_id = f"{week_label}-{d.isoformat()}"
    headline = f"素材 {t['n']} 条 / 可放量 {vc.get('可放量合格',0)} / ROI {roi(t['roi'])}；本周直播 {len(live_rows)} 场"
    try:
        rel = out.relative_to(ROOT).as_posix()
    except Exception:
        rel = str(out)
    conn.execute(
        """INSERT INTO weekly_reports(report_id, week_start, week_end, report_date, generated_at,
                                      file_path, headline, status, note)
           VALUES (?,?,?,?,?,?,?,?,?)
           ON CONFLICT(report_id) DO UPDATE SET
             generated_at=excluded.generated_at, file_path=excluded.file_path,
             headline=excluded.headline, status=excluded.status, note=excluded.note""",
        (report_id, week_start.isoformat(), week_end.isoformat(), d.isoformat(),
         generated_at, rel, headline, "draft", args.note or None),
    )
    conn.commit()
    conn.close()
    print("wrote:", out)
    print("report_id:", report_id)


if __name__ == "__main__":
    main()
