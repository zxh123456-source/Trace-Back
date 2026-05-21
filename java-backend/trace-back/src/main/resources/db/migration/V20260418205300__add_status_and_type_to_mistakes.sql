-- Add status and type columns to the mistakes table
ALTER TABLE `mistakes`
ADD COLUMN `status` VARCHAR(50) NOT NULL DEFAULT 'pending_review' COMMENT '错题状态 (e.g., pending_review, mastered)',
ADD COLUMN `type` VARCHAR(50) COMMENT '题型 (e.g., single_choice, multiple_choice)';
