# 未来自我 - 职业探索原型 (v1.0)

## 项目简介

"未来自我"是一个创新的职业探索工具，通过AI驱动的交互式体验，帮助用户探索职业可能性。

### 核心流程
1. **入职阶段**: 零摩擦匿名登录
2. **档案创建**: 完成当前档案问卷 + 创建未来人设
3. **写信交互**: 向未来自我写信，获得AI回信
4. **深度对话**: 与未来自我进行5条消息的深度聊天
5. **洞见总结**: 自动生成WOOP框架的职业洞见报告

## 技术架构

### 前端
- **框架**: React 18 + TypeScript
- **状态管理**: Zustand
- **UI组件**: Tailwind CSS + shadcn/ui
- **路由**: React Router v6
- **HTTP客户端**: Axios
- **部署**: Vercel

### 后端
- **框架**: FastAPI (Python 3.11+)
- **ORM**: SQLAlchemy 2.0
- **异步任务**: Celery + Redis
- **AI框架**: LangChain
- **向量化**: OpenAI Embeddings (text-embedding-3-small)
- **LLM**: GPT-4o-mini / Claude-3-Haiku/Sonnet
- **部署**: Render.com

### 数据库
- **主库**: PostgreSQL 15 + pgvector扩展
- **部署**: Supabase

### 任务队列
- **消息队列**: Redis
- **部署**: Render.com (Managed Redis)

## 项目结构

```
FutureSelf-V1/
├── backend/              # 后端服务
│   ├── app/             # FastAPI应用
│   ├── migrations/      # 数据库迁移
│   ├── worker/          # Celery Worker
│   └── tests/           # 后端测试
├── frontend/            # 前端应用
│   ├── src/            # 源代码
│   ├── public/         # 静态资源
│   └── tests/          # 前端测试
├── docs/               # 项目文档
├── docker-compose.yml  # 本地开发环境
└── README.md          # 项目说明
```

## 快速开始

### 本地开发环境

#### 前置要求
- Node.js 18+
- Python 3.11+
- Docker & Docker Compose

#### 步骤1: 启动数据层 (终端1)
```bash
docker-compose up
```

#### 步骤2: 启动后端API (终端2)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 步骤3: 启动后端Worker (终端3)
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
celery -A app.worker.tasks worker --loglevel=info
```

#### 步骤4: 启动前端 (终端4)
```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173 开始使用！

## 核心功能模块

### 模块一：用户与认证
- **F1.1**: 零摩擦匿名登录 (P0)

### 模块二：档案管理
- **F2.1**: 当前档案问卷 (P0)
- **F2.2**: 未来档案创建 (P0)

### 模块三：核心交互
- **F3.1.2**: 提交信件 (异步) (P0)
- **F3.1.3**: 阅读回信 (P0)
- **F3.2.2**: 实时聊天 (5条限制) (P0)

### 模块四：AI代理与编排
- **F4.2**: RAG记忆检索 (P0)
- **F4.3**: 异步回信生成 (P0)
- **F4.4**: 同步聊天响应 (P0)
- **F4.5**: 异步总结生成 (P1)
- **F4.6**: AI一致性监督 (P1)

### 模块五：洞见与报告
- **F5.1**: 触发报告生成 (P1)
- **F5.2**: 查看报告 (P1)
- **F5.3**: 报告状态轮询 (P1)

### 模块六：首页与导航
- **F6.1**: 首页导航 (P0)
- **F6.5**: 收信箱 (P0)
- **F6.6**: 回信状态轮询 (P0)
- **F6.7**: 重置会话 (仅开发) (P0)

## 环境变量配置

### 后端 (.env)
```
DATABASE_URL=postgresql://user:password@localhost:5432/future_self_db
REDIS_URL=redis://localhost:6379
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
LANGCHAIN_API_KEY=...
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=future-self-v1
```

### 前端 (.env.local)
```
VITE_API_URL=http://localhost:8000
VITE_APP_ENV=development
```

## 部署

详细部署指南请参阅 [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

## 文档

- [功能需求文档 (FRD)](docs/FRD.md)
- [数据库架构设计](docs/DATABASE.md)
- [系统架构说明](docs/SYSTEM_ARCHITECTURE.md)
- [技术架构说明](docs/TECH_ARCHITECTURE.md)
- [API接口文档](docs/API.md)
- [前端开发指南](docs/FRONTEND.md)
- [后端开发指南](docs/BACKEND.md)
- [部署手册](docs/DEPLOYMENT.md)

## 开发规范

- 代码风格: Python (Black + Ruff), TypeScript (ESLint + Prettier)
- 提交规范: Conventional Commits
- 分支策略: Git Flow

## 许可证

MIT License

## 联系方式

项目维护者: [Your Name]
Email: [Your Email]

