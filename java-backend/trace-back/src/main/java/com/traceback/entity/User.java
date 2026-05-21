package com.traceback.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 用户实体类
 */
@Data
@TableName("users")
public class User {
    @TableId(type = IdType.AUTO)
    private Long id;

    private String userId;

    private String username;

    private String email;

    private String password;

    /**
     * 角色：admin/user
     */
    private String role;

    /**
     * 手机号（非数据库字段）
     */
    @TableField(exist = false)
    private String phone;

    /**
     * 年龄（非数据库字段）
     */
    @TableField(exist = false)
    private Integer age;

    /**
     * 性别（非数据库字段）：male/female/secret
     */
    @TableField(exist = false)
    private String gender;

    /**
     * 头像URL（非数据库字段）
     */
    @TableField(exist = false)
    private String avatar;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
