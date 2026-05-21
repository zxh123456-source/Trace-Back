package com.traceback.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.time.LocalDateTime;

/**
 * 文件记录实体类
 */
@Data
@TableName("files")
public class FileRecord {
    @TableId(type = IdType.AUTO)
    private Long id;

    private String fileId;

    private String userId;

    private String knowledgeId;

    private String fileName;

    private String filePath;

    private Long fileSize;

    private String fileType;

    private String source;

    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createdAt;
}
