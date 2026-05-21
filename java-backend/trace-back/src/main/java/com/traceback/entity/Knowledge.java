package com.traceback.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 知识实体类 (MySQL 元数据)
 */
@Data
@TableName("knowledge")
public class Knowledge {
    @TableId(type = IdType.AUTO)
    private Long id;

    private String knowledgeId;

    private String userId;

    private String title;

    private String content;

    private String chapter;

    private String difficulty;

    private String tags; // 存储为 JSON 字符串

    private String source;

    private Integer page;

    private Boolean isPrivate;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
