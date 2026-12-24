---
name: zeroout-material-review
description: 零外DD 的素材复盘 / 周报 skill（仅 DSH 用）。用于每周四晚直播后汇总数据、每周五上午汇报，或用户说「零外素材复盘 / 素材周报 / 五维 / 素材判定 / 直播复盘 / 更新数据中台」时。把千川素材快照 + 人群画像 + 罗盘直播场次入 zeroout_ops.sqlite，按四道闸与五维判读，生成周报。
---

# 零外素材复盘（zeroout-material-review）

**DSH 专用 · 只做零外DD（创始人本人账号）**

数据中台根目录：`D:\Projet with ZHAOYUAN\品牌运营操盘\零外品牌-数据中台_v0.1`

## 什么时候用

- 每周四晚直播结束后 → **汇总数据**（快照入库 + 周报草稿）
- 每周五上午 → **汇报**（读周报，一页结论）
- 用户说：零外素材复盘 / 素材周报 / 五维 / 素材判定 / 直播复盘 / 更新数据中台

## 先看这 6 条硬边界（不可违反）

1. **只零外DD**（`accounts.is_ip_eval = 1`）；官方号 / 全账户**不混算**。
2. **快照只追加**：每次用新 `snapshot_id`；不覆盖旧快照，不篡改旧数字。
3. 判定顺序：**合规/事实 → 有效样本（≥10 单）→ 人群匹配 → 转化&经济**。无事实卡 / 合规不过 → 不拍、不发、不投。
4. **<10 单只读方向**，不叫验证、不放大；缺素材级 7 日结算 / 完整成本 / 保本 ROI / CAC_max → **不给「可放量合格」**。
5. ROI = 素材 GMV ÷ 素材消耗，**不是利润**；「缺」写缺，不写 0。
6. **只读千川/罗盘**；不改预算、ROI 目标、出价、素材、任务。不要凭数据直接改后台设置。

## 路径

| 文件 | 用途 |
|---|---|
| `数据/zeroout_ops.sqlite` | 单一数据源（SQLite 3） |
| `schema.sql` | 全部表结构；当前 schema_version = 0.1 |
| `scripts/init_db.py` | 建库（幂等） |
| `scripts/seed_from_repo.py` | 从仓库历史数据初始化（幂等，可用） |
| `scripts/validate.py` | 49 项对账校验；有 FAIL → exit 1 |
| `scripts/weekly_report.py` | 生成周报 Markdown + 在 weekly_reports 登记 |
| `scripts/ingest_weekly.py` | 周四：新素材快照 + 人群 + 判定入库（`--live-csv` 可选，32 列整理表） |
| `scripts/ingest_live_overview.py` | 周四：罗盘直播概览 55 列 xlsx（+ 详情页补充 JSON）→ live_sessions |
| `reports/` | 周报输出，`YYYY-Wxx_周报_YYYYMMDD.md` |
| `inbox/` | 周四采集的 CSV 放这里（README 有命名约定） |
| `README.md` | 完整使用说明、表结构、数据来源与限制 |

## 标准流程

### 周四晚 22:30｜数据汇总

1. 看当前状态：日期 → 本周周一～周日；`git status`（有并行改动时不要覆盖）；库中最新快照 / 直播最新日期。
2. **取数**（先确认有没有导出入口；当前已知：**罗盘能下载，千川素材没有导出**）：
   - **千川素材**：巨量千川 → 素材/素材数据 → 素材分析（`dataV3/roi2-material-analysis`）→ 30 天窗口 → 15 条原视频；同时取 3 秒播放率、五维人群画像。**页面无导出按钮 → 用 ego 抓取**。
   - **罗盘直播场次**：抖音电商罗盘 → 直播 → 直播概览及列表 → **下载明细**（**55 列 xlsx**：`直播间明细`）。另打开该场详情页，补：观看-互动率(人数)、观看-关注率(人数)、付费流量渠道曝光次数、首购率 → 存 `罗盘直播详情页_补充字段_YYYYMMDD.json`；`live_room_id` 从详情链接取。放 `inbox/<日期>/`。
   - 如果平台以后加导出按钮：导出文件放 inbox 即可，不重复用 ego。
3. inbox 文件（照 2026-12-24 样例）：
   - `素材跑量_30天_YYYYMMDD.csv`（28 列；必须含 素材ID/组别/消耗/展现/点击/3秒播放率/订单/成交金额/ROI/判定/依据/画像覆盖率 等）
   - `素材人群画像_30天_YYYYMMDD.csv`（7 列：序号/素材ID/维度/分类/曝光/点击/成交金额）
   - `罗盘直播概览明细_YYYYMMDD.xlsx`（55 列原样；只取主播昵称=零外DD 的行）
   - `罗盘直播详情页_补充字段_YYYYMMDD.json`
   - 若 review_data.json 也有，一并放在同一 inbox。
4. 入库（示例）：素材快照（`ingest_weekly.py`） + 直播（`ingest_live_overview.py`）
   ```powershell
   $py = 'C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
   Set-Location '零外品牌-数据中台_v0.1'
   & $py scripts\ingest_weekly.py `
     --snapshot-id 20261231-0020 --collected-at '2026-12-31 00:20' `
     --window-start '2026-12-01 00:00:00' --window-end '2026-12-30 23:59:59' `
     --material-csv 'inbox\2026-12-31\素材跑量_30天_20261231.csv' `
     --audience-csv 'inbox\2026-12-31\素材人群画像_30天_20261231.csv'
    & $py scripts\ingest_live_overview.py `
     --xlsx 'inbox\2026-12-31\罗盘直播概览明细_20261231.xlsx' `
     --date 2026-12-31 `
     --extras-json 'inbox\2026-12-31\罗盘直播详情页_补充字段_20261231.json' `
     --batch-id compass_live-20261231 --collected-at '2026-12-31 22:30'
   ```
   旧的 32 列 `直播场次_近30天_YYYYMMDD.csv` 仍可用 `ingest_weekly.py --live-csv ...` 入库。
5. `& $py scripts\validate.py` → 必须 100% PASS（行数 / 合计 / 判定分布 / 人群 / 直播）。
6. 出周报：
   ```powershell
   & $py scripts\weekly_report.py --date 2026-12-31 --note '周四晚数据汇总（周五上午汇报用）'
   ```
7. 检查报告：一页结论 → 素材层 → 直播层 → 人群 → 数据缺口 → 本周唯一变量。
8. `git add` **只加本数据中台 / 新周报**；commit + push；不要加并行改动的其他目录。

### 周五 09:00｜汇报

1. 读昨晚的 `reports/YYYY-Wxx_周报_YYYYMMDD.md`。
2. 给 4–5 句话：**素材总盘 / 四道闸判定 / 本周直播 / 下周唯一变量 / 缺数**。
3. 写清：<10 单只读方向；ROI 不是利润；缺 7 日结算不能判可放量。
4. 如果周四没有新快照，就读库中最新快照并标注日期，不硬造新数据。

## 评估依据（写进结论时必须带）

### 四道闸

| 顺序 | 闸门 | 过 | 不过 |
|---|---|---|---|
| 1 | 合规 / 事实 | 已核备案原文；无禁用词、无未证事实；商品/状态对得上 | **不合格 · 停**：先停、改、重审 |
| 2 | 有效样本 | **≥10 单**；时间/预算/数据完整；没中途换变量 | **样本不足**：只写方向 |
| 3 | 人群匹配 | 实际曝光 ≈ 立项「对谁说话」；画像覆盖够 | **不合格 · 换人群/母题** |
| 4 | 转化 & 经济 | 五维健康 + 7 日结算 ROI ≥ 保本 + CAC ≤ CAC_max + 退款不恶化 | 有信号未达标 → **观察**；没信号 → **不合格** |
| 终 | **可放量合格** | 四闸全过 + ≥10 单 + 7 日结算 ≥ 保本 + CAC ≤ 上限 | 缺成本 / 7 日结算 → **不给此结论** |

### 五维（15 条内相对位次 0–100，看形状，不算总分）

**展现量 → 3 秒播放率 → 点击率 → 转化率 → 整体 ROI**

- 3 秒低 + 点击低 → 开头/封面没抓住；改前 3 秒或封面
- 3 秒高 + 点击低 → 正文/证据没接住；改证据顺序/主体/字幕
- 3 秒/点击高 + 转化低 → 人群/需求/承诺不对；查人群匹配与直播承接
- 转化有 + ROI 低 → 成本/客单/退款/后端吃不住；不放大
- 3 秒低 + 转化/ROI 高 → 小众高意图；只小额留观

### 数据口径

- 整体 ROI = 素材 GMV ÷ 素材消耗；CTR = 点击 ÷ 展现；转化率 = 订单 ÷ 点击；订单成本 = 消耗 ÷ 订单。
- 3 秒播放率 = 平台字段；人群 = 平台「人群分析」可识别曝光口径。
- 最新快照 = `ingest_batches` 中 `source = 'qianchuan_material'` 按 `collected_at` 最新；周报的「本周」= 周一 00:00 → 周日 24:00。
- 2026-12-24 00:20 快照基线：15 条，¥568.63 / 7 单 / ¥329.30 / ROI 0.58；0 可放量、10 不合格、2 观察、3 样本不足。旧快照 12-23 00:38 保留作 delta。

## 常见查询（sqlite3）

```sql
-- 最新快照总盘
SELECT COUNT(*) n, ROUND(SUM(spend),2) spend, SUM(orders) orders, ROUND(SUM(gmv),2) gmv
FROM material_snapshots
WHERE snapshot_id = (SELECT batch_id FROM ingest_batches
                     WHERE source='qianchuan_material' ORDER BY collected_at DESC LIMIT 1);

-- 最新判定
SELECT m.seq_no, m.title, v.verdict, v.disposition
FROM material_verdicts v JOIN materials m USING(material_id)
WHERE v.snapshot_id = '20261224-0020' ORDER BY m.seq_no;

-- 本周直播
SELECT session_date, exposure_people, watch_people, buyers, orders, gmv, ad_spend
FROM live_sessions WHERE session_date BETWEEN '2026-12-21' AND '2026-12-27'
ORDER BY session_date;
```

## 输出要求

- 周报必须包含：**0 一页结论 / 1 素材层 / 2 直播层 / 3 人群 / 4 数据缺口 / 5 本周唯一变量**。
- 每个数字要有来源（snapshot / collected_at）；算不出的写「缺」；不要外推。
- 用户要求「完整版」时发 `素材复盘报告_完整版_...md` 或 HTML，不只发摘要。
- 报告文件落在 `reports/`；同时在 SQLite 的 `weekly_reports` 中登记。

## 第一次初始化（仅当 DB 不存在 / 重建）

```powershell
Set-Location '零外品牌-数据中台_v0.1'
& $py scripts\init_db.py
& $py scripts\seed_from_repo.py
& $py scripts\validate.py
& $py scripts\weekly_report.py --date 2026-12-24 --note '12-24 00:20 新快照样板'
```
