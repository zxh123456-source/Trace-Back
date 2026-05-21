# 数据库表结构文档

## 概述

本文档描述了竞争溯源系统的数据库表结构设计。

---

## 数据库配置

| 项目 | 值 |
|------|------|
| 数据库引擎 | InnoDB |
| 字符集 | utf8mb4 |

---

## 表结构详情

### 1. users（用户表）

存储系统用户信息。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | BIGINT | PRIMARY KEY AUTO_INCREMENT | 自增ID |
| user_id | VARCHAR(50) | UNIQUE NOT NULL | 用户唯一标识 |
| username | VARCHAR(50) | NOT NULL | 用户名 |
| email | VARCHAR(100) | UNIQUE NOT NULL | 邮箱 |
| password | VARCHAR(255) | NOT NULL | 密码（加密） |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**索引**：
- idx_email (email)
- idx_user_id (user_id)

---

### 2. sessions（会话表）

存储用户与系统的会话信息。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | BIGINT | PRIMARY KEY AUTO_INCREMENT | 自增ID |
| session_id | VARCHAR(50) | UNIQUE NOT NULL | 会话唯一标识 |
| user_id | VARCHAR(50) | NOT NULL | 用户ID |
| title | VARCHAR(200) | - | 会话标题 |
| status | VARCHAR(20) | DEFAULT 'active' | 会话状态（active/closed） |
| mode | VARCHAR(20) | DEFAULT 'normal' | 会话模式（normal/guide） |
| cache | TEXT | - | 知识点缓存（JSON格式，存储当前错题周期的核心数据） |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**索引**：
- idx_user_id (user_id)
- idx_status (status)

**外键约束**：
- user_id REFERENCES users(user_id) ON DELETE CASCADE

---

### 3. mistakes（错题表）

存储用户的错题信息。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | BIGINT | PRIMARY KEY AUTO_INCREMENT | 自增ID |
| mistake_id | VARCHAR(50) | UNIQUE NOT NULL | 错题唯一标识 |
| user_id | VARCHAR(50) | NOT NULL | 用户ID |
| title | VARCHAR(200) | NOT NULL | 错题标题 |
| content | TEXT | NOT NULL | 错题内容 |
| error_context | TEXT | - | 错误思路 |
| tags | JSON | - | 错题标签（JSON数组） |
| related_knowledge | JSON | - | 相关知识点ID列表（JSON数组） |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**索引**：
- idx_user_id (user_id)
- idx_created_at (created_at)

**外键约束**：
- user_id REFERENCES users(user_id) ON DELETE CASCADE

---

### 4. conversations（对话表）

存储会话中的对话消息。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | BIGINT | PRIMARY KEY AUTO_INCREMENT | 自增ID |
| conversation_id | VARCHAR(50) | UNIQUE NOT NULL | 对话唯一标识 |
| user_id | VARCHAR(50) | NOT NULL | 用户ID |
| session_id | VARCHAR(50) | NOT NULL | 会话ID |
| mistake_id | VARCHAR(50) | - | 关联的错题ID |
| message | TEXT | NOT NULL | 消息内容 |
| sender | VARCHAR(20) | NOT NULL | 发送者（user/agent） |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

**索引**：
- idx_user_id (user_id)
- idx_session_id (session_id)
- idx_created_at (created_at)

**外键约束**：
- user_id REFERENCES users(user_id) ON DELETE CASCADE
- session_id REFERENCES sessions(session_id) ON DELETE CASCADE
- mistake_id REFERENCES mistakes(mistake_id) ON DELETE SET NULL

---

## 表关系图

```
users
  │
  ├── sessions (1:N)
  │     │
  │     └── conversations (1:N)
  │
  └── mistakes (1:N)
        │
        └── conversations (1:N)
```

---

## 数据字典

### 枚举值说明

| 表名 | 字段名 | 枚举值 | 说明 |
|------|--------|--------|------|
| sessions | status | active, closed | 会话状态 |
| conversations | sender | user, agent | 消息发送者 |

### JSON字段格式

| 表名 | 字段名 | 格式说明 |
|------|--------|----------|
| mistakes | tags | ["标签1", "标签2", ...] |
| mistakes | related_knowledge | ["知识点ID1", "知识点ID2", ...] |

---

## 更新记录

| 日期 | 版本 | 变更说明 |
|------|------|----------|
| 2026-04-21 | V1.3 | 添加引导模式相关字段：sessions表新增mode和cache字段，mistakes表新增original_question、knowledge_content、knowledge_source、knowledge_summary、mode字段 |
| 2026-04-18 | V1.2 | 添加错题的answer_analysis字段和status、type字段 |
| 2024-04-06 | V1.0 | 初始表结构创建 |
