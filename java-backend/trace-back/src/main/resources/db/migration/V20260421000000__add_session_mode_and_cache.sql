-- Add mode and cache columns to sessions table
ALTER TABLE `sessions`
ADD COLUMN `mode` VARCHAR(20) DEFAULT 'normal' COMMENT '会话模式 (normal/guide)',
ADD COLUMN `cache` TEXT COMMENT '知识点缓存（JSON格式，存储当前错题周期的核心数据）';
