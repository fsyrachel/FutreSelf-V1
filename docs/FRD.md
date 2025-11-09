# 功能需求文档 (FRD) - v1.10

## 文档目的
最终定义 P1 冲刺 (Sprint) 的最小化功能范围。

## 核心流程
入职 (无隐私) -> 写信 -> 读信 -> (5条)聊天 -> 自动总结 -> 看报告 -> 状态禁用

## 核心架构决策

1. **登录 (F1.1)**: 零摩擦匿名登录，F1.1 必须负责新用户的路由
2. **异步流程 (F3.1.2)**: "提交 -> 异步轮询 -> 展示"架构
3. **AI 监督 (F4.6)**: P1 必须包含一致性监督层
4. **本地测试重置 (F6.7)**: P0 必须包含纯前端"重置"按钮
5. **聊天限制 (F3.2.2)**: 必须被限定为"用户 5 条消息"
6. **自动总结 (F5.1)**: 第 5 条消息回复后，必须自动触发 F5.1 (总结)
7. **首页简化 (F6.1)**: 必须只显示 F6.2 (写信) 和 F6.5 (收信) 两个 P0 入口
8. **状态管理 (F6.5)**: 必须能展示"已聊完"的状态，并禁用 F3.1.3 的聊天入口
9. **范围冻结**: 移除 F1.2 (隐私), F1.3 (数据管理), F2.3 (人设管理), F6.3, F6.4

---

## 模块一：用户与认证 (User & Auth)

### F1.1 匿名用户初始化 [P0]

**功能描述**:  
用户首次访问时，前端自动调用后端API，后端生成匿名UUID并返回。前端将该UUID存储在localStorage中。

**优先级**: P0 (Must-Have)

**前端职责**:
- 页面加载时检查 `localStorage.getItem('anonymous_user_id')`
- 如果不存在，调用 `POST /api/v1/user/init { anonymous_user_id: null }`
- 收到响应后，存储 `user_id` 和 `status` 到 localStorage
- 根据 `status` 进行路由:
  - `ONBOARDING` → 跳转到 F2.1 (档案问卷页面)
  - `ACTIVE` → 跳转到 F6.1 (首页)

**后端职责**:
- 接收请求，检查 `anonymous_user_id`
- 如果为 null 或不存在于数据库:
  - 创建新用户记录 (users 表)
  - 设置 `status = 'ONBOARDING'`
- 如果存在:
  - 查询用户状态
- 返回 `{ user_id, status }`

**接口**: `POST /api/v1/user/init`

**数据流**:
```
Frontend → Backend API → Database (users)
```

---

## 模块二：档案管理 (Profile Management)

### F2.1 提交「当前档案」[P0]

**功能描述**:  
用户完成包含人口学、价值观(PVQ)、大五人格(BFI)和生命故事的问卷。

**优先级**: P0 (Must-Have)

**前端职责**:
- 提供多步骤表单界面:
  1. 人口学信息 (年龄、状态、领域)
  2. 价值观量表 (PVQ-21)
  3. 大五人格量表 (BFI-10)
  4. 生命故事 (3个开放问题)
- 收集完整数据后，调用 `POST /api/v1/profile/current`
- 收到成功响应后，更新本地状态并跳转到 F2.2

**后端职责**:
- 接收问卷数据
- 验证数据完整性
- 存储到 `current_profiles` 表 (JSONB 格式)
- 更新 `users.status = 'ACTIVE'`
- 返回成功状态

**接口**: `POST /api/v1/profile/current`

**数据结构**:
```json
{
  "demo_data": {
    "age": 25,
    "status": "研究生",
    "field": "计算机"
  },
  "vals_data": {
    "self_direction": 5,
    "stimulation": 4,
    ...
  },
  "big5_data": {
    "extraversion": 3,
    "neuroticism": 4,
    ...
  },
  "story_data": {
    "proud_moment": "...",
    "turning_point": "...",
    "difficult_moment": "..."
  }
}
```

---

### F2.2 新增「未来档案」[P0]

**功能描述**:  
用户创建1-3个"未来自我"人设，每个人设包含名称和描述。

**优先级**: P0 (Must-Have)

**前端职责**:
- 提供人设创建表单 (名称 + 描述)
- 支持创建多个人设 (最多3个)
- 每创建一个，调用 `POST /api/v1/profile/future`
- 创建完成后，跳转到 F6.1 (首页)

**后端职责**:
- 接收人设数据
- 存储到 `future_profiles` 表
- **向量化处理**:
  - 调用 OpenAI Embedding API 对 `profile_description` 进行向量化
  - 存储到 `vector_memory` 表 (doc_type='future_profile')
- 返回成功状态

**接口**: `POST /api/v1/profile/future`

**数据流**:
```
Frontend → Backend API → Database (future_profiles, vector_memory)
                      → OpenAI Embedding API
```

---

## 模块三：核心交互 (Core Interaction)

### F3.1.2 提交信件 [P0] - 异步

**功能描述**:  
用户写一封给"未来自我们"的信，后端异步生成所有未来人设的回信。

**优先级**: P0 (Must-Have)

**前端职责**:
- 提供信件编辑器
- 调用 `POST /api/v1/letters/submit { content: "..." }`
- 收到 202 响应后:
  - 显示"正在生成回信..."
  - 启动 F6.6 轮询流程

**后端职责**:
- **API 层** (同步部分):
  - 接收信件内容
  - 存储到 `letters` 表 (status='PENDING')
  - 推送任务到 Redis 队列: `process_letter(letter_id)`
  - 立即返回 202 Accepted
  
- **Worker 层** (异步部分):
  - 消费 `process_letter` 任务
  - 加载用户的 `current_profile` 和所有 `future_profiles`
  - **向量化信件**:
    - 对信件内容分块
    - 向量化并存储到 `vector_memory` (doc_type='letter')
  - **为每个未来人设生成回信**:
    - 构建 Prompt (LetterReplyChain)
    - 调用 LLM (GPT-4o-mini)
    - 调用 F4.6 (一致性监督)
    - 存储到 `letter_replies` 表 (chat_status='NOT_STARTED')
  - 更新 `letters.status = 'REPLIES_READY'`

**接口**: `POST /api/v1/letters/submit`

**数据流**:
```
Frontend → Backend API → Database (letters) → Redis Queue
                                            ↓
                     Worker → LLM API → Database (letter_replies, vector_memory)
```

---

### F6.6 检查回信状态 [P0] - 轮询

**功能描述**:  
前端定时轮询后端，检查回信是否生成完成。

**优先级**: P0 (Must-Have)

**前端职责**:
- 启动轮询: 每 3-5 秒调用 `GET /api/v1/letters/status`
- 如果 `status = 'REPLIES_READY'`:
  - 停止轮询
  - 跳转到 F6.5 (收信箱)

**后端职责**:
- 查询最新信件的状态
- 返回 `{ status: 'PENDING' | 'REPLIES_READY' }`

**接口**: `GET /api/v1/letters/status`

---

### F6.5 获取收信箱 [P0]

**功能描述**:  
展示最新信件和所有未来人设的回信列表。

**优先级**: P0 (Must-Have)

**前端职责**:
- 调用 `GET /api/v1/inbox/latest`
- 展示:
  - 用户原始信件的摘要
  - 每个未来人设的回信卡片
  - 每个卡片显示:
    - 人设名称
    - 聊天状态 (未开始 / 已完成)
    - "查看回信"按钮 → F3.1.3
    - 如果 chat_status='COMPLETED'，禁用"开始聊天"按钮

**后端职责**:
- 查询最新 `letters` 记录
- 联表查询所有 `letter_replies`
- 返回结构化数据

**接口**: `GET /api/v1/inbox/latest`

---

### F3.1.3 获取单封回信 [P0]

**功能描述**:  
用户点击某个回信卡片，查看完整的回信内容。

**优先级**: P0 (Must-Have)

**前端职责**:
- 调用 `GET /api/v1/letters/reply/{replyId}`
- 展示:
  - 回信全文
  - "开始聊天"按钮 (如果 chat_status='NOT_STARTED')
  - 点击后跳转到 F3.2.2 聊天界面

**后端职责**:
- 根据 reply_id 查询 `letter_replies` 表
- 返回回信内容和状态

**接口**: `GET /api/v1/letters/reply/{replyId}`

---

### F3.2.2 发送聊天消息 [P0] - 同步 + 5条限制

**功能描述**:  
用户与某个未来人设进行实时聊天，限制为5条用户消息。

**优先级**: P0 (Must-Have)

**前端职责**:
- 提供聊天界面
- **消息计数器**:
  - 记录用户已发送的消息数量
  - 当达到 5 条时:
    - 禁用输入框
    - 显示"聊天已结束，正在生成总结..."
    - **自动调用 F5.1** (触发报告生成)
    - 启动 F5.3 轮询
- 发送消息: `POST /api/v1/chat/{futureId}/send { content: "..." }`
- 实时展示 AI 回复

**后端职责**:
- **API 层**:
  - 检查该 future_profile 的用户消息数量
  - 如果 ≥ 5 条，返回 403 Forbidden
  - 如果 < 5 条:
    - 存储用户消息到 `chat_messages` (sender='USER')
    - **同步执行 F4.4 AI 链**:
      - RAG 查询 (vector_memory)
      - 加载最近聊天历史 (chat_messages)
      - 调用 LLM (Claude-3-Haiku, 快速)
      - 调用 F4.6 监督
    - 存储 AI 回复到 `chat_messages` (sender='AI')
    - 如果这是第 5 条用户消息:
      - 更新 `letter_replies.chat_status = 'COMPLETED'`
    - 返回 AI 回复

**接口**: `POST /api/v1/chat/{futureId}/send`

**SLA**: < 8 秒响应时间

---

### F3.2.3 获取聊天历史 [P0]

**功能描述**:  
加载与某个未来人设的完整聊天记录。

**优先级**: P0 (Must-Have)

**前端职责**:
- 进入聊天界面时，调用 `GET /api/v1/chat/{futureId}/history`
- 渲染聊天历史

**后端职责**:
- 查询 `chat_messages` 表
- 按时间排序返回

**接口**: `GET /api/v1/chat/{futureId}/history`

---

## 模块四：AI 代理与编排 (Backend AI)

### F4.2 RAG 记忆检索 [P0]

**功能描述**:  
使用 pgvector 进行语义相似度搜索，为 AI 提供上下文记忆。

**优先级**: P0 (Must-Have)

**后端职责**:
- 在 F4.4 (聊天) 被调用时:
  1. 对用户消息进行向量化
  2. 执行 pgvector 查询:
     ```sql
     SELECT text_chunk
     FROM vector_memory
     WHERE user_id = ? 
       AND (future_profile_id = ? OR doc_type = 'letter')
     ORDER BY embedding <-> ?
     LIMIT 5
     ```
  3. 将检索结果注入到 AI Prompt 中

**数据流**:
```
User Message → Embedding API → pgvector Query → LLM Prompt
```

---

### F4.3 异步回信生成 [P0]

**功能描述**:  
Worker 异步执行的 AI 链，生成未来人设的回信。

**优先级**: P0 (Must-Have)

**后端职责** (Worker):
- 消费 `process_letter` 任务
- 加载完整上下文:
  - 用户信件
  - current_profile (完整版，包括 story_data)
  - future_profile
- 构建 Prompt (LetterReplyChain):
  ```
  System: 你是 {future_profile_name}...
  包含: current_profile 全部数据
  Human: 这是我写给你的信...
  ```
- 调用 LLM (GPT-4o-mini)
- 调用 F4.6 验证
- 如果通过，存储到 `letter_replies`

**Prompt 模板**: 见技术架构文档 2.1

---

### F4.4 同步聊天响应 [P0]

**功能描述**:  
API 层同步执行的 AI 链，快速生成聊天回复。

**优先级**: P0 (Must-Have)

**后端职责** (API):
- 加载上下文:
  - current_profile (阉割版，不含 story_data)
  - future_profile
  - RAG 记忆 (F4.2)
  - 最近聊天历史 (最多 10 条)
- 构建 Prompt (ChatResponseChain)
- 调用 LLM (Claude-3-Haiku, 最快)
- 调用 F4.6 验证
- 返回回复

**性能要求**: < 8 秒

**Prompt 模板**: 见技术架构文档 2.2

---

### F4.5 异步总结生成 [P1]

**功能描述**:  
Worker 异步执行的 AI 链，生成 WOOP 框架的职业洞见报告。

**优先级**: P1 (Should-Have)

**后端职责** (Worker):
- 消费 `generate_report` 任务
- 加载所有数据:
  - current_profile
  - 原始信件
  - 所有聊天记录
- 构建 Prompt (MetaAgent_Chain)
- 调用 LLM (GPT-4o-mini)
- 解析 JSON 响应 (WOOP 结构)
- 存储到 `reports` 表
- 更新 status='READY'

**Prompt 模板**: 见技术架构文档 2.4

---

### F4.6 AI 一致性监督 [P1]

**功能描述**:  
验证 AI 回复是否符合人设。

**优先级**: P1 (Should-Have)

**后端职责**:
- 在每次 LLM 调用后:
  1. 构建验证 Prompt
  2. 调用 Claude-3-Haiku (快速)
  3. 解析响应 (Y/N)
  4. 如果 N:
     - 记录到 LangSmith
     - 重试 (最多 2 次)
     - 如果仍失败，使用降级响应

**Prompt 模板**: 见技术架构文档 2.3

---

## 模块五：洞见与报告 (Insight & Reporting)

### F5.1 触发报告生成 [P1] - 异步

**功能描述**:  
当用户完成 5 条消息聊天后，前端自动触发报告生成。

**优先级**: P1 (Should-Have)

**前端职责**:
- 在发送第 5 条消息并收到回复后:
  - 自动调用 `POST /api/v1/report/generate`
  - 显示"正在生成您的职业洞见报告..."
  - 启动 F5.3 轮询

**后端职责**:
- **API 层**:
  - 创建 `reports` 记录 (status='GENERATING')
  - 推送 `generate_report` 任务到 Redis
  - 返回 202 Accepted
  
- **Worker 层**:
  - 执行 F4.5 (异步总结生成)

**接口**: `POST /api/v1/report/generate`

---

### F5.3 检查报告状态 [P1] - 轮询

**功能描述**:  
前端轮询报告生成状态。

**优先级**: P1 (Should-Have)

**前端职责**:
- 每 3-5 秒调用 `GET /api/v1/report/status`
- 如果 `status = 'READY'`:
  - 停止轮询
  - 跳转到 F5.2 (查看报告)

**后端职责**:
- 查询最新报告的状态
- 返回 `{ status: 'GENERATING' | 'READY' }`

**接口**: `GET /api/v1/report/status`

---

### F5.2 获取报告 [P1]

**功能描述**:  
展示 WOOP 框架的职业洞见报告。

**优先级**: P1 (Should-Have)

**前端职责**:
- 调用 `GET /api/v1/report/latest`
- 展示报告的 4 个部分:
  - W (Wish - 愿望)
  - O (Outcome - 结果)
  - O (Obstacle - 障碍)
  - P (Plan - 计划)

**后端职责**:
- 查询最新报告
- 返回结构化内容

**接口**: `GET /api/v1/report/latest`

**数据结构**:
```json
{
  "report_id": "uuid",
  "status": "READY",
  "content": {
    "W": "你的愿望是...",
    "O": "理想的结果是...",
    "O": "主要的障碍是...",
    "P": "你的计划是..."
  }
}
```

---

## 模块六：首页与导航 (Homepage & Navigation)

### F6.1 首页导航 [P0]

**功能描述**:  
简化的首页，仅展示两个核心入口。

**优先级**: P0 (Must-Have)

**前端职责**:
- 展示:
  1. "写信给未来"按钮 → F3.1.2
  2. "查看收信箱"按钮 → F6.5
  3. (开发环境) "重置会话"按钮 → F6.7

---

### F6.7 重置会话 [P0] - 仅开发

**功能描述**:  
仅在本地开发环境显示的纯前端重置按钮。

**优先级**: P0 (Must-Have)

**前端职责**:
- 检查环境变量 `VITE_APP_ENV === 'development'`
- 如果是，显示"重置会话"按钮
- 点击后:
  - 清空 `localStorage`
  - 刷新页面
  - 用户将体验全新的入职流程

**注意**: 此功能不清理数据库，仅清理前端状态，用于 User Study 测试。

---

## 优先级总结

### P0 (Must-Have)
- F1.1, F2.1, F2.2
- F3.1.2, F3.1.3, F3.2.2, F3.2.3
- F4.2, F4.3, F4.4
- F6.1, F6.5, F6.6, F6.7

### P1 (Should-Have)
- F4.5, F4.6
- F5.1, F5.2, F5.3

### P2 (Nice-to-Have) - 暂不实现
- F1.2 (隐私设置)
- F1.3 (数据管理)
- F2.3 (人设管理)
- F6.3, F6.4 (其他导航)

---

## 前后端分工总结

### 前端核心职责
1. **状态管理**: localStorage 管理用户会话
2. **路由控制**: 根据用户状态跳转页面
3. **表单管理**: 问卷、人设创建、信件编辑
4. **异步轮询**: F6.6 (回信状态) 和 F5.3 (报告状态)
5. **消息计数**: F3.2.2 的 5 条限制和自动触发 F5.1
6. **UI/UX**: 所有用户界面和交互

### 后端核心职责
1. **API 层**: 
   - 快速响应 (档案、状态查询、同步聊天)
   - 任务调度 (推送异步任务到队列)
2. **Worker 层**:
   - 异步 AI 链 (F4.3 回信, F4.5 总结)
   - 向量化处理
3. **AI 编排**:
   - Prompt 工程
   - LLM 调用
   - RAG 检索
   - 一致性监督
4. **数据管理**:
   - 数据库读写
   - 状态机管理
   - 向量存储

