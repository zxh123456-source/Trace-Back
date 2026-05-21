-- 知识表：存储知识元数据（MySQL 部分）
CREATE TABLE knowledge (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '自增ID',
    knowledge_id VARCHAR(50) UNIQUE NOT NULL COMMENT '知识唯一标识',
    user_id VARCHAR(50) COMMENT '用户ID',
    title VARCHAR(200) NOT NULL COMMENT '知识标题',
    content TEXT NOT NULL COMMENT '知识内容',
    chapter VARCHAR(100) COMMENT '所属章节',
    difficulty VARCHAR(20) COMMENT '难度等级',
    tags JSON COMMENT '标签列表（JSON数组）',
    source VARCHAR(100) NOT NULL COMMENT '来源',
    page INT COMMENT '页码',
    is_private BOOLEAN DEFAULT FALSE COMMENT '是否为私人知识',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_user_id (user_id),
    INDEX idx_is_private (is_private),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识表';

-- 文件表：存储用户上传文件记录
CREATE TABLE files (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '自增ID',
    file_id VARCHAR(50) UNIQUE NOT NULL COMMENT '文件唯一标识',
    user_id VARCHAR(50) NOT NULL COMMENT '用户ID',
    knowledge_id VARCHAR(50) NOT NULL COMMENT '关联的知识ID',
    file_name VARCHAR(255) NOT NULL COMMENT '文件名',
    file_path VARCHAR(500) NOT NULL COMMENT '文件存储路径',
    file_size BIGINT NOT NULL COMMENT '文件大小（字节）',
    file_type VARCHAR(50) NOT NULL COMMENT '文件类型',
    source VARCHAR(100) NOT NULL COMMENT '文件来源',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_user_id (user_id),
    INDEX idx_knowledge_id (knowledge_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (knowledge_id) REFERENCES knowledge(knowledge_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件表';
