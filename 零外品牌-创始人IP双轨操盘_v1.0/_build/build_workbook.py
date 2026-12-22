# -*- coding: utf-8 -*-
"""Build the founder-IP dual-track operating workbook (v1.0)."""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "零外品牌-创始人IP双轨工作台_v1.0.xlsx"

CREAM = "FAF7F0"
GREEN = "3B6D11"
GREEN_DARK = "2F5A0C"
GREEN_LIGHT = "EAF3DE"
GREEN_MID = "C0DD97"
RED = "A32D2D"
RED_LIGHT = "FCEBEB"
INPUT = "FFF8DE"
FORMULA = "ECF3E3"
NEUTRAL = "F4EFE4"
FONT_NAME = "微软雅黑"

thin = Side(style="thin", color="D8D0C0")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
NO_BORDER = Border()
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
LEFT_TOP = Alignment(horizontal="left", vertical="top", wrap_text=True)


def fill_for(color: str) -> PatternFill:
    return PatternFill("solid", fgColor=color)


def style_cell(cell, *, fill=None, bold=False, color="333333", size=10, align=LEFT, border=True, italic=False):
    cell.font = Font(name=FONT_NAME, size=size, bold=bold, color=color, italic=italic)
    cell.alignment = align
    if fill:
        cell.fill = fill_for(fill)
    if border:
        cell.border = BORDER


def merge_text(ws, row, text, ncols, *, fill=GREEN, color="FFFFFF", size=10, bold=True, height=24, align=LEFT):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row=row, column=1, value=text)
    style_cell(c, fill=fill, bold=bold, color=color, size=size, align=align, border=False)
    for col in range(2, ncols + 1):
        ws.cell(row=row, column=col).fill = fill_for(fill)
    ws.row_dimensions[row].height = height


def title_block(ws, title, subtitle, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(row=1, column=1, value=title)
    style_cell(c, fill=GREEN, color="FFFFFF", size=17, bold=True, border=False)
    for col in range(2, ncols + 1):
        ws.cell(row=1, column=col).fill = fill_for(GREEN)
    ws.row_dimensions[1].height = 34

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c = ws.cell(row=2, column=1, value=subtitle)
    style_cell(c, fill=GREEN_LIGHT, color=GREEN_DARK, size=10, bold=False, border=False)
    for col in range(2, ncols + 1):
        ws.cell(row=2, column=col).fill = fill_for(GREEN_LIGHT)
    ws.row_dimensions[2].height = 32


def header_row(ws, row, headers, *, height=40, fill=GREEN, color="FFFFFF"):
    for i, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=i, value=h)
        style_cell(c, fill=fill, color=color, bold=True, size=10, align=CENTER)
    ws.row_dimensions[row].height = height


def set_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def paint(ws, min_row, max_row, min_col, max_col, fill):
    for r in range(min_row, max_row + 1):
        for c in range(min_col, max_col + 1):
            ws.cell(row=r, column=c).fill = fill_for(fill)


def outline(ws, min_row, max_row, min_col, max_col):
    for r in range(min_row, max_row + 1):
        for c in range(min_col, max_col + 1):
            ws.cell(row=r, column=c).border = BORDER


def add_list(ws, options, cell_range, *, title="输入不合规", msg="请从下拉列表选择"):
    dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True)
    dv.error = msg
    dv.errorTitle = title
    dv.errorStyle = "stop"
    dv.showErrorMessage = True
    dv.showInputMessage = False
    ws.add_data_validation(dv)
    dv.add(cell_range)
    return dv


def cf_equal(ws, cell_range, value, fill, font_color):
    first = cell_range.split(":")[0]
    ws.conditional_formatting.add(
        cell_range,
        FormulaRule(formula=[f'{first}="{value}"'], fill=fill_for(fill), font=Font(name=FONT_NAME, color=font_color)),
    )


def df(ws, coord, fmt):
    ws[coord].number_format = fmt


def base_sheet(wb, name, title, subtitle, ncols, widths, *, tab=GREEN, zoom=90):
    ws = wb.create_sheet(name)
    ws.sheet_properties.tabColor = tab
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = zoom
    set_widths(ws, widths)
    title_block(ws, title, subtitle, ncols)
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_margins.left = ws.page_margins.right = 0.25
    ws.page_margins.top = ws.page_margins.bottom = 0.35
    ws.oddFooter.center.text = "零外 LINGWAI · 创始人 IP 双轨操盘工作台 v1.0  |  &A  |  第 &P/&N 页"
    return ws


wb = Workbook()
wb.remove(wb.active)
wb.properties.title = "零外 LINGWAI · 创始人 IP 双轨操盘工作台 v1.0"
wb.properties.subject = "创始人 IP 双轨操盘体系：事实、母题、内容、投流、直播、数据、资产"
wb.properties.creator = "零外品牌项目"
wb.properties.description = "与《零外品牌-创始人IP双轨操盘体系 v1.0》配套使用；空白不等于0，待核不得写成事实。"

# =============================================================================
# 00-使用说明
# =============================================================================
ws = base_sheet(
    wb,
    "00-使用说明",
    "零外 LINGWAI｜创始人 IP 双轨操盘工作台 v1.0",
    "A 轨立信 · B 轨给证 · 直播验真 · 数据记账 · 资产复用  ｜  2026-12-23  —  与《零外品牌-创始人IP双轨操盘体系 v1.0》配套使用",
    5,
    [8, 28, 48, 24, 18],
    zoom=95,
)
merge_text(ws, 4, "一句话先记住", 5, fill=GREEN_LIGHT, color=GREEN_DARK, size=10, height=22)
merge_text(ws, 5, "先让值得相信的事被看见，再让被看见的人有地方验证并购买。每一周有母题、每条有证据、每场有承接、每个数有口径。", 5,
           fill=CREAM, color=GREEN_DARK, size=12, bold=True, height=38)

merge_text(ws, 7, "先做这 6 步（不要先开投流）", 5, height=24)
header_row(ws, 8, ["步骤", "你要做的事", "看哪份 / 哪张表", "负责人", "完成标志"], height=30)
steps = [
    ("1", "确认主出镜人、真实称谓、可公开范围；拿到签字/纪要", "01-启动闸门 · 07-创始人访谈提纲", "创始人", "G01/G02 有结论"),
    ("2", "拉现有直播/投放/成交/品牌搜索数据，缺的写无数据", "09-双轨日报 · 10-直播日报 · 11-品牌日度", "操盘手 + 直播/投手", "基线表可填"),
    ("3", "做 90 分钟访谈，把故事变成带证据的事实卡", "03-创始人访谈库 → 02-事实底稿", "操盘手 + 创始人", "≥10 张事实卡"),
    ("4", "选 1 个母题，核对证据/合规，写 2A+2B+1 直播", "04-母题库 · 05-双轨排期 · 08-直播脚本", "操盘手", "母题=可生产"),
    ("5", "按三段式开主题直播；不先卖、不即兴承诺", "08-直播脚本 · 03-直播承接SOP", "直播负责人", "4 周 4 场"),
    ("6", "每日填数、每周复盘、再决定放大或停", "07/06/12/14 · 04-数据SOP", "操盘手 + 投手", "一页结论 + 下周变量"),
]
for r, row in enumerate(steps, start=9):
    for c, val in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=val)
        style_cell(cell, fill=INPUT, size=10, align=LEFT if c in (2, 3) else CENTER)
    ws.row_dimensions[r].height = 34

merge_text(ws, 16, "颜色约定", 5, height=24)
for i, (color, label) in enumerate([
    (GREEN, "标题 / 表头：不要填，改了会丢格式"),
    (INPUT, "浅黄：可以填写的输入格"),
    (FORMULA, "浅绿：自动计算 / 参考，不要覆盖"),
    (RED_LIGHT, "浅红：红线 / 必须确认，先停再查"),
], start=17):
    ws.cell(row=i, column=1).fill = fill_for(color)
    ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=5)
    c = ws.cell(row=i, column=1, value=("    " + label))
    style_cell(c, fill=color, color="FFFFFF" if color in (GREEN, RED) else "333333", size=10)
    ws.row_dimensions[i].height = 24

merge_text(ws, 22, "七条纪律（比填表更重要）", 5, height=24)
rules = [
    "1. 没有事实卡、没有证据的内容，不拍、不发。没有 A 母题的 B 轨，不发。",
    "2. “十年”是美妆渠道经验，不是研发十年；没有自有工厂，不说自有工厂/自研。",
    "3. 功效只按备案原文；“舒缓”只作产品名；不说修护、急救、敏感肌适用、高浓度、无添加。",
    "4. 价格口径未统一（尤其是 35.9/15 片倒挂）前，不拍价格母题、不在直播间即兴报价。",
    "5. A 轨不挂商品、不口播优惠；直播前 20 分钟不卖货；所有内容看三本账，不看单一浏览量。",
    "6. 空白不等于 0；待核不得写成已核；平台归因不是因果；没有数据就写“无数据”。",
    "7. 先跑 1 个母题/周，连续 4 周；没有过闸门不投流、不扩号、不加直播场次。",
]
for r, text in enumerate(rules, start=23):
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(row=r, column=1, value=text)
    style_cell(c, fill=CREAM, size=10, align=LEFT)
    ws.row_dimensions[r].height = 22

merge_text(ws, 31, "工作表导航（共 15 页）", 5, height=24)
header_row(ws, 32, ["序号", "工作表", "用途", "更新频率", "主责"], height=28)
nav = [
    ("00", "00-使用说明", "本页：导航、颜色、纪律", "随版本", "操盘手"),
    ("01", "01-启动闸门", "14 项闸门 / 分级放行 / 启动会签字", "启动前 + 阶段评审", "创始人/操盘手"),
    ("02", "02-事实底稿", "事实卡：可公开 / 证据 / 边界 / 状态", "每周补充", "操盘手"),
    ("03", "03-创始人访谈库", "30 个问题 + 追问 + 记录 + 转事实卡", "访谈时", "操盘手"),
    ("04", "04-母题库", "候选母题：用户问题 / 判断 / A / B / 风险", "每周", "操盘手"),
    ("05", "05-双轨排期", "4 周 × (2A + 2B + 1 场直播)", "每周", "操盘手"),
    ("06", "06-内容资产台账", "资产卡、切片、D1/D3/D7/D30 体检、入库", "发布后 + 周度", "操盘手"),
    ("07", "07-投放测试台账", "测试格 / 预算 / 指标 / 放大-止损", "投放期每日", "投手"),
    ("08", "08-直播脚本", "90 分钟三时段模板 + 场次信息 + 停止线", "每场", "直播负责人"),
    ("09", "09-双轨日报", "轨道×平台每日汇总：内容 / 进房 / 消耗 / 成交", "每日 15 分钟", "操盘手"),
    ("10", "10-直播日报", "每场直播：来源进房 / 停留 / 成交 / 新客 / 退款", "每场", "直播负责人"),
    ("11", "11-品牌日度", "品牌词搜索日度、7 日均值、基线对照", "每日 / 每周", "数据"),
    ("12", "12-周复盘", "12 周趋势 + 本周结论 + 决策记录", "每周五", "操盘手"),
    ("13", "13-指标口径", "所有指标：公式 / 窗口 / 来源 / 用途 / 陷阱", "随时查", "全员"),
    ("14", "14-预算与阈值", "经济线、CAC_max、CAC/ROI、预算三池、放缩规则", "阶段 + 周度", "创始人/投手"),
]
for r, row in enumerate(nav, start=33):
    for c, val in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=val)
        style_cell(cell, fill=CREAM, size=10, align=LEFT if c in (3, 5) else CENTER)
    ws.row_dimensions[r].height = 24

merge_text(ws, 50, "版本说明：本工作台是模板，不包含任何编造的业务事实。黄色输入格里的“已有数据”均标注来源；未标来源的空白请先补证据。开工前先读 01-启动闸门，未过闸门只做内部准备。",
           5, fill=RED_LIGHT, color=RED, size=10, bold=False, height=40)
ws.freeze_panes = "A4"

# =============================================================================
# 01-启动闸门
# =============================================================================
ws = base_sheet(
    wb,
    "01-启动闸门",
    "01 · 启动闸门",
    "硬闸门不过 → 只做内部访谈/试拍，不对外发布、不新增投流。状态必须由证据支撑，不能靠口号；当前状态按 2026-12-03 资料预填，请打开后复核。",
    9,
    [8, 15, 26, 46, 14, 34, 16, 11, 24],
)
merge_text(ws, 4, "A. 启动闸门清单（14 项）", 9, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
header_row(ws, 5, ["编号", "类别", "闸门", "通过标准（可验证）", "当前状态", "当前证据 / 缺口", "负责人", "最晚日期", "备注"], height=42)
gates = [
    ("G01", "身份与事实", "主出镜人确认", "创始人本人（或联合创始人）真实称谓；本人同意连续 8 周参与；书面/会议纪要", "待核", "零外DD已确认为创始人本人账号；长期出镜/称谓与书面承诺待确认", "创始人", "D3", "不得由演员/员工冒充创始人"),
    ("G02", "身份与事实", "十年渠道可公开", "本人确认“10 年美妆渠道”的时间线、至少 3 个可讲案例与证据；公开边界清楚", "待核", "仅 12-02 口述；缺时间线与证据", "创始人 + 操盘手", "D7", "不得改成 10 年研发"),
    ("G03", "身份与事实", "事实卡可生产", "≥10 张事实卡；≥3 张状态=已核可公开；至少 1 个母题可生产", "未开始", "02-事实底稿为空白模板", "操盘手", "D14", "无证据不拍"),
    ("G04", "合规与货品", "合规 P0 关闭", "舒缓功效报告/范围、敏感肌口径、洁面备案功效原文、英文名全平台更正均有结论", "待核", "10-25 记录为 P0；最新未复核", "创始人/合规/开品", "D7", "未关前不使用相关宣称"),
    ("G05", "合规与货品", "在售 / 挂车一致", "当前在售 SKU 与直播/视频链接一致；11 月 H4 查清；洁面是否暂缓有定论", "待核", "12-02 口述两 SKU vs 12-03 审计洁面暂缓", "自营 + 操盘手", "D7", "禁止视频讲面膜、链接挂洁面"),
    ("G06", "合规与货品", "价格口径唯一", "创始人确认当前主推/挂价/促销；35.9/15 渠道与倒挂解决；直播/客服同一版本", "待核", "29.9/12 为 2.49/片；35.9/15 为 2.39/片且渠道未定", "创始人/财务/店铺", "D10", "未解决前不拍价格母题"),
    ("G07", "经济线", "成本与 CAC 上限", "财务确认单笔贡献毛利、保本 ROI、CAC_max（首单）；成本缺项清零", "进行中", "已知 6.6/2.7/5.8%；缺退款率、佣金、售后等", "财务 + 创始人", "D14", "未确认前不设 ROI 目标"),
    ("G08", "数据与组织", "直播 / 投放基线", "≥4 周或可用历史：品牌搜索、直播停留、进房、成交、退款、消耗；缺项写明", "待补", "12-02 口述数据未齐；归因缺失", "直播负责人/投手/数据", "D14", "没有基线只记录不强判"),
    ("G09", "数据与组织", "账号与权限", "主阵地零外DD（创始人本人账号）已确认；千川数据可只读；明确谁可修改预算/出价与审批", "进行中", "2026-12-23确认零外DD=创始人本人账号；只读可见；修改权限/审批人待定", "创始人", "D7", "官方号独立成库，不混算"),
    ("G10", "数据与组织", "核心角色到位", "操盘手、直播负责人、投手、合规最终签核人有名有责", "未开始", "尚未开会确认", "创始人", "D10", "角色不悬空"),
    ("G11", "内容与产能", "真人素材可拍", "主出镜人 + 手机/拍摄协助 + 场景；每周至少 2 小时拍摄/90 分钟直播；不靠旧产品特写混剪", "未开始", "旧素材缺真人/场景；需新拍", "操盘手", "D14", "拍不了真人就不叫创始人 IP"),
    ("G12", "数据与组织", "台账与归因标签", "工作台启用；主题/轨道/版本/日期标签；统一归因窗口", "未开始", "工作台新建", "操盘手 + 投手", "D14", "无标签不投放/不进复盘"),
    ("G13", "预算", "投流上限批准", "月/周投流上限、审批人、止损条件、资金来源书面确认", "未开始", "12-02 称预算未定", "创始人/财务", "投流前", "不挪用内容/KOC 预算"),
    ("G14", "内容与组织", "合规答复与停止线", "高风险 FAQ 有标准答案；主播/中控知道停止线；合规签核人明确", "未开始", "FAQ 待创始人/合规定稿", "操盘手/直播", "D14", "不确定就说不确定"),
]
for r, row in enumerate(gates, start=6):
    for c, val in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=val)
        fill = RED_LIGHT if c == 5 and val in ("待核", "不通过", "未开始") else (INPUT if c in (5, 6, 7, 8, 9) else CREAM)
        style_cell(cell, fill=fill, size=10, align=LEFT if c in (3, 4, 6, 9) else CENTER)
    ws.row_dimensions[r].height = 40
add_list(ws, ["未开始", "进行中", "待核", "待补", "已通过", "不通过", "不适用"], "E6:E19", title="状态", msg="请选择：未开始/进行中/待核/待补/已通过/不通过/不适用")

merge_text(ws, 21, "B. 分级放行规则（按上面的编号执行）", 9, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
header_row(ws, 22, ["级别", "放行动作", "", "必须先通过", "", "说明", "", "", ""], height=32)
ws.merge_cells(start_row=22, start_column=2, end_row=22, end_column=3)
ws.merge_cells(start_row=22, start_column=4, end_row=22, end_column=5)
ws.merge_cells(start_row=22, start_column=6, end_row=22, end_column=9)
release = [
    ("内部准备", "可随时开始（内部）", "G01/G02 可先访谈核实", "只做访谈、事实卡、内部分析；不对外发布、不使用禁用宣称。"),
    ("对外发布单条", "必须全过", "G01 + 该条事实卡已核可公开 + G04/G05/G14 相关项", "没有事实卡、没有合规结论、不是同款产品 → 不发。"),
    ("开创始人主题直播", "发布条件 +", "G08 + G09 + G10 + G11", "先 1 场/周 × 4 周；不扩频、不新开直播间、不加大时长。"),
    ("新增投流测试", "直播条件 +", "G06 + G07 + G12 + G13 + 已跑≥1个完整母题", "默认 D46 后按 P2；B 轨必须过经济线才放大。"),
    ("扩大投流", "全部 +", "P3 经济线成立 + 连续 2 周可归因 + 素材/承接正常", "先加 20–30%，不翻倍；每 2 周复核边际 ROI。"),
    ("加直播场次 / 扩号", "全部 +", "4 场主题直播 + 4 周数据 + 创始人书面同意", "不因单场 GMV 或一条播放高就扩。"),
]
for i, (level, action, gate, note) in enumerate(release, start=23):
    ws.cell(row=i, column=1, value=level)
    ws.cell(row=i, column=2, value=action)
    ws.cell(row=i, column=4, value=gate)
    ws.cell(row=i, column=6, value=note)
    for c in range(1, 10):
        cell = ws.cell(row=i, column=c)
        style_cell(cell, fill=CREAM, size=10, align=LEFT if c in (2, 3, 4, 5, 6, 7, 8, 9) else CENTER)
    ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=3)
    ws.merge_cells(start_row=i, start_column=4, end_row=i, end_column=5)
    ws.merge_cells(start_row=i, start_column=6, end_row=i, end_column=9)
    ws.row_dimensions[i].height = 30

merge_text(ws, 30, "C. 启动会签字确认（模板；请把结论写清楚）", 9, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
header_row(ws, 31, ["#", "决策项", "", "结论 / 批准内容", "", "", "确认人", "", "日期"], height=28)
ws.merge_cells(start_row=31, start_column=2, end_row=31, end_column=3)
ws.merge_cells(start_row=31, start_column=4, end_row=31, end_column=6)
ws.merge_cells(start_row=31, start_column=7, end_row=31, end_column=8)
ws.merge_cells(start_row=31, start_column=9, end_row=31, end_column=9)
signs = [
    "主出镜人 / 对外身份",
    "项目范围（先抖音 + 现有直播/账号）",
    "账号 / 直播 / 店铺 / 数据权限",
    "投流上限、审批人与止损",
    "归因窗口（整月固定）",
    "价格版本 / 主推机制",
    "合规最终签核人 / 停止线",
    "当前主推利基（C1/C2）",
    "90 天复盘日期",
]
for i, item in enumerate(signs, start=32):
    ws.cell(row=i, column=1, value=i - 31)
    ws.cell(row=i, column=2, value=item)
    ws.cell(row=i, column=4, value="")
    ws.cell(row=i, column=7, value="")
    ws.cell(row=i, column=9, value="")
    for c in range(1, 10):
        style_cell(ws.cell(row=i, column=c), fill=INPUT if c >= 4 else CREAM, size=10, align=LEFT if c in (2, 4) else CENTER)
    ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=3)
    ws.merge_cells(start_row=i, start_column=4, end_row=i, end_column=6)
    ws.merge_cells(start_row=i, start_column=7, end_row=i, end_column=8)
    ws.row_dimensions[i].height = 28
ws.freeze_panes = "A6"

# conditional formatting for gates
for val, fill, fc in [("已通过", "EAF3DE", GREEN), ("不通过", "FCEBEB", RED), ("待核", "FFF8DE", "7F6000"), ("待补", "FFF8DE", "7F6000")]:
    cf_equal(ws, "E6:E19", val, fill, fc)

# =============================================================================
# 02-事实底稿
# =============================================================================
ws = base_sheet(
    wb,
    "02-事实底稿",
    "02 · 事实底稿",
    "一张事实卡 = 具体事实 + 证据 + 可公开范围 + 关联判断。先用 03 访谈，再把可公开的填进来；没有证据的写“待核”，不要写成已核。",
    14,
    [8, 12, 38, 14, 30, 24, 22, 30, 16, 22, 12, 14, 16, 24],
)
header_row(ws, 4, ["F-ID", "类型", "一句话事实（可写进内容）", "时间/阶段", "情境/细节", "冲突/取舍", "代价/结果", "证据 / 文件 / 来源", "可公开范围", "关联品牌判断", "关联母题", "状态", "核验人/日期", "备注"], height=42)
facts = [
    ("F001", "创始人经历", "创始人在美妆渠道工作十年（具体年限、岗位、可公开案例待本人确认）", "约 20__—20__（待填）", "", "", "", "本人履历 / 可公开时间线（待补）", "待本人确认", "十年渠道老兵，用选品与踩坑讲真话", "M01-M08", "待核", "创始人", "不得写成 10 年研发；公开前补证据"),
    ("F002", "产品事实", "零外舒缓保湿面膜，28ml×10 片，粤G妆网备字2026255966", "现行", "产品包装 / 备案信息", "", "", "备案号、包装、原备案资料", "可公开", "说事实，不说因果", "M01/M02/M04/M06/M07", "已核可公开", "品牌资料", "舒缓仅作产品名，不作功效"),
    ("F003", "产品事实", "备案功效原文：柔和水润、密集滋润、改善干燥粗糙、清爽沁透补水、焕发水嫩美颜、细嫩光滑", "现行", "备案原文六项", "", "", "备案原文", "可公开", "只说备案原文", "M02/M06/M07", "已核可公开", "品牌资料", "不得加舒缓/修护/急救等"),
    ("F004", "产品事实", "成分表第一位是库拉索芦荟叶水", "现行", "包装背面成分表", "", "", "包装 / 备案", "可公开", "你可以不懂配方，但你能看懂第一行", "M01/M06", "已核可公开", "品牌资料", "不等于高浓度/比水更补水/唯一"),
    ("F005", "产品事实", "零外没有自有工厂；面膜由广东伊美生物科技有限公司 ODM 生产", "现行", "备案人/生产企业为广东伊美", "", "", "公开备案信息 / 包装", "可公开", "品牌方没有工厂，不代表可以把责任外包", "M03", "已核可公开", "品牌资料", "不许说自有工厂/实验室/自研"),
    ("F006", "价格机制", "直播主推 29.9 元/12 片（2.49/片）；39.9 元/10 片为挂价锚点；35.9 元/15 片为日常促销（渠道待确认）", "现行", "价格机制", "35.9/15 与 29.9/12 单片倒挂", "", "D-005 + 12-02 口述", "仅内部（35.9 渠道待定）", "不贵不代表不好，但算术要讲清楚", "M04/M08", "待核", "创始人/财务", "35.9/15 与倒挂未解决前，不拍价格母题、不直播比价"),
    ("F007", "品牌事实", "品牌名零外，英文 LINGWAI；官方主张“向外归零，向内新生”", "现行", "品牌资料", "", "", "品牌硬事实", "可公开", "向外归零，向内新生", "M01-M08", "已核可公开", "品牌资料", "“零外在压力”不是官方释义"),
]
for r, row in enumerate(facts, start=5):
    for c, val in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=val)
        style_cell(cell, fill=CREAM if r < 12 else INPUT, size=10, align=LEFT if c in (3, 5, 6, 7, 8, 10, 14) else CENTER)
    ws.row_dimensions[r].height = 46
for r in range(12, 42):
    for c in range(1, 15):
        cell = ws.cell(row=r, column=c, value=None)
        style_cell(cell, fill=INPUT, size=10, align=LEFT if c in (3, 5, 6, 7, 8, 10, 14) else CENTER)
    ws.row_dimensions[r].height = 30
add_list(ws, ["创始人经历", "行业观察", "产品事实", "用户反馈", "品牌事件", "价格机制", "其他"], "B5:B41")
add_list(ws, ["可公开", "待本人确认", "需脱敏", "仅内部", "禁止"], "I5:I41")
add_list(ws, ["已核可公开", "仅内部", "待核", "不可说"], "L5:L41", title="事实状态", msg="已核可公开/仅内部/待核/不可说")
for val, fill, fc in [("已核可公开", "EAF3DE", GREEN), ("仅内部", "FFF8DE", "7F6000"), ("待核", "FFF8DE", "7F6000"), ("不可说", "FCEBEB", RED)]:
    cf_equal(ws, "L5:L41", val, fill, fc)
ws.freeze_panes = "C5"
ws.auto_filter.ref = "A4:N41"

# =============================================================================
# 03-创始人访谈库
# =============================================================================
ws = base_sheet(
    wb,
    "03-创始人访谈库",
    "03 · 创始人访谈库（90 分钟）",
    "这是题库，不是审讯表：先问“发生了什么”，再追“有什么能证明”。优先问 Q01、Q06、Q10、Q12、Q15、Q17、Q22、Q25、Q26、Q29、Q30。访谈完 24 小时内转成 02-事实底稿。",
    9,
    [7, 14, 52, 30, 26, 26, 14, 12, 12],
)
header_row(ws, 4, ["Q-ID", "模块", "访谈问题", "追问方向", "要拿到的资产", "记录摘要（访谈时填）", "事实卡 IDs", "状态", "日期"], height=38)
questions = [
    ("Q01", "这十年", "你最早进入美妆行业是哪一年？第一份工作/第一个岗位是什么？", "具体做什么渠道？当时负责什么指标？", "可核实的时间线起点"),
    ("Q02", "这十年", "从入行到现在，按阶段讲一遍你的渠道/岗位经历。哪几年影响最大？", "每一段的公司/岗位/渠道；哪些能公开、哪些要匿名", "十年渠道时间线（不是研发）"),
    ("Q03", "这十年", "你做过最“卖得动”的一个产品/活动是什么？当时为什么卖得动？", "哪部分其实是渠道/流量/价格的作用？", "行业观察 + 一个具体案例"),
    ("Q04", "这十年", "哪一句话/一条规则你一直记到现在？", "谁说的？哪件事之后？", "品牌判断的种子"),
    ("Q05", "这十年", "别人说你“懂行”，具体懂哪件事？希望人们因什么记住你？", "不要只答“专业/靠谱”，要一个例子", "人设锚点候选"),
    ("Q06", "踩坑与代价", "这十年里，你做过最错的一个判断是什么？当时怎么想、后来怎么发现、损失了什么？", "时间、地点、金额（可脱敏）、谁参与、有什么记录", "A 轨核心故事：踩坑/代价/证据"),
    ("Q07", "踩坑与代价", "有没有一次，你被销量/老板/客户/渠道逼着做不对的事？后来呢？", "当时要写/要卖的是什么？谁拍的板？", "A 轨：原则与压力"),
    ("Q08", "踩坑与代价", "有没有一次，你坚持了一个后来证明正确的决定？你为它付出了什么代价？", "当时反对的人、损失、你拿什么坚持", "A 轨：选择与代价"),
    ("Q09", "踩坑与代价", "你和工厂/供应链/合作方之间，最激烈的一次冲突是什么？", "争执点、结果、打样件/照片/记录", "M03 的证据与产品责任"),
    ("Q10", "踩坑与代价", "有没有一次，你为了合规/不骗人/不夸大，放弃了一个能赚钱的机会？", "当时想写的那句话是什么？为什么不能写？谁删的？", "《这次我为什么说不》"),
    ("Q11", "踩坑与代价", "哪一次让你觉得这个行业可以更诚实一点？哪一次又觉得很难？", "具体行为、具体人、具体结果", "行业观察 / 价值观"),
    ("Q12", "产品决策", "为什么先做面膜？最早想做几个 SKU？现在到底在售哪几个 SKU？", "洁面是暂停还是继续？谁确认？", "M05；当前在售状态澄清"),
    ("Q13", "产品决策", "为什么这款面膜的第一位成分是库拉索芦荟叶水？备选是什么？谁拍板？", "当时最担心什么？有没有配方/成本对比记录？", "M01 的决策事实"),
    ("Q14", "产品决策", "为什么是 28ml、10 片？为什么不是其他规格/片数？", "28ml 指什么？指给我看包装原文", "规格取舍 + 可拍证据"),
    ("Q15", "产品决策", "价格：39.9、29.9、35.9 各是什么角色？35.9 在哪个渠道卖？为什么比 29.9 单片便宜？", "哪个是当前主推？谁能统一？为什么倒挂？", "M04/M08；价格机制唯一版本"),
    ("Q16", "产品决策", "成本：6.6 元/盒、2.7 元/件、平台 5.8% 准确吗？还缺哪些成本？", "包材、退款、售后、佣金、团队成本", "G07 经济线；公开范围"),
    ("Q17", "产品决策", "有没有一次，为了成本/包装/香味/肤感/备案要求，砍掉了你很喜欢的东西？", "砍了什么？谁反对？怎么定？有什么凭据？", "产品取舍的细节"),
    ("Q18", "产品决策", "品牌方和工厂怎么分工？你怎么验收？哪些文件可公开？", "品牌负责什么、工厂负责什么；资质/报告", "M03；可公开证据清单"),
    ("Q19", "产品决策", "哪一条用户反馈/退货/投诉改变了你的看法？", "有脱敏原始记录吗？当事人授权？", "M06《用户给我上的一课》"),
    ("Q20", "产品决策", "如果只能说三条产品事实，是哪三条？为什么不是更好听的卖点？", "每条事实的证据是什么？哪条不能延伸？", "B 轨证据排序"),
    ("Q21", "不敢写的话", "你见过最好卖、但你觉得最不能写的话是什么？为什么它好卖？", "在什么产品/渠道见过？代价是什么？", "M02/M07 的故事背景"),
    ("Q22", "不敢写的话", "“舒缓、修护、急救”在你的产品里是什么关系？哪句能说、哪句不能说？", "名字与功效的区别；用户的误解", "M02/M07；法务预审"),
    ("Q23", "不敢写的话", "有没有一次，你们想写的功效备案里没有？后来怎么改的？", "原标题/改后文案、谁拍板、损失", "克制/合规的真实事件"),
    ("Q24", "不敢写的话", "“敏感肌适用”和“敏感肌建议先在耳后试”，为什么必须选后者？用户不满怎么办？", "当时谁坚持？有投诉/售后吗？", "敏感肌标准答复"),
    ("Q25", "不敢写的话", "直播被问“敷完会不会还是干”，你的真实回答是什么？哪些话不能为了成交说？", "如果你自己也没法保证，你会怎么讲？", "M06 的标准答疑"),
    ("Q26", "品牌与证据", "“向外归零，向内新生”对你个人意味着什么？讲一个真实瞬间，不要背释义。", "哪个时刻让你有体感？", "品牌价值观的真实故事"),
    ("Q27", "品牌与证据", "三句品牌话术哪句你最有体感？为什么？", "十年里哪件事证明或反证了它？", "品牌判断 + 故事"),
    ("Q28", "品牌与证据", "你希望三个月后用户记住零外什么、记住你什么？最不希望被贴什么标签？", "如果只能留一个锚点，是哪一个？", "人设锚点 / 不做什么"),
    ("Q29", "品牌与证据", "“十年”具体指哪十年？哪些经历可公开、哪些要匿名？有什么证据？", "列出每一段、证明人、可公开级别", "G02 / F001 的核验"),
    ("Q30", "品牌与证据", "能带来哪些旧物件/文件？下次何时能拍？能给多少时间？", "旧包装、打样单、旧文案、工牌、记录", "拍摄清单 + 时间承诺"),
]
for r, (qid, module, q, follow, asset) in enumerate(questions, start=5):
    vals = [qid, module, q, follow, asset, "", "", "未问", ""]
    for c, val in enumerate(vals, start=1):
        cell = ws.cell(row=r, column=c, value=val)
        fill = CREAM if c <= 5 else INPUT
        style_cell(cell, fill=fill, size=10, align=LEFT if c in (3, 4, 5, 6) else CENTER)
    ws.row_dimensions[r].height = 42
add_list(ws, ["未问", "已问待整理", "已形成事实卡", "不适用"], "H5:H34", title="访谈状态", msg="未问/已问待整理/已形成事实卡/不适用")
for val, fill, fc in [("已形成事实卡", "EAF3DE", GREEN), ("已问待整理", "FFF8DE", "7F6000"), ("不适用", "F4EFE4", "666666")]:
    cf_equal(ws, "H5:H34", val, fill, fc)
ws.freeze_panes = "C5"
ws.auto_filter.ref = "A4:I34"

# =============================================================================
# 04-母题库
# =============================================================================
ws = base_sheet(
    wb,
    "04-母题库",
    "04 · 母题库",
    "候选 ≠ 可生产。只有事实卡、证据、合规与直播可行性都过线，状态才改为“可生产”，才允许进入 05-双轨排期。下面 8 个是种子母题，需访谈确认后才可拍。",
    13,
    [8, 28, 24, 36, 36, 28, 24, 14, 30, 30, 16, 12, 9],
)
header_row(ws, 4, ["母题ID", "母题（用户会问/搜的问题）", "核心判断（一句话）", "A 轨主片角度 / 栏目", "B 轨产品证据", "直播承接点", "目标场景 / 搜索词（待验证）", "事实卡 IDs", "需要补的缺口", "不能说的话", "当前状态", "负责人", "周次"], height=42)
themes = [
    ("M01", "成分表第一行不是水，代表什么？", "你可以不懂配方，但你能看懂第一行。", "《这次我为什么说不》/《当年没人告诉我》：十年渠道看成本表，为什么自己定产品时先看第一行；讲一次选择与代价。", "包装成分表第一行：库拉索芦荟叶水；备案/标签可拍；说明“第一行不等于高浓度”。", "拆包装逐行读第一行；回答“第一行能说明/不能说明什么”。", "成分表第一位、芦荟叶水面膜、面膜怎么选", "F002,F004", "补一条创始人“为什么选芦荟叶水、放弃了什么”的事实卡", "唯一/第一好/高浓度/比水更补水/纯芦荟", "候选-待事实核验", "操盘手", ""),
    ("M02", "一句能多卖货的话，为什么不敢写？", "说事实，不说因果；有些话我担不起。", "《这次我为什么说不》：团队曾想写一个更好卖的卖点，最后因为证据/备案删掉；讲审稿与代价。", "备案 6 项功效原文；展示“产品名不是功效”；不说禁用词。", "创始人现场回答“能/不能承诺什么”；高风险，法务预审。", "面膜备案功效、舒缓面膜是什么意思", "F003", "补删词/审稿经历 + 法务预审", "舒缓作功效/修护/急救/敏感肌适用/绝对化", "候选-待事实核验", "操盘手", ""),
    ("M03", "没有自己的工厂，怎么做产品？", "品牌方没有工厂，不代表可以把责任外包。", "《做品牌后才明白的账》：渠道老兵怎么选厂、打样、验收；不装自有工厂。", "公开备案信息显示生产企业；产品规格/标签；可公开资质。", "读备案信息；讲品牌负责的环节；不泄露合同。", "ODM 面膜、自有工厂、零外生产", "F005", "补一次选厂/打样/验收经历；确认可公开范围", "自有工厂/自有实验室/自研/大牌同厂", "候选-待事实核验", "操盘手", ""),
    ("M04", "为什么我把价格算到每片？", "不贵不代表不好，但算术要讲清楚。", "《做品牌后才明白的账》：渠道十年见过的价格机制；把促销写成算式，而不是口号。", "直播主推 29.9/12 片 = 2.49/片；挂价 39.9/10 = 3.99；35.9/15 挂起，不用。", "算单片价；解释机制；先解决倒挂。", "29.9 元面膜、面膜每片多少钱、平价面膜", "F006", "创始人确认价格唯一版本；35.9 渠道/倒挂解决；补定价取舍事实卡", "亏本/最低/平替/原价/35.9 比价", "暂停-待价格口径", "操盘手", ""),
    ("M05", "为什么先只做一盒，不铺一堆新品？", "少一点，才有可能把一件事做好。", "《这次我为什么说不》：渠道里见过铺货与复购的账；为什么忍住不扩。", "面膜备案/规格/28ml×10；当前 SKU 状态需确认；不拿暂停的洁面凑数。", "用实物讲为什么保留/砍掉；不评价竞品。", "面膜怎么选、平价面膜、只做一款", "F002", "确认当前 SKU 状态；补砍产品线/定 SKU 的故事", "唯一在售/不铺货/只做一款（若洁面仍在售）", "候选-待事实核验", "操盘手", ""),
    ("M06", "敷完还是会干吗？", "我不能承诺你一定不干，只能把我敢负责的事实说清楚。", "《用户给我上的一课》：一次面对用户失望/质疑，为什么不敢承诺“明天不干”；讲清能负责的边界。", "备案原文“改善干燥粗糙、密集滋润”；28ml/膜布展示；明确个体差异。", "回答“敷完会干吗”；不承诺时点；退换/售后口径。", "面膜敷完还是干、补水面膜、面膜多久见效", "F003,F004", "补一次真实用户反馈（授权）或创始人面对质疑的经历", "敷完不干/明天不卡粉/急救/立刻/保证", "候选-待事实核验", "操盘手", ""),
    ("M07", "为什么我们不敢把“舒缓”当功效讲？", "名字可以叫舒缓，话不能越过备案。", "《这次我为什么说不》：一个能多卖的词，为什么不能当功效承诺；创始人/团队如何决定。", "产品名与备案六项原文并列；讲清“名称≠功效宣称”；高风险，需法务。", "仅做预审过的文字/问答；不做即兴；不投流。", "舒缓面膜是什么意思、面膜功效备案", "F003,F007", "法务/合规预审 + 创始人删词经历", "舒缓敏感/修护/抗敏/急救/任何功效延伸", "候选-待事实核验", "操盘手", ""),
    ("M08", "便宜就只能将就吗？", "不贵不代表不好。", "《当年没人告诉我》：渠道十年里的平价生意；为什么愿意把成本花在看不见的地方；不卖惨。", "价格算术 + 备案 + 规格；第三方检测/资质如可公开；不点名品牌。", "把账算给用户看；不与大牌对比；价格口径先统一。", "平价面膜值得买吗、便宜面膜、面膜性价比", "F002,F006", "补一次被压价/坚持不降配的事实卡；确认可公开成本范围；解决价格倒挂", "平替/大牌同款/性价比之王/亏本/绝对化", "暂停-待价格口径", "操盘手", ""),
]
for r, row in enumerate(themes, start=5):
    for c, val in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=val)
        style_cell(cell, fill=CREAM, size=10, align=LEFT if c in (2, 3, 4, 5, 6, 7, 9, 10) else CENTER)
    ws.row_dimensions[r].height = 82
for r in range(13, 23):
    for c in range(1, 14):
        style_cell(ws.cell(row=r, column=c), fill=INPUT, size=10, align=LEFT if c in (2, 3, 4, 5, 6, 7, 9, 10) else CENTER)
    ws.row_dimensions[r].height = 30
add_list(ws, ["候选-待事实核验", "可生产", "已排期", "已发布", "暂停-待价格口径", "暂停", "废弃"], "K5:K22", title="母题状态", msg="候选-待事实核验/可生产/已排期/已发布/暂停-待价格口径/暂停/废弃")
for val, fill, fc in [("可生产", "EAF3DE", GREEN), ("已排期", "C0DD97", GREEN_DARK), ("已发布", "C0DD97", GREEN_DARK), ("暂停-待价格口径", "FCEBEB", RED), ("废弃", "FCEBEB", RED)]:
    cf_equal(ws, "K5:K22", val, fill, fc)
ws.freeze_panes = "C5"
ws.auto_filter.ref = "A4:M22"

# =============================================================================
# 05-双轨排期
# =============================================================================
ws = base_sheet(
    wb,
    "05-双轨排期",
    "05 · 双轨排期（4 周模板）",
    "标准周：2 条 A + 2 条 B + 1 场 90 分钟主题直播。A 先发，B 至少晚 24 小时；先填母题 ID，再排内容；日期和发布时段以实际账号/直播排期为准。",
    15,
    [8, 7, 12, 14, 16, 9, 10, 12, 22, 16, 28, 16, 18, 12, 12],
)
header_row(ws, 4, ["周次", "日序", "日期", "时段（示例）", "内容位", "轨道", "母题ID", "内容ID", "形态", "事实卡IDs", "收口 / CTA", "平台 / 账号", "负责人", "合规审核", "状态"], height=36)
week_slots = [
    ("D1", "周三 20:00", "A 主片", "A轨", "60–90s 口播 / 图文", "评论 / 关注，不挂商品", "创始人 / 操盘手"),
    ("D2", "周四 12:00", "A 切片", "A轨", "30–45s 切片", "评论追问 / 关注", "操盘手"),
    ("D3", "周五 20:00", "B 主片", "B轨", "45–60s 证据", "预约直播 / 商品（按规则）", "操盘手"),
    ("D4", "周六 12:00", "B 问答", "B轨", "20–45s FAQ 切片", "直播预约", "操盘手"),
    ("D5", "周六 20:00", "主题直播", "直播", "90 分钟三时段", "直播承接", "直播负责人"),
]
row = 5
for week in range(1, 5):
    for day, slot, content, track, fmt, cta, owner in week_slots:
        vals = [f"W{week}", day, "", slot, content, track, "M__", "", fmt, "", cta, "抖音（待定）", owner, "待审", "待排"]
        for c, val in enumerate(vals, start=1):
            cell = ws.cell(row=row, column=c, value=val)
            style_cell(cell, fill=INPUT, size=10, align=CENTER if c in (1, 2, 4, 6, 7, 8, 14, 15) else LEFT)
        ws.row_dimensions[row].height = 30
        row += 1
add_list(ws, ["A轨", "B轨", "直播"], "F5:F24", title="轨道", msg="A轨/B轨/直播")
add_list(ws, ["待排", "脚本中", "已拍", "剪辑中", "待审", "已排", "已发布", "暂停"], "O5:O24", title="状态", msg="请选择排期状态")
add_list(ws, ["待审", "通过", "不通过", "待法务"], "N5:N24", title="合规审核", msg="待审/通过/不通过/待法务")
for val, fill, fc in [("已发布", "EAF3DE", GREEN), ("通过", "EAF3DE", GREEN), ("暂停", "FCEBEB", RED), ("不通过", "FCEBEB", RED)]:
    cf_equal(ws, "O5:O24", val, fill, fc)
    cf_equal(ws, "N5:N24", val, fill, fc)

# 本周进度小卡（看板）：根据固定行填充自动计数
ws.merge_cells("A27:E27")
ws["A27"] = "每周结构校验（自动）"
style_cell(ws["A27"], fill=GREEN_LIGHT, color=GREEN_DARK, bold=True)
for col in range(2, 6):
    ws.cell(row=27, column=col).fill = fill_for(GREEN_LIGHT)
checks = [
    ("W1 A 条数", '=COUNTIFS($A$5:$A$24,"W1",$F$5:$F$24,"A轨")'),
    ("W1 B 条数", '=COUNTIFS($A$5:$A$24,"W1",$F$5:$F$24,"B轨")'),
    ("W1 直播场次", '=COUNTIFS($A$5:$A$24,"W1",$F$5:$F$24,"直播")'),
    ("标准应为", "2A / 2B / 1 直播"),
]
for i, (label, formula) in enumerate(checks, start=28):
    ws.cell(row=i, column=1, value=label)
    ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=2)
    ws.cell(row=i, column=3, value=formula)
    ws.merge_cells(start_row=i, start_column=3, end_row=i, end_column=5)
    for c in range(1, 6):
        style_cell(ws.cell(row=i, column=c), fill=FORMULA if i < 31 else CREAM, size=10, align=LEFT)
    ws.row_dimensions[i].height = 24
ws.freeze_panes = "F5"
ws.auto_filter.ref = "A4:O24"

# =============================================================================
# 06-内容资产台账
# =============================================================================
ws = base_sheet(
    wb,
    "06-内容资产台账",
    "06 · 内容资产台账",
    "五项齐全才入库：① 事实来源/证据 ② 原始素材+时间码 ③ 合规结论 ④ 可切片清单 ⑤ 发布链接与数据。曝光为累计值；D1/D3/D7/D30 四次体检，不必日日记单条。",
    33,
    [9, 8, 8, 10, 9, 11, 11, 22, 12, 24, 9, 7, 8, 7, 8, 8, 8, 8, 10, 9, 9, 8, 8, 8, 9, 9, 8, 9, 8, 8, 8, 8, 20],
)
asset_headers = [
    "资产ID", "母题ID", "轨道", "内容ID", "平台", "账号", "发布日期", "内容链接", "事实卡IDs",
    "原始素材路径/时间码", "合规结论", "可切片数", "已上架切片", "复用次数", "D1曝光", "D3曝光",
    "D7曝光", "D30曝光", "D8–D30曝光", "D7播放量", "D7互动数", "互动率", "D7新增关注", "D7主页访问",
    "关注转化率", "有效评论数", "正向评论数", "正向度", "人设锚点评论", "人设提及率", "入库验收", "资产结论", "备注",
]
header_row(ws, 4, asset_headers, height=48)
formula_cols = {19: "=IF(OR(Q{r}=\"\",R{r}=\"\"),\"\",R{r}-Q{r})", 22: "=IFERROR(U{r}/T{r},\"\")", 25: "=IFERROR(W{r}/X{r},\"\")",
                28: "=IFERROR(AA{r}/Z{r},\"\")", 30: "=IFERROR(AC{r}/Z{r},\"\")"}
for r in range(5, 65):
    for c in range(1, 34):
        if c in formula_cols:
            value = formula_cols[c].format(r=r)
            fill = FORMULA
        else:
            value = None
            fill = INPUT
        cell = ws.cell(row=r, column=c, value=value)
        style_cell(cell, fill=fill, size=10, align=CENTER if c in (1, 2, 3, 4, 5, 6, 7, 11, 12, 13, 14, 31, 32) else LEFT)
    ws.row_dimensions[r].height = 28
for col in (22, 25, 28, 30, 2, 3, 4, 5, 6, 7, 11, 31, 32):
    for r in range(5, 65):
        ws.cell(row=r, column=col).number_format = "0.0%" if col in (22, 25, 28, 30) else "General"
for r in range(5, 65):
    ws.cell(row=r, column=7).number_format = "yyyy-mm-dd"
add_list(ws, ["A轨", "B轨", "直播", "其他"], "C5:C64", title="轨道", msg="A轨/B轨/直播/其他")
add_list(ws, ["通过", "待审", "不通过"], "K5:K64", title="合规结论", msg="通过/待审/不通过")
add_list(ws, ["未入库", "待补", "已入库", "停用"], "AE5:AE64", title="入库验收", msg="未入库/待补/已入库/停用")
add_list(ws, ["主推资产", "常青资产", "测试中", "停用"], "AF5:AF64", title="资产结论", msg="主推资产/常青资产/测试中/停用")
for val, fill, fc in [("已入库", "EAF3DE", GREEN), ("通过", "EAF3DE", GREEN), ("停用", "FCEBEB", RED), ("不通过", "FCEBEB", RED), ("待审", "FFF8DE", "7F6000"), ("待补", "FFF8DE", "7F6000")]:
    cf_equal(ws, "AE5:AE64", val, fill, fc)
    cf_equal(ws, "K5:K64", val, fill, fc)
ws.freeze_panes = "C5"
ws.auto_filter.ref = "A4:AG64"

# =============================================================================
# 07-投放测试台账
# =============================================================================
ws = base_sheet(
    wb,
    "07-投放测试台账",
    "07 · 投放测试台账",
    "一个测试格 = 1 母题 × 1 轨道 × 1 变量 × 1 定向层。A 轨看触达/互动/搜索，不用 GMV ROI 判生死；B 轨看进房、CAC、GMV ROI。先设预算上限，再跑；样本 <10 单只写方向。",
    37,
    [9, 11, 11, 8, 7, 28, 16, 12, 22, 16, 13, 11, 12, 12, 11, 11, 12, 10, 10, 10, 10, 10, 12, 12, 11, 22, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12],
)
test_headers = [
    "测试ID", "开始日期", "结束日期", "母题ID", "轨道", "假设（只改一个变量）", "版本 / 素材ID", "定向层", "投放计划名",
    "投放目标", "计量口径（UV/次数）", "归因窗口", "预算上限（元）", "消耗（元）", "曝光", "播放量/UV", "点击/组件点击",
    "3秒播放量", "完播量", "直播进房UV", "成交人数", "新客成交人数", "成交金额（元）", "退款金额（元）", "结果判定", "下一步",
    "备注", "CPM", "CTR", "3秒率", "完播率", "进房率", "进房成本", "新客CAC", "GMV ROI", "退款率", "是否超预算",
]
header_row(ws, 4, test_headers, height=52)
test_input_count = 27
for r in range(5, 55):
    for c in range(1, 38):
        cell = ws.cell(row=r, column=c)
        if c <= test_input_count:
            fill = INPUT
        else:
            fill = FORMULA
        style_cell(cell, fill=fill, size=10, align=CENTER if c in (1, 2, 3, 4, 5, 11, 12, 25) else LEFT)
    # formulas
    ws.cell(row=r, column=28, value=f'=IFERROR(N{r}/O{r}*1000,"")')  # CPM
    ws.cell(row=r, column=29, value=f'=IFERROR(Q{r}/O{r},"")')     # CTR
    ws.cell(row=r, column=30, value=f'=IFERROR(R{r}/P{r},"")')     # 3s rate
    ws.cell(row=r, column=31, value=f'=IFERROR(S{r}/P{r},"")')     # completion
    ws.cell(row=r, column=32, value=f'=IFERROR(T{r}/P{r},"")')     # entry rate
    ws.cell(row=r, column=33, value=f'=IFERROR(N{r}/T{r},"")')     # entry cost
    ws.cell(row=r, column=34, value=f'=IFERROR(N{r}/V{r},"")')     # new CAC
    ws.cell(row=r, column=35, value=f'=IFERROR(W{r}/N{r},"")')     # ROI
    ws.cell(row=r, column=36, value=f'=IFERROR(X{r}/W{r},"")')     # refund
    ws.cell(row=r, column=37, value=f'=IF(M{r}="","",IF(N{r}>M{r},"是","否"))')  # over cap
    ws.row_dimensions[r].height = 30
    for c, fmt in [(13, "0.00"), (14, "0.00"), (23, "0.00"), (24, "0.00"), (28, "0.00"), (33, "0.00"), (34, "0.00"), (35, "0.00"), (29, "0.0%"), (30, "0.0%"), (31, "0.0%"), (32, "0.0%"), (36, "0.0%")]:
        ws.cell(row=r, column=c).number_format = fmt
    ws.cell(row=r, column=2).number_format = "yyyy-mm-dd"
    ws.cell(row=r, column=3).number_format = "yyyy-mm-dd"
add_list(ws, ["A轨", "B轨"], "E5:E54", title="轨道", msg="A轨或B轨")
add_list(ws, ["测试中", "放大", "观察", "止损", "立即停", "样本不足", "待归因"], "Y5:Y54", title="结果判定", msg="请选择判定")
for val, fill, fc in [("放大", "EAF3DE", GREEN), ("测试中", "FFF8DE", "7F6000"), ("观察", "FFF8DE", "7F6000"), ("止损", "FCEBEB", RED), ("立即停", "FCEBEB", RED), ("样本不足", "F4EFE4", "666666")]:
    cf_equal(ws, "Y5:Y54", val, fill, fc)
ws.freeze_panes = "F5"
ws.auto_filter.ref = "A4:AK54"

# =============================================================================
# 08-直播脚本
# =============================================================================
ws = base_sheet(
    wb,
    "08-直播脚本",
    "08 · 直播脚本｜90 分钟三段式",
    "【】必须替换为已核事实；没有的事实不要补。本场先在现有抖音自播场内做 90 分钟主题段，不新开直播间；每场复制本页使用。",
    11,
    [12, 8, 8, 15, 15, 20, 64, 24, 24, 26, 16],
)
merge_text(ws, 4, "场次信息（开播前填）", 11, fill=GREEN_LIGHT, color=GREEN_DARK, height=22)
meta = [
    ("日期", "", "场次ID", "", "母题ID", "", "主播", ""),
    ("助播", "", "中控", "", "场控/数据", "", "目标 / 基线", ""),
]
for r, row in enumerate(meta, start=5):
    for idx in range(0, 8, 2):
        label, val = row[idx], row[idx + 1]
        c1 = ws.cell(row=r, column=idx + 1, value=label)
        style_cell(c1, fill=CREAM, size=10, bold=True)
        c2 = ws.cell(row=r, column=idx + 2, value=val)
        style_cell(c2, fill=INPUT, size=10)
    ws.row_dimensions[r].height = 26
merge_text(ws, 8, "开播前必查（逐项确认）：☐ 事实卡已核可公开  ☐ 合规预审通过  ☐ 价格口径唯一  ☐ 链接/库存/优惠已核  ☐ 商品与内容同款  ☐ FAQ 有标准答案  ☐ 三段流程/上链接时点已告知中控  ☐ 数据基线已记  ☐ 录屏/切片/脱敏已安排  ☐ 售后知道本场机制",
           11, fill=RED_LIGHT, color=RED, size=10, bold=False, height=48, align=LEFT)
merge_text(ws, 10, "90 分钟脚本骨架（A 轨先讲信，20 分钟后才上商品；晚到流量每 15 分钟补课）", 11, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
script_headers = ["段落", "起(min)", "止(min)", "环节", "对应流量", "目标", "主播动作 / 话术骨架（【】=待填真实事实）", "道具 / 证据", "观察 / 通过标准", "合规红线", "实际记录"]
header_row(ws, 11, script_headers, height=42)
script = [
    ("心智承接", 0, 3, "冷开场：不先卖", "A 轨泛兴趣", "留住；预告差异", "“今天这场先不讲价格。先讲一句我们一直没敢随便讲的话：____。如果你只是想领券可以先等等；想听真话的先留下来。”", "无；人物正对镜头", "前 3 秒留存 / 停留", "不报价、不挂商品、不制造焦虑", ""),
    ("心智承接", 3, 8, "身份交代（可验证）", "A 轨 / 推荐", "建立资格", "“我在美妆渠道做了十年，不是做研发的。____ 是我以前亲历的一个坑。”", "旧物件 / 样品", "评论“懂行/真实”类", "不得说十年研发/自有工厂", ""),
    ("心智承接", 8, 15, "母题故事现场版", "A 轨核心", "理解取舍", "用一处真实细节讲两个选择：____ 能多卖，____ 才对得起证据；当时我们选了____，代价是____。", "旧包装/打样单/旧文案", "平均停留；评论区共鸣", "不编故事、不煽情、不拉踩", ""),
    ("心智承接", 15, 18, "收成一句判断", "A 轨", "留下可复述的品牌判断", "“所以零外做产品，会先把____放在前面。我们信的是：____。”", "产品/包装", "评论复述判断", "判断不能越过品牌事实", ""),
    ("心智承接", 18, 20, "抛问题 + 过渡", "A 轨", "互动；转证据", "“你有没有遇到过____？公屏打有/没有。接下来只看证据：为什么当时这样选。”", "无", "互动数；无硬卖", "不突然上链接", ""),
    ("产品转化", 20, 24, "30 秒补课", "晚到流量", "让新人听懂", "“刚进来的朋友补个课：今天讲【母题】。接下来你看三样：包装/备案上的【原文】、【演示】、今天【已批准机制】。不用急着买，先看证据。”", "包装/备案原件", "新进来的人停留", "只讲已核事实", ""),
    ("产品转化", 24, 32, "证据一：标签/备案", "B 轨高意向", "事实可核对", "手指沿包装逐行读【原文】。说清“能证明什么、不能证明什么”；“第一行不等于高浓度”。", "包装背面/备案原件", "商品点击；提问是否对题", "只读备案原文；不说舒缓/修护/急救等", ""),
    ("产品转化", 32, 40, "证据二：质地/规格/使用", "B 轨 / A 轨留下的人", "看得见的体验", "实拍 28ml/膜布/开袋/使用步骤；展示真实状态；个体差异提示。", "实物/量杯/盘子/使用步骤卡", "评论问题；停留", "不做前后对比、不保证效果", ""),
    ("产品转化", 40, 45, "证据三：价格机制", "B 轨 / 高意向", "算得清", "“今天直播机制是【经确认的官方价格】。折合每片____。为什么这样定：____（只讲可公开事实）。”", "手写算式/链接页面", "商品点击；订单", "不说亏本/最低/原价；不提 35.9 未确认口径", ""),
    ("产品转化", 45, 60, "第二轮：回主线 + 证据 + 下单", "晚到流量", "重复承接", "“刚进来的再补一次课：……；今天____号链接是【已批准机制】，按需买。” 重复证据，不重复造焦虑。", "同上", "进房来源；成交", "价格/证据版本必须同一", ""),
    ("产品转化", 60, 65, "异议快答", "B 轨 / 高意向", "清障", "只从标准 FAQ 抽 2–3 条：敷完会干吗 / 为什么便宜 / 敏感肌 / 没有工厂？——按标准答案。", "FAQ 卡", "问题解决率；停留", "不确定就说“我核实后回复”，不即兴", ""),
    ("联动升维", 65, 70, "回扣母题，讲品牌为什么", "全场", "从产品升到品牌", "“今天讲的不是一盒面膜有多神，而是我们为什么坚持____。零外想做的不是把话说大，而是____。”", "品牌主张卡（准确原文）", "关注；正向评论", "不说官方未定义的“零外在压力”", ""),
    ("联动升维", 70, 78, "现场 Q&A", "全场", "真实感 / 答疑", "挑 3–5 个真实问题，按 FAQ；不会的直说会去核。", "评论区/场控记录", "评论质量；负向处理", "禁止超备案承诺；不泄露隐私", ""),
    ("联动升维", 78, 83, "用户共创下一期", "粉丝 / 留存", "参与感", "“下一条你想听哪个？A____ / B____，公屏打字母。被选中的下期拆。”", "两个候选母题", "互动；下一期预约", "候选不能含禁用词", ""),
    ("联动升维", 83, 88, "轻收口 / 预告", "全场", "不逼单", "“如果需要，链接还在；不需要也没关系。下一场我们讲____。”", "无", "关注 / 预约", "不虚构库存/时限", ""),
    ("联动升维", 88, 90, "售后与关注引导", "已购 / 留存", "降低退货与问题", "“收到货怎么用、有问题找客服；关注/粉丝群（如有）看后续。”", "售后卡/客服入口", "售后咨询数；关注", "不公开订单/个人信息", ""),
]
for r, row in enumerate(script, start=12):
    for c, val in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=val)
        fill = GREEN_LIGHT if row[0] == "心智承接" else (INPUT if row[0] == "产品转化" else CREAM)
        style_cell(cell, fill=fill, size=10, align=CENTER if c in (1, 2, 3) else LEFT)
    ws.row_dimensions[r].height = 58
merge_text(ws, 29, "停止线（出现任一项，立即停讲、切安全内容/下播核对）：① 提到禁用功效或未核事实；② 观众强烈指出事实错误/货不对板；③ 价格/链接/库存不一致；④ 人身攻击/法律威胁；⑤ 平台警示。",
           11, fill=RED_LIGHT, color=RED, size=10, bold=True, height=40)
merge_text(ws, 30, "晚到流量 30–60 秒补课模板：刚进来的朋友，今天我们在讲【母题】；创始人的判断是【品牌判断】；接下来看三样：① ____ ② ____ ③ ____。不用急着买，先看证据。",
           11, fill=GREEN_LIGHT, color=GREEN_DARK, size=10, height=32)
ws.freeze_panes = "A12"

# =============================================================================
# 09-双轨日报
# =============================================================================
ws = base_sheet(
    wb,
    "09-双轨日报",
    "09 · 双轨日报（轨道级汇总）",
    "每天 15 分钟：按轨道汇总，不逐条抄数；单条用 06 的 D1/D3/D7/D30 体检。只写观测值，空白=无数据（不是 0）。投流成交金额仅填平台可归因部分。",
    23,
    [11, 10, 8, 8, 10, 7, 7, 7, 7, 9, 9, 9, 9, 10, 10, 9, 11, 13, 13, 9, 11, 11, 24],
)
report_headers = [
    "日期", "平台", "轨道", "发布条数", "播放/阅读", "点赞", "收藏", "评论", "分享", "互动数", "互动率",
    "新增关注", "主页访问", "关注转化率", "直播进房UV", "进房率", "投流消耗", "当日归因成交金额", "其中投流成交金额",
    "投流ROI", "新客成交人数", "单客成交成本", "备注",
]
header_row(ws, 4, report_headers, height=42)
formula_map = {
    10: '=IF(COUNT(F{r}:I{r})=0,"",SUM(F{r}:I{r}))',
    11: '=IFERROR(J{r}/E{r},"")',
    14: '=IFERROR(L{r}/M{r},"")',
    16: '=IFERROR(O{r}/E{r},"")',
    20: '=IFERROR(S{r}/Q{r},"")',
    22: '=IFERROR(Q{r}/U{r},"")',
}
for r in range(5, 185):
    for c in range(1, 24):
        if c in formula_map:
            value = formula_map[c].format(r=r)
            fill = FORMULA
        else:
            value = "A轨" if (r - 5) % 2 == 0 and c == 3 else ("B轨" if c == 3 else None)
            fill = INPUT
        cell = ws.cell(row=r, column=c, value=value)
        style_cell(cell, fill=fill, size=10, align=CENTER if c in (1, 2, 3, 4, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22) else LEFT)
    ws.row_dimensions[r].height = 24
    ws.cell(row=r, column=1).number_format = "yyyy-mm-dd"
    for c, fmt in [(11, "0.0%"), (14, "0.0%"), (16, "0.0%"), (20, "0.00"), (22, "0.00")]:
        ws.cell(row=r, column=c).number_format = fmt
add_list(ws, ["抖音", "小红书", "视频号", "快手", "其他"], "B5:B184", title="平台", msg="请选择平台")
add_list(ws, ["A轨", "B轨"], "C5:C184", title="轨道", msg="A轨或B轨")
ws.freeze_panes = "E5"
ws.auto_filter.ref = "A4:W184"

# =============================================================================
# 10-直播日报
# =============================================================================
ws = base_sheet(
    wb,
    "10-直播日报",
    "10 · 直播日报（每场一行）",
    "主题场与普通场都记，用于对照。来源无法拆 A/B 时留空，不硬分；短视频引流成交额只能填平台可归因部分。全场ROI=总成交/投流消耗，混合自然流量，仅参考；投放决策看07。",
    27,
    [11, 10, 8, 10, 9, 10, 10, 12, 12, 12, 11, 11, 10, 11, 11, 13, 11, 9, 6, 10, 24, 11, 11, 11, 10, 11, 11],
)
live_headers = [
    "日期", "场次ID", "母题ID", "是否主题场", "开始时间", "时长(分钟)", "总进房UV", "A轨来源进房UV", "B轨来源进房UV",
    "其他/未知进房UV", "平均停留(秒)", "商品点击人数", "成交人数", "成交金额", "新客成交人数", "短视频引流成交金额",
    "投流消耗", "新增关注", "入群/会员新增", "退款金额", "备注", "引流成交占比", "A+B来源进房占比",
    "单客成交成本", "全场ROI（参考）", "退款率", "GPM",
]
header_row(ws, 4, live_headers, height=46)
live_formulas = {
    22: '=IFERROR(P{r}/N{r},"")',
    23: '=IFERROR((H{r}+I{r})/G{r},"")',
    24: '=IFERROR(Q{r}/O{r},"")',
    25: '=IFERROR(N{r}/Q{r},"")',
    26: '=IFERROR(T{r}/N{r},"")',
    27: '=IFERROR(N{r}/G{r}*1000,"")',
}
for r in range(5, 65):
    for c in range(1, 28):
        if c in live_formulas:
            val = live_formulas[c].format(r=r)
            fill = FORMULA
        else:
            val = None
            fill = INPUT
        cell = ws.cell(row=r, column=c, value=val)
        style_cell(cell, fill=fill, size=10, align=CENTER if c in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27) else LEFT)
    ws.row_dimensions[r].height = 24
    ws.cell(row=r, column=1).number_format = "yyyy-mm-dd"
    for c, fmt in [(14, "0.00"), (16, "0.00"), (17, "0.00"), (20, "0.00"), (22, "0.0%"), (23, "0.0%"), (24, "0.00"), (25, "0.00"), (26, "0.0%"), (27, "0.00")]:
        ws.cell(row=r, column=c).number_format = fmt
add_list(ws, ["是", "否"], "D5:D64", title="是否主题场", msg="是/否")
ws.freeze_panes = "E5"
ws.auto_filter.ref = "A4:AA64"

# =============================================================================
# 11-品牌日度
# =============================================================================
ws = base_sheet(
    wb,
    "11-品牌日度",
    "11 · 品牌日度（单一主口径）",
    "品牌词搜索是最重要的心智指标。全周期只用一个主口径（同一平台/工具/口径），不要混加；基线=开跑前 7 日均值；看 7 日均值，不看单日波动。",
    8,
    [13, 15, 15, 13, 15, 12, 17, 28],
)
for coord, label in [("A5", "主口径来源"), ("E5", "单位"), ("G5", "D0 基线（前 7 日均值）")]:
    c = ws[coord]
    c.value = label
    style_cell(c, fill=CREAM, size=10, bold=True)
ws.merge_cells("B5:D5")
ws["B5"].fill = fill_for(INPUT)
ws["B5"].border = BORDER
ws["B5"].font = Font(name=FONT_NAME, size=10)
ws["F5"].fill = fill_for(INPUT)
ws["F5"].border = BORDER
ws["H5"].fill = fill_for(INPUT)
ws["H5"].border = BORDER
ws["H5"].number_format = "0.00"
for c in ("C5", "D5"):
    ws[c].fill = fill_for(INPUT)
ws["A6"] = "基线日期区间"
style_cell(ws["A6"], fill=CREAM, size=10, bold=True)
ws.merge_cells("B6:D6")
ws["B6"].fill = fill_for(INPUT)
ws["B6"].border = BORDER
ws["B6"].font = Font(name=FONT_NAME, size=10)
for col, label in [("E6", "记录人"), ("G6", "备注")]:
    ws[col] = label
    style_cell(ws[col], fill=CREAM, size=10, bold=True)
for col in ("F6", "H6"):
    ws[col].fill = fill_for(INPUT)
    ws[col].border = BORDER
    ws[col].font = Font(name=FONT_NAME, size=10)
ws.row_dimensions[5].height = 28
ws.row_dimensions[6].height = 28
header_row(ws, 8, ["日期", "品牌词搜索量 / 指数", "7日均值（自动）", "较基线%", "目标词进前50个数", "UGC新增数", "自然搜索进店占比", "备注"], height=40)
for r in range(9, 99):
    for c in range(1, 9):
        if c == 1:
            val = None
        elif c == 2:
            val = None
        elif c == 3:
            if r >= 15:
                val = f'=IF(COUNT(B{r-6}:B{r})=7,AVERAGE(B{r-6}:B{r}),"")'
            else:
                val = None
        elif c == 4:
            val = f'=IF(OR($H$5="",$H$5=0,C{r}=""),"",(C{r}-$H$5)/$H$5)'
        else:
            val = None
        fill = FORMULA if c in (3, 4) else INPUT
        cell = ws.cell(row=r, column=c, value=val)
        style_cell(cell, fill=fill, size=10, align=CENTER if c in (1, 3, 4, 5, 6) else LEFT)
    ws.row_dimensions[r].height = 24
    ws.cell(row=r, column=1).number_format = "yyyy-mm-dd"
    ws.cell(row=r, column=2).number_format = "0.00"
    ws.cell(row=r, column=3).number_format = "0.00"
    ws.cell(row=r, column=4).number_format = "0.0%"
    ws.cell(row=r, column=7).number_format = "0.0%"
ws.freeze_panes = "C9"
ws.auto_filter.ref = "A8:H98"

# =============================================================================
# 12-周复盘
# =============================================================================
ws = base_sheet(
    wb,
    "12-周复盘",
    "12 · 周复盘（12 周趋势）",
    "每周五 45 分钟：先看三本账，再写结论。数据完整率 <80% 的周，不得用于方向决策；样本不足只写方向性信号。最下方决策记录要能回答“为什么当时这样调”。",
    24,
    [8, 22, 12, 14, 11, 13, 11, 12, 11, 14, 13, 14, 11, 14, 12, 10, 10, 13, 12, 12, 34, 28, 24, 24],
)
week_headers = [
    "周次", "日期范围", "本周母题ID", "品牌搜索7日均", "A互动率", "A关注转化率", "A正向度", "A长尾周期(天)",
    "B进房率", "直播平均停留(秒)", "引流成交占比", "B单客成交成本", "B GMV ROI", "复购潜力代理", "资产入库率",
    "平均切片数", "长尾贡献", "人设锚点提及率", "计划完成率", "数据完整率", "本周最值得继续", "本周最该停 / 改", "下周唯一变量", "需拍板",
]
header_row(ws, 4, week_headers, height=45)
for r in range(5, 17):
    for c in range(1, 25):
        cell = ws.cell(row=r, column=c, value=f"W{r-4}" if c == 1 else None)
        style_cell(cell, fill=FORMULA if c == 1 else INPUT, size=10, align=LEFT if c >= 21 else CENTER)
    ws.row_dimensions[r].height = 30
    for c in [5, 6, 7, 9, 11, 15, 17, 18, 19, 20]:
        ws.cell(row=r, column=c).number_format = "0.0%"
    for c in [4, 12, 13, 14, 16]:
        ws.cell(row=r, column=c).number_format = "0.00"

merge_text(ws, 19, "决策记录（每次调预算 / 改母题 / 停直播，都留一行）", 24, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
header_row(ws, 20, ["日期", "决策", "依据（数据/事实）", "负责人", "复查日期", "结果 / 是否有效"], height=30)
for c in range(7, 25):
    ws.cell(row=20, column=c).fill = fill_for(GREEN)
for r in range(21, 31):
    for c in range(1, 7):
        style_cell(ws.cell(row=r, column=c), fill=INPUT, size=10, align=LEFT if c in (2, 3, 6) else CENTER)
    ws.row_dimensions[r].height = 28
ws.freeze_panes = "B5"

# =============================================================================
# 13-指标口径
# =============================================================================
ws = base_sheet(
    wb,
    "13-指标口径",
    "13 · 指标口径词典",
    "统一口径优先于多做几张表。平台定义不同的指标不能直接相加/比较；没有数据就空白；所有分母/窗口在表上写清楚。",
    8,
    [10, 22, 52, 25, 22, 24, 32, 32],
)
header_row(ws, 4, ["账本", "指标", "公式 / 定义", "分母 / 单位", "观察窗口", "数据来源", "怎么用 / 决策", "备注 / 陷阱"], height=36)
metrics = [
    ("心智", "互动率", "（点赞 + 收藏 + 评论 + 分享）÷ 播放量（图文用阅读/曝光）", "同平台同形态一致", "发布后 72h、D7", "平台后台", "判断内容是否有反应", "不能只看点赞；跨平台不直接比"),
    ("心智", "品牌搜索量增幅", "（发布后 7 日日均 − 发布前 7 日日均）÷ 发布前 7 日日均", "品牌词搜索量/指数", "母题单元：前 7 日 vs 后 7 日", "平台搜索/第三方", "A 轨核心；决定继续/放大母题", "基数 <5 或为 0 只报绝对增量；单条不精确归因"),
    ("心智", "粉丝关注转化率", "新增关注数 ÷ 主页访问人数", "同平台", "发布后 7 日", "平台后台", "人设是否让人想继续看", "只有内容挂载关注时用替代口径并标注；不可与主页口径混比"),
    ("心智", "用户评论正向度", "正向评论数 ÷（正向 + 中性 + 负向评论数）", "有效评论", "首周 + 持续", "人工/半自动标注", "判断信任与风险", "剔除广告/刷屏；求链接算高意向，不算正向"),
    ("心智", "长尾传播周期", "发布后单日曝光 ≥ 发布后 7 日日均 ×20% 的最后一天序号（最高 30 天）", "天", "D1–D30", "平台后台每日导出", "看内容有没有持续被找到", "20% 为初版约定；可校准；防止只看首日"),
    ("心智", "3 秒留存 / 完播率（诊断）", "平台定义", "同平台", "发布后 72h", "平台后台", "排查钩子失败或内容/承接失败", "非唯一考核；先固定口径"),
    ("转化", "短视频引流进房率", "由该短视频组件/预约进入直播间的 UV ÷ 该短视频播放 UV", "人（UV）", "发布后 72h / 对应直播场", "平台直播来源/预约组件", "B 轨主要承接指标", "无来源数据时不硬算；次数口径必须另标"),
    ("转化", "直播间平均停留时长", "总观看时长 ÷ 观看人数（或平台人均停留）", "秒/人", "每场", "直播后台", "看内容匹配与承接", "与同基线普通场比；受推荐流量影响"),
    ("转化", "引流成交占比", "来自短视频引流的成交金额 ÷ 直播间总成交金额", "%", "每场 / 同周期", "平台归因/直播后台", "看多少成交由内容带来", "不能归因写“不可分”；可另记人数占比"),
    ("转化", "单客成交成本（CAC）", "该轨投流消耗 ÷ 该轨归因新客成交人数", "元/新客", "与投放归因窗口一致", "投放后台 + 订单", "与 CAC_max 比较", "不能区分新客时改叫“归因成交人数成本”；不冒充 CAC"),
    ("转化", "引流用户复购潜力（早期代理）", "引流成交用户中 30 日内完成关注/入群/入会/店铺收藏等关系沉淀的人数 ÷ 引流成交人数", "%", "首购后 30 日", "订单 + 粉丝群/会员后台", "只能叫“潜力代理”", "不能当真实复购率；定期看队列"),
    ("转化", "90 日复购率（滞后）", "同批首购用户中 90 日内产生第 2 笔已支付订单的人数 ÷ 同批首购人数", "%", "首购后 90 日队列", "订单数据", "唯一能证明复购的结果口径", "样本不足标“样本不足”"),
    ("资产", "可复用资产率（供给口径）", "通过资产卡完整性验收的内容数 ÷ 已发布内容数", "%", "每批/月", "06-内容资产台账", "看发布是否留下资产", "五项齐全：事实、素材、合规、切片、数据"),
    ("资产", "实际复用率（使用口径）", "发布后 30 日内被二次复用≥1 次的资产数 ÷ 已入库资产数", "%", "30 日", "06-内容资产台账", "看资产是否真的流动", "复用包括切片、改开头再剪、图文、直播话术"),
    ("资产", "可切片数量", "每条主内容经合规批准、可独立成条（≥15秒或可成图文）的切片数；报单条与均值", "条", "发布后 7 日内登记", "06-内容资产台账", "规划一鱼多吃", "只算已批准；不重复算同一切片"),
    ("资产", "长期长尾流量贡献", "D8–D30 曝光量 ÷ D1–D30 总曝光量", "%", "D30", "平台后台", "看内容的长期可搜索性", "图文用阅读/曝光并注明口径"),
    ("资产", "品牌人设强化程度", "主指标：人设锚点提及率 = 有效评论中明确提到目标锚点（做过渠道/懂行/敢讲实话/不夸大/认真）的评论数 ÷ 有效评论总数；辅：月度小样本回访命中率（n≥30 才报告）", "%/定性", "每周 + 每月", "评论标注 + 小样本回访", "看用户能否自发复述想建立的判断", "先固定 4–6 个锚点，不能因结果换锚点"),
    ("健康", "计划完成率", "实际发布条数 ÷ 计划条数；主题场次 ÷ 计划场次", "%", "每周", "05/06/10", "低于 70% 连续 2 周 → 降频不断更", "产能是前提，不是借口"),
    ("健康", "数据完整率", "已填必填字段数 ÷ 应填字段数", "%", "每周", "工作台", "<80% 不做方向决策，先补表", "无数据写“缺”，不是 0"),
    ("健康", "合规事故数", "平台警示/下架/投诉且确认成立的次数", "件", "每周", "平台/客服/直播", "目标 0；出现即停、复查", "不把“没被罚”当合规通过"),
    ("健康", "追因记录率", "有母题ID+轨道+版本+日期+来源的投放/内容记录数 ÷ 全部记录数", "%", "每周", "工作台", "没标签的素材不进复盘", "标签是基础设施"),
    ("健康", "创始人负荷", "每周拍摄/直播小时数", "小时", "每周", "访谈/排期/直播记录", "超过可持续范围就降频", "不要用健康换报表"),
]
for r, row in enumerate(metrics, start=5):
    for c, val in enumerate(row, start=1):
        cell = ws.cell(row=r, column=c, value=val)
        style_cell(cell, fill=CREAM, size=10, align=CENTER if c in (1, 4, 5) else LEFT)
    ws.row_dimensions[r].height = 42
for r in range(5, 5 + len(metrics)):
    ledger = ws.cell(row=r, column=1).value
    if ledger == "心智":
        ws.cell(row=r, column=1).fill = fill_for(GREEN_LIGHT)
    elif ledger == "转化":
        ws.cell(row=r, column=1).fill = fill_for(INPUT)
    elif ledger == "资产":
        ws.cell(row=r, column=1).fill = fill_for(FORMULA)
    else:
        ws.cell(row=r, column=1).fill = fill_for(NEUTRAL)
ws.freeze_panes = "C5"
ws.auto_filter.ref = f"A4:H{4 + len(metrics)}"
merge_text(ws, 29, "评论分类：正向=认同/共鸣/经验分享/感谢；中性=提问未表态/普通讨论；负向=质疑事实/虚假/反感/对立；无效=广告/刷屏/无关。另记“高意向”（问价格/问链接/问怎么买/预约）但不计入正向度。",
           8, fill=CREAM, color=GREEN_DARK, size=10, bold=False, height=34)

# =============================================================================
# 14-预算与阈值
# =============================================================================
ws = base_sheet(
    wb,
    "14-预算与阈值",
    "14 · 预算与阈值",
    "先算经济线，再谈投放。黄色为输入，绿色为自动计算。财务未确认全部成本前，这里的结果只用于暴露缺项，不能当预算结论。",
    6,
    [26, 16, 16, 22, 22, 40],
)
merge_text(ws, 4, "① 单笔经济线测算（必须财务确认）", 6, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
header_row(ws, 5, ["项目", "数值", "单位", "说明 / 来源", "", ""], height=28)
ws.merge_cells("D5:F5")
econ = [
    ("单笔实收（元）", 29.9, "元/件", "直播主推 29.9 元 / 12 片（D-005）；可改，但须与价格版本一致"),
    ("生产成本（含包材，元/件）", 6.6, "元/件", "12-02 口述；待财务确认"),
    ("快递 / 履约（元/件）", 2.7, "元/件", "12-02 口述；待财务确认"),
    ("平台技术服务 + 支付费率", 0.058, "%", "抖音约 5.2% 技术服务 + 0.6% 支付 ≈ 5.8%（12-03 查得，需复核）"),
    ("预计退款率", None, "%", "待补：退款金额/成交金额（按历史或保守估计）"),
    ("达人佣金 / 赠品（元/件）", None, "元/件", "待补：没有就填 0，不能留假想"),
    ("售后 / 其他随单成本（元/件）", None, "元/件", "待补：耗材、补偿、客服分摊等"),
    ("其他变动成本（元/件）", None, "元/件", "待补：无则填 0"),
]
for r, (label, value, unit, note) in enumerate(econ, start=6):
    ws.cell(row=r, column=1, value=label)
    ws.cell(row=r, column=2, value=value if value is not None else None)
    ws.cell(row=r, column=3, value=unit)
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
    ws.cell(row=r, column=4, value=note)
    for c in range(1, 7):
        style_cell(ws.cell(row=r, column=c), fill=INPUT if c in (1, 2, 3) else CREAM, size=10, align=LEFT if c in (1, 4) else CENTER)
    ws.row_dimensions[r].height = 28
for r, (label, formula, unit, note) in enumerate([
    ("单笔贡献毛利（元）", '=IF(COUNT(B6:B13)<8,"",B6-B7-B8-B6*B9-B6*B10-B11-B12-B13)', "元/件", "实收 − 生产成本 − 履约 − 平台费 − 退款损失 − 佣金/赠品 − 售后 − 其他；简化测算"),
    ("贡献毛利率", '=IFERROR(B15/B6,"")', "%", "贡献毛利 ÷ 实收；用于保本 ROI"),
    ("保本 ROI（GMV / 投流消耗）", '=IFERROR(1/B16,"")', "倍", "保本点；实际 ROI ≥ 它才有贡献利润"),
    ("最高可接受 CAC（首单）", '=IFERROR(B15,"")', "元/新客", "首单口径；要用复购放宽须有真实 90 日复购数据"),
    ("数据完整性", '=IF(COUNT(B6:B13)<8,"缺项—不可作为预算依据","齐—仍需财务确认")', "—", "只要有一个成本/费率项未填，不得把本页数字当投放承诺"),
], start=15):
    ws.cell(row=r, column=1, value=label)
    ws.cell(row=r, column=2, value=formula)
    ws.cell(row=r, column=3, value=unit)
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
    ws.cell(row=r, column=4, value=note)
    for c in range(1, 7):
        style_cell(ws.cell(row=r, column=c), fill=FORMULA if c <= 3 else CREAM, size=10, align=LEFT if c in (1, 4) else CENTER, bold=(c == 1))
    ws.row_dimensions[r].height = 30
for coord, fmt in [("B9", "0.0%"), ("B10", "0.0%"), ("B15", "0.00"), ("B16", "0.0%"), ("B17", "0.00"), ("B18", "0.00")]:
    df(ws, coord, fmt)

merge_text(ws, 21, "② 周投流池（先批总额，再分轨；不挪用内容/KOC 预算）", 6, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
header_row(ws, 22, ["输入 / 输出", "数值", "单位", "说明", "", ""], height=28)
ws.merge_cells("D22:F22")
ws["A23"] = "周投流总预算"; ws["C23"] = "元"; ws.merge_cells("D23:F23")
ws["D23"] = "必须由创始人/财务书面批准；未批不填"
ws["A24"] = "当前阶段"; ws["C24"] = ""; ws.merge_cells("D24:F24")
ws["D24"] = "下拉选择 P0–P4；P0/P1 默认不投放"
ws["A25"] = "A 轨占比"; ws["C25"] = "%"
ws.merge_cells("D25:F25"); ws["D25"] = "P2 60% / P3 50% / P4 50% / P0-P1 0"
ws["A26"] = "B 轨占比"; ws["C26"] = "%"
ws.merge_cells("D26:F26"); ws["D26"] = "余量；P0/P1 也为 0"
for r, val in [(23, None), (24, "P0 立地基"), (25, '=IF(B24="","",IF(OR(B24="P0 立地基",B24="P1 跑母题"),0,IF(B24="P2 小闭环",0.6,0.5)))'),
               (26, '=IF(B24="","",IF(OR(B24="P0 立地基",B24="P1 跑母题"),0,1-B25))')]:
    ws.cell(row=r, column=2, value=val)
for r in range(23, 27):
    for c in range(1, 7):
        style_cell(ws.cell(row=r, column=c), fill=INPUT if c in (2, 3) or r == 24 and c == 2 else CREAM, size=10, align=LEFT if c in (1, 4) else CENTER)
    ws.row_dimensions[r].height = 28
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
ws["B25"].fill = fill_for(FORMULA); ws["B26"].fill = fill_for(FORMULA)
ws["B25"].number_format = "0.0%"; ws["B26"].number_format = "0.0%"
add_list(ws, ["P0 立地基", "P1 跑母题", "P2 小闭环", "P3 放大", "P4 稳态"], "B24", title="阶段", msg="P0–P4")
header_row(ws, 28, ["投流池", "周预算（元）", "放大盘（元）", "测试盘（元）", "机动盘（元）", "说明"], height=32)
ws["A29"] = "A轨"; ws["A30"] = "B轨"; ws["A31"] = "合计"
ws["B29"] = '=IF($B$23="","",$B$23*$B$25)'
ws["B30"] = '=IF($B$23="","",$B$23*$B$26)'
ws["B31"] = "=SUM(B29:B30)"
for col, letter in [(3, "C"), (4, "D"), (5, "E")]:
    # C=放大盘, D=测试盘, E=机动盘
    pass
for r, budget_col in [(29, "B29"), (30, "B30")]:
    ws.cell(row=r, column=3, value=f'=IF({budget_col}="","",{budget_col}*IF($B$24="P2 小闭环",0.5,0.7))')
    ws.cell(row=r, column=4, value=f'=IF({budget_col}="","",{budget_col}*IF($B$24="P2 小闭环",0.4,0.2))')
    ws.cell(row=r, column=5, value=f'=IF({budget_col}="","",{budget_col}*0.1)')
ws["F29"] = "P2: 50 / 40 / 10；P3、P4: 70 / 20 / 10"
ws["C31"] = "=SUM(C29:C30)"; ws["D31"] = "=SUM(D29:D30)"; ws["E31"] = "=SUM(E29:E30)"
for r in range(29, 32):
    for c in range(1, 7):
        style_cell(ws.cell(row=r, column=c), fill=FORMULA if c in (2, 3, 4, 5, 6) or r == 31 else (INPUT if c == 1 else CREAM), size=10, align=LEFT if c in (1, 6) else CENTER)
    ws.row_dimensions[r].height = 28
ws.merge_cells("F29:F31")
for col in "BCDE":
    for r in range(29, 32):
        ws[f"{col}{r}"].number_format = "0.00"
ws["A33"] = "A 轨单格测试上限（建议）"; ws["B33"] = '=IF(B29="","",B29*0.05)'; ws["C33"] = "元"
ws.merge_cells("D33:F33"); ws["D33"] = "≤ A 轨周预算×5%；若低于平台最低起量，减少测试格数，不无限拆细"
ws["A34"] = "B 轨单格测试上限（建议）"; ws["B34"] = '=IF(B30="","",B30*0.05)'; ws["C34"] = "元"
ws.merge_cells("D34:F34"); ws["D34"] = "≤ B 轨周预算×5%；一个测试先设硬上限，再运行"
for r in (33, 34):
    for c in range(1, 7):
        style_cell(ws.cell(row=r, column=c), fill=FORMULA if c in (2, 3) else CREAM, size=10, align=LEFT if c in (1, 4) else CENTER)
    ws["B" + str(r)].number_format = "0.00"
    ws.row_dimensions[r].height = 28

merge_text(ws, 36, "③ 放大 / 观察 / 止损（起始规则，跑满 4 周后按本账号校准）", 6, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
header_row(ws, 37, ["判定", "条件", "", "动作", "", "备注 / 约束"], height=28)
ws.merge_cells("B37:C37")
ws.merge_cells("D37:E37")
rules = [
    ("放大", "B轨 ROI ≥ 保本 ROI 且 CAC ≤ CAC_max（连续 2 日、承接正常）", "日预算 +20–30%，不一次翻倍；看边际 ROI", "A轨不按 ROI 判：同批至少 2 项领先（搜索/关注/正向）再放大"),
    ("观察", "ROI 在保本线 80–100%，或成交样本 <10 单", "维持小额；不放大；补证据/查承接", "少于 3 天不下结论；只写方向性信号"),
    ("止损", "ROI < 保本线 80% 连续 2 日，或 CAC 连续 2 日 > CAC_max", "停止/降到最低；改开头、人群、证据或母题", "不要只靠加钱救；不把 A 轨拿去按 ROI 杀"),
    ("立即停", "合规、错品、价格不一致、事实争议、投诉", "先停，再查；不进入优化 ROI 流程", "由合规/操盘手触发；创始人最终确认"),
    ("再分配", "每周只用同轨结果调整下一周放大/测试/机动盘", "过线者进放大盘；连续 2 次无信号的母题暂停", "日级只止损，不因单日波动全盘改结构"),
]
for r, (label, cond, act, note) in enumerate(rules, start=38):
    ws.cell(row=r, column=1, value=label)
    ws.cell(row=r, column=2, value=cond)
    ws.cell(row=r, column=4, value=act)
    ws.cell(row=r, column=6, value=note)
    for c in range(1, 7):
        style_cell(ws.cell(row=r, column=c), fill=RED_LIGHT if label == "立即停" else CREAM, size=10, align=LEFT if c in (2, 3, 4, 5, 6) else CENTER)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
    ws.row_dimensions[r].height = 40

merge_text(ws, 44, "④ 阶段配额速查", 6, fill=GREEN_LIGHT, color=GREEN_DARK, height=24)
header_row(ws, 45, ["阶段", "投流池", "", "A / B 轨配额", "三池（放大/测试/机动）", "准入条件"], height=30)
ws.merge_cells("B45:C45")
phases = [
    ("P0 立地基", "0 新增", "—", "—", "事实、合规、数据基线未齐"),
    ("P1 跑母题", "原则上 0；P1 探索另批", "—", "—", "P0 过，≥1 个完整母题"),
    ("P2 小闭环", "≤已批准上限 50%", "A60 / B40", "A/B 三池 50/40/10", "≥4 个母题、数据完整≥80%、无合规事故、B 可归因"),
    ("P3 放大", "≤已批准上限 100%", "A50 / B50（±10pp）", "A/B 三池 70/20/10", "B 达经济线连续 2 周、承接稳、产能跟得上"),
    ("P4 稳态", "滚动批准", "按边际贡献", "同 P3 / 另批", "有复购/贡献毛利数据"),
]
for r, row in enumerate(phases, start=46):
    ws.cell(row=r, column=1, value=row[0])
    ws.cell(row=r, column=2, value=row[1])
    ws.cell(row=r, column=4, value=row[2])
    ws.cell(row=r, column=5, value=row[3])
    ws.cell(row=r, column=6, value=row[4])
    for c in range(1, 7):
        style_cell(ws.cell(row=r, column=c), fill=CREAM, size=10, align=LEFT if c in (2, 3, 4, 5, 6) else CENTER)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    ws.row_dimensions[r].height = 34
ws.freeze_panes = "A6"

# =============================================================================
# finalize: default cream background, metadata, save
# =============================================================================
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for cell in row:
            if cell.fill.fill_type is None:
                cell.fill = fill_for(CREAM)
    ws.sheet_view.showGridLines = False
    # print titles for tabular sheets where frozen header rows exist
    try:
        ws.print_options.horizontalCentered = True
    except Exception:
        pass

wb.active = 0
OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print(f"saved: {OUT}")
print("sheets:", [w.title for w in wb.worksheets])
