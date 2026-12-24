# 零外品牌 · 数据中台 v0.1

> 2026-12-24 · SQLite 3 · 只收 **零外DD（创始人本人账号）**；官方号 / 全账户不混算。
> 已拍板：**每周四晚直播后汇总数据 → 每周五上午汇报**；复盘 skill **只给 DSH 用**。

## 现在有什么

| 对象 | 状态 |
|---|---|
| `数据/zeroout_ops.sqlite` | 已建库并灌入历史数据（49/49 校验通过） |
| `schema.sql` | 13 张表 + 2 个视图（schema v0.1） |
| `scripts/` | 建库 / 灌历史 / 新快照入库 / 校验 / 周报生成 |
| `reports/2026-W52_周报_20261224.md` | 第一份周报样例（含 12-24 晚场；素材快照仍为 12-24 00:20） |
| DSH skill `zeroout-material-review` | 已写入 `skills/zeroout-material-review/SKILL.md` 并安装到 DSH（`~/.agents/skills/zeroout-material-review/SKILL.md`） |
| 定时 | 已建 2 个 DSH 定时任务（周四 22:30 汇总 / 周五 09:00 汇报） |

**库内现状**：2 个账号 · 15 条素材 · **30 条素材快照**（2 个快照 × 15）· **1,217 行人群画像** · 15 条判定 · **12 场直播** · 21 条母题 · 14 条脚本（R01–R10 + S-05 4 条）· 6 个采集批次 · 1 份周报登记。

## 目录

```text
零外品牌-数据中台_v0.1/
├─ README.md                     ← 你在这里
├─ schema.sql                    ← 全部表结构
├─ 数据/zeroout_ops.sqlite       ← 单一数据源（SQLite）
├─ scripts/
│  ├─ _common.py                 ← 公共连接 / 工具
│  ├─ init_db.py                 ← 建库
│  ├─ seed_from_repo.py          ← 历史数据灌库（可重复）
│  ├─ ingest_weekly.py           ← 周四：新素材快照 + 人群 + 判定入库
│  ├─ ingest_live_overview.py    ← 周四：罗盘直播概览 55 列 xlsx → live_sessions
│  ├─ validate.py                ← 49 项对账（FAIL 则 exit 1）
│  └─ weekly_report.py           ← 生成周报 MD + 登记 weekly_reports
├─ reports/2026-W52_周报_20261224.md  ← 第一份周报样例
├─ inbox/README.md               ← 新数据放这里
└─ skills/zeroout-material-review/SKILL.md  ← DSH 专用复盘 skill（仓库留档）
```

## 快速开始

```powershell
$py = 'C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
Set-Location 'D:\Projet with ZHAOYUAN\品牌运营操盘\零外品牌-数据中台_v0.1'

& $py scripts\validate.py                         # 49 项对账
& $py scripts\weekly_report.py --date 2026-12-24  # 重出本周样例周报
```

第一次 / 重建（**先删 `数据/zeroout_ops.sqlite`**）：

```powershell
& $py scripts\init_db.py
& $py scripts\seed_from_repo.py
& $py scripts\validate.py
& $py scripts\weekly_report.py --date 2026-12-24 --note '12-24 00:20 新快照样板'
```

## 数据来源 & 快照

| snapshot_id / batch | 来源 | 窗口 | 内容 |
|---|---|---|---|
| `20261224-0020` | 千川 · 新快照（12-24 00:20–00:31） | 2026-11-24 → 12-23 | 15 条、3 秒播放率、五维人群、判定 |
| `20261223-0038` | 千川 · 旧快照（12-23 00:38） | 2026-11-24 → 12-23 | 15 条（无 3 秒 / 无人群；用于 delta） |
| `compass_live-20261223` | 抖音电商罗盘 · 11 场基线 | 2026-11-23 → 12-22 | 直播场次 32 列 |
| `compass_live-20261224` | 抖音电商罗盘 · 12-24 场 | 2026-12-24 | 直播概览 55 列 + 详情页补充 |
| `repo_topics-v0.1` | 内容体系 02 母题库 | — | 21 条母题 |
| `repo_scripts-10-v0.1` | 10 条素材脚本 | — | R01–R10（S-05 4 条另在 content_scripts） |

**已对上的账（validate.py → 49/49 PASS）**：
- 新快照：¥568.63 · 7 单 · ¥329.30 · 3,955 展现 · 499 点击 · ROI 0.58
- 旧快照：¥409.34 · 5 单 · ¥229.50 · ROI 0.56
- 直播基线（11 场）：曝光 10,136 · 观看 1,727 · 买家 30 · 31 单 · GMV ¥1,142.40 · 消耗 ¥723.85 · 退款 ¥159.60
- **新增 12-24 场**：曝光 1,075 / 1,831 · 观看 127 / 159 · 买家 3 / 3 单 · GMV ¥109.70 · 消耗 ¥26.70（与千川整体消耗一致）· 评论 42 · 新粉 5 · 退款 ¥0
- 判定：0 可放量 / 10 不合格 / 2 观察 / 3 样本不足；人群画像 1,217 行。

## 表结构一览

| 表 | 用途 / 关键字段 |
|---|---|
| `accounts` | 账号：zeroout_dd（is_ip_eval=1）/ zeroout_official（0） |
| `ingest_batches` | 每次采集批次：source、collected_at、window、文件、行数、checksum |
| `materials` | 素材维度：seq_no、标题、组别、first_seen_date、state |
| `material_snapshots` | 快照事实：消耗/展现/点击/CTR/3 秒/订单/GMV/整体 ROI/1h ROI/转化率/订单成本/CPC/CPM；PK(snapshot_id, material_id) |
| `material_audience` | 曝光口径五维：八大人群/年龄/性别/省份/城市 × 曝光/点击/GMV |
| `material_verdicts` | 判定/处置/依据/匹配判断/覆盖率/31–50 年龄比/女性比 |
| `live_sessions` | 罗盘直播：曝光/观看/进房率/停留/评论/成交/消耗/退款/首购率…；含 `live_room_id`、`ad_spend_shop_bound`、`ad_spend_shop_invested` |
| `content_topics` | 21 条母题：轨道/证据/状态/优先级 |
| `content_scripts` | 14 条脚本（R01–R10 + S-05 2A+2B） |
| `content_assets` | 预留：发布后资产卡（目前 0） |
| `weekly_reports` | 周报登记：周起止、report_date、file_path、headline、status |
| `data_gaps` | 3 个未关闭的数据缺口 |

**视图**：`v_latest_material_snapshot`、`v_latest_material_verdict`（按 `ingest_batches.collected_at` 取最新）。

## 关键口径

- 只 `is_ip_eval = 1`（零外DD）；官方号另库存，**不进周报**。
- **快照只追加**：每次放入一个**新 snapshot_id**；不覆盖旧快照。
- 整体 ROI = 素材 GMV ÷ 素材消耗（**不是利润**）；CTR = 点击 ÷ 展现；转化率 = 订单 ÷ 点击；订单成本 = 消耗 ÷ 订单。
- **<10 单只读方向**；缺 7 日结算 / 完整成本 / 保本 ROI / CAC_max → **不给「可放量合格」**。
- 周报「本周」= 周一 00:00 → 周日 24:00；最新素材快照 = 按 `collected_at` 取最新。
- 缺值存 NULL，不写 0。

## 周四晚 / 周五上午怎么跑

**周四晚（建议 22:30）— 汇总**
1. 罗盘直播概览 → **下载明细**（55 列 xlsx）放 `inbox/<日期>/`；再打开该场详情页补 互动率 / 关注率 / 付费曝光 / 首购率 到 `..._补充字段_YYYYMMDD.json`；千川素材走 **ego**（见下）。
2. 素材快照 / 人群文件照 12-24 样例放 inbox。
3. `scripts\ingest_weekly.py` 入素材快照（新 snapshot）；`scripts\ingest_live_overview.py` 入直播场次（最新样例：`inbox\2026-12-24\`）。
4. `scripts\validate.py` → 必须全 PASS（当前 49 项）。
5. `scripts\weekly_report.py --date <周四>` 生成 `reports/<ISO周>_周报_<日期>.md`。
6. `git add` 只加本数据中台相关文件 → commit → push。

> 2026-12-24 21:26：已录入 12-24 晚场 `DD-20261224-1908`（直播概览 55 列 + 详情页补充）。投放消耗取与千川整体消耗一致的店铺绑定 26.70；店铺被投为 0，两个原始字段另存。

**周五上午（建议 09:00）— 汇报**
读昨晚周报 → 4–5 句：**素材总盘 / 四道闸判定 / 本周直播 / 下周唯一变量 / 缺数**。

## 数据导出实测（2026-12-24 13:39–13:44）

| 数据 | 后台入口 | 是否能导出 | 结论 |
|---|---|---|---|
| **罗盘 直播场次** | 直播 → 直播概览及列表 → 直播明细 | **有「下载明细」**（55 列 xlsx；12-23/12-24 均已下） | ✅ 可导出 → inbox |
| **千川 素材分析 / 人群** | 素材经营洞察、`dataV3/roi2-material-analysis`、全域数据 → 素材维度 | 页面 / HTML 均**没有导出或下载按钮**（实测） | ❌ 无导出 → **继续用 ego 抓** |

> 千川入口：`https://qianchuan.jinritemai.com/dataV3/roi2-material-analysis?aavid=1877746025964544`（aavid=零外DD 千川账户）；账号 `零外DD`（抖音号 dtx951101）。只读，未改任何后台设置。

## 尚未取得 / 限制

- **素材级 7 日结算**未拆到素材；ROI 都是整体支付 ROI，**不是利润**。
- **完整成本 / 保本 ROI / CAC_max** 未给 → 不能判「可放量合格」。
- 素材只有 30 天累计快照，**没有逐日** → 只能做快照对比。
- 人群画像只覆盖平台可识别部分（各素材覆盖率 12.8%–86.6%）；省市仅 5 笔成交，不作统计证据。

## 定时（DSH）

- 周四 **22:30**：按 `zeroout-material-review` skill 汇总 → 写周四草稿周报（避开 21:59 才下播的场次）。
- 周五 **09:00**：读周报 → 发周五上午汇报。
- 两者只在 DSH 中运行；不会自动改千川 / 罗盘后台。

## 关联

- 数据报告：[素材复盘报告·完整版](../零外品牌-素材五维与10条脚本_v0.1/素材复盘报告_完整版_20261224.md) · [五维复盘 HTML](../零外品牌-素材五维与10条脚本_v0.1/index.html)
- 周报样例：[2026-W52_周报_20261224.md](reports/2026-W52_周报_20261224.md)
- 内容体系：[DD素材内容体系](../零外品牌-DD素材内容体系_v0.1/README.md) · 今日拍摄：[R01/R02](../零外品牌-DD素材内容体系_v0.1/07-今日拍摄_R01_R02_20261224.md)
- Skill：`skills/zeroout-material-review/SKILL.md`（DSH）
