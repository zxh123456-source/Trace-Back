package com.traceback.controller;

import com.traceback.entity.Session;
import com.traceback.service.SessionService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/sessions")
public class SessionController {

    private static final Logger logger = LoggerFactory.getLogger(SessionController.class);

    @Autowired
    private SessionService sessionService;

    private Map<String, Object> buildResponse(int code, String message, Object data) {
        Map<String, Object> response = new HashMap<>();
        response.put("code", code);
        response.put("message", message);
        response.put("data", data);
        return response;
    }

    @PostMapping
    public ResponseEntity<Map<String, Object>> createSession(@RequestBody Map<String, String> body) {
        logger.info("===== 创建会话 - 请求体 =====");
        logger.info("完整请求体: {}", body);
        
        String userId = body.get("user_id");
        String title = body.get("title");
        String mode = body.get("mode");
        
        logger.info("解析参数:");
        logger.info("user_id: {}", userId);
        logger.info("title: {}", title);
        logger.info("mode: {}", mode);
        
        try {
            Session session = sessionService.create(userId, title, mode);
            logger.info("会话创建成功: id={}, sessionId={}, title={}, mode={}, status={}", 
                session.getId(), session.getSessionId(), session.getTitle(), session.getMode(), session.getStatus());
            return ResponseEntity.ok(buildResponse(200, "创建成功", session));
        } catch (Exception e) {
            logger.error("创建会话失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "创建失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    @GetMapping
    public ResponseEntity<Map<String, Object>> getSessions(@RequestParam String user_id,
                                                           @RequestParam(defaultValue = "1") int page,
                                                           @RequestParam(defaultValue = "10") int page_size) {
        logger.info("===== 查询会话列表 =====");
        logger.info("用户ID: {}, 页码: {}, 每页大小: {}", user_id, page, page_size);
        try {
            Map<String, Object> result = sessionService.list(user_id, page, page_size);
            logger.info("查询成功: 总数={}", result.get("total"));
            return ResponseEntity.ok(buildResponse(200, "success", result));
        } catch (Exception e) {
            logger.error("查询会话列表失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "查询失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    @GetMapping("/{sessionId}")
    public ResponseEntity<Map<String, Object>> getSessionDetail(@PathVariable String sessionId) {
        logger.info("===== 查询会话详情 =====");
        logger.info("会话ID: {}", sessionId);
        try {
            Session session = sessionService.findById(sessionId);
            logger.info("查询成功: sessionId={}, title={}", session.getId(), session.getTitle());
            return ResponseEntity.ok(buildResponse(200, "success", session));
        } catch (Exception e) {
            logger.error("查询会话详情失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "查询失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    @PutMapping("/{sessionId}")
    public ResponseEntity<Map<String, Object>> updateSession(@PathVariable String sessionId, @RequestBody Map<String, String> body) {
        String title = body.get("title");
        String status = body.get("status");
        logger.info("===== 更新会话 =====");
        logger.info("会话ID: {}, 标题: {}, 状态: {}", sessionId, title, status);
        try {
            Session session = sessionService.update(sessionId, title, status);
            logger.info("更新成功: sessionId={}, title={}", session.getId(), session.getTitle());
            return ResponseEntity.ok(buildResponse(200, "更新成功", session));
        } catch (Exception e) {
            logger.error("更新会话失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "更新失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    @DeleteMapping("/{sessionId}")
    public ResponseEntity<Map<String, Object>> deleteSession(@PathVariable String sessionId) {
        logger.info("===== 删除会话 =====");
        logger.info("会话ID: {}", sessionId);
        try {
            int count = sessionService.delete(sessionId);
            logger.info("删除成功: sessionId={}, 删除数量={}", sessionId, count);
            Map<String, Object> data = new HashMap<>();
            data.put("session_id", sessionId);
            data.put("deleted_count", count);
            return ResponseEntity.ok(buildResponse(200, "删除成功", data));
        } catch (Exception e) {
            logger.error("删除会话失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "删除失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    // ========== 模式切换接口（仅前端调用） ==========
    
    @PutMapping("/{sessionId}/mode")
    public ResponseEntity<Map<String, Object>> updateSessionMode(@PathVariable String sessionId, @RequestBody(required = false) Map<String, String> body) {
        logger.info("===== 更新会话模式 =====");
        logger.info("会话ID: {}", sessionId);
        logger.info("请求体: {}", body);
        
        if (body == null) {
            logger.error("请求体为空");
            return ResponseEntity.badRequest().body(buildResponse(-1, "请求体不能为空", null));
        }
        
        String mode = body.get("mode");
        logger.info("模式参数: {}", mode);
        
        if (mode == null || mode.isEmpty()) {
            logger.error("模式参数为空");
            return ResponseEntity.badRequest().body(buildResponse(-1, "模式参数不能为空", null));
        }
        
        try {
            Session session = sessionService.updateMode(sessionId, mode);
            logger.info("模式更新成功: sessionId={}, mode={}", sessionId, mode);
            return ResponseEntity.ok(buildResponse(200, "模式更新成功", session));
        } catch (Exception e) {
            logger.error("更新会话模式失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "更新失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    // ========== 会话切换接口（仅前端调用） ==========
    
    @PostMapping("/switch")
    public ResponseEntity<Map<String, Object>> switchSession(@RequestBody Map<String, String> body) {
        String userId = body.get("user_id");
        String targetSessionId = body.get("session_id");
        logger.info("===== 切换会话 =====");
        logger.info("用户ID: {}, 目标会话ID: {}", userId, targetSessionId);
        try {
            Session session = sessionService.switchSession(userId, targetSessionId);
            logger.info("会话切换成功: sessionId={}", targetSessionId);
            return ResponseEntity.ok(buildResponse(200, "会话切换成功", session));
        } catch (Exception e) {
            logger.error("切换会话失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "切换失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    // ========== 缓存管理接口（仅前端调用） ==========
    
    @PutMapping("/{sessionId}/cache")
    public ResponseEntity<Map<String, Object>> updateCache(@PathVariable String sessionId, @RequestBody Map<String, String> body) {
        String cacheJson = body.get("cache");
        logger.info("===== 更新会话缓存 =====");
        logger.info("会话ID: {}, 缓存长度: {}", sessionId, cacheJson != null ? cacheJson.length() : 0);
        try {
            Session session = sessionService.updateCache(sessionId, cacheJson);
            logger.info("缓存更新成功: sessionId={}", sessionId);
            return ResponseEntity.ok(buildResponse(200, "缓存更新成功", session));
        } catch (Exception e) {
            logger.error("更新会话缓存失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "更新失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    @GetMapping("/{sessionId}/cache")
    public ResponseEntity<Map<String, Object>> getCache(@PathVariable String sessionId) {
        logger.info("===== 查询会话缓存 =====");
        logger.info("会话ID: {}", sessionId);
        try {
            String cache = sessionService.getCache(sessionId);
            logger.info("查询成功: sessionId={}, 缓存长度={}", sessionId, cache != null ? cache.length() : 0);
            return ResponseEntity.ok(buildResponse(200, "success", cache));
        } catch (Exception e) {
            logger.error("查询会话缓存失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "查询失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    @DeleteMapping("/{sessionId}/cache")
    public ResponseEntity<Map<String, Object>> clearCache(@PathVariable String sessionId) {
        logger.info("===== 清空会话缓存 =====");
        logger.info("会话ID: {}", sessionId);
        try {
            Session session = sessionService.clearCache(sessionId);
            logger.info("缓存清空成功: sessionId={}", sessionId);
            return ResponseEntity.ok(buildResponse(200, "缓存清空成功", session));
        } catch (Exception e) {
            logger.error("清空会话缓存失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "清空失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }

    // ========== 用户退出登录时清空所有缓存（仅前端调用） ==========
    
    @DeleteMapping("/user/{userId}/caches")
    public ResponseEntity<Map<String, Object>> clearAllUserCaches(@PathVariable String userId) {
        logger.info("===== 清空用户所有会话缓存 =====");
        logger.info("用户ID: {}", userId);
        try {
            sessionService.clearAllUserCaches(userId);
            logger.info("清空成功: userId={}", userId);
            Map<String, Object> response = new HashMap<>();
            response.put("code", 200);
            response.put("message", "所有缓存已清空");
            response.put("data", null);
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            logger.error("清空用户缓存失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(buildResponse(-1, "清空失败: " + (e.getMessage() != null ? e.getMessage() : "未知错误"), null));
        }
    }
}
