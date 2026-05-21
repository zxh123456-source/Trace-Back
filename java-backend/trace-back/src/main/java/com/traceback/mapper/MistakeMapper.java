package com.traceback.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.traceback.entity.Mistake;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface MistakeMapper extends BaseMapper<Mistake> {
}
