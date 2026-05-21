CREATE TABLE users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '自增ID',
    user_id VARCHAR(50) UNIQUE NOT NULL COMMENT '用户唯一标识',
    username VARCHAR(50) NOT NULL COMMENT '用户名',
    email VARCHAR(100) UNIQUE NOT NULL COMMENT '邮箱',
    password VARCHAR(255) NOT NULL COMMENT '密码（加密）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_email (email),
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

CREATE TABLE sessions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '自增ID',
    session_id VARCHAR(50) UNIQUE NOT NULL COMMENT '会话唯一标识',
    user_id VARCHAR(50) NOT NULL COMMENT '用户ID',
    title VARCHAR(200) COMMENT '会话标题',
    status VARCHAR(20) DEFAULT 'active' COMMENT '会话状态（active/closed）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='会话表';

CREATE TABLE mistakes (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '自增ID',
    mistake_id VARCHAR(50) UNIQUE NOT NULL COMMENT '错题唯一标识',
    user_id VARCHAR(50) NOT NULL COMMENT '用户ID',
    title VARCHAR(200) NOT NULL COMMENT '错题标题',
    content TEXT NOT NULL COMMENT '错题内容',
    error_context TEXT COMMENT '错误思路',
    tags JSON COMMENT '错题标签（JSON数组）',
    related_knowledge JSON COMMENT '相关知识点ID列表（JSON数组）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='错题表';

CREATE TABLE conversations (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '自增ID',
    conversation_id VARCHAR(50) UNIQUE NOT NULL COMMENT '对话唯一标识',
    user_id VARCHAR(50) NOT NULL COMMENT '用户ID',
    session_id VARCHAR(50) NOT NULL COMMENT '会话ID',
    mistake_id VARCHAR(50) COMMENT '关联的错题ID',
    message TEXT NOT NULL COMMENT '消息内容',
    sender VARCHAR(20) NOT NULL COMMENT '发送者（user/agent）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE,
    FOREIGN KEY (mistake_id) REFERENCES mistakes(mistake_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='对话表';
