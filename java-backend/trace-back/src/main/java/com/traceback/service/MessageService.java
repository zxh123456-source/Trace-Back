package com.traceback.service;

import com.traceback.entity.Conversation;
import java.util.List;
import java.util.Map;

public interface MessageService {
    Conversation save(Conversation conversation);
    void saveBatch(String userId, String sessionId, List<Map<String, String>> messages);
    Map<String, Object> list(String sessionId, int page, int pageSize);
    // 根据错题ID查询对话列表
    List<Conversation> listByMistakeId(String mistakeId);
}
