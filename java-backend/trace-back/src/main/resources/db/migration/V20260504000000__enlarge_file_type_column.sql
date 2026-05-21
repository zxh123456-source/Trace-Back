-- Enlarge file_type column to accommodate long MIME types (e.g., application/vnd.openxmlformats-officedocument.wordprocessingml.document)
ALTER TABLE files MODIFY COLUMN file_type VARCHAR(255) NOT NULL;
