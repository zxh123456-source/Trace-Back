package com.traceback.service;

import com.traceback.entity.FileRecord;
import org.springframework.web.multipart.MultipartFile;
import java.util.Map;

public interface FileService {
    FileRecord upload(MultipartFile file, String userId, String purpose);
    Map<String, Object> list(String userId, int page, int pageSize);
    FileRecord getFileById(String fileId);
    String getFileContent(String fileId);
    boolean delete(String fileId);
}
