# 数据库架构 v1.3 更新总结

## 📌 更新时间
2024-11-09

## 🎯 更新目标
根据 FRD v1.11 和最新问卷设计，重构数据库架构以支持新的 P1 问卷流程。

---

## 🔄 核心变更

### 1. `current_profiles` 表 (表2) - 重大重构

**之前 (v1.2)**:
```sql
psycho_data JSONB  -- 单一JSONB字段
```

**现在 (v1.3)**:
```sql
demo_data   JSONB  -- 基本信息
vals_data   JSONB  -- 价值观 (PVQ-10)
bfi_data    JSONB  -- 人格特质 (BFI-10)
story_data  JSONB  -- 生命故事 (3个开放问题)
```

**原因**: 
- 新问卷设计分为4个独立部分
- 便于 F4.4 (聊天) 快速加载精简版数据（不含 story_data）
- 提高数据查询性能

---

### 2. `future_profiles` 表 (表3) - 重大重构

**之前 (v1.2)**:
```sql
profile_name        TEXT
profile_description TEXT  -- 用户直接填写
```

**现在 (v1.3)**:
```sql
profile_name        TEXT  -- 人设名称
future_values       TEXT  -- F2.2 价值观模块
future_vision       TEXT  -- F2.2 愿景模块
future_obstacles    TEXT  -- F2.2 障碍模块
profile_description TEXT  -- 由API同步拼接生成 (V1妥协)
```

**原因**:
- 新问卷要求用户填写3个独立文本框
- V1 不支持异步人格合成，采用"同步拼接"妥协方案
- `profile_description` = `future_values` + `future_vision` + `future_obstacles`
- P1 AI 链仍然只读 `profile_description`

---

## 📝 影响范围

### 后端代码更新

#### 1. 数据模型 (`backend/app/models/profile.py`)
- ✅ `CurrentProfile`: 改为4个独立JSONB字段
- ✅ `FutureProfile`: 新增3个原始字段 + profile_description

#### 2. API Schema (`backend/app/schemas/profile.py`)
- ✅ `DemoData`: 新增 name, interests, location, future_location
- ✅ `ValsData`: PVQ-10 (10个维度)
- ✅ `BFIData`: BFI-10 (5个维度，浮点数)
- ✅ `StoryData`: 3个开放式问题
- ✅ `FutureProfileItem`: 新增3个文本字段
- ✅ `FutureProfileCreate`: 支持批量创建

#### 3. API 端点 (`backend/app/api/v1/endpoints/profile.py`)
- ✅ `POST /profile/current`: 存储4个独立JSONB字段
- ✅ `POST /profile/future`: 实现"同步拼接"逻辑

#### 4. 聊天端点 (`backend/app/api/v1/endpoints/chat.py`)
- ✅ 更新数据加载逻辑，构建精简版 `current_profile_lite`

#### 5. 数据库迁移 (`backend/migrations/versions/`)
- ✅ 创建 `001_init_db_v1_3.py` 初始化脚本

---

## 🆕 新增文件

1. **`docs/API_v1.5.md`** - 完整的API接口文档
2. **`docs/DATABASE_v1.3.md`** - 数据库架构文档
3. **`backend/migrations/versions/001_init_db_v1_3.py`** - 数据库迁移脚本
4. **`backend/DB_V1.3_UPDATE_SUMMARY.md`** - 本文档

---

## 🔧 开发者指南

### 运行迁移

```bash
# 进入后端目录
cd backend

# 运行迁移
alembic upgrade head

# 如需回滚
alembic downgrade -1
```

### 测试新API

#### 测试 F2.1 (当前档案)

```bash
curl -X POST "http://localhost:8000/api/v1/profile/current?user_id=YOUR_UUID" \
  -H "Content-Type: application/json" \
  -d '{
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
      "proud_moment": "我人生中一个让我感到自豪的时刻是完成了我的第一个独立研究项目...",
      "turning_point": "一个让我对未来方向产生改变的重要事件是在实习期间接触到了用户研究...",
      "difficult_moment": "一个我曾感到受挫或迷茫的经历是面对技术瓶颈时，不知道是否该转行..."
    }
  }'
```

#### 测试 F2.2 (未来档案)

```bash
curl -X POST "http://localhost:8000/api/v1/profile/future?user_id=YOUR_UUID" \
  -H "Content-Type: application/json" \
  -d '{
    "profiles": [
      {
        "profile_name": "UX研究员",
        "future_values": "我希望我的工作能够真正帮助到他人，让产品更加人性化...",
        "future_vision": "我理想的状态是在一家注重用户体验的科技公司工作...",
        "future_obstacles": "我担心我的技术背景不够扎实..."
      }
    ]
  }'
```

---

## ⚠️ 注意事项

### 破坏性变更
- ❌ 与 v1.2 **不兼容**
- ❌ 需要重新设计前端问卷表单
- ❌ 现有数据无法直接迁移

### 数据验证
- ✅ `vals_data`: 所有值必须在 1-7 范围内
- ✅ `bfi_data`: 所有值必须在 1.0-5.0 范围内
- ✅ `story_data`: 每个问题最少 50 字符
- ✅ `future_*` 字段: 每个最少 50 字符，最多 2000 字符

### 性能考虑
- 📊 `story_data` 不会在 F4.4 (聊天) 时加载，减少延迟
- 📊 `profile_description` 拼接在 API 层完成，不影响数据库性能
- 📊 建议对 `demo_data.name`, `demo_data.age` 等常用字段添加 GIN 索引

---

## 📚 相关文档

- [API 接口文档 v1.5](../docs/API_v1.5.md)
- [数据库架构 v1.3](../docs/DATABASE_v1.3.md)
- [FRD v1.11](../docs/FRD_v1.11.md)

---

## ✅ 验证清单

在部署前，请确认：

- [ ] 数据库迁移已成功运行
- [ ] `current_profiles` 表有4个JSONB字段
- [ ] `future_profiles` 表有7个字段（profile_name + 3个原始 + profile_description + 时间戳）
- [ ] API端点返回正确的响应格式
- [ ] 前端问卷表单已更新以匹配新Schema
- [ ] 所有单元测试通过
- [ ] API文档已更新

---

**更新者**: AI Assistant  
**审核者**: 待审核  
**版本**: v1.3  
**状态**: ✅ 完成

