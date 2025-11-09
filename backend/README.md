# FutureSelf Backend

未来自我项目的后端服务，基于 FastAPI 和 Python 3.11+。

## 技术栈

- **Web框架**: FastAPI 0.104+
- **ORM**: SQLAlchemy 2.0
- **数据库**: PostgreSQL 15 + pgvector
- **任务队列**: Celery + Redis
- **AI框架**: LangChain
- **LLM**: OpenAI GPT-4o-mini / Anthropic Claude-3
- **向量化**: OpenAI text-embedding-3-small

## 项目结构

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用入口
│   ├── core/                # 核心配置
│   │   ├── config.py        # 环境配置
│   │   └── database.py      # 数据库会话
│   ├── models/              # SQLAlchemy 模型 (8个表)
│   │   ├── user.py
│   │   ├── profile.py
│   │   ├── letter.py
│   │   ├── chat.py
│   │   ├── report.py
│   │   └── vector.py
│   ├── schemas/             # Pydantic 模型
│   ├── api/                 # API 路由
│   │   └── v1/
│   │       └── endpoints/
│   ├── services/            # 业务逻辑层
│   └── worker/              # Celery Worker
├── migrations/              # Alembic 迁移
├── tests/                   # 测试
├── requirements.txt
└── .env                     # 环境变量 (需创建)
```

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件（参考 `.env.example`）:

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/future_self_db
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

### 3. 启动数据库 (Docker)

```bash
# 在项目根目录
cd ..
docker-compose up -d
```

### 4. 运行数据库迁移

```bash
# 创建初始迁移
alembic revision --autogenerate -m "Initial migration"

# 执行迁移
alembic upgrade head
```

### 5. 启动开发服务器

```bash
# 启动 API 服务器 (终端 1)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 启动 Worker (终端 2)
celery -A app.worker.tasks worker --loglevel=info
```

访问:
- API: http://localhost:8000
- 文档: http://localhost:8000/docs
- Health: http://localhost:8000/health

## API 模块

### 1. 用户与认证 (`/api/v1/user`)
- `POST /init` - F1.1: 匿名用户初始化

### 2. 档案管理 (`/api/v1/profile`)
- `POST /current` - F2.1: 提交当前档案
- `POST /future` - F2.2: 创建未来档案

### 3. 信件交互 (`/api/v1/letters`)
- `POST /submit` - F3.1.2: 提交信件 (异步)
- `GET /status` - F6.6: 检查回信状态
- `GET /reply/{reply_id}` - F3.1.3: 获取单封回信

### 4. 收信箱 (`/api/v1/inbox`)
- `GET /latest` - F6.5: 获取收信箱

### 5. 聊天 (`/api/v1/chat`)
- `GET /{future_profile_id}/history` - F3.2.3: 获取聊天历史
- `POST /{future_profile_id}/send` - F3.2.2: 发送消息 (同步, 5条限制)

### 6. 报告 (`/api/v1/report`)
- `POST /generate` - F5.1: 触发报告生成 (异步)
- `GET /status` - F5.3: 检查报告状态
- `GET /latest` - F5.2: 获取报告

## 数据库架构

8个核心表:
1. `users` - 用户
2. `current_profiles` - 当前档案
3. `future_profiles` - 未来档案
4. `letters` - 信件
5. `letter_replies` - 回信
6. `chat_messages` - 聊天消息
7. `reports` - 报告
8. `vector_memory` - 向量记忆 (pgvector)

## 异步任务

### Worker 任务:
- `process_letter` - F4.3: 异步生成回信
- `generate_report` - F4.5: 异步生成总结报告

## 开发规范

### 代码格式化
```bash
# Black
black app/

# Ruff
ruff check app/
```

### 类型检查
```bash
mypy app/
```

### 测试
```bash
pytest tests/ -v --cov=app
```

## 部署

详见主项目的 `docs/DEPLOYMENT.md`

## 常见问题

### Q: 数据库连接失败?
A: 确保 PostgreSQL 已启动，并且 `.env` 中的 `DATABASE_URL` 正确。

### Q: pgvector 扩展未找到?
A: 使用 `ankane/pgvector` Docker 镜像，或手动安装 pgvector 扩展。

### Q: Worker 无法连接 Redis?
A: 确保 Redis 已启动，并且 `.env` 中的 `REDIS_URL` 正确。

## 许可证

MIT License

