package com.traceback.controller;

import com.traceback.entity.Conversation;
import com.traceback.service.MessageService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/messages")
public class MessageController {

    private Map<String, Object> errorResponse(String message) {
        Map<String, Object> map = new HashMap<>();
        map.put("code", -1);
        map.put("message", message);
        map.put("data", null);
        return map;
    }

    private static final Logger logger = LoggerFactory.getLogger(MessageController.class);

    @Autowired
    private MessageService messageService;

    // ========== 前端调用 - 单轮对话保存（支持user/agent发送者） ==========
    @PostMapping
    public ResponseEntity<Map<String, Object>> saveMessage(@RequestBody Conversation conversation) {
        logger.info("===== 保存消息 =====");
        logger.info("消息信息: sessionId={}, sender={}, message_length={}", 
            conversation.getSessionId(), conversation.getSender(), 
            conversation.getMessage() != null ? conversation.getMessage().length() : 0);
        
        // 校验sender参数
        if (conversation.getSender() == null || 
            (!"user".equals(conversation.getSender()) && !"agent".equals(conversation.getSender()))) {
            logger.error("无效的发送者类型: {}", conversation.getSender());
            return ResponseEntity.ok(errorResponse("无效的发送者类型，仅支持user/agent"));
        }
        
        try {
            Conversation saved = messageService.save(conversation);
            logger.info("保存成功: conversationId={}", saved.getId());
            return ResponseEntity.ok(Map.of("code", 200, "message", "保存成功", "data", saved));
        } catch (Exception e) {
            logger.error("保存消息失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("保存失败: " + e.getMessage()));
        }
    }

    // ========== 根据错题ID查询对话（前端调用） ==========
    @GetMapping("/mistake/{mistakeId}")
    public ResponseEntity<Map<String, Object>> getMessagesByMistake(@PathVariable String mistakeId) {
        logger.info("===== 根据错题ID查询对话 =====");
        logger.info("错题ID: {}", mistakeId);
        try {
            java.util.List<Conversation> messages = messageService.listByMistakeId(mistakeId);
            logger.info("查询成功: 消息数量={}", messages.size());
            return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", messages));
        } catch (Exception e) {
            logger.error("查询对话失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("查询失败: " + e.getMessage()));
        }
    }

    // ========== 前端调用 - 对话历史查询（仅前端可调用） ==========
    @GetMapping
    public ResponseEntity<Map<String, Object>> getHistory(@RequestParam String session_id,
                                                        @RequestParam(defaultValue = "1") int page,
                                                        @RequestParam(defaultValue = "10") int page_size) {
        logger.info("===== 查询消息历史 =====");
        logger.info("会话ID: {}, 页码: {}, 每页大小: {}", session_id, page, page_size);
        try {
            Map<String, Object> result = messageService.list(session_id, page, page_size);
            logger.info("查询成功: 总数={}", result.get("total"));
            return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", result));
        } catch (Exception e) {
            logger.error("查询消息历史失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("查询失败: " + e.getMessage()));
        }
    }

    // ========== Python后端调用 - 批量保存消息（仅Python可调用） ==========
    @SuppressWarnings("unchecked")
    @PostMapping("/batch")
    public ResponseEntity<Map<String, Object>> batchSaveMessages(@RequestBody Map<String, Object> body) {
        String userId = (String) body.get("user_id");
        String sessionId = (String) body.get("session_id");
        List<Map<String, String>> messages = (List<Map<String, String>>) body.get("messages");
        
        logger.info("===== 批量保存消息（Python调用） =====");
        logger.info("用户ID: {}, 会话ID: {}, 消息数量: {}", userId, sessionId, messages != null ? messages.size() : 0);
        
        // 校验消息发送者，Python调用时仅允许agent发送
        if (messages != null) {
            for (Map<String, String> msg : messages) {
                String role = msg.get("role");
                if (role != null && !"agent".equals(role) && !"user".equals(role)) {
                    logger.error("无效的消息角色: {}", role);
                    return ResponseEntity.ok(errorResponse("无效的消息角色，仅支持user/agent"));
                }
            }
        }
        
        try {
            messageService.saveBatch(userId, sessionId, messages);
            logger.info("批量保存成功");
            return ResponseEntity.ok(Map.of("code", 200, "message", "批量保存成功"));
        } catch (Exception e) {
            logger.error("批量保存消息失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("批量保存失败: " + e.getMessage()));
        }
    }
}
