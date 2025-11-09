# 未来自我 - 开发指南

## 🎯 项目状态

**当前阶段**: 基础架构搭建完成，核心功能待实现

## ✅ 已完成

### 项目结构
- ✅ 根目录配置 (README, .gitignore, docker-compose.yml)
- ✅ 完整的项目文档 (FRD, API, 部署指南)
- ✅ 前后端项目框架

### 后端 (Backend)
- ✅ FastAPI 应用骨架 (`app/main.py`)
- ✅ 配置管理 (`app/core/config.py`)
- ✅ 数据库会话 (`app/core/database.py`)
- ✅ 8个数据模型 (SQLAlchemy)
- ✅ Alembic 迁移配置
- ✅ 基础API路由结构
- ✅ F1.1 用户初始化 API
- ✅ F2.1/F2.2 档案管理 API

### 前端 (Frontend)
- ✅ React + TypeScript + Vite 配置
- ✅ Tailwind CSS 配置
- ✅ 路由配置 (React Router)
- ✅ 用户状态管理 (Zustand)
- ✅ F1.1 匿名用户初始化
- ✅ F6.1 首页导航
- ✅ F6.7 重置会话
- ✅ 入职引导页面
- ✅ 所有页面组件骨架

## 🚧 待实现功能

### 优先级 P0 (必须完成)

#### 后端 API 端点
1. **信件模块** (`backend/app/api/v1/endpoints/letter.py`)
   - [ ] POST `/letters/submit` - F3.1.2 提交信件
   - [ ] GET `/letters/status` - F6.6 轮询状态
   - [ ] GET `/letters/reply/{id}` - F3.1.3 获取回信
   - [ ] GET `/inbox/latest` - F6.5 收信箱

2. **聊天模块** (`backend/app/api/v1/endpoints/chat.py`)
   - [ ] GET `/chat/{id}/history` - F3.2.3 聊天历史
   - [ ] POST `/chat/{id}/send` - F3.2.2 发送消息 (5条限制)

3. **报告模块** (`backend/app/api/v1/endpoints/report.py`)
   - [ ] POST `/report/generate` - F5.1 触发生成
   - [ ] GET `/report/status` - F5.3 轮询状态
   - [ ] GET `/report/latest` - F5.2 获取报告

#### 后端 Worker (Celery)
创建 `backend/app/worker/` 目录:

1. **任务定义** (`tasks.py`)
   - [ ] `process_letter(letter_id)` - F4.3 异步回信生成
   - [ ] `generate_report(user_id)` - F4.5 异步报告生成

2. **AI 服务** (`backend/app/services/`)
   - [ ] `ai_service.py` - LangChain 集成
   - [ ] `vector_service.py` - 向量化 + RAG (F4.2)
   - [ ] `prompt_templates.py` - Prompt 模板
   - [ ] `validator.py` - AI 一致性监督 (F4.6)

3. **向量化集成**
   - [ ] OpenAI Embedding API 调用
   - [ ] pgvector 写入逻辑
   - [ ] RAG 检索逻辑

#### 前端页面实现
完善 `frontend/src/pages/` 中的组件:

1. **ProfileQuestionnairePage** (F2.1)
   - [ ] 多步骤表单 (4步)
   - [ ] 表单验证 (Zod)
   - [ ] 提交到后端

2. **FutureProfilePage** (F2.2)
   - [ ] 人设创建表单
   - [ ] 支持创建多个 (最多3个)
   - [ ] 向量化触发

3. **WriteLetterPage** (F3.1.2)
   - [ ] 富文本编辑器
   - [ ] 异步提交
   - [ ] 跳转到轮询页面

4. **InboxPage** (F6.5 + F6.6)
   - [ ] 回信列表展示
   - [ ] 状态轮询 (3-5秒)
   - [ ] chat_status 标记

5. **LetterReplyPage** (F3.1.3)
   - [ ] 回信全文展示
   - [ ] "开始聊天"按钮
   - [ ] 路由跳转

6. **ChatPage** (F3.2.2 + F3.2.3)
   - [ ] 聊天界面 UI
   - [ ] 消息历史加载
   - [ ] 实时消息发送
   - [ ] 5条消息计数器
   - [ ] 自动触发 F5.1

7. **ReportPage** (F5.2 + F5.3)
   - [ ] 轮询报告状态
   - [ ] WOOP 框架展示
   - [ ] 美化设计

### 优先级 P1 (强烈建议)

#### AI Prompt 工程
创建 `backend/app/prompts/` 目录:

- [ ] `letter_reply_prompt.py` - F4.3 回信生成 Prompt
- [ ] `chat_response_prompt.py` - F4.4 聊天响应 Prompt
- [ ] `report_generation_prompt.py` - F4.5 报告生成 Prompt
- [ ] `validator_prompt.py` - F4.6 一致性检查 Prompt

#### 监控与日志
- [ ] LangSmith 集成
- [ ] 性能监控 (聊天 < 8s SLA)
- [ ] 错误日志记录

#### 测试
- [ ] 后端 API 集成测试 (`backend/tests/`)
- [ ] 前端组件单元测试 (`frontend/src/__tests__/`)
- [ ] E2E 测试 (Playwright)

### 优先级 P2 (可选)

#### 部署配置
- [ ] Render.com 配置文件
- [ ] Vercel 配置文件
- [ ] 生产环境变量管理
- [ ] CI/CD Pipeline (GitHub Actions)

#### UI/UX 优化
- [ ] Loading 动画
- [ ] 错误边界组件
- [ ] Toast 通知
- [ ] 响应式设计优化

## 📝 开发流程建议

### 阶段 1: 完成数据流 (3-4天)
1. 创建数据库迁移并执行
2. 实现所有后端 API 端点 (无 AI)
3. 前端页面与 API 集成
4. 测试完整用户流程 (使用 Mock 数据)

### 阶段 2: AI 集成 (3-5天)
1. 实现向量化服务 (OpenAI Embedding)
2. 实现 RAG 检索 (pgvector)
3. 编写 Prompt 模板
4. 实现 Celery Worker 任务
5. 集成 LangChain + OpenAI/Anthropic
6. 实现 AI 监督层 (F4.6)

### 阶段 3: 测试与优化 (2-3天)
1. 编写单元测试
2. 性能优化 (聊天响应时间)
3. 错误处理完善
4. UI/UX 细节打磨

### 阶段 4: 部署 (1-2天)
1. 配置生产环境变量
2. 部署到 Supabase + Render + Vercel
3. 烟雾测试
4. 文档更新

## 🛠️ 开发命令速查

### 后端
```bash
# 创建迁移
alembic revision --autogenerate -m "description"

# 执行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1

# 启动 API
uvicorn app.main:app --reload

# 启动 Worker
celery -A app.worker.tasks worker --loglevel=info

# 运行测试
pytest tests/ -v --cov=app

# 代码格式化
black app/
ruff check app/
```

### 前端
```bash
# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 预览构建
npm run preview

# 代码检查
npm run lint

# 类型检查
npx tsc --noEmit

# 运行测试
npm test
```

### Docker
```bash
# 启动数据库和 Redis
docker-compose up -d

# 停止
docker-compose down

# 查看日志
docker-compose logs -f

# 重建
docker-compose up -d --build
```

## 📚 关键文件路径

### 配置文件
- 后端环境变量: `backend/.env`
- 前端环境变量: `frontend/.env.local`
- 数据库迁移: `backend/migrations/`

### API 实现
- 路由定义: `backend/app/api/v1/endpoints/`
- 数据模型: `backend/app/models/`
- Schema: `backend/app/schemas/`

### 前端实现
- 页面组件: `frontend/src/pages/`
- 状态管理: `frontend/src/stores/`
- API 调用: `frontend/src/services/`

### 文档
- 功能需求: `docs/FRD.md`
- API 文档: `docs/API.md`
- 项目总结: `PROJECT_SUMMARY.md`

## 🐛 常见问题

### 数据库相关
**Q: Cannot connect to PostgreSQL**  
A: 检查 Docker 是否运行，端口 5432 是否被占用

**Q: pgvector extension not found**  
A: 使用 `ankane/pgvector` Docker 镜像，或手动安装扩展

### API 相关
**Q: CORS 错误**  
A: 检查 `backend/app/core/config.py` 中的 `CORS_ORIGINS` 配置

**Q: 422 Validation Error**  
A: 检查请求体格式是否符合 Schema 定义

### Worker 相关
**Q: Celery worker not consuming tasks**  
A: 检查 Redis 连接，确保 `CELERY_BROKER_URL` 配置正确

**Q: Task timeout**  
A: 调整 Celery 配置中的超时时间

## 🎓 学习资源

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [SQLAlchemy 2.0 教程](https://docs.sqlalchemy.org/en/20/)
- [Celery 文档](https://docs.celeryq.dev/)
- [LangChain 文档](https://python.langchain.com/)
- [React Query 文档](https://tanstack.com/query/latest)
- [Zustand 文档](https://github.com/pmndrs/zustand)

## 📞 支持

遇到问题？
1. 查看 `docs/` 目录下的文档
2. 检查 `PROJECT_SUMMARY.md` 中的已知问题
3. 查看代码中的 TODO 注释

---

**祝开发顺利！** 🚀

