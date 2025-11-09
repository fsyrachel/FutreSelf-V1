# Future Self v1.3 快速开始指南

## 🎯 版本说明

本指南适用于 **DB v1.3** (新问卷架构)

**核心变更**:
- ✅ F2.1: 4部分结构化问卷 (基本信息、价值观、人格、生命故事)
- ✅ F2.2: 3模块未来档案 (价值观、愿景、障碍)
- ✅ API v1.5: 完整的RESTful API
- ✅ 数据库迁移: Alembic自动化

---

## 📋 前置要求

- **Python**: 3.9+
- **Node.js**: 18+
- **PostgreSQL**: 14+ (带 pgvector 扩展)
- **Redis**: 6+
- **Docker** (可选): 用于本地开发

---

## 🚀 快速启动 (5分钟)

### 方式1: Docker (推荐)

```bash
# 1. 克隆项目
git clone <your-repo-url>
cd FutreSelf-V1

# 2. 启动数据库和Redis
docker-compose up -d

# 3. 配置环境变量
cp backend/.env.example backend/.env
# 编辑 backend/.env，填入必要的配置

# 4. 安装后端依赖
cd backend
pip install -r requirements.txt

# 5. 运行数据库迁移
alembic upgrade head

# 6. 启动后端
python -m uvicorn app.main:app --reload --port 8000

# 7. 新终端：启动Celery Worker
celery -A app.worker.tasks worker --loglevel=info

# 8. 新终端：安装前端依赖并启动
cd ../frontend
npm install
npm run dev
```

访问:
- 前端: http://localhost:5173
- 后端API文档: http://localhost:8000/docs
- 后端健康检查: http://localhost:8000/health

---

### 方式2: 手动安装

#### 步骤1: 安装PostgreSQL和Redis

**macOS**:
```bash
brew install postgresql@14 redis
brew services start postgresql@14
brew services start redis
```

**Ubuntu/Debian**:
```bash
sudo apt update
sudo apt install postgresql-14 postgresql-contrib redis-server
sudo systemctl start postgresql redis
```

**Windows**:
- 下载 [PostgreSQL](https://www.postgresql.org/download/windows/)
- 下载 [Redis](https://redis.io/download/)

#### 步骤2: 配置PostgreSQL

```bash
# 创建数据库
psql -U postgres -c "CREATE DATABASE future_self_db;"

# 启用 pgvector 扩展
psql -U postgres -d future_self_db -c "CREATE EXTENSION vector;"
```

#### 步骤3: 配置环境变量

```bash
cd backend
cp .env.example .env
```

编辑 `.env`:
```env
# 数据库
DATABASE_URL=postgresql://postgres:password@localhost:5432/future_self_db

# Redis
REDIS_URL=redis://localhost:6379/0

# AI API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# 配置
MAX_CHAT_MESSAGES=5
MAX_FUTURE_PROFILES=3
```

#### 步骤4: 安装依赖并运行

```bash
# 后端
cd backend
pip install -r requirements.txt
alembic upgrade head
python -m uvicorn app.main:app --reload --port 8000

# 新终端：Celery Worker
cd backend
celery -A app.worker.tasks worker --loglevel=info

# 新终端：前端
cd frontend
npm install
npm run dev
```

---

## 🧪 验证安装

### 1. 检查后端健康状态

```bash
curl http://localhost:8000/health
```

预期响应:
```json
{
  "status": "healthy",
  "database": "connected",
  "redis": "connected"
}
```

### 2. 测试用户初始化 (F1.1)

```bash
curl -X POST "http://localhost:8000/api/v1/user/init" \
  -H "Content-Type: application/json" \
  -d '{"anonymous_user_id": null}'
```

预期响应:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "ONBOARDING"
}
```

### 3. 测试当前档案创建 (F2.1)

保存 `user_id` 并测试：

```bash
USER_ID="<从上一步获取的UUID>"

curl -X POST "http://localhost:8000/api/v1/profile/current?user_id=$USER_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "demo_data": {
      "name": "测试用户",
      "age": 25,
      "status": "研究生",
      "field": "计算机",
      "interests": ["AI"],
      "location": "上海",
      "future_location": "北京"
    },
    "vals_data": {
      "self_direction": 5, "stimulation": 4, "hedonism": 4,
      "achievement": 5, "power": 2, "security": 5,
      "conformity": 3, "tradition": 2, "benevolence": 4,
      "universalism": 5
    },
    "bfi_data": {
      "extraversion": 4.0, "agreeableness": 3.5,
      "conscientiousness": 5.0, "neuroticism": 2.0,
      "openness": 4.5
    },
    "story_data": {
      "proud_moment": "我人生中一个让我感到自豪的时刻是完成了我的第一个独立研究项目，这个项目让我深刻体会到了科研的魅力和成就感。",
      "turning_point": "一个让我对未来方向产生改变的重要事件是在实习期间接触到了用户研究领域，这让我意识到技术与人文的结合是多么重要。",
      "difficult_moment": "一个我曾感到受挫或迷茫的经历是面对技术瓶颈时，不知道是继续深入还是转换方向，那段时间我经常质疑自己的选择。"
    }
  }'
```

预期响应:
```json
{
  "status": "CURRENT_PROFILE_SAVED"
}
```

---

## 📖 完整用户流程测试

### 步骤1: 初始化用户
```bash
USER_ID=$(curl -s -X POST "http://localhost:8000/api/v1/user/init" \
  -H "Content-Type: application/json" \
  -d '{"anonymous_user_id": null}' | jq -r '.user_id')

echo "User ID: $USER_ID"
```

### 步骤2: 创建当前档案
(使用上面的 F2.1 测试命令)

### 步骤3: 创建未来档案

```bash
curl -X POST "http://localhost:8000/api/v1/profile/future?user_id=$USER_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "profiles": [
      {
        "profile_name": "UX研究员",
        "future_values": "我希望我的工作能够真正帮助到他人，让产品更加人性化。我相信通过深入了解用户需求，可以创造出更有意义的产品体验。我希望能在工作中保持好奇心和同理心。",
        "future_vision": "我理想的状态是在一家注重用户体验的科技公司工作，领导一个小型研究团队。我希望能够平衡工作与生活，同时保持对新技术的持续学习。我看到自己在会议上分享研究发现，推动产品决策。",
        "future_obstacles": "我担心我的技术背景不够扎实，可能在与工程师沟通时遇到困难。同时，我也担心从学术界转向工业界后，研究的深度会受到影响。此外，我对自己的沟通能力和领导能力还不够自信。"
      }
    ]
  }'
```

预期响应:
```json
{
  "status": "ACTIVE",
  "user_id": "...",
  "created_profiles": [
    {
      "future_profile_id": "...",
      "profile_name": "UX研究员"
    }
  ]
}
```

### 步骤4: 提交信件

```bash
curl -X POST "http://localhost:8000/api/v1/letters/submit?user_id=$USER_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "亲爱的未来的我，\n\n我现在正处于人生的十字路口。我在思考是否应该继续读博，还是进入工业界。我对用户研究很感兴趣，但又担心自己的技术背景不够扎实。我也不确定自己是否适合做研究，还是更适合做产品。\n\n你现在过得怎么样？你当时是怎么做出选择的？你后悔过吗？\n\n过去的你"
  }'
```

### 步骤5: 轮询回信状态

```bash
# 每3秒检查一次
while true; do
  STATUS=$(curl -s "http://localhost:8000/api/v1/letters/status?user_id=$USER_ID" | jq -r '.status')
  echo "Status: $STATUS"
  
  if [ "$STATUS" = "REPLIES_READY" ]; then
    echo "✅ 回信已生成！"
    break
  fi
  
  sleep 3
done
```

### 步骤6: 查看收信箱

```bash
curl -s "http://localhost:8000/api/v1/inbox/latest?user_id=$USER_ID" | jq
```

### 步骤7: 查看单封回信

```bash
REPLY_ID=$(curl -s "http://localhost:8000/api/v1/inbox/latest?user_id=$USER_ID" | jq -r '.replies[0].reply_id')

curl -s "http://localhost:8000/api/v1/letters/reply/$REPLY_ID" | jq
```

---

## 🐛 常见问题

### 问题1: `alembic upgrade head` 失败

**错误**: `sqlalchemy.exc.OperationalError: (psycopg2.OperationalError) FATAL: database "future_self_db" does not exist`

**解决**:
```bash
psql -U postgres -c "CREATE DATABASE future_self_db;"
psql -U postgres -d future_self_db -c "CREATE EXTENSION vector;"
```

---

### 问题2: Celery Worker 无法连接Redis

**错误**: `kombu.exceptions.OperationalError: [Errno 111] Connection refused`

**解决**:
```bash
# 检查Redis是否运行
redis-cli ping
# 应该返回 PONG

# 如果没有运行，启动Redis
# macOS
brew services start redis

# Linux
sudo systemctl start redis
```

---

### 问题3: OpenAI API Key 错误

**错误**: `openai.error.AuthenticationError: Invalid API key`

**解决**:
1. 检查 `backend/.env` 中的 `OPENAI_API_KEY`
2. 确保没有多余的空格或引号
3. 验证密钥: https://platform.openai.com/api-keys

---

### 问题4: 前端无法连接后端

**错误**: `Failed to fetch` 或 `Network Error`

**解决**:
1. 确保后端正在运行: `curl http://localhost:8000/health`
2. 检查前端 `vite.config.ts` 中的 proxy 配置
3. 检查 CORS 设置（`backend/app/main.py`）

---

## 📚 下一步

- 📖 阅读 [API 接口文档 v1.5](./docs/API_v1.5.md)
- 📖 阅读 [数据库架构 v1.3](./docs/DATABASE_v1.3.md)
- 🧑‍💻 查看 [开发指南](./DEVELOPMENT_GUIDE.md)
- 🚀 查看 [部署手册](./DEPLOYMENT.md)

---

## 💬 获取帮助

- 查看 [API 文档](http://localhost:8000/docs)
- 查看 [项目 README](./README.md)
- 提交 Issue: <your-repo-url>/issues

---

**版本**: v1.3  
**最后更新**: 2024-11-09  
**维护者**: 开发团队

