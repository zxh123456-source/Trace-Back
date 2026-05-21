package com.traceback.dto;

import lombok.Data;

@Data
public class UserUpdateDTO {
    private String username;
    private String email;
    private String phone;
    private Integer age;
    private String gender;
    private String avatar;
}
