package com.traceback.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.traceback.dto.MistakeStatisticsDTO;
import com.traceback.entity.Mistake;
import com.traceback.service.MistakeService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/mistakes")
public class MistakeController {

    private static final Logger logger = LoggerFactory.getLogger(MistakeController.class);

    @Autowired
    private MistakeService mistakeService;

    private Map<String, Object> errorResponse(String message) {
        Map<String, Object> map = new HashMap<>();
        map.put("code", -1);
        map.put("message", message);
        map.put("data", null);
        return map;
    }

    // ========== 前端调用 - 引导模式手动保存（从缓存取数） ==========
    @PostMapping("/from-cache")
    public ResponseEntity<Map<String, Object>> saveMistakeFromCache(@RequestBody Map<String, String> body) {
        String sessionId = body.get("session_id");
        logger.info("===== 引导模式保存错题（从缓存） =====");
        logger.info("会话ID: {}", sessionId);
        try {
            Mistake saved = mistakeService.saveFromCache(sessionId);
            logger.info("保存成功: mistakeId={}", saved.getId());
            return ResponseEntity.ok(Map.of("code", 200, "message", "保存成功", "data", saved));
        } catch (Exception e) {
            logger.error("保存错题失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("保存失败: " + e.getMessage()));
        }
    }

    // ========== Python后端调用 - 普通模式自动保存（直接写入） ==========
    @PostMapping("/from-python")
    public ResponseEntity<Map<String, Object>> saveMistakeFromPython(@RequestBody Mistake mistake) {
        logger.info("===== 普通模式保存错题（Python调用） =====");
        logger.info("错题信息: userId={}, title={}", mistake.getUserId(), mistake.getTitle());
        try {
            Mistake saved = mistakeService.saveFromPython(mistake);
            logger.info("保存成功: mistakeId={}", saved.getId());
            return ResponseEntity.ok(Map.of("code", 200, "message", "保存成功", "data", saved));
        } catch (Exception e) {
            logger.error("保存错题失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("保存失败: " + e.getMessage()));
        }
    }

    // ========== 通用创建接口（保留兼容） ==========
    @PostMapping
    public ResponseEntity<Map<String, Object>> createMistake(@RequestBody Mistake mistake) {
        logger.info("===== 创建错题（通用） =====");
        logger.info("错题信息: userId={}, title={}, type={}", mistake.getUserId(), mistake.getTitle(), mistake.getType());
        try {
            Mistake saved = mistakeService.create(mistake);
            logger.info("创建成功: mistakeId={}", saved.getId());
            return ResponseEntity.ok(Map.of("code", 200, "message", "创建成功", "data", saved));
        } catch (Exception e) {
            logger.error("创建错题失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("创建失败: " + e.getMessage()));
        }
    }

    // ========== 根据会话ID查询错题列表（前端调用）==========
    @GetMapping("/session/{sessionId}")
    public ResponseEntity<Map<String, Object>> listMistakesBySession(@PathVariable String sessionId) {
        logger.info("===== 根据会话ID查询错题列表 =====");
        logger.info("会话ID: {}", sessionId);
        try {
            java.util.List<Mistake> mistakes = mistakeService.listBySessionId(sessionId);
            logger.info("查询成功: 错题数量={}", mistakes.size());
            return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", mistakes));
        } catch (Exception e) {
            logger.error("查询错题列表失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("查询失败: " + e.getMessage()));
        }
    }

    @GetMapping("/list")
    public ResponseEntity<Map<String, Object>> listMistakes(
            @RequestParam("user_id") String userId,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int pageSize,
            @RequestParam(required = false) String status,
            @RequestParam(required = false) String type,
            @RequestParam(required = false) String keyword) {
        logger.info("===== 查询错题列表 =====");
        logger.info("用户ID: {}, 页码: {}, 每页大小: {}, 状态: {}, 类型: {}, 关键词: {}", userId, page, pageSize, status, type, keyword);
        try {
            Page<Mistake> result = mistakeService.listMistakes(userId, page, pageSize, status, type, keyword);
            logger.info("查询成功: 总数={}", result.getTotal());
            return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", result));
        } catch (Exception e) {
            logger.error("查询错题列表失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("查询失败: " + e.getMessage()));
        }
    }

    @GetMapping("/statistics")
    public ResponseEntity<Map<String, Object>> getMistakeStatistics(@RequestParam("user_id") String userId) {
        logger.info("===== 查询错题统计 =====");
        logger.info("用户ID: {}", userId);
        try {
            MistakeStatisticsDTO statistics = mistakeService.getMistakeStatistics(userId);
            logger.info("查询成功: total={}, pendingReview={}, mastered={}", 
                statistics.getTotal(), statistics.getPendingReview(), statistics.getMastered());
            return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", statistics));
        } catch (Exception e) {
            logger.error("查询错题统计失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("查询失败: " + e.getMessage()));
        }
    }

    @GetMapping("/{id}")
    public ResponseEntity<Map<String, Object>> getMistakeDetail(@PathVariable Long id) {
        logger.info("===== 查询错题详情 =====");
        logger.info("错题ID: {}", id);
        try {
            Mistake mistake = mistakeService.findById(id);
            logger.info("查询成功: mistakeId={}, title={}", mistake.getId(), mistake.getTitle());
            return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", mistake));
        } catch (Exception e) {
            logger.error("查询错题详情失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("查询失败: " + e.getMessage()));
        }
    }

    @PutMapping("/{id}")
    public ResponseEntity<Map<String, Object>> updateMistake(@PathVariable Long id, @RequestBody Mistake mistake) {
        logger.info("===== 更新错题 =====");
        logger.info("错题ID: {}, 更新信息: {}", id, mistake);
        try {
            Mistake updated = mistakeService.update(id, mistake);
            logger.info("更新成功: mistakeId={}", updated.getId());
            return ResponseEntity.ok(Map.of("code", 200, "message", "更新成功", "data", updated));
        } catch (Exception e) {
            logger.error("更新错题失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("更新失败: " + e.getMessage()));
        }
    }
    
    @PutMapping("/{id}/status")
    public ResponseEntity<Map<String, Object>> updateMistakeStatus(@PathVariable Long id, @RequestBody Map<String, String> payload) {
        String status = payload.get("status");
        logger.info("===== 更新错题状态 =====");
        logger.info("错题ID: {}, 新状态: {}", id, status);
        try {
            mistakeService.updateMistakeStatus(id, status);
            logger.info("状态更新成功: mistakeId={}, status={}", id, status);
            return ResponseEntity.ok(Map.of("code", 200, "message", "状态更新成功"));
        } catch (Exception e) {
            logger.error("更新错题状态失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("状态更新失败: " + e.getMessage()));
        }
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Map<String, Object>> deleteMistake(@PathVariable Long id) {
        logger.info("===== 删除错题 =====");
        logger.info("错题ID: {}", id);
        try {
            mistakeService.delete(id);
            logger.info("删除成功: mistakeId={}", id);
            return ResponseEntity.ok(Map.of("code", 200, "message", "删除成功"));
        } catch (Exception e) {
            logger.error("删除错题失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("删除失败: " + e.getMessage()));
        }
    }
}
