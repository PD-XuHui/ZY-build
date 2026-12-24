# inbox · 每周四晚的新数据放这里

每周四直播结束后，把**新快照**（先别入库）放在 `inbox/YYYY-MM-DD/`：

```text
inbox/2026-12-31/
  素材跑量_30天_20261231.csv          ← 28 列，同 12-24 源文件
  素材人群画像_30天_20261231.csv       ← 7 列
  直播场次_近30天_20261231.csv          ← 32 列
  review_data.json                     ← 可选（只影响 match_note）
```

**列名不要改**，照以下两份源文件：
- `零外品牌-素材五维与10条脚本_v0.1/数据/素材跑量_30天_20261224.csv`
- `零外品牌-素材五维与10条脚本_v0.1/数据/素材人群画像_30天_20261224.csv`
- `零外品牌-直播投放_v0.1/数据/直播场次_近30天_整理.csv`

## 入库

```powershell
$py = 'C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
Set-Location 'D:\Projet with ZHAOYUAN\品牌运营操盘\零外品牌-数据中台_v0.1'

& $py scripts\ingest_weekly.py `
  --snapshot-id 20261231-0020 `
  --collected-at '2026-12-31 00:20' `
  --window-start '2026-12-01 00:00:00' --window-end '2026-12-30 23:59:59' `
  --material-csv 'inbox\2026-12-31\素材跑量_30天_20261231.csv' `
  --audience-csv 'inbox\2026-12-31\素材人群画像_30天_20261231.csv' `
  --live-csv 'inbox\2026-12-31\直播场次_近30天_20261231.csv' `
  --review-json 'inbox\2026-12-31\review_data.json'

& $py scripts\validate.py
& $py scripts\weekly_report.py --date 2026-12-31 --note '周四晚数据汇总（周五上午汇报用）'
```

规则：
- **只零外DD**；官方号 / 全账户不混进来。
- **新 snapshot_id，不覆盖旧快照**；每次入库都是追加。
- 先 `validate.py` 全 PASS 再出周报；不过就停下来查。
- 千川素材/人群目前**没有导出** → 用 ego 抓后整理成以上列名；罗盘场次可直接「下载明细」。

取数入口：千川 `https://qianchuan.jinritemai.com/dataV3/roi2-material-analysis?aavid=1877746025964544`（零外DD / dtx951101）；罗盘 → 直播 → 场次明细 → 下载明细。
