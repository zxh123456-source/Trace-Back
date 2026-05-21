package com.traceback.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.UpdateWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.traceback.entity.Session;
import com.traceback.mapper.SessionMapper;
import com.traceback.service.SessionService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Service
public class SessionServiceImpl implements SessionService {

    private static final Logger logger = LoggerFactory.getLogger(SessionServiceImpl.class);

    @Autowired
    private SessionMapper sessionMapper;

    @Override
    public Session create(String userId, String title, String mode) {
        // 新建会话联动规则：创建新会话前，先将用户当前激活的会话设为closed
        closeActiveSession(userId);
        
        Session session = new Session();
        session.setSessionId(UUID.randomUUID().toString());
        session.setUserId(userId);
        session.setTitle(title != null ? title : "新会话");
        session.setStatus("active");
        // 使用前端传递的模式，默认为 normal
        session.setMode(mode != null && !mode.isEmpty() ? mode : "normal");
        session.setCache(null); // 初始化缓存为空
        sessionMapper.insert(session);
        return session;
    }
    
    /**
     * 将用户当前激活的会话设为closed
     */
    private void closeActiveSession(String userId) {
        // 使用selectList处理用户可能有多个active会话的情况
        List<Session> activeSessions = sessionMapper.selectList(
            new LambdaQueryWrapper<Session>()
                .eq(Session::getUserId, userId)
                .eq(Session::getStatus, "active")
        );
        for (Session activeSession : activeSessions) {
            activeSession.setStatus("closed");
            sessionMapper.update(activeSession, 
                new LambdaQueryWrapper<Session>().eq(Session::getSessionId, activeSession.getSessionId()));
        }
    }

    @Override
    public Map<String, Object> list(String userId, int page, int pageSize) {
        Page<Session> sessionPage = new Page<>(page, pageSize);
        sessionMapper.selectPage(sessionPage, new LambdaQueryWrapper<Session>()
            .eq(Session::getUserId, userId)
            .orderByDesc(Session::getCreatedAt)); // 按创建时间倒序，最新会话排在前面
        Map<String, Object> result = new HashMap<>();
        result.put("total", sessionPage.getTotal());
        result.put("page", page);
        result.put("page_size", pageSize);
        result.put("records", sessionPage.getRecords());
        return result;
    }

    @Override
    public Session findById(String sessionId) {
        return sessionMapper.selectOne(new LambdaQueryWrapper<Session>().eq(Session::getSessionId, sessionId));
    }

    @Override
    public Session update(String sessionId, String title, String status) {
        Session session = findById(sessionId);
        if (session != null) {
            if (title != null) session.setTitle(title);
            if (status != null) session.setStatus(status);
            sessionMapper.update(session, new LambdaQueryWrapper<Session>().eq(Session::getSessionId, sessionId));
        }
        return session;
    }

    @Override
    public int delete(String sessionId) {
        // 删除会话时同步清空缓存
        Session session = findById(sessionId);
        if (session != null) {
            session.setCache(null);
            sessionMapper.update(session, new LambdaQueryWrapper<Session>().eq(Session::getSessionId, sessionId));
        }
        return sessionMapper.delete(new LambdaQueryWrapper<Session>().eq(Session::getSessionId, sessionId));
    }
    
    @Override
    public Session updateMode(String sessionId, String mode) {
        // 模式切换规则：仅更新mode字段，不修改会话状态、session_id、不清空缓存与历史
        logger.info("===== 开始更新会话模式 =====");
        logger.info("会话ID: {}, 新模式: {}", sessionId, mode);
        
        Session session = findById(sessionId);
        if (session != null) {
            // 更新前记录旧模式
            String oldMode = session.getMode();
            logger.info("更新前模式: {}", oldMode);
            
            session.setMode(mode);
            int updateCount = sessionMapper.update(session, new LambdaQueryWrapper<Session>().eq(Session::getSessionId, sessionId));
            
            // 更新后验证
            Session updatedSession = findById(sessionId);
            String afterMode = updatedSession != null ? updatedSession.getMode() : null;
            logger.info("更新结果: 影响行数={}, 更新后模式={}", updateCount, afterMode);
            logger.info("模式更新结果: {}", mode.equals(afterMode) ? "成功" : "失败");
        } else {
            logger.warn("会话不存在: {}", sessionId);
        }
        
        logger.info("===== 更新会话模式结束 =====");
        return session;
    }
    
    @Override
    public Session switchSession(String userId, String targetSessionId) {
        // 会话切换联动规则：先将当前激活会话设为closed，再将目标会话设为active
        closeActiveSession(userId);
        
        Session targetSession = findById(targetSessionId);
        if (targetSession != null && userId.equals(targetSession.getUserId())) {
            targetSession.setStatus("active");
            sessionMapper.update(targetSession, new LambdaQueryWrapper<Session>().eq(Session::getSessionId, targetSessionId));
        }
        return targetSession;
    }
    
    @Override
    public Session updateCache(String sessionId, String cacheJson) {
        // 缓存写入/更新规则：仅能通过此方法更新缓存内容（全量覆盖）
        Session session = findById(sessionId);
        if (session != null) {
            session.setCache(cacheJson);
            sessionMapper.update(session, new LambdaQueryWrapper<Session>().eq(Session::getSessionId, sessionId));
        }
        return session;
    }
    
    @Override
    public String getCache(String sessionId) {
        // 缓存查询规则：完整返回当前会话缓存区内容
        Session session = findById(sessionId);
        return session != null ? session.getCache() : null;
    }
    
    @Override
    public Session clearCache(String sessionId) {
        // 缓存清空规则：清空当前会话缓存区
        logger.info("===== 开始清空会话缓存 =====");
        logger.info("会话ID: {}", sessionId);
        
        Session session = findById(sessionId);
        if (session != null) {
            // 清空前先记录缓存内容
            String beforeCache = session.getCache();
            logger.info("清空前缓存长度: {}", beforeCache != null ? beforeCache.length() : 0);
            if (beforeCache != null && beforeCache.length() > 0) {
                // 只显示前200个字符，避免日志过长
                String preview = beforeCache.length() > 200 ? beforeCache.substring(0, 200) + "..." : beforeCache;
                logger.info("清空前缓存内容预览: {}", preview);
            }
            
            // 使用UpdateWrapper强制更新null值（MyBatis-Plus默认忽略null值）
            UpdateWrapper<Session> updateWrapper = new UpdateWrapper<>();
            updateWrapper.eq("session_id", sessionId);
            updateWrapper.set("cache", null);
            int updateCount = sessionMapper.update(null, updateWrapper);
            
            logger.info("UPDATE影响行数: {}", updateCount);
            
            // 清空后验证
            Session updatedSession = findById(sessionId);
            String afterCache = updatedSession != null ? updatedSession.getCache() : null;
            logger.info("清空后缓存长度: {}", afterCache != null ? afterCache.length() : 0);
            logger.info("缓存清空结果: {}", afterCache == null ? "成功（缓存为null）" : "失败（缓存不为null）");
        } else {
            logger.warn("会话不存在: {}", sessionId);
        }
        
        logger.info("===== 清空会话缓存结束 =====");
        return session;
    }
    
    @Override
    public void clearAllUserCaches(String userId) {
        // 用户退出登录时清空所有会话缓存
        List<Session> sessions = sessionMapper.selectList(
            new LambdaQueryWrapper<Session>().eq(Session::getUserId, userId)
        );
        for (Session session : sessions) {
            session.setCache(null);
            sessionMapper.update(session, new LambdaQueryWrapper<Session>().eq(Session::getSessionId, session.getSessionId()));
        }
    }
}
