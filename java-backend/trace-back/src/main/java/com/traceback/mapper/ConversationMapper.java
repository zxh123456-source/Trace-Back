package com.traceback.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.traceback.entity.Conversation;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface ConversationMapper extends BaseMapper<Conversation> {
}
