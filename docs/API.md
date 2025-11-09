# API 接口文档 v1.4

## 基础信息

- **Base URL**: `/api/v1`
- **认证方式**: 匿名 UUID (通过 localStorage)
- **Content-Type**: `application/json`
- **字符编码**: UTF-8

## 全局响应格式

### 成功响应
```json
{
  "data": { ... },
  "timestamp": "2024-11-09T12:34:56Z"
}
```

### 错误响应
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Error description",
    "details": { ... }
  },
  "timestamp": "2024-11-09T12:34:56Z"
}
```

## 状态码说明

| 状态码 | 含义 | 说明 |
|--------|------|------|
| 200 | OK | 请求成功 |
| 201 | Created | 资源创建成功 |
| 202 | Accepted | 异步任务已接受 |
| 400 | Bad Request | 请求参数错误 |
| 403 | Forbidden | 禁止访问（如超过限制） |
| 404 | Not Found | 资源不存在 |
| 500 | Internal Server Error | 服务器内部错误 |

---

## 1. 用户与认证模块

### 1.1 初始化匿名用户
**POST** `/user/init`

#### 请求体
```json
{
  "anonymous_user_id": "uuid-or-null"
}
```

#### 响应 (200 OK)
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "ONBOARDING" // 或 "ACTIVE"
}
```

#### 业务逻辑
- 如果 `anonymous_user_id` 为 null 或不存在 → 创建新用户
- 如果存在 → 返回现有用户状态

---

## 2. 档案管理模块

### 2.1 提交当前档案
**POST** `/profile/current`

#### 请求体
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
    "hedonism": 3,
    "achievement": 5,
    "power": 2,
    "security": 4,
    "conformity": 3,
    "tradition": 2,
    "benevolence": 4,
    "universalism": 5
  },
  "big5_data": {
    "extraversion": 3,
    "agreeableness": 4,
    "conscientiousness": 5,
    "neuroticism": 4,
    "openness": 5
  },
  "story_data": {
    "proud_moment": "完成了第一个独立项目...",
    "turning_point": "决定转行学习编程...",
    "difficult_moment": "面对技术瓶颈时..."
  }
}
```

#### 响应 (200 OK)
```json
{
  "status": "PROFILE_COMPLETE"
}
```

---

### 2.2 创建未来档案
**POST** `/profile/future`

#### 请求体
```json
{
  "name": "UX研究员的我",
  "desc": "三年后，我成为了一名资深的UX研究员，专注于AI产品的用户体验研究..."
}
```

#### 响应 (201 Created)
```json
{
  "status": "ACTIVE",
  "future_profile_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
}
```

#### 说明
- 同一用户可创建最多 3 个未来档案
- 后端会自动进行向量化并存储到 `vector_memory` 表

---

## 3. 核心交互模块

### 3.1 提交信件 (异步)
**POST** `/letters/submit`

#### 请求体
```json
{
  "content": "亲爱的未来的我，我想知道..."
}
```

#### 响应 (202 Accepted)
```json
{
  "letter_id": "1a2b3c4d-5e6f-7g8h-9i10-j11k12l13m14",
  "status": "SUBMITTED"
}
```

#### 说明
- 信件提交后立即返回，异步生成回信
- 使用 F6.6 轮询获取状态

---

### 3.2 检查回信状态 (轮询)
**GET** `/letters/status`

#### 查询参数
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 是 | 用户UUID |

#### 响应 (200 OK)
```json
{
  "status": "PENDING" // 或 "REPLIES_READY"
}
```

#### 轮询建议
- 间隔: 3-5 秒
- 超时: 300 秒
- 当 status = "REPLIES_READY" 时停止轮询

---

### 3.3 获取收信箱
**GET** `/inbox/latest`

#### 查询参数
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 是 | 用户UUID |

#### 响应 (200 OK)
```json
{
  "letter_id": "1a2b3c4d-5e6f-7g8h-9i10-j11k12l13m14",
  "letter_content_snippet": "亲爱的未来的我，我想知道...",
  "replies": [
    {
      "reply_id": "a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5p6",
      "future_profile_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
      "from_profile_name": "UX研究员的我",
      "chat_status": "NOT_STARTED" // 或 "COMPLETED"
    },
    {
      "reply_id": "q6r7s8t9-u0v1-w2x3-y4z5-a6b7c8d9e0f1",
      "future_profile_id": "8d0f7780-8536-51ef-a55c-f18gd2g01bf8",
      "from_profile_name": "读博的我",
      "chat_status": "COMPLETED"
    }
  ]
}
```

---

### 3.4 获取单封回信
**GET** `/letters/reply/{reply_id}`

#### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| reply_id | string | 回信UUID |

#### 响应 (200 OK)
```json
{
  "reply_id": "a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5p6",
  "future_profile_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "content": "亲爱的过去的我，我记得你当时的迷茫...",
  "from_profile_name": "UX研究员的我",
  "chat_status": "NOT_STARTED"
}
```

---

### 3.5 获取聊天历史
**GET** `/chat/{future_profile_id}/history`

#### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| future_profile_id | string | 未来档案UUID |

#### 查询参数
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 是 | 用户UUID |

#### 响应 (200 OK)
```json
[
  {
    "message_id": "m1a2b3c4-d5e6-f7g8-h9i0-j1k2l3m4n5o6",
    "sender": "USER",
    "content": "你好，未来的我",
    "created_at": "2024-11-09T10:30:00Z"
  },
  {
    "message_id": "m2p7q8r9-s0t1-u2v3-w4x5-y6z7a8b9c0d1",
    "sender": "AI",
    "content": "你好，过去的我。我很高兴能和你对话...",
    "created_at": "2024-11-09T10:30:05Z"
  }
]
```

---

### 3.6 发送聊天消息 (同步)
**POST** `/chat/{future_profile_id}/send`

#### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| future_profile_id | string | 未来档案UUID |

#### 请求体
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "content": "你今天过得怎么样?"
}
```

#### 响应 (201 Created) - 消息 1-5
```json
{
  "message_id": "m3x4y5z6-a7b8-c9d0-e1f2-g3h4i5j6k7l8",
  "sender": "AI",
  "content": "我今天过得很充实，一直在做用户研究...",
  "created_at": "2024-11-09T10:35:10Z"
}
```

#### 响应 (403 Forbidden) - 消息 6+
```json
{
  "error": {
    "code": "MESSAGE_LIMIT_EXCEEDED",
    "message": "您已达到5条消息的限制",
    "details": {
      "max_messages": 5,
      "current_count": 5
    }
  }
}
```

#### 性能要求
- SLA: < 8 秒响应时间
- 超时: 返回 504 Gateway Timeout

---

## 4. 洞见与报告模块

### 4.1 触发报告生成 (异步)
**POST** `/report/generate`

#### 请求体
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### 响应 (202 Accepted)
```json
{
  "report_id": "r1s2t3u4-v5w6-x7y8-z9a0-b1c2d3e4f5g6",
  "status": "GENERATING"
}
```

#### 说明
- 由前端在第5条消息后自动触发
- 使用 F5.3 轮询获取状态

---

### 4.2 检查报告状态 (轮询)
**GET** `/report/status`

#### 查询参数
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 是 | 用户UUID |

#### 响应 (200 OK)
```json
{
  "status": "GENERATING" // 或 "READY"
}
```

#### 轮询建议
- 间隔: 5 秒
- 超时: 180 秒

---

### 4.3 获取报告
**GET** `/report/latest`

#### 查询参数
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 是 | 用户UUID |

#### 响应 (200 OK)
```json
{
  "report_id": "r1s2t3u4-v5w6-x7y8-z9a0-b1c2d3e4f5g6",
  "status": "READY",
  "content": {
    "W": "你的愿望是成为一名优秀的UX研究员，希望能够通过研究影响产品设计...",
    "O": "理想的结果是，你能够在3年内成为团队的核心成员，领导重要的研究项目...",
    "O": "主要的障碍包括：1) 技术背景转型的挑战 2) 对用户研究方法论的系统学习需求 3) 职业转换期的不确定感...",
    "P": "你的行动计划包括：1) 报名UX专业课程 2) 在当前项目中主动承担用户研究任务 3) 建立个人作品集..."
  },
  "created_at": "2024-11-09T11:00:00Z"
}
```

---

## 错误码参考

| 错误码 | HTTP状态码 | 说明 |
|--------|-----------|------|
| INVALID_USER_ID | 400 | 用户ID无效 |
| USER_NOT_FOUND | 404 | 用户不存在 |
| PROFILE_INCOMPLETE | 400 | 档案信息不完整 |
| PROFILE_LIMIT_EXCEEDED | 403 | 超过未来档案数量限制(3个) |
| MESSAGE_LIMIT_EXCEEDED | 403 | 超过聊天消息限制(5条) |
| LETTER_NOT_FOUND | 404 | 信件不存在 |
| REPLY_NOT_FOUND | 404 | 回信不存在 |
| REPORT_NOT_FOUND | 404 | 报告不存在 |
| LLM_TIMEOUT | 504 | AI服务超时 |
| LLM_ERROR | 500 | AI服务错误 |
| INTERNAL_ERROR | 500 | 服务器内部错误 |

---

## API 使用流程示例

### 完整用户旅程

```
1. 初始化用户
POST /user/init
{ "anonymous_user_id": null }
→ { "user_id": "xxx", "status": "ONBOARDING" }

2. 提交当前档案
POST /profile/current
{ demo_data, vals_data, big5_data, story_data }
→ { "status": "PROFILE_COMPLETE" }

3. 创建未来档案 (重复3次)
POST /profile/future
{ "name": "...", "desc": "..." }
→ { "status": "ACTIVE", "future_profile_id": "xxx" }

4. 提交信件
POST /letters/submit
{ "content": "..." }
→ { "letter_id": "xxx", "status": "SUBMITTED" }

5. 轮询回信状态
GET /letters/status?user_id=xxx
→ { "status": "REPLIES_READY" }

6. 获取收信箱
GET /inbox/latest?user_id=xxx
→ { letter_id, replies: [...] }

7. 查看单封回信
GET /letters/reply/{reply_id}
→ { reply_id, content, ... }

8. 开始聊天
GET /chat/{future_profile_id}/history?user_id=xxx
→ []

POST /chat/{future_profile_id}/send
{ "content": "..." }
→ { message_id, sender: "AI", content: "..." }
(重复5次)

9. 自动触发报告生成
POST /report/generate
{ "user_id": "xxx" }
→ { "report_id": "xxx", "status": "GENERATING" }

10. 轮询报告状态
GET /report/status?user_id=xxx
→ { "status": "READY" }

11. 查看报告
GET /report/latest?user_id=xxx
→ { report_id, content: { W, O, O, P }, ... }
```

---

## 开发环境特殊接口

### 重置会话 (仅开发)
**DELETE** `/dev/reset`

#### 说明
- 仅在 `APP_ENV=development` 时可用
- 清空用户所有数据（不推荐使用，前端直接清空 localStorage 即可）

---

## 附录：数据验证规则

### demo_data
- `age`: 整数, 18-100
- `status`: 字符串, 不为空
- `field`: 字符串, 不为空

### vals_data
- 所有字段: 整数, 1-7 (李克特量表)

### big5_data
- 所有字段: 整数, 1-5 (李克特量表)

### story_data
- 所有字段: 字符串, 最小长度 50 字符

### 未来档案
- `name`: 字符串, 最大 100 字符
- `desc`: 字符串, 最小 100 字符, 最大 2000 字符

### 信件
- `content`: 字符串, 最小 100 字符, 最大 5000 字符

### 聊天消息
- `content`: 字符串, 最小 1 字符, 最大 500 字符

