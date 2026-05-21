package com.traceback.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.traceback.dto.LoginDTO;
import com.traceback.dto.RegisterDTO;
import com.traceback.dto.UserUpdateDTO;
import com.traceback.entity.User;
import com.traceback.mapper.UserMapper;
import com.traceback.service.UserService;
import org.apache.commons.lang3.StringUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@Service
public class UserServiceImpl implements UserService {

    @Autowired
    private UserMapper userMapper;

    @Autowired
    private PasswordEncoder passwordEncoder;

    @Override
    public User register(RegisterDTO registerDTO) {
        User user = new User();
        user.setUserId(UUID.randomUUID().toString());
        user.setUsername(registerDTO.getUsername());
        user.setEmail(registerDTO.getEmail());
        user.setPassword(passwordEncoder.encode(registerDTO.getPassword()));
        user.setRole("user");
        userMapper.insert(user);
        return user;
    }

    @Override
    public Map<String, Object> login(LoginDTO loginDTO) {
        User user = userMapper.selectOne(new LambdaQueryWrapper<User>().eq(User::getEmail, loginDTO.getEmail()));
        if (user != null && passwordEncoder.matches(loginDTO.getPassword(), user.getPassword())) {
            Map<String, Object> data = new HashMap<>();
            data.put("user_id", user.getUserId());
            data.put("username", user.getUsername());
            data.put("token", "fake-jwt-token-" + UUID.randomUUID().toString());
            data.put("token_expires_in", 3600);
            return data;
        }
        throw new RuntimeException("登录失败");
    }

    @Override
    public User findById(String userId) {
        return userMapper.selectOne(new LambdaQueryWrapper<User>().eq(User::getUserId, userId));
    }

    @Override
    public User updateUser(String userId, UserUpdateDTO userUpdateDTO) {
        User user = findById(userId);
        if (user == null) {
            throw new RuntimeException("用户不存在");
        }

        if (StringUtils.isNotBlank(userUpdateDTO.getUsername())) {
            user.setUsername(userUpdateDTO.getUsername());
        }
        if (StringUtils.isNotBlank(userUpdateDTO.getEmail())) {
            user.setEmail(userUpdateDTO.getEmail());
        }
        if (userUpdateDTO.getPhone() != null) {
            user.setPhone(userUpdateDTO.getPhone());
        }
        if (userUpdateDTO.getAge() != null) {
            user.setAge(userUpdateDTO.getAge());
        }
        if (userUpdateDTO.getGender() != null) {
            user.setGender(userUpdateDTO.getGender());
        }
        if (userUpdateDTO.getAvatar() != null) {
            user.setAvatar(userUpdateDTO.getAvatar());
        }

        userMapper.updateById(user);
        return user;
    }
}
