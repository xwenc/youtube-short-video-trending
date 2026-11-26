# YouTube 游戏热点 & Shorts 雷达系统（程序文档）

## 1. 功能概述
本系统用于每日追踪 YouTube 平台游戏垂类的爆款内容与搜索趋势，支持按国家/地区切换并归档至本地 MySQL 数据库：
1. **每日最热游戏长视频**：调用 YouTube Data API v3 `videos.list`（`chart=mostPopular`, `videoCategoryId=20`），获取当日官方游戏热度榜。
2. **每日最热游戏 Shorts 短视频**：结合 `search.list`（最近 48 小时、`videoDuration=short`、按 `viewCount` 排序）与 `videos.list` 精确时长过滤（`<= 65s`），筛选爆发型游戏短视频。
3. **每日游戏热度词挖掘**：融合爆款视频 Tags、标题双词短语（Bigram）以及 YouTube 搜索框实时自动补全（Autocomplete），生成综合热度分与较昨日排名变化（`rank_delta`）。
4. **自动定时任务**：后端内置 `APScheduler`，每日 09:00 自动执行数据快照采集，支持按历史日期回溯。

---

## 2. 前置环境与 API 密钥申请

### 2.1 获取 YouTube Data API v3 Key
1. 登录 [Google Cloud Console](https://console.cloud.google.com/) 并新建项目。
2. 进入 **API 和服务 -> 库**，搜索并启用 **YouTube Data API v3**。
3. 进入 **API 和服务 -> 凭据 -> 创建凭据 -> API 密钥**，复制生成的 Key。
4. **配额说明**：默认每日免费配额为 **10,000 单位**。本程序每次点击「立即采集今日数据」约消耗 `1 + 4×100 + 1 = 402` 单位，每日可手动刷新约 20 次。

### 2.2 初始化 MySQL 数据库
确保本地 MySQL 8.x 已启动，执行建表脚本：
```bash
mysql -u root -p < backend/schema.sql
```

---

## 3. 本地启动步骤

### Docker 一键启动（推荐）
确保 Docker Desktop 已运行，在项目根目录执行：
```bash
cp .env.example .env
# 在根目录 .env 中填写 YOUTUBE_API_KEY
docker compose up -d --build --wait
```
访问前端 http://localhost:5173 ，后端文档 http://localhost:8000/docs 。
未配置 API Key 时可以打开界面和查询数据库，采集 YouTube 数据需要有效密钥。
容器使用 Europe/Madrid 时区，每日 09:00 执行采集任务。

```bash
docker compose ps                   # 查看运行状态
docker compose logs -f              # 查看日志
docker compose down                 # 停止服务，保留数据库数据
docker compose up -d --force-recreate backend  # 修改 .env 后应用密钥
```
MySQL 使用 Docker volume 持久化，仅在容器网络中开放。Compose 中的数据库密码用于本地开发。
首次启动会自动初始化数据库，无需手动执行 SQL。

### 3.1 启动后端（FastAPI）
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# 编辑 .env，填入 YOUTUBE_API_KEY 与 DATABASE_URL

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
* 后端健康检查：`http://localhost:8000/health`
* Swagger 在线接口文档：`http://localhost:8000/docs`

### 3.2 启动前端（React + Vite）
```bash
cd frontend
npm install
npm run dev
```
* 浏览器访问：`http://localhost:5173`

---

## 4. 核心 REST API 接口说明

| 方法 | 路径 | 说明 | 核心参数 |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/radar/sync` | 触发一次全量采集并写入 MySQL | `region_code` (如 `US`, `ES`, `JP`), `seed_keywords` (字符串数组) |
| `GET` | `/api/radar/videos` | 查询热门长视频或 Shorts 列表 | `video_type` (`short` / `long`), `region_code`, `snapshot_date`, `sort_by` (`view_count` / `views_per_hour`) |
| `GET` | `/api/radar/keywords` | 查询当日聚合热度词与排名变化 | `region_code`, `snapshot_date` |
