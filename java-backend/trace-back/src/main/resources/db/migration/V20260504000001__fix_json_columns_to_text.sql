-- Change related_knowledge and tags from JSON to TEXT to support plain text values
ALTER TABLE mistakes MODIFY COLUMN related_knowledge TEXT;
ALTER TABLE mistakes MODIFY COLUMN tags TEXT;
