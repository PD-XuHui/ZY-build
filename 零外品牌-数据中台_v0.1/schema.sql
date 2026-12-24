-- 零外品牌 · 数据中台 v0.1
-- SQLite 3 · 只收录创始人账号「零外DD」（is_ip_eval=1）；官方号另存，不混算。
-- 设计原则：快照只追加，不覆盖；口径集中在 view / report 脚本里。

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS meta (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

-- 账号 ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS accounts (
  account_id TEXT PRIMARY KEY,
  platform TEXT NOT NULL DEFAULT 'douyin',
  display_name TEXT NOT NULL,
  handle TEXT,
  role TEXT,
  is_ip_eval INTEGER NOT NULL DEFAULT 0 CHECK (is_ip_eval IN (0, 1)),
  note TEXT
);

-- 采集批次 -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS ingest_batches (
  batch_id TEXT PRIMARY KEY,
  source TEXT NOT NULL,                 -- qianchuan_material / compass_live / repo_seed
  collected_at TEXT NOT NULL,
  window_start TEXT,
  window_end TEXT,
  scope TEXT,
  file_path TEXT,
  row_count INTEGER,
  checksum TEXT,
  note TEXT
);
CREATE INDEX IF NOT EXISTS idx_batches_source ON ingest_batches(source, collected_at);

-- 素材维度 -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS materials (
  material_id TEXT PRIMARY KEY,
  seq_no INTEGER,
  title TEXT NOT NULL,
  group_label TEXT,
  first_seen_date TEXT,
  status TEXT NOT NULL DEFAULT 'active',   -- active / watch / stopped
  compliance_status TEXT NOT NULL DEFAULT 'unknown',
  note TEXT
);

-- 素材快照（一行 = 一个快照 × 一条素材）---------------------------------
CREATE TABLE IF NOT EXISTS material_snapshots (
  snapshot_id TEXT NOT NULL,
  material_id TEXT NOT NULL,
  batch_id TEXT,
  spend REAL,
  impressions INTEGER,
  clicks INTEGER,
  ctr_pct REAL,
  s3_pct REAL,
  orders INTEGER,
  gmv REAL,
  roi_overall REAL,
  roi_1h REAL,
  cvr_pct REAL,
  cost_per_order REAL,
  cpc REAL,
  cpm REAL,
  PRIMARY KEY (snapshot_id, material_id),
  FOREIGN KEY (material_id) REFERENCES materials(material_id),
  FOREIGN KEY (batch_id) REFERENCES ingest_batches(batch_id)
);
CREATE INDEX IF NOT EXISTS idx_ms_snapshot ON material_snapshots(snapshot_id);
CREATE INDEX IF NOT EXISTS idx_ms_material ON material_snapshots(material_id);

-- 素材人群画像（曝光口径，一行 = 快照 × 素材 × 维度 × 分类）--------------
CREATE TABLE IF NOT EXISTS material_audience (
  snapshot_id TEXT NOT NULL,
  material_id TEXT NOT NULL,
  dimension TEXT NOT NULL,     -- 八大人群 / 年龄 / 性别 / 省份 / 城市
  category TEXT NOT NULL,
  exposure INTEGER,
  clicks INTEGER,
  gmv REAL,
  PRIMARY KEY (snapshot_id, material_id, dimension, category),
  FOREIGN KEY (material_id) REFERENCES materials(material_id)
);
CREATE INDEX IF NOT EXISTS idx_ma_snapshot ON material_audience(snapshot_id);

-- 判定（四道闸的结论 + 依据）--------------------------------------------
CREATE TABLE IF NOT EXISTS material_verdicts (
  snapshot_id TEXT NOT NULL,
  material_id TEXT NOT NULL,
  verdict TEXT NOT NULL,          -- 不合格 / 样本不足 / 观察 / 可放量合格
  disposition TEXT,
  reason TEXT,
  match_judgment TEXT,
  match_note TEXT,
  audience_coverage_pct REAL,
  age_31_50_pct REAL,
  female_pct REAL,
  reviewed_at TEXT,
  PRIMARY KEY (snapshot_id, material_id),
  FOREIGN KEY (material_id) REFERENCES materials(material_id)
);

-- 直播场次（罗盘，一行 = 一场）--------------------------------------------
CREATE TABLE IF NOT EXISTS live_sessions (
  session_id TEXT PRIMARY KEY,
  live_room_id TEXT,
  account_id TEXT NOT NULL DEFAULT 'zeroout_dd',
  session_date TEXT NOT NULL,
  start_time TEXT,
  end_time TEXT,
  duration_min INTEGER,
  exposure_people INTEGER,
  exposure_times INTEGER,
  watch_people INTEGER,
  watch_times INTEGER,
  entry_rate_people_pct REAL,
  exposure_watch_rate_times_pct REAL,
  peak_online INTEGER,
  avg_online REAL,
  avg_stay_min REAL,
  comments INTEGER,
  interaction_rate_pct REAL,
  new_fans INTEGER,
  follow_rate_pct REAL,
  paid_exposure_times INTEGER,
  paid_exposure_share_pct REAL,
  product_exposure_people INTEGER,
  product_click_people INTEGER,
  product_ctr_people_pct REAL,
  watch_to_order_rate_people_pct REAL,
  buyers INTEGER,
  orders INTEGER,
  gmv REAL,
  user_pay REAL,
  ad_spend REAL,
  ad_spend_shop_bound REAL,
  ad_spend_shop_invested REAL,
  gpm REAL,
  refund_amount REAL,
  net_gmv REAL,
  refund_rate_1h REAL,
  first_order_rate_pct REAL,
  source_batch_id TEXT,
  note TEXT,
  FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);
CREATE INDEX IF NOT EXISTS idx_live_date ON live_sessions(session_date);

-- 内容/脚本（来自内容体系）----------------------------------------------
CREATE TABLE IF NOT EXISTS content_topics (
  topic_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  track TEXT,
  evidence_summary TEXT,
  status TEXT,
  priority TEXT,
  source TEXT,
  note TEXT
);

CREATE TABLE IF NOT EXISTS content_scripts (
  script_id TEXT PRIMARY KEY,
  topic_id TEXT,
  track TEXT,
  title TEXT,
  duration TEXT,
  audience_hypothesis TEXT,
  status TEXT NOT NULL DEFAULT '草稿·待合规',
  source_file TEXT,
  note TEXT,
  FOREIGN KEY (topic_id) REFERENCES content_topics(topic_id)
);

CREATE TABLE IF NOT EXISTS content_assets (
  asset_id TEXT PRIMARY KEY,
  script_id TEXT,
  topic_id TEXT,
  track TEXT,
  version TEXT,
  platform TEXT,
  account_id TEXT DEFAULT 'zeroout_dd',
  publish_date TEXT,
  url TEXT,
  compliance_status TEXT,
  raw_path TEXT,
  d1_play INTEGER, d3_play INTEGER, d7_play INTEGER,
  d7_completion_rate REAL,
  d7_engagement_rate REAL,
  profile_visits INTEGER,
  new_followers INTEGER,
  verdict TEXT,
  note TEXT,
  created_at TEXT
);

-- 周报 / 数据缺口 ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS weekly_reports (
  report_id TEXT PRIMARY KEY,
  week_start TEXT,
  week_end TEXT,
  report_date TEXT,
  generated_at TEXT,
  file_path TEXT,
  headline TEXT,
  status TEXT DEFAULT 'draft',
  note TEXT
);

CREATE TABLE IF NOT EXISTS data_gaps (
  gap_id INTEGER PRIMARY KEY AUTOINCREMENT,
  gap_code TEXT UNIQUE,
  description TEXT,
  impact TEXT,
  status TEXT DEFAULT 'open',
  owner TEXT,
  due_date TEXT
);

-- 便捷视图：最新一期素材快照（按 ingest_batches.collected_at）-----------------
CREATE VIEW IF NOT EXISTS v_latest_material_snapshot AS
SELECT ms.*
FROM material_snapshots ms
WHERE ms.snapshot_id = (
  SELECT batch_id FROM ingest_batches
  WHERE source = 'qianchuan_material'
  ORDER BY collected_at DESC LIMIT 1
);

CREATE VIEW IF NOT EXISTS v_latest_material_verdict AS
SELECT mv.*
FROM material_verdicts mv
WHERE mv.snapshot_id = (
  SELECT batch_id FROM ingest_batches
  WHERE source = 'qianchuan_material'
  ORDER BY collected_at DESC LIMIT 1
);
