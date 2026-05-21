-- Add core fields for guiding mode mistake saving
ALTER TABLE `mistakes`
ADD COLUMN `original_question` TEXT COMMENT '原始错题题目',
ADD COLUMN `knowledge_content` TEXT COMMENT 'RAG知识点原文',
ADD COLUMN `knowledge_source` VARCHAR(500) COMMENT '知识点来源',
ADD COLUMN `knowledge_summary` TEXT COMMENT 'AI知识点总结',
ADD COLUMN `mode` VARCHAR(20) DEFAULT 'normal' COMMENT '学习模式 (normal/guide)';
