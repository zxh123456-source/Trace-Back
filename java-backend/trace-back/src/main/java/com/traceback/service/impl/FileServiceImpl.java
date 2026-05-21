package com.traceback.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.traceback.entity.FileRecord;
import com.traceback.mapper.FileMapper;
import com.traceback.service.FileService;
import jakarta.annotation.PostConstruct;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@Service
public class FileServiceImpl implements FileService {

    @Autowired
    private FileMapper fileMapper;

    @Value("${file.upload-dir}")
    private String uploadDir;

    private Path uploadPath;

    @PostConstruct
    public void init() {
        try {
            uploadPath = Paths.get(uploadDir);
            if (Files.notExists(uploadPath)) {
                Files.createDirectories(uploadPath);
            }
        } catch (IOException e) {
            throw new RuntimeException("Could not create upload directory: " + uploadDir, e);
        }
    }

    @Override
    public FileRecord upload(MultipartFile file, String userId, String purpose) {
        try {
            String originalFileName = file.getOriginalFilename();
            String fileId = UUID.randomUUID().toString();
            String newFileName = fileId + "_" + originalFileName;
            
            // 创建用户专属目录（按用户ID隔离存储）
            Path userDir = this.uploadPath.resolve(userId).normalize().toAbsolutePath();
            if (Files.notExists(userDir)) {
                Files.createDirectories(userDir);
            }
            
            // 将文件存储到用户专属目录
            Path destinationFile = userDir.resolve(Paths.get(newFileName)).normalize().toAbsolutePath();
            Files.copy(file.getInputStream(), destinationFile);

            FileRecord fileRecord = new FileRecord();
            fileRecord.setFileId(fileId);
            fileRecord.setUserId(userId);
            fileRecord.setKnowledgeId(null); // 设置为 null，数据库已允许为空
            fileRecord.setFileName(originalFileName);
            fileRecord.setFilePath(destinationFile.toString()); // Store absolute path
            fileRecord.setFileSize(file.getSize());
            fileRecord.setFileType(file.getContentType() != null ? file.getContentType() : "application/octet-stream");
            fileRecord.setSource(purpose);
            fileMapper.insert(fileRecord);

            // ===============================================================
            //  TODO: 调用队长的方法，将 destinationFile.toString() 作为参数传入
            //  例如: teamLeaderService.processFile(destinationFile.toString());
            // ===============================================================

            return fileRecord;
        } catch (IOException e) {
            throw new RuntimeException("文件上传失败", e);
        }
    }

    @Override
    public Map<String, Object> list(String userId, int page, int pageSize) {
        Page<FileRecord> fileRecordPage = new Page<>(page, pageSize);
        fileMapper.selectPage(fileRecordPage, new LambdaQueryWrapper<FileRecord>().eq(FileRecord::getUserId, userId));
        Map<String, Object> result = new HashMap<>();
        result.put("total", fileRecordPage.getTotal());
        result.put("page", page);
        result.put("page_size", pageSize);
        result.put("files", fileRecordPage.getRecords());
        return result;
    }

    @Override
    public FileRecord getFileById(String fileId) {
        return fileMapper.selectOne(new LambdaQueryWrapper<FileRecord>().eq(FileRecord::getFileId, fileId));
    }

    @Override
    public String getFileContent(String fileId) {
        FileRecord record = getFileById(fileId);
        if (record == null) {
            throw new RuntimeException("文件不存在: " + fileId);
        }
        
        Path filePath = Paths.get(record.getFilePath());
        try {
            if (!Files.exists(filePath)) {
                throw new RuntimeException("文件不存在: " + record.getFilePath());
            }
            
            String extension = record.getFileName().substring(record.getFileName().lastIndexOf(".") + 1).toLowerCase();
            StringBuilder content = new StringBuilder();
            
            if ("txt".equals(extension) || "md".equals(extension)) {
                content.append(Files.readString(filePath));
            } else if ("pdf".equals(extension)) {
                content.append("PDF文件内容需要在Python后端处理");
            } else if ("docx".equals(extension)) {
                content.append("DOCX文件内容需要在Python后端处理");
            } else {
                content.append(Files.readString(filePath));
            }
            
            return content.toString();
        } catch (IOException e) {
            throw new RuntimeException("读取文件失败: " + e.getMessage(), e);
        }
    }

    @Override
    public boolean delete(String fileId) {
        FileRecord record = getFileById(fileId);
        if (record == null) {
            return false;
        }
        
        // 删除物理文件
        Path filePath = Paths.get(record.getFilePath());
        try {
            if (Files.exists(filePath)) {
                Files.delete(filePath);
            }
        } catch (IOException e) {
            // 物理文件删除失败不影响数据库删除，但记录日志
            System.err.println("删除物理文件失败: " + e.getMessage());
        }
        
        // 删除数据库记录
        int deleted = fileMapper.delete(new LambdaQueryWrapper<FileRecord>().eq(FileRecord::getFileId, fileId));
        return deleted > 0;
    }
}
