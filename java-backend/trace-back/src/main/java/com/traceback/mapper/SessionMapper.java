package com.traceback.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.traceback.entity.Session;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;
import java.time.LocalDateTime;

@Mapper
public interface SessionMapper extends BaseMapper<Session> {
    @Select("SELECT COUNT(DISTINCT user_id) FROM sessions WHERE created_at >= #{since}")
    long countActiveSessionsSince(LocalDateTime since);
}
