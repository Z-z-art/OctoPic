# OctoPic 数据库设计原理

## 1. 概述

数据库选型：MySQL 8.0，使用 InnoDB 存储引擎，字符集 utf8mb4。

## 2. 表结构 DDL

### 2.1 tasks（任务表）

```sql
CREATE TABLE tasks (
    id          BIGINT UNSIGNED  NOT NULL AUTO_INCREMENT  COMMENT '主键',
    uuid        CHAR(36)         NOT NULL                 COMMENT '业务UUID，对外暴露',
    user_id     BIGINT UNSIGNED  DEFAULT NULL             COMMENT '关联用户ID，NULL表示访客',
    file_name   VARCHAR(512)     NOT NULL                 COMMENT '原始文件名',
    file_size   BIGINT UNSIGNED  NOT NULL                 COMMENT '文件大小(字节)',
    file_type   VARCHAR(16)      NOT NULL                 COMMENT '文件类型: pdf/docx/doc',
    status      ENUM('pending','processing','completed','failed') 
                                 NOT NULL DEFAULT 'pending' COMMENT '任务状态',
    image_count INT UNSIGNED     DEFAULT 0                COMMENT '提取到的图片数量',
    error_msg   VARCHAR(1024)    DEFAULT NULL             COMMENT '失败原因',
    created_at  DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at  DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_uuid (uuid),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='任务表';
```

### 2.2 images（图片表）

```sql
CREATE TABLE images (
    id          BIGINT UNSIGNED  NOT NULL AUTO_INCREMENT  COMMENT '主键',
    task_id     BIGINT UNSIGNED  NOT NULL                 COMMENT '关联任务ID',
    order_index INT UNSIGNED     NOT NULL                 COMMENT '图片在原文档中的顺序(从1开始)',
    file_name   VARCHAR(512)     NOT NULL                 COMMENT '图片文件名(含扩展名)',
    file_type   VARCHAR(16)      NOT NULL                 COMMENT '图片格式: png/jpeg/bmp等',
    file_size   BIGINT UNSIGNED  NOT NULL                 COMMENT '图片大小(字节)',
    width       INT UNSIGNED     DEFAULT NULL             COMMENT '图片宽度(px)',
    height      INT UNSIGNED     DEFAULT NULL             COMMENT '图片高度(px)',
    storage_path VARCHAR(1024)   NOT NULL                 COMMENT '存储路径(本地路径或对象存储key)',
    created_at  DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (id),
    INDEX idx_task_id (task_id),
    INDEX idx_task_order (task_id, order_index)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='图片表';
```

### 2.3 users（用户表 — 预留）

```sql
CREATE TABLE users (
    id            BIGINT UNSIGNED  NOT NULL AUTO_INCREMENT  COMMENT '主键',
    email         VARCHAR(256)     NOT NULL                 COMMENT '邮箱',
    password_hash VARCHAR(256)     NOT NULL                 COMMENT '密码哈希',
    created_at    DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    updated_at    DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
```

## 3. 设计决策说明

### 3.1 为什么 tasks 表使用 UUID 作为业务主键

- **对外暴露安全**：自增 ID 易被遍历猜测，UUID 对外暴露可防止用户枚举他人的任务
- **与内部 ID 解耦**：`id` 用于内部高效 JOIN，`uuid` 对外暴露，未来切换 ID 生成策略不影响外部
- **分布式友好**：如果将来拆库分表，UUID 天然全局唯一

### 3.2 为什么分设 id 和 uuid 而不只用 UUID 作主键

- InnoDB 使用聚簇索引，主键越紧凑越好。UUID v4 随机性强，作为主键会导致大量页分裂，写入性能差
- 自增 BIGINT 作为主键，写入顺序性好，索引紧凑
- UUID 通过 UNIQUE KEY 保证唯一性，对外使用即可

### 3.3 为什么 images 表要记录 order_index

- 文档中的图片有先后顺序（如图 1、图 2），用户期望提取后在页面上看到与原文一致的顺序
- 后端解析文档时按遍历顺序分配 order_index（从 1 递增）
- 前端展示按 order_index 排序，保证顺序正确
- `idx_task_order` 联合索引支持"查某个任务的所有图片并按顺序排列"这个高频查询

### 3.4 为什么 images 表记录 width 和 height

- 图片尺寸信息可在解析时一并获取，几乎无额外开销
- 前端画廊展示时可提前预留占位空间，避免布局抖动（CLS 优化）
- 允许为 NULL，兼容某些格式无法获取尺寸的场景

### 3.5 为什么 tasks.status 用 ENUM 而非 INT

- ENUM 可读性强，SQL 直查时无需查映射表
- MySQL 内部 ENUM 存储为整数（1-2 字节），空间效率与 TINYINT 相当
- 状态值有限且不会频繁变更，适合 ENUM

### 3.6 user_id 为 NULL 的设计

- NULL 表示访客任务，注册用户的任务填具体 user_id
- 比"用一个特殊值（如 0）表示访客"更语义化
- 索引中 NULL 值不参与，查询"某用户的历史"（`WHERE user_id = ?`）不会混入访客记录

### 3.7 ER 关系

```
users (1) ──< (N) tasks (1) ──< (N) images
```

- 一个用户可创建多个任务
- 一个任务包含多张图片
- 访客任务 `user_id = NULL`，不与任何用户关联
