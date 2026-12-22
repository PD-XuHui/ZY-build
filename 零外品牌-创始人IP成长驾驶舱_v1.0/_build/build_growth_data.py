# -*- coding: utf-8 -*-
"""Build the data layer for the founder-IP growth cockpit."""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
SRC = ROOT / "零外品牌-创始人IP双轨操盘_v1.0" / "数据附件" / "千川_20261223" / "创始人账号_零外DD"
OUT = HERE / "data.js"

with (SRC / "零外DD直播计划_30天日数据_20261124-20261223.csv").open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))


def num(s: str) -> float:
    return float((s or "0").replace(",", "").replace("%", "").strip() or 0)


daily = []
for r in rows:
    daily.append({
        "date": r["时间"],
        "spend": round(num(r["整体消耗(元)"]), 2),
        "gmv": round(num(r["整体成交金额(元)"]), 2),
        "orders": int(num(r["整体成交订单数"])),
        "roi": round(num(r["整体支付ROI"]), 2),
        "netRoi": round(num(r["1小时净成交ROI"]), 2),
        "netGmv": round(num(r["1小时净成交金额(元)"]), 2),
        "netOrders": int(num(r["1小时净成交订单数"])),
        "refundRate": round(num(r["1小时内退款率"]), 2),
        "refund1h": round(num(r["1小时内退款金额(元)"]), 2),
        "settledGmv": round(num(r["7日结算金额(元)"]), 2),
        "settledOrders": int(num(r["7日结算订单数"])),
        "settledRoi": round(
            (num(r["7日结算金额(元)"]) / num(r["整体消耗(元)"])) if num(r["整体消耗(元)"]) else 0, 2
        ),
    })

data = {
    "meta": {
        "brand": "零外 LINGWAI",
        "name": "创始人 IP 成长驾驶舱",
        "version": "v1.0",
        "account": "零外DD",
        "accountType": "创始人本人账号",
        "dateRange": "2026-11-24 — 2026-12-23",
        "updated": "2026-12-23 00:47",
        "source": "巨量千川 · 只读快照",
        "scope": "仅创始人账号零外DD；官方号与全账户数据已独立存放",
    },
    "stage": {
        "current": 1,
        "kicker": "PHASE 01 · 单点成交",
        "headline": "已经能卖，还没长出复利",
        "summary": "付费直播画面带来 74.97% 成交；但 7 日结算后计划 ROI 只有 1.32。视频内容、品牌搜索、复购和资产还没被验证。下一步不是加预算，而是让一个母题跑通 A→B→直播→数据。",
        "stages": [
            {"n": "00", "title": "起盘", "desc": "账号、直播、投放已在跑", "state": "done"},
            {"n": "01", "title": "单点成交", "desc": "直播画面有成交，7日结算后承压", "state": "current"},
            {"n": "02", "title": "双轨闭环", "desc": "1 个母题打通 A→B→直播→数据", "state": "next"},
            {"n": "03", "title": "可复制", "desc": "连续 4 周复制同一方法", "state": "future"},
            {"n": "04", "title": "品牌复利", "desc": "搜索、复购、资产自然增长", "state": "future"},
        ],
        "gate": "完成 1 个母题单元，并让 A→B→直播→数据 的链路可辨认。",
    },
    "kpis": [
        {"label": "30天成交", "value": "¥1,112.50", "sub": "30 单 · 平均订单 ¥37.08", "tone": "green"},
        {"label": "30天投放", "value": "¥723.86", "sub": "11 天有消耗 / 19 天为 0", "tone": "plain"},
        {"label": "整体支付 ROI", "value": "1.54", "sub": "7 日结算后只有 1.32", "tone": "amber"},
        {"label": "7日结算 ROI", "value": "1.32", "sub": "结算 ¥952.90 · 26 单 · 85.65%", "tone": "amber"},
    ],
    "layers": [
        {"n": "01", "title": "被看见", "status": "缺记忆指标", "tone": "partial", "value": "有曝光，没搜索基线", "detail": "视频展现 2,084；直播间画面 17,421。品牌搜索未测，无法判断是否被记住。"},
        {"n": "02", "title": "被相信", "status": "缺信任指标", "tone": "partial", "value": "有互动，没信任刻度", "detail": "直播画面有 307 条评论、16 个新粉；评论正向度、人设锚点还没录。"},
        {"n": "03", "title": "被购买", "status": "已发生", "tone": "good", "value": "30 单 · ¥1,112.50", "detail": "整体 ROI 1.54；7日结算 ROI 1.32；7日结算 ¥952.90 / 26 单。"},
        {"n": "04", "title": "被留下", "status": "未测", "tone": "none", "value": "复购未知 · 资产卡 0", "detail": "7日结算后仍未测复购；没有复购队列，也没有内容资产入库。"},
    ],
    "daily": daily,
    "chartNotes": [
        {"label": "有消耗的天", "value": "11 / 30", "note": "11/24–12/7 完全没花；12/8 才开始。"},
        {"label": "7日结算 ROI", "value": "1.32", "note": "整体 1.54、1h 净 1.45；再等结算，掉到 1.32。"},
        {"label": "日耗 ≥ ¥50 的 7日ROI", "value": "1.20", "note": "8 天合计；日耗 ≥¥100 的 3 天仅 0.93。"},
    ],
    "materials": {
        "title": "钱和成交，走的是两条路",
        "summary": "30.57% 的消耗贡献 74.97% 的成交；56.52% 的消耗只贡献 20.63%。",
        "mix": [
            {"key": "live", "label": "直播间画面", "spend": 221.27, "spendShare": 30.57, "gmv": 834.00, "gmvShare": 74.97, "orders": 24, "roiLabel": "1h 净 ROI", "roi": "3.50", "roiValue": 3.50, "note": "1条直播间画面素材；另有 16 个新粉、307 条评论。"},
            {"key": "video", "label": "视频", "spend": 409.34, "spendShare": 56.52, "gmv": 229.50, "gmvShare": 20.63, "orders": 5, "roiLabel": "整体 ROI", "roi": "0.56", "roiValue": 0.56, "note": "15 条视频；只有 4 条出单。"},
            {"key": "other", "label": "其他创意", "spend": 93.25, "spendShare": 12.91, "gmv": 49.00, "gmvShare": 4.40, "orders": 1, "roiLabel": "约 ROI", "roi": "0.53", "roiValue": 0.53, "note": "消耗为总量倒算（页面未直接显示）。"},
        ],
        "funnels": [
            {"key": "live", "label": "直播间画面", "impressions": 17421, "clicks": 2166, "orders": 24, "ctr": "12.43%", "cvr": "1.11%", "roi": "3.50", "tone": "deep"},
            {"key": "video", "label": "15 条视频", "impressions": 2084, "clicks": 350, "orders": 5, "ctr": "16.79%", "cvr": "1.43%", "roi": "0.56", "tone": "light"},
        ],
        "videos": {
            "total": 15,
            "spend": 409.34,
            "gmv": 229.50,
            "orders": 5,
            "roi": 0.56,
            "withOrders": 4,
            "top": [
                {"title": "买面膜前，先想清楚这两件事", "spend": 45.20, "orders": 2, "gmv": 59.80, "roi": 1.32, "ctr": "13.11%", "flag": "订单最多"},
                {"title": "一款面膜加不加香精，我们聊了很久", "spend": 95.57, "orders": 1, "gmv": 69.90, "roi": 0.73, "ctr": "17.45%", "flag": "合规复核"},
                {"title": "不想让第一批信任我们的人后悔", "spend": 64.17, "orders": 1, "gmv": 29.90, "roi": 0.47, "ctr": "16.00%", "flag": ""},
                {"title": "越长大，越不想为小事较劲了", "spend": 11.74, "orders": 1, "gmv": 69.90, "roi": 5.95, "ctr": "14.42%", "flag": "仅1单"},
            ],
            "other": {"count": 11, "spend": 192.66, "orders": 0, "gmv": 0.0},
            "note": "15 条视频共消耗 ¥409.34，成交 ¥229.50；11 条 0 单。生活/情绪/感悟内容合计约 ¥143.54，仅 1 单。",
        },
        "controls": {
            "rows": [
                {"label": "素材/人群追投", "count": 7, "spend": 415.31, "orders": 5, "gmv": 229.50, "roi": 0.55},
                {"label": "一键调速", "count": 3, "spend": 251.29, "orders": 1, "gmv": 29.90, "roi": 0.12},
            ],
            "total": {"spend": 666.60, "orders": 6, "gmv": 259.40, "roi": 0.39},
            "note": "两页调控消耗合计 ¥666.60 · 表观 ROI 0.39。与计划总消耗比 92.1%；页面归因可能重叠，仅作风险提示。",
        },
    },
    "dataDomains": [
        {"id": "ad", "n": "01", "title": "投放 · 千川", "status": "ready", "badge": "已接入", "value": "30 天计划明细", "detail": "零外DD直播计划 30 天逐日、15 条视频、直播间画面、素材追投、一键调速。", "ask": "已从后台读取"},
        {"id": "finance", "n": "02", "title": "财务 · 经济线", "status": "missing", "badge": "缺", "value": "完整成本与退款", "detail": "单件实收、生产成本/包材、履约、平台费、全周期退款、佣金、售后、人工。", "ask": "财务 / 创始人"},
        {"id": "live", "n": "03", "title": "直播 · 逐场承接", "status": "partial", "badge": "部分", "value": "只有计划汇总", "detail": "每场平均停留、来源进房、商品点击、成交、新增粉/群、退换。", "ask": "直播负责人 / 抖音罗盘"},
        {"id": "brand", "n": "04", "title": "品牌 · 心智", "status": "missing", "badge": "缺", "value": "品牌搜索基线", "detail": "品牌词搜索量（7 日基线）、目标词排名、UGC；先确认可用数据源。", "ask": "数据 / 操盘手"},
        {"id": "user", "n": "05", "title": "用户 · 复购", "status": "missing", "badge": "缺", "value": "复购队列与回访", "detail": "脱敏订单、新老客、90 日复购；3–5 位买家回访。", "ask": "店铺 / 客服"},
        {"id": "content", "n": "06", "title": "内容 · 双轨", "status": "system", "badge": "系统自生", "value": "0 个母题", "detail": "第 1 个母题启动后自动入库；不需要补旧历史。", "ask": "内容组（启动后）"},
        {"id": "asset", "n": "07", "title": "资产 · 复用", "status": "system", "badge": "系统自生", "value": "0 条资产卡", "detail": "入库后自动记：切片、复用、长尾、人设锚点。", "ask": "内容组（启动后）"},
        {"id": "budget", "n": "08", "title": "预算 · 授权", "status": "partial", "badge": "部分", "value": "计划日预算 30 万", "detail": "需定：月度投流上限、单场止损、审批人、账户日预算。", "ask": "创始人"},
    ],
    "actions": {
        "must": [
            {"tag": "P0", "title": "先设刹车", "desc": "计划日预算 ¥300,000、目标 ROI 6.00，账户日预算不限；开播会自动恢复。先设上限、单场止损、审批人。"},
            {"tag": "P0", "title": "合规复核", "desc": "停/改“它就是舒缓补水的面膜”；“花一两百万”补证据。确认前不放大。"},
            {"tag": "P0", "title": "停无效调控", "desc": "素材追投 ROI 0.55、一键调速 0.12；确认暂停任务是否会随开播恢复。"},
            {"tag": "P1", "title": "补齐经济线", "desc": "拿完整成本算保本 ROI / CAC_max；不要再把 6.00 当业务目标。"},
        ],
        "experiment": {
            "title": "本周唯一增长实验",
            "desc": "先用 1 个母题把 A→B→直播→数据 打通，而不是继续加 15 条泛视频。",
            "steps": [
                {"n": "01", "title": "90 分钟访谈", "desc": "创始人真事实；产出 ≥10 张事实卡"},
                {"n": "02", "title": "1 个母题卡", "desc": "用户问题 × 品牌判断 × 产品证据"},
                {"n": "03", "title": "2A + 2B + 直播", "desc": "A 先发、B 给证；90 分钟主题直播"},
                {"n": "04", "title": "D7 只复盘", "desc": "三本账、一个继续、一个停、一个变量"},
            ],
            "criteria": "完成 1 个母题单元 · 无合规事故 · A/B/直播都有可读数据",
        },
        "notNow": [
            "不按 1.54 的 ROI 放大视频素材",
            "不重启素材追投 / 一键调速",
            "不新增账号或直播场次",
            "不把官方号数据纳入 IP 考核",
        ],
        "migrate": "2027-01-04 前，按官方路径把全域计划迁至乘方。",
    },
    "notes": [
        "数据窗口：2026-11-24 至 2026-12-23；读取时间 2026-12-23 00:47。",
        "数字为平台页面归因值；7日结算字段见原始日数据。7日/14日/30日/90日结算字段在本快照同值，不等于完整财务净利。",
        "所有素材/投放数据仅来自创始人账号零外DD，不含官方号。",
    ],
}

OUT.write_text("window.GROWTH_DATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
print("wrote", OUT, OUT.stat().st_size)
