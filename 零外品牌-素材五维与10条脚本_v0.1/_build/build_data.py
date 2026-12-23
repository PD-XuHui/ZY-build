#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build normalized 30-day material review data from Qianchuan v2 captures.

Inputs (working scratch, not committed): _ego_qianchuan/qc_v2/
  detail30/{material_id}.json  -> detail metrics for 15 founder-account videos
  crowd30_all.json             -> audience profiles (5 dimensions)
  five_dim_data.json           -> derived 5-dim percentile values
Outputs inside this folder:
  data/review_data.json
  data/素材跑量_30天_20261224.csv
  data/素材人群画像_30天_20261224.csv
"""
from __future__ import annotations
import csv
import json
from pathlib import Path
from statistics import median
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(__file__).resolve().parent
OUT = BUILD.parent / "数据"
OUT.mkdir(exist_ok=True)

FIVE = json.loads((ROOT / "_ego_qianchuan/qc_v2/five_dim_data.json").read_text(encoding="utf-8"))
CROWD = json.loads((ROOT / "_ego_qianchuan/qc_v2/crowd30_all.json").read_text(encoding="utf-8"))

ORDER = list(range(1, 16))
META = {
    1: dict(short="一款面膜加不加香精，我们聊了很久", group="产品/信任",
            verdict="不合格", verdict_kind="hard",
            disposition="暂停 · 合规复核",
            reason="文案把“舒缓补水”当功效讲；“舒缓”只能作产品名。3单<10单，订单成本¥74.42、ROI0.76；先停再核。",
            intent="对香味/成分有顾虑的面膜用户说",
            match="方向对，覆盖不足",
            match_note="女75.2%、31–40岁41.8%；但画像覆盖12.8%，不能代表1872次展现，不能定论。"),
    2: dict(short="买面膜前，先想清楚这两件事", group="产品/信任",
            verdict="观察", verdict_kind="watch",
            disposition="限额留观（不放大）",
            reason="2单/ROI1.32，5维后段好；但2单<10单，且3秒42.59%只是中下位，不能称为已验证。",
            intent="对正在挑面膜的消费者说",
            match="最贴合",
            match_note="女91.7%、31–40岁56.1%；top3小镇青年/新锐白领/精致妈妈；覆盖86.6%。只作方向。"),
    3: dict(short="不想让第一批信任我们的人后悔", group="产品/信任",
            verdict="不合格", verdict_kind="bad",
            disposition="停投",
            reason="1单、ROI0.47低于15条整体0.58、订单成本¥64.17；3秒52.06%不差，但后段转化没接住。",
            intent="对第一次尝试新品牌、还在犹豫的人说",
            match="较贴合",
            match_note="女85.3%、31–40岁53.9%；top新锐白领/精致妈妈；覆盖67.5%。"),
    4: dict(short="我的宝贝给我生了一个宝宝", group="情绪/生活",
            verdict="不合格", verdict_kind="bad",
            disposition="停投",
            reason="¥34.99、0单；CTR18.24%能拿点击，但“当爸/新生儿”与面膜购买需求弱关联。",
            intent="对当爸/有新生儿的生活有共鸣的人说",
            match="人群有重合，话题不贴",
            match_note="女66.4%、31–40岁46.4%；但“生宝宝”不是面膜购买问题。"),
    5: dict(short="零外是什么？一个品牌创始人真诚的初心", group="品牌理念",
            verdict="不合格", verdict_kind="bad",
            disposition="停付费 · 转A轨观察",
            reason="¥32.00、0单；CTR25.55%高但转化0，曝光男50.0%、24–30岁37.2%。付费不成立。",
            intent="对想了解品牌的人说",
            match="偏离",
            match_note="男50.0%、24–30岁37.2%、Z世代24.0%；覆盖56.9%。"),
    6: dict(short="你持续想什么，就会走向什么", group="情绪/生活",
            verdict="不合格", verdict_kind="bad",
            disposition="停投",
            reason="¥24.93、0单；3秒58.82%高但只到点击，未形成成交；人群偏泛。",
            intent="对自我成长/行动话题有共鸣的人说",
            match="偏泛",
            match_note="女55.9%、31–50岁36.8%、50岁以上15.8%。"),
    7: dict(short="花一两百万买来的创业复盘", group="情绪/生活",
            verdict="不合格", verdict_kind="bad",
            disposition="停投 + 补证据",
            reason="¥21.82、0单；“一两百万”还缺创始人确认与可公开证据。停投，先补事实卡。",
            intent="对创业/亏损复盘感兴趣的人说",
            match="偏泛",
            match_note="女71.4%、24–30岁39.5%、31–40岁34.9%；覆盖63.2%。"),
    8: dict(short="越长大，越不想为小事较劲了", group="情绪/生活",
            verdict="观察", verdict_kind="watch",
            disposition="停投 · 不放大",
            reason="1单/ROI5.95/订单成本¥11.74，但1单极小样本；曝光18–30岁54.7%，唯一有画像成交却是41–50岁。",
            intent="对情绪共鸣/关系话题感兴趣的人说",
            match="偏移",
            match_note="18–30岁54.7%、Z世代23.0%；唯一有画像的成交是41–50岁、¥69.90（1单）。"),
    9: dict(short="希望我们都能活得快乐又自由", group="情绪/生活",
            verdict="不合格", verdict_kind="bad",
            disposition="停投",
            reason="¥20.14、0单；CTR18.09%但无成交；24–30岁41.9%，泛生活话题。",
            intent="对“自由、快乐”生活话题有共鸣的人说",
            match="偏泛",
            match_note="女62.3%、24–30岁41.9%、31–50岁30.6%。"),
    10: dict(short="敏感是一种天赋，痛苦也会是双倍的", group="情绪/生活",
            verdict="不合格", verdict_kind="bad",
            disposition="停投",
            reason="¥25.75、0单；CTR26.37%高，但男54.5%、24–30岁45.6%。“敏感”不是产品功效。",
            intent="对“敏感/共情”话题有共鸣的人说",
            match="偏离",
            match_note="男54.5%、24–30岁45.6%、18–23岁21.1%；覆盖62.6%。"),
    11: dict(short="干了十年美妆，创业还得从头来过", group="品牌理念",
            verdict="样本不足", verdict_kind="thin",
            disposition="补证据后再评",
            reason="¥8.03、0单；160展现仅9点击，CTR5.62%；“十年”还缺确认+证据。",
            intent="对美妆渠道/创业经历感兴趣的人说",
            match="低覆盖；方向偏",
            match_note="18–23岁43.9%、Z世代42.4%、男53.0%；但画像覆盖41.2%，只看方向。"),
    12: dict(short="一个新品牌的底气，不是说自己多好", group="品牌理念",
            verdict="样本不足", verdict_kind="thin",
            disposition="补样本再评",
            reason="¥11.28、0单；146展现22点击、CTR15.07%；样本不足，不能判。",
            intent="对想聊新品牌“底气”的人说",
            match="低覆盖；偏泛",
            match_note="女55.8%、24–30岁40.4%、新锐白领38.5%；覆盖35.6%。"),
    13: dict(short="洗完脸紧绷发涩，可能是洗过头了", group="洁面",
            verdict="不合格", verdict_kind="bad",
            disposition="停投（商品错配）",
            reason="¥34.66、0单；洁面状态未定；CTR8.38%低，内容与当前面膜线错配。",
            intent="对“洗脸后紧绷”的洁面需求者说",
            match="商品错配",
            match_note="女67.4%、31–40岁44.2%；但洁面状态未定，不能拿洁面流量卖面膜。"),
    14: dict(short="人不是输给难，是输给那句“算了”", group="情绪/生活",
            verdict="样本不足", verdict_kind="thin",
            disposition="停投 · 暂不重测",
            reason="¥10.66、0单；112展现、20点击；画像覆盖17.0%，样本不足。",
            intent="对人生低谷/励志话题有共鸣的人说",
            match="不可判",
            match_note="画像覆盖17.0%（19曝光）；女性68.4%但样本过小。"),
    15: dict(short="车刚开出来，我心里空了一块", group="情绪/生活",
            verdict="不合格", verdict_kind="bad",
            disposition="不再投（审核不通过）",
            reason="审核不通过；7展现、0消耗、0点击，无有效投放数据。",
            intent="对离家/不舍的情绪有共鸣的人说",
            match="不可判",
            match_note="7次展现、画像仅6条；无有效数据。"),
}

# small helper to read a dimension distribution
def dist_rows(mid: str, dim: str):
    res = CROWD[mid][dim]["res"].get("data", {}).get("StatsData", {})
    out = {}
    for row in res.get("Rows", []):
        lbl = next(iter(row.get("Dimensions", {}).values()), {}).get("ValueStr", "")
        m = row.get("Metrics", {})
        out[lbl] = {
            "show": m.get("live_show_count_for_roi2_v2", {}).get("Value", 0) or 0,
            "click": m.get("live_watch_count_for_roi2_v2", {}).get("Value", 0) or 0,
            "gmv": m.get("total_pay_order_gmv_include_coupon_for_roi2", {}).get("Value", 0) or 0,
        }
    return out

# Buyer profile reference: GMV-weighted among audience rows that Qianshu could classify.
DIMS = ["user_group_label_name", "age", "gender", "province_name", "city_name"]
DIM_LABEL = {
    "user_group_label_name": "八大人群",
    "age": "年龄",
    "gender": "性别",
    "province_name": "省份",
    "city_name": "城市",
}

def buyer_profile(dim):
    out = defaultdict(float)
    for mid in CROWD:
        for lbl, v in dist_rows(mid, dim).items():
            out[lbl] += v["gmv"]
    tot = sum(out.values())
    return {k: round(v / tot * 100, 1) for k, v in out.items() if v > 0}, round(tot, 2)

def top_items(d, n=3):
    pos = [(k, v["show"]) for k, v in d.items() if v["show"] > 0]
    tot = sum(v for _, v in pos) or 1
    return [
        {"label": k, "count": v, "share": round(v / tot * 100, 1)}
        for k, v in sorted(pos, key=lambda kv: -kv[1])[:n]
    ]

# Build per-material rows.
def pct_rank(key: str, value: float) -> float:
    """0 = lowest, 100 = highest. Zero conversion/ROI is always 0 (not a tie mid-point)."""
    if value <= 0:
        return 0.0
    vals = sorted(x[key] for x in FIVE.values())
    lower = sum(1 for v in vals if v < value)
    return round(lower / (len(vals) - 1) * 100, 1)


MATERIALS = []
for mid, base in sorted(FIVE.items(), key=lambda kv: kv[1]["seq"]):
    i = base["seq"]
    meta = META[i]
    crowd = {}
    age_rows = dist_rows(mid, "age")
    age_total = sum(v["show"] for v in age_rows.values())
    coverage = round(age_total / base["show"] * 100, 1) if base["show"] else None
    for dim in DIMS:
        d = dist_rows(mid, dim)
        top = top_items(d, 3 if dim not in ("province_name", "city_name") else 3)
        crowd[dim] = {"top": top, "total": sum(v["show"] for v in d.values())}
    female = dist_rows(mid, "gender").get("女", {}).get("show", 0)
    fsum = sum(v["show"] for v in dist_rows(mid, "gender").values()) or 1
    age = dist_rows(mid, "age")
    age_tot = sum(v["show"] for v in age.values()) or 1
    s3150 = round((age.get("31-40", {}).get("show", 0) + age.get("41-50", {}).get("show", 0)) / age_tot * 100, 1)
    fem = round(female / fsum * 100, 1)
    row = {
        "seq": i,
        "id": mid,
        "title": meta["short"],
        "group": meta["group"],
        "verdict": meta["verdict"],
        "verdict_kind": meta["verdict_kind"],
        "disposition": meta["disposition"],
        "reason": meta["reason"],
        "intent": meta["intent"],
        "match": meta["match"],
        "match_note": meta["match_note"],
        "spend": round(base["spend"], 2),
        "show": base["show"],
        "click": base["click"],
        "ctr": round(base["ctr"], 2),
        "s3": round(base["s3"], 2),
        "orders": base["orders"],
        "gmv": round(base["gmv"], 2),
        "roi": round(base["roi"], 2),
        "cvr": round(base["cvr"], 2),
        "cpa": round(base["spend"] / base["orders"], 2) if base["orders"] else None,
        "show_pct": pct_rank("show", base["show"]),
        "s3_pct": pct_rank("s3", base["s3"]),
        "ctr_pct": pct_rank("ctr", base["ctr"]),
        "cvr_pct": pct_rank("cvr", base["cvr"]),
        "roi_pct": pct_rank("roi", base["roi"]),
        "coverage": coverage,
        "female": fem,
        "age_31_50": s3150,
        "crowd": crowd,
    }
    MATERIALS.append(row)

# Old snapshot for diff, from prior 15-row CSV. Read via explicit IDs only.
with open(ROOT / "零外品牌-创始人IP双轨操盘_v1.0/数据附件/千川_20261223/创始人账号_零外DD/零外DD直播计划_视频素材15条.csv",
          encoding="utf-8-sig", newline="") as f:
    old_rows = {r["素材ID"]: r for r in csv.DictReader(f)}
for row in MATERIALS:
    old = old_rows[row["id"]]
    row["old_spend"] = round(float(old["整体消耗(元)"]), 2)
    row["old_orders"] = int(old["成交订单数"])
    row["old_gmv"] = round(float(old["成交金额(元)"]), 2)
    row["delta_spend"] = round(row["spend"] - row["old_spend"], 2)
    row["delta_orders"] = row["orders"] - row["old_orders"]
    row["delta_gmv"] = round(row["gmv"] - row["old_gmv"], 2)

TOTAL = {
    "videos": len(MATERIALS),
    "spend": round(sum(r["spend"] for r in MATERIALS), 2),
    "show": sum(r["show"] for r in MATERIALS),
    "click": sum(r["click"] for r in MATERIALS),
    "orders": sum(r["orders"] for r in MATERIALS),
    "gmv": round(sum(r["gmv"] for r in MATERIALS), 2),
}
TOTAL["ctr"] = round(TOTAL["click"] / TOTAL["show"] * 100, 2)
TOTAL["cvr"] = round(TOTAL["orders"] / TOTAL["click"] * 100, 2)
TOTAL["roi"] = round(TOTAL["gmv"] / TOTAL["spend"], 2)
TOTAL["cpa"] = round(TOTAL["spend"] / TOTAL["orders"], 2)
TOTAL["s3_median"] = median(r["s3"] for r in MATERIALS)
TOTAL["s3_range"] = [min(r["s3"] for r in MATERIALS), max(r["s3"] for r in MATERIALS)]
TOTAL["old"] = {
    "spend": round(sum(float(old_rows[r["id"]]["整体消耗(元)"]) for r in MATERIALS), 2),
    "orders": sum(int(old_rows[r["id"]]["成交订单数"]) for r in MATERIALS),
    "gmv": round(sum(float(old_rows[r["id"]]["成交金额(元)"]) for r in MATERIALS), 2),
}
TOTAL["delta"] = {
    "spend": round(TOTAL["spend"] - TOTAL["old"]["spend"], 2),
    "orders": TOTAL["orders"] - TOTAL["old"]["orders"],
    "gmv": round(TOTAL["gmv"] - TOTAL["old"]["gmv"], 2),
}
TOTAL["verdicts"] = {
    "不合格": sum(1 for r in MATERIALS if r["verdict"] == "不合格"),
    "观察": sum(1 for r in MATERIALS if r["verdict"] == "观察"),
    "样本不足": sum(1 for r in MATERIALS if r["verdict"] == "样本不足"),
    "可放量合格": 0,
}
TOTAL["groups"] = {}
for g in ["产品/信任", "情绪/生活", "品牌理念", "洁面"]:
    gs = [r for r in MATERIALS if r["group"] == g]
    TOTAL["groups"][g] = {
        "n": len(gs),
        "spend": round(sum(r["spend"] for r in gs), 2),
        "orders": sum(r["orders"] for r in gs),
        "gmv": round(sum(r["gmv"] for r in gs), 2),
        "roi": round(sum(r["gmv"] for r in gs) / sum(r["spend"] for r in gs), 2) if sum(r["spend"] for r in gs) else None,
    }

buyer = {}
for dim in DIMS:
    prof, val = buyer_profile(dim)
    buyer[dim] = {"gmv": val, "profile": sorted(prof.items(), key=lambda kv: -kv[1])}
BUYER_GMV = buyer["age"]["gmv"]
COVERED_GMV = round(sum(r["gmv"] for r in MATERIALS), 2)

# exposure (classified rows) totals per dimension
EXPO = {}
for dim in DIMS:
    d = defaultdict(int)
    for r in MATERIALS:
        for lbl, v in dist_rows(r["id"], dim).items():
            d[lbl] += v["show"]
    tot = sum(d.values())
    EXPO[dim] = {"show": tot, "profile": sorted(((k, round(v / tot * 100, 1)) for k, v in d.items() if v), key=lambda kv: -kv[1])}

DATA = {
    "collected_at": "2026-12-24 00:20–00:31",
    "window": "2026-11-24 00:00:00 → 2026-12-23 23:59:59",
    "scope": "零外DD 创始人账号；不含官方号「零外品牌官方账号」",
    "materials": MATERIALS,
    "total": TOTAL,
    "buyer": buyer,
    "buyer_gmv": BUYER_GMV,
    "expo": EXPO,
    "dimensions": DIMS,
    "dim_label": DIM_LABEL,
}
(OUT / "review_data.json").write_text(json.dumps(DATA, ensure_ascii=False, indent=2), encoding="utf-8")

# CSV: main review table
cols = ["序号", "素材ID", "标题", "组别", "判定", "建议处置", "消耗(元)", "展现次数", "点击次数",
        "点击率(%)", "3秒播放率(%)", "成交订单数", "成交金额(元)", "整体ROI", "1小时净成交ROI",
        "转化率_订单÷点击(%)", "订单成本(元)", "上一快照消耗(元)", "消耗增量(元)",
        "上一快照订单", "订单增量", "画像覆盖率(%)", "31-50岁曝光占比(%)", "女性曝光占比(%)",
        "画像匹配判断", "依据"]
with open(OUT / "素材跑量_30天_20261224.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in MATERIALS:
        w.writerow([r["seq"], r["id"], r["title"], r["group"], r["verdict"], r["disposition"],
                    r["spend"], r["show"], r["click"], r["ctr"], r["s3"], r["orders"], r["gmv"], r["roi"], "见下方",
                    r["cvr"], r["cpa"] if r["cpa"] is not None else "", r["old_spend"], r["delta_spend"],
                    r["old_orders"], r["delta_orders"], r["coverage"], r["age_31_50"], r["female"],
                    r["match"], r["reason"]])
# add 1h ROI from detail raw rather than approximation; leave column placeholder comment not needed? We'll replace below using detail JSON.

# CSV: long audience profile (all rows, not only top). This is the five-dimension source for the match section.
with open(OUT / "素材人群画像_30天_20261224.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "素材ID", "维度", "分类", "曝光(平台可识别口径)", "点击", "成交金额(元)"])
    for r in MATERIALS:
        for dim in DIMS:
            for lbl, v in dist_rows(r["id"], dim).items():
                if v["show"] or v["click"] or v["gmv"]:
                    w.writerow([r["seq"], r["id"], DIM_LABEL[dim], lbl, v["show"], v["click"], f"{v['gmv']:.2f}"])

# compute exact 1h ROI and patch CSV? We'll write a small separate file for 1h ROI too.
detail = {}
for r in MATERIALS:
    p = ROOT / f"_ego_qianchuan/qc_v2/detail30/{r['id']}.json"
    j = json.loads(p.read_text(encoding="utf-8"))["res"]["data"]["StatsData"]["Rows"][0]["Metrics"]
    detail[r["id"]] = {
        "roi_1h": j.get("total_prepay_and_pay_settle_roi2_1h", {}).get("Value", 0),
        "settle_amount_1h": j.get("total_order_settle_amount_for_roi2_1h", {}).get("Value", 0),
        "settle_order_count_1h": j.get("total_order_settle_count_for_roi2_1h", {}).get("Value", 0),
        "ecpm": j.get("total_ecpm_for_roi2", {}).get("Value", 0),
        "cpc": j.get("total_cpc_for_roi2", {}).get("Value", 0),
        "prepay_roi": j.get("total_prepay_and_pay_order_roi2", {}).get("Value", 0),
    }
for r in MATERIALS:
    r["roi_1h"] = detail[r["id"]]["roi_1h"]
    r["cpc"] = detail[r["id"]]["cpc"]
    r["ecpm"] = detail[r["id"]]["ecpm"]
(OUT / "review_data.json").write_text(json.dumps(DATA, ensure_ascii=False, indent=2), encoding="utf-8")

# rewrite main CSV adding those values (do a clean single write)
with open(OUT / "素材跑量_30天_20261224.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "素材ID", "标题", "组别", "判定", "建议处置", "消耗(元)", "展现次数", "点击次数",
                "点击率(%)", "3秒播放率(%)", "成交订单数", "成交金额(元)", "整体ROI", "1小时净成交ROI",
                "转化率_订单÷点击(%)", "订单成本(元)", "点击单价(元)", "千次展现成本(元)", "上一快照消耗(元)",
                "消耗增量(元)", "上一快照订单", "订单增量", "画像覆盖率(%)", "31-50岁曝光占比(%)",
                "女性曝光占比(%)", "画像匹配判断", "依据"])
    for r in MATERIALS:
        w.writerow([r["seq"], r["id"], r["title"], r["group"], r["verdict"], r["disposition"],
                    r["spend"], r["show"], r["click"], r["ctr"], r["s3"], r["orders"], r["gmv"], r["roi"], r["roi_1h"],
                    r["cvr"], r["cpa"] if r["cpa"] is not None else "", r["cpc"], r["ecpm"], r["old_spend"], r["delta_spend"],
                    r["old_orders"], r["delta_orders"], r["coverage"], r["age_31_50"], r["female"],
                    r["match"], r["reason"]])

print("built:", OUT / "review_data.json")
print("total:", TOTAL)
print("buyer_gmv:", BUYER_GMV)
