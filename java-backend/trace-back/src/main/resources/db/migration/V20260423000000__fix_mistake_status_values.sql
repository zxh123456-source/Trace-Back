-- Fix mistake status values: change 'pending_review' to 'pending'
-- This migration updates existing data and table default value

-- 1. Update existing records: change 'pending_review' to 'pending'
UPDATE `mistakes` SET `status` = 'pending' WHERE `status` = 'pending_review';

-- 2. Update table default value to 'pending'
ALTER TABLE `mistakes` ALTER COLUMN `status` SET DEFAULT 'pending';
