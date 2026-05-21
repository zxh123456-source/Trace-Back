package com.traceback.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 错题实体类
 */
@Data
@TableName("mistakes")
public class Mistake {
    @TableId(type = IdType.AUTO)
    private Long id;

    private String mistakeId;

    private String userId;

    private String sessionId;

    private String title;

    private String content;

    private String errorContext;

    private String tags; // 存储为 JSON 字符串

    private String relatedKnowledge; // 存储为 JSON 字符串

    private String answerAnalysis;

    private String status;

    private String type;

    private String originalQuestion; // 原始错题题目

    private String knowledgeContent; // RAG知识点原文

    private String knowledgeSource; // 知识点来源

    private String knowledgeSummary; // AI知识点总结

    private String chapter; // 知识点章节

    private String difficulty; // 难度等级

    private String fileName; // 来源文件名

    private String knowledgeId; // 知识点ID

    private Double matchScore; // 检索匹配分数

    private String metadataJson; // 完整元数据JSON（用于扩展）

    private String mode; // 学习模式 (normal/guide)

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
