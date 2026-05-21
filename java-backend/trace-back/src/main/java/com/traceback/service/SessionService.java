package com.traceback.service;

import com.traceback.entity.Session;
import java.util.Map;

public interface SessionService {
    Session create(String userId, String title, String mode);
    Map<String, Object> list(String userId, int page, int pageSize);
    Session findById(String sessionId);
    Session update(String sessionId, String title, String status);
    int delete(String sessionId);
    
    // 模式切换 - 仅更新mode字段，不修改其他属性
    Session updateMode(String sessionId, String mode);
    
    // 切换会话 - 将目标会话设为active，原active会话设为closed
    Session switchSession(String userId, String targetSessionId);
    
    // 缓存管理
    Session updateCache(String sessionId, String cacheJson);
    String getCache(String sessionId);
    Session clearCache(String sessionId);
    
    // 清空用户所有会话缓存（退出登录时调用）
    void clearAllUserCaches(String userId);
}
