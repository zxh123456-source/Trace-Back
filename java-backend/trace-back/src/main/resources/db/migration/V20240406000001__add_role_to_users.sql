-- 为用户表增加角色字段
ALTER TABLE users ADD COLUMN role VARCHAR(20) DEFAULT 'user' NOT NULL COMMENT '角色（admin/user）' AFTER password;

-- 为现有的管理员（如果有）更新角色（示例）
-- UPDATE users SET role = 'admin' WHERE username = 'admin';
