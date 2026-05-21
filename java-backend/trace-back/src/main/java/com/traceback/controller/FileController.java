package com.traceback.controller;

import com.traceback.entity.FileRecord;
import com.traceback.service.FileService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/files")
public class FileController {

    private Map<String, Object> errorResponse(String message) {
        Map<String, Object> map = new HashMap<>();
        map.put("code", -1);
        map.put("message", message);
        map.put("data", null);
        return map;
    }

    @Autowired
    private FileService fileService;

    @PostMapping("/upload")
    public ResponseEntity<Map<String, Object>> uploadFile(@RequestParam("file") MultipartFile file,
                                                         @RequestParam("user_id") String userId,
                                                         @RequestParam(value = "is_private", defaultValue = "false") boolean isPrivate) {
        try {
            FileRecord record = fileService.upload(file, userId, isPrivate ? "private" : "public");
            Map<String, Object> data = new HashMap<>();
            data.put("code", 200);
            data.put("message", "上传成功");
            data.put("data", record);
            return ResponseEntity.ok(data);
        } catch (Exception e) {
            return ResponseEntity.ok(errorResponse("上传失败: " + e.getMessage()));
        }
    }

    @GetMapping
    public ResponseEntity<Map<String, Object>> getFiles(@RequestParam String user_id,
                                                       @RequestParam(defaultValue = "1") int page,
                                                       @RequestParam(defaultValue = "10") int page_size) {
        Map<String, Object> result = fileService.list(user_id, page, page_size);
        return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", result));
    }

    @GetMapping("/{fileId}/content")
    public ResponseEntity<Map<String, Object>> getFileContent(@PathVariable String fileId) {
        try {
            FileRecord record = fileService.getFileById(fileId);
            String content = fileService.getFileContent(fileId);
            Map<String, Object> data = new java.util.HashMap<>();
            data.put("file_id", record.getFileId());
            data.put("file_name", record.getFileName());
            data.put("file_path", record.getFilePath());
            data.put("file_type", record.getFileType());
            data.put("content", content);
            data.put("user_id", record.getUserId());
            data.put("created_at", record.getCreatedAt());
            return ResponseEntity.ok(Map.of(
                "code", 200, 
                "message", "success", 
                "data", data
            ));
        } catch (Exception e) {
            return ResponseEntity.ok(errorResponse(e.getMessage()));
        }
    }

    @GetMapping("/{fileId}")
    public ResponseEntity<Map<String, Object>> getFileInfo(@PathVariable String fileId) {
        FileRecord record = fileService.getFileById(fileId);
        if (record == null) {
            return ResponseEntity.ok(errorResponse("文件不存在"));
        }
        return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", record));
    }

    @DeleteMapping("/{fileId}")
    public ResponseEntity<Map<String, Object>> deleteFile(@PathVariable String fileId) {
        boolean deleted = fileService.delete(fileId);
        Map<String, Object> result = new java.util.HashMap<>();
        if (deleted) {
            result.put("code", 200);
            result.put("message", "删除成功");
            result.put("data", null);
        } else {
            result.put("code", -1);
            result.put("message", "文件不存在或删除失败");
            result.put("data", null);
        }
        return ResponseEntity.ok(result);
    }
}
