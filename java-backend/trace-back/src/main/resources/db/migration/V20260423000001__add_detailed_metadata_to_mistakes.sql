-- Add detailed metadata fields to mistakes table for better knowledge tracing
ALTER TABLE `mistakes`
ADD COLUMN `chapter` VARCHAR(255) COMMENT '知识点章节',
ADD COLUMN `difficulty` VARCHAR(50) COMMENT '难度等级',
ADD COLUMN `file_name` VARCHAR(255) COMMENT '来源文件名',
ADD COLUMN `knowledge_id` VARCHAR(100) COMMENT '知识点ID',
ADD COLUMN `match_score` DECIMAL(5,2) COMMENT '检索匹配分数',
ADD COLUMN `metadata_json` TEXT COMMENT '完整元数据JSON（用于扩展）';
