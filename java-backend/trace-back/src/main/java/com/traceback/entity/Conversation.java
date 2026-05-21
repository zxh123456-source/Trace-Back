package com.traceback.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 对话历史实体类
 */
@Data
@TableName("conversations")
public class Conversation {
    @TableId(type = IdType.AUTO)
    private Long id;

    private String conversationId;

    private String userId;

    private String sessionId;

    private String mistakeId; // 可选关联

    private String message;

    private String sender; // user/agent

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;
}
