package com.traceback.controller;

import com.traceback.dto.LoginDTO;
import com.traceback.dto.RegisterDTO;
import com.traceback.dto.UserUpdateDTO;
import com.traceback.entity.User;
import com.traceback.service.UserService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/users")
public class UserController {

    private Map<String, Object> errorResponse(String message) {
        Map<String, Object> map = new HashMap<>();
        map.put("code", -1);
        map.put("message", message);
        map.put("data", null);
        return map;
    }

    private static final Logger logger = LoggerFactory.getLogger(UserController.class);

    @Autowired
    private UserService userService;

    @PostMapping("/register")
    public ResponseEntity<Map<String, Object>> register(@RequestBody RegisterDTO registerDTO) {
        logger.info("===== 用户注册请求 =====");
        logger.info("注册信息: username={}, email={}", 
            registerDTO.getUsername(), registerDTO.getEmail());
        try {
            User user = userService.register(registerDTO);
            logger.info("注册成功: userId={}, username={}", user.getId(), user.getUsername());
            // 返回安全的用户信息（不包含password和敏感字段）
            Map<String, Object> userData = Map.of(
                "id", user.getId(),
                "userId", user.getUserId(),
                "username", user.getUsername(),
                "email", user.getEmail(),
                "role", user.getRole()
            );
            return ResponseEntity.ok(Map.of("code", 200, "message", "注册成功", "data", userData));
        } catch (Exception e) {
            logger.error("注册失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("注册失败: " + e.getMessage()));
        }
    }

    @PostMapping("/login")
    public ResponseEntity<Map<String, Object>> login(@RequestBody LoginDTO loginDTO) {
        logger.info("===== 用户登录请求 =====");
        logger.info("登录信息: email={}, password=******", loginDTO.getEmail());
        try {
            Map<String, Object> result = userService.login(loginDTO);
            logger.info("登录成功: userId={}, username={}", 
                result.get("user_id"), result.get("username"));
            return ResponseEntity.ok(Map.of("code", 200, "message", "登录成功", "data", result));
        } catch (Exception e) {
            logger.error("登录失败: {}", e.getMessage(), e);
            Map<String, Object> errorResult = new HashMap<>();
            errorResult.put("code", -1);
            errorResult.put("message", "登录失败: " + e.getMessage());
            errorResult.put("data", null);
            return ResponseEntity.ok(errorResult);
        }
    }

    @GetMapping("/{userId}")
    public ResponseEntity<Map<String, Object>> getUserById(@PathVariable String userId) {
        logger.info("===== 查询用户信息 =====");
        logger.info("查询用户ID: {}", userId);
        try {
            User user = userService.findById(userId);
            logger.info("查询成功: userId={}, username={}", user.getId(), user.getUsername());
            // 返回安全的用户信息
            Map<String, Object> userData = new java.util.HashMap<>();
            userData.put("id", user.getId());
            userData.put("userId", user.getUserId());
            userData.put("username", user.getUsername());
            userData.put("email", user.getEmail());
            userData.put("role", user.getRole());
            userData.put("phone", user.getPhone());
            userData.put("age", user.getAge());
            userData.put("gender", user.getGender());
            userData.put("avatar", user.getAvatar());
            userData.put("registerTime", user.getCreatedAt());
            return ResponseEntity.ok(Map.of("code", 200, "message", "success", "data", userData));
        } catch (Exception e) {
            logger.error("查询用户失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("查询失败: " + e.getMessage()));
        }
    }

    @PutMapping("/{userId}")
    public ResponseEntity<Map<String, Object>> updateUser(@PathVariable String userId, @RequestBody UserUpdateDTO userUpdateDTO) {
        logger.info("===== 更新用户信息 =====");
        logger.info("更新用户ID: {}, 更新信息: {}", userId, userUpdateDTO);
        try {
            User updatedUser = userService.updateUser(userId, userUpdateDTO);
            logger.info("更新成功: userId={}, username={}", updatedUser.getId(), updatedUser.getUsername());
            // 返回安全的用户信息
            Map<String, Object> userData = new java.util.HashMap<>();
            userData.put("id", updatedUser.getId());
            userData.put("userId", updatedUser.getUserId());
            userData.put("username", updatedUser.getUsername());
            userData.put("email", updatedUser.getEmail());
            userData.put("role", updatedUser.getRole());
            userData.put("phone", updatedUser.getPhone());
            userData.put("age", updatedUser.getAge());
            userData.put("gender", updatedUser.getGender());
            userData.put("avatar", updatedUser.getAvatar());
            userData.put("registerTime", updatedUser.getCreatedAt());
            return ResponseEntity.ok(Map.of("code", 200, "message", "更新成功", "data", userData));
        } catch (Exception e) {
            logger.error("更新用户失败: {}", e.getMessage(), e);
            return ResponseEntity.ok(errorResponse("更新失败: " + e.getMessage()));
        }
    }
}
