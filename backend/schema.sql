CREATE DATABASE IF NOT EXISTS yt_gaming_radar
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE yt_gaming_radar;

CREATE TABLE IF NOT EXISTS crawl_batches (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  region_code VARCHAR(10) NOT NULL COMMENT '地区代码，如 US, ES, JP, TW',
  query_keyword VARCHAR(100) DEFAULT '' COMMENT '附加搜索词',
  status VARCHAR(20) NOT NULL DEFAULT 'completed',
  long_video_count INT NOT NULL DEFAULT 0,
  short_video_count INT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_region_created (region_code, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS gaming_videos (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  batch_id BIGINT NOT NULL,
  video_id VARCHAR(32) NOT NULL,
  video_type ENUM('long', 'short') NOT NULL COMMENT 'long=热门长视频, short=Shorts短视频',
  region_code VARCHAR(10) NOT NULL,
  title VARCHAR(500) NOT NULL,
  channel_title VARCHAR(255) NOT NULL,
  channel_id VARCHAR(64) NOT NULL,
  thumbnail_url VARCHAR(500) NOT NULL,
  duration_sec INT NOT NULL DEFAULT 0,
  view_count BIGINT NOT NULL DEFAULT 0,
  like_count BIGINT NOT NULL DEFAULT 0,
  comment_count BIGINT NOT NULL DEFAULT 0,
  views_per_hour DECIMAL(14, 2) NOT NULL DEFAULT 0 COMMENT '每小时平均播放增速',
  tags_json JSON NULL,
  published_at DATETIME NOT NULL,
  snapshot_date DATE NOT NULL COMMENT '统计日期',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_date_region_type_vid (snapshot_date, region_code, video_type, video_id),
  INDEX idx_snapshot_type_views (snapshot_date, region_code, video_type, view_count DESC),
  CONSTRAINT fk_videos_batch FOREIGN KEY (batch_id) REFERENCES crawl_batches(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS trending_keywords (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  snapshot_date DATE NOT NULL,
  region_code VARCHAR(10) NOT NULL,
  keyword VARCHAR(120) NOT NULL,
  source_type ENUM('video_tag', 'title_ngram', 'autocomplete') NOT NULL,
  video_mentions INT NOT NULL DEFAULT 1 COMMENT '关联高热视频数',
  total_views BIGINT NOT NULL DEFAULT 0 COMMENT '关联视频总播放量',
  heat_score DECIMAL(14, 2) NOT NULL DEFAULT 0 COMMENT '综合热度分',
  rank_delta INT NOT NULL DEFAULT 0 COMMENT '较昨日排名变化',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_date_region_kw (snapshot_date, region_code, keyword),
  INDEX idx_date_region_score (snapshot_date, region_code, heat_score DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
