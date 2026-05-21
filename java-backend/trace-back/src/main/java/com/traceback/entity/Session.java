package com.traceback.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 会话实体类
 */
@Data
@TableName("sessions")
public class Session {
    @TableId(type = IdType.AUTO)
    private Long id;

    private String sessionId;

    private String userId;

    private String title;

    private String status; // active/closed

    private String mode; // normal/guide

    private String cache; // JSON格式存储知识点缓存

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
