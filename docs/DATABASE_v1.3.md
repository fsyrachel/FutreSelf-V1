# 数据库架构设计 (v1.3 - P1 新问卷版)

- **文档目的**: (v1.3) **P1 架构的最终数据库设计**。

- **核心变更**: (v1.3) **重构** `current_profiles` (表 2) 和 `future_profiles` (表 3) 以 100% 匹配新的"P1 问卷 (`FRD v1.11`)"，同时**保留** `letter_replies.chat_status` (表 5) 以支持 P1 闭环。

- **架构**: (P1) **PostgreSQL (All-in-One)** + `pgvector` 扩展。

- **版本**: v1.3 (基于 `FRD v1.11` 最终定稿)。

---

## 1. 核心架构决策 (v1.3)

1.  **数据库选型 (P1)**: **PostgreSQL + `pgvector` (All-in-One)**。
    * **理由**: 这是实现 P1 架构（关系型 + 语义 RAG）的最轻量方案。

2.  **数据加密 (P1)**: 所有 PII (姓名、年龄、信件、聊天、问卷) 字段在存入数据库前，**必须**在后端 API (FastAPI) 层面进行加密。

3.  **JSONB 存储 (P1)**: (v1.3 变更) 我们将**广泛**使用 `JSONB` 字段来存储 P1 新问卷的结构化数据（`F2.1 DEMO, PVQ, BFI`）。

4.  **状态管理 (P1)**: `letter_replies` (表 5) **必须**包含 `chat_status` 字段，用于管理"5 条消息闭环"的状态。

5.  **(V1.3 核心妥协) "同步合成"**:
    * **P1 架构 (v1.10)** 没有 V2 的 `F2.5 (人格合成器)` 异步 Worker。
    * **V1.3 变更**: `future_profiles` (表 3) **必须**新增 `future_values`, `future_vision`, `future_obstacles` 三个字段来存储 F2.2 问卷的原始数据。
    * `POST /api/v1/profile/future` 接口**必须**在**同步**（API 层面）将这 3 个字段**拼接 (concatenate)** 成一个字符串，并存入 `profile_description` 字段。
    * P1 的 AI 链 (F4.3, F4.4) 就可以**继续**从 `profile_description` 读取人设，**无需**感知这个变更。

---

## 2. P1 数据库表结构 (Schema v1.3)

### 表 1: `users` (用户表)

* **用途**: 存储核心用户，管理 P1 流程状态。

| 字段名 | 类型 | 约束 | 备注 (FRD v1.11) |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | **Primary Key** | (F1.1) 匿名登录 ID (`anonymous_user_id`) |
| `status` | `String` | `NOT NULL`, `Default: 'ONBOARDING'` | (F1.1) `ONBOARDING` -> `ACTIVE` |
| `created_at` | `Timestamp` | `Default: NOW()` | |
| `updated_at` | `Timestamp` | `Default: NOW()` | |

### 表 2: `current_profiles` (当前档案 - v1.3 重构)

* **用途**: (v1.3) 结构化存储 F2.1 的 4 部分新问卷。

| 字段名 | 类型 | 约束 | 备注 (FRD v1.11) |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | **Primary Key** | |
| `user_id` | `UUID` | **Foreign Key** (users.id) | `1:1` 关系 |
| **`demo_data`** | `JSONB` | `(加密)` | (v1.3 新) 存储"1. 基本信息" (姓名, 年龄, 状态...) |
| **`vals_data`** | `JSONB` | `(加密)` | (v1.3 新) 存储"2. 价值观 (PVQ)" (10个 Likert 键值对) |
| **`bfi_data`** | `JSONB` | `(加密)` | (v1.3 新) 存储"3. 人格特质 (BFI)" (10个 Likert 键值对) |
| **`story_data`** | `JSONB` | `(加密)` | (v1.3 新) 存储"4. 生命故事" (3个开放式叙事) |
| `created_at` | `Timestamp` | `Default: NOW()` | |
| `updated_at` | `Timestamp` | `Default: NOW()` | |

### 表 3: `future_profiles` (未来档案 - v1.3 重构)

* **用途**: (v1.3) 存储 F2.2 的原始问卷和"同步合成"的人设。

| 字段名 | 类型 | 约束 | 备注 (FRD v1.11) |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | **Primary Key** | |
| `user_id` | `UUID` | **Foreign Key** (users.id) | `1:N` 关系 |
| `profile_name` | `String` | `NOT NULL`, `(加密)` | F2.2 表单: "UX 研究员" |
| **`future_values`** | `TEXT` | `(加密)` | (v1.3 新) F2.2 表单: "模块一 (价值观)" |
| **`future_vision`** | `TEXT` | `(加密)` | (v1.3 新) F2.2 表单: "模块二 (愿景)" |
| **`future_obstacles`** | `TEXT` | `(加密)` | (v1.3 新) F2.2 表单: "模块三 (障碍)" |
| **`profile_description`** | `TEXT` | `(加密)` | **(V1 核心)** 由 API (F2.2) **同步拼接** (Values + Vision + Obstacles) 而成。**P1 AI (F4.x) 只读这个字段**。 |
| `created_at` | `Timestamp` | `Default: NOW()` | |
| `updated_at` | `Timestamp` | `Default: NOW()` | |

### 表 4-8: 其他表

其他表（letters, letter_replies, chat_messages, reports, vector_memory）与 v1.2 保持一致，请参考完整文档。

---

## 3. 数据示例 (v1.3)

### current_profiles 示例

```json
{
  "id": "uuid-xxx",
  "user_id": "uuid-user",
  "demo_data": {
    "name": "张三",
    "age": 25,
    "status": "研究生",
    "field": "计算机科学",
    "interests": ["AI", "UX"],
    "location": "上海",
    "future_location": "新加坡"
  },
  "vals_data": {
    "self_direction": 5,
    "stimulation": 4,
    "hedonism": 4,
    "achievement": 5,
    "power": 2,
    "security": 5,
    "conformity": 3,
    "tradition": 2,
    "benevolence": 4,
    "universalism": 5
  },
  "bfi_data": {
    "extraversion": 4.5,
    "agreeableness": 3.5,
    "conscientiousness": 5.0,
    "neuroticism": 2.0,
    "openness": 4.0
  },
  "story_data": {
    "proud_moment": "我人生中一个让我感到自豪的时刻是...",
    "turning_point": "一个让我对未来方向产生改变的重要事件是...",
    "difficult_moment": "一个我曾感到受挫或迷茫的经历是..."
  }
}
```

### future_profiles 示例 (v1.3)

```json
{
  "id": "uuid-yyy",
  "user_id": "uuid-user",
  "profile_name": "UX研究员",
  "future_values": "我希望我的工作能够真正帮助到他人，让产品更加人性化...",
  "future_vision": "我理想的状态是在一家注重用户体验的科技公司工作...",
  "future_obstacles": "我担心我的技术背景不够扎实...",
  "profile_description": "# 价值观 (Values)\n我希望我的工作能够真正帮助到他人，让产品更加人性化...\n\n# 愿景 (Vision)\n我理想的状态是在一家注重用户体验的科技公司工作...\n\n# 障碍 (Obstacles)\n我担心我的技术背景不够扎实..."
}
```

---

## 4. 迁移指南

### 从无到有 (新项目)

```bash
# 1. 确保PostgreSQL已安装pgvector
psql -U postgres -c "CREATE EXTENSION vector;"

# 2. 运行迁移
cd backend
alembic upgrade head
```

### 从 v1.2 迁移到 v1.3

⚠️ **破坏性变更**: 需要重新设计问卷表单。

如果你已有 v1.2 的数据，需要：
1. 备份现有数据
2. 编写数据转换脚本
3. 应用新的迁移

---

## 5. 相关文档

- [功能需求文档 (FRD v1.11)](./FRD_v1.11.md)
- [API 接口文档 (API v1.5)](./API_v1.5.md)
- [技术架构文档 (Tech v1.5)](./TECH_ARCHITECTURE_v1.5.md)

---

**文档版本**: v1.3  
**最后更新**: 2024-11-09  
**维护者**: 开发团队

