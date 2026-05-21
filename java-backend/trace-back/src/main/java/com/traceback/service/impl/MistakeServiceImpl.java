package com.traceback.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.traceback.dto.MistakeStatisticsDTO;
import com.traceback.entity.Mistake;
import com.traceback.entity.Session;
import com.traceback.mapper.MistakeMapper;
import com.traceback.mapper.SessionMapper;
import com.traceback.service.MistakeService;
import org.apache.commons.lang3.StringUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.Map;
import java.util.UUID;

@Service
public class MistakeServiceImpl implements MistakeService {

    @Autowired
    private MistakeMapper mistakeMapper;
    
    @Autowired
    private SessionMapper sessionMapper;
    
    @Autowired
    private ObjectMapper objectMapper;

    @Override
    public Mistake create(Mistake mistake) {
        mistake.setMistakeId(UUID.randomUUID().toString());
        if (StringUtils.isBlank(mistake.getStatus())) {
            mistake.setStatus("pending"); // 默认状态：待复习
        }
        mistakeMapper.insert(mistake);
        return mistake;
    }

    @Override
    public Page<Mistake> listMistakes(String userId, Integer page, Integer pageSize, String status, String type, String keyword) {
        Page<Mistake> mistakePage = new Page<>(page, pageSize);
        LambdaQueryWrapper<Mistake> queryWrapper = new LambdaQueryWrapper<>();
        queryWrapper.eq(Mistake::getUserId, userId);

        if (StringUtils.isNotBlank(status) && !"all".equalsIgnoreCase(status)) {
            queryWrapper.eq(Mistake::getStatus, status);
        }
        if (StringUtils.isNotBlank(type) && !"all".equalsIgnoreCase(type)) {
            queryWrapper.eq(Mistake::getType, type);
        }
        if (StringUtils.isNotBlank(keyword)) {
            queryWrapper.like(Mistake::getContent, keyword);
        }

        queryWrapper.orderByDesc(Mistake::getCreatedAt);

        return mistakeMapper.selectPage(mistakePage, queryWrapper);
    }

    @Override
    public Mistake findById(Long id) {
        return mistakeMapper.selectById(id);
    }

    @Override
    public Mistake update(Long id, Mistake mistake) {
        mistake.setId(id);
        mistakeMapper.updateById(mistake);
        return mistake;
    }

    @Override
    public void delete(Long id) {
        mistakeMapper.deleteById(id);
    }

    @Override
    public MistakeStatisticsDTO getMistakeStatistics(String userId) {
        MistakeStatisticsDTO dto = new MistakeStatisticsDTO();
        LambdaQueryWrapper<Mistake> baseWrapper = new LambdaQueryWrapper<Mistake>().eq(Mistake::getUserId, userId);

        long total = mistakeMapper.selectCount(baseWrapper);
        long mastered = mistakeMapper.selectCount(new LambdaQueryWrapper<Mistake>().eq(Mistake::getUserId, userId).eq(Mistake::getStatus, "mastered"));
        // 兼容旧数据：pending_review 和 pending 都视为待复习状态
        long pendingReview = mistakeMapper.selectCount(new LambdaQueryWrapper<Mistake>()
            .eq(Mistake::getUserId, userId)
            .and(wrapper -> wrapper.eq(Mistake::getStatus, "pending").or().eq(Mistake::getStatus, "pending_review")));

        dto.setTotal(total);
        dto.setMastered(mastered);
        dto.setPendingReview(pendingReview);

        return dto;
    }

    @Override
    public void updateMistakeStatus(Long id, String status) {
        Mistake mistake = new Mistake();
        mistake.setId(id);
        mistake.setStatus(status);
        mistakeMapper.updateById(mistake);
    }
    
    @Override
    public java.util.List<Mistake> listBySessionId(String sessionId) {
        return mistakeMapper.selectList(
            new LambdaQueryWrapper<Mistake>()
                .eq(Mistake::getSessionId, sessionId)
                .orderByDesc(Mistake::getCreatedAt)
        );
    }
    
    @Override
    public Mistake saveFromCache(String sessionId) {
        // 引导模式错题保存规则：
        // 1. 仅从会话缓存中提取数据
        // 2. 写入成功后立即清空缓存
        // 3. 新保存的错题状态必须是 pending（待复习），不能是 mastered（已掌握）
        
        Session session = sessionMapper.selectOne(
            new LambdaQueryWrapper<Session>().eq(Session::getSessionId, sessionId)
        );
        
        if (session == null) {
            throw new RuntimeException("会话不存在");
        }
        
        String cacheJson = session.getCache();
        if (StringUtils.isBlank(cacheJson)) {
            throw new RuntimeException("会话缓存为空，无法保存错题");
        }
        
        try {
            // 解析缓存中的错题数据（使用Object兼容非字符串值）
            Map<String, Object> rawCache = objectMapper.readValue(cacheJson,
                new TypeReference<Map<String, Object>>() {});

            // 安全地将值转为String
            java.util.function.Function<Object, String> toStr = v -> v == null ? null : v.toString();

            Mistake mistake = new Mistake();
            mistake.setMistakeId(UUID.randomUUID().toString());
            mistake.setUserId(session.getUserId());
            mistake.setSessionId(sessionId);
            mistake.setOriginalQuestion(toStr.apply(rawCache.get("originalQuestion")));
            mistake.setKnowledgeContent(toStr.apply(rawCache.get("knowledgeContent")));
            mistake.setKnowledgeSource(toStr.apply(rawCache.get("knowledgeSource")));
            mistake.setKnowledgeSummary(toStr.apply(rawCache.get("knowledgeSummary")));
            mistake.setMode("guide");
            mistake.setStatus("pending");

            // 详细元数据字段
            mistake.setChapter(toStr.apply(rawCache.get("chapter")));
            mistake.setDifficulty(toStr.apply(rawCache.get("difficulty")));
            mistake.setFileName(toStr.apply(rawCache.get("file_name")));
            mistake.setKnowledgeId(toStr.apply(rawCache.get("knowledge_id")));
            // 处理match_score（可能是Double或String）
            try {
                Object ms = rawCache.get("match_score");
                if (ms instanceof Number) {
                    mistake.setMatchScore(((Number) ms).doubleValue());
                } else {
                    mistake.setMatchScore(Double.parseDouble(toStr.apply(ms) != null ? toStr.apply(ms) : "0.0"));
                }
            } catch (Exception e) {
                mistake.setMatchScore(0.0);
            }
            Object metaJson = rawCache.get("metadata_json");
            mistake.setMetadataJson(metaJson instanceof String ? (String) metaJson : objectMapper.writeValueAsString(metaJson));

            // 保存其他字段
            mistake.setErrorContext(toStr.apply(rawCache.get("error_context")));
            mistake.setTags(toStr.apply(rawCache.get("tags")));
            mistake.setRelatedKnowledge(toStr.apply(rawCache.get("related_knowledge")));
            mistake.setAnswerAnalysis(toStr.apply(rawCache.get("answer_analysis")));
            mistake.setType(toStr.apply(rawCache.get("type")));

            // 使用缓存中的题目作为标题和内容
            mistake.setTitle(toStr.apply(rawCache.get("originalQuestion")));
            mistake.setContent(toStr.apply(rawCache.get("originalQuestion")));
            
            mistakeMapper.insert(mistake);
            
            // 写入成功后立即清空缓存
            session.setCache(null);
            sessionMapper.update(session, 
                new LambdaQueryWrapper<Session>().eq(Session::getSessionId, sessionId));
            
            return mistake;
            
        } catch (Exception e) {
            throw new RuntimeException("解析缓存数据失败: " + e.getMessage(), e);
        }
    }
    
    @Override
    public Mistake saveFromPython(Mistake mistake) {
        // 普通模式错题保存规则：
        // 1. 直接使用传入的数据写入
        // 2. 无缓存逻辑
        
        mistake.setMistakeId(UUID.randomUUID().toString());
        mistake.setMode("normal");
        if (StringUtils.isBlank(mistake.getStatus())) {
            mistake.setStatus("pending"); // 默认状态：待复习
        }
        
        mistakeMapper.insert(mistake);
        return mistake;
    }
}
