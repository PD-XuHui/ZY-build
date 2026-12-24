# inbox · 每周四晚的新数据放这里

每周四直播结束后，把**新快照**（先别入库）放在 `inbox/YYYY-MM-DD/`：

```text
inbox/2026-12-31/
  素材跑量_30天_20261231.csv              ← 28 列，同 12-24 源文件
  素材人群画像_30天_20261231.csv           ← 7 列
  罗盘直播概览明细_20261231.xlsx           ← 55 列（直播概览 → 下载明细）
  罗盘直播详情页_补充字段_20261231.json    ← 互动率/关注率/付费曝光/首购率
  review_data.json                         ← 可选（只影响 match_note）
```

**列名不要改**，照 2026-12-24 的样例：
- `零外品牌-素材五维与10条脚本_v0.1/数据/素材跑量_30天_20261224.csv`
- `零外品牌-素材五维与10条脚本_v0.1/数据/素材人群画像_30天_20261224.csv`
- `inbox/2026-12-24/罗盘直播概览明细_20261224.xlsx`
- `inbox/2026-12-24/罗盘直播详情页_补充字段_20261224.json`

## 入库

```powershell
$py = 'C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
Set-Location 'D:\Projet with ZHAOYUAN\品牌运营操盘\零外品牌-数据中台_v0.1'

# 1) 素材快照（新 snapshot，不覆盖旧）
& $py scripts\ingest_weekly.py `
  --snapshot-id 20261231-0020 `
  --collected-at '2026-12-31 00:20' `
  --window-start '2026-12-01 00:00:00' --window-end '2026-12-30 23:59:59' `
  --material-csv 'inbox\2026-12-31\素材跑量_30天_20261231.csv' `
  --audience-csv 'inbox\2026-12-31\素材人群画像_30天_20261231.csv' `
  --review-json 'inbox\2026-12-31\review_data.json'

# 2) 罗盘直播概览 55 列 → live_sessions
& $py scripts\ingest_live_overview.py `
  --xlsx 'inbox\2026-12-31\罗盘直播概览明细_20261231.xlsx' `
  --date 2026-12-31 `
  --extras-json 'inbox\2026-12-31\罗盘直播详情页_补充字段_20261231.json' `
  --batch-id compass_live-20261231 --collected-at '2026-12-31 22:30'

# 3) 校验 + 周报
& $py scripts\validate.py
& $py scripts\weekly_report.py --date 2026-12-31 --note '周四晚数据汇总（周五上午汇报用）'
```

## 规则

- **只零外DD**；官方号 / 全账户不混进来（xlsx 按 `主播昵称 == 零外DD` 过滤）。
- **新 snapshot_id / 新 batch_id，不覆盖旧快照**；每次都是追加。
- `ingest_live_overview.py` 的 `ad_spend` 取「店铺绑定」与「店铺被投」中非零者（12-24：绑定 26.70 = 千川整体消耗 26.70，被投 0）；两个原始字段也存。
- 直播场次详情页补充：观看-互动率(人数)、观看-关注率(人数)、付费流量渠道曝光次数、首购率（没有就 null）；`live_room_id` 从详情链接取。
- 先 `validate.py` 全 PASS 再出周报；不过就停下来查。
- 千川素材/人群目前**没有导出** → 用 ego 抓后整理成以上列名；罗盘直播概览可直接「下载明细」。

取数入口：千川 `https://qianchuan.jinritemai.com/dataV3/roi2-material-analysis?aavid=1877746025964544`（零外DD / dtx951101）；罗盘 → 直播 → 直播概览及列表 → 下载明细 → `直播间明细`。
