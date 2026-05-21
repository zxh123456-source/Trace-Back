package com.traceback.service;

import com.traceback.dto.LoginDTO;
import com.traceback.dto.RegisterDTO;
import com.traceback.dto.UserUpdateDTO;
import com.traceback.entity.User;
import java.util.Map;

public interface UserService {
    User register(RegisterDTO registerDTO);
    Map<String, Object> login(LoginDTO loginDTO);
    User findById(String userId);
    User updateUser(String userId, UserUpdateDTO userUpdateDTO);
}
