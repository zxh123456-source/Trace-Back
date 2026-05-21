package com.traceback.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.traceback.dto.MistakeStatisticsDTO;
import com.traceback.entity.Mistake;

public interface MistakeService {
    Mistake create(Mistake mistake);
    Page<Mistake> listMistakes(String userId, Integer page, Integer pageSize, String status, String type, String keyword);
    Mistake findById(Long id);
    Mistake update(Long id, Mistake mistake);
    void delete(Long id);
    MistakeStatisticsDTO getMistakeStatistics(String userId);
    void updateMistakeStatus(Long id, String status);
    
    // 根据会话ID查询错题列表
    java.util.List<Mistake> listBySessionId(String sessionId);
    
    // 引导模式错题保存（仅前端调用，从会话缓存取数）
    Mistake saveFromCache(String sessionId);
    
    // 普通模式错题保存（仅Python后端调用，直接写入）
    Mistake saveFromPython(Mistake mistake);
}
