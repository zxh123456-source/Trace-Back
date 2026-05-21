package com.traceback.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.traceback.entity.Conversation;
import com.traceback.mapper.ConversationMapper;
import com.traceback.service.MessageService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Service
public class MessageServiceImpl implements MessageService {

    @Autowired
    private ConversationMapper conversationMapper;

    @Override
    public Conversation save(Conversation conversation) {
        conversation.setConversationId(UUID.randomUUID().toString());
        conversationMapper.insert(conversation);
        return conversation;
    }

    @Override
    public void saveBatch(String userId, String sessionId, List<Map<String, String>> messages) {
        for (Map<String, String> msg : messages) {
            Conversation conversation = new Conversation();
            conversation.setConversationId(UUID.randomUUID().toString());
            conversation.setUserId(userId);
            conversation.setSessionId(sessionId);
            conversation.setMessage(msg.get("content"));
            conversation.setSender(msg.get("role"));
            conversationMapper.insert(conversation);
        }
    }

    @Override
    public Map<String, Object> list(String sessionId, int page, int pageSize) {
        Page<Conversation> conversationPage = new Page<>(page, pageSize);
        conversationMapper.selectPage(conversationPage, new LambdaQueryWrapper<Conversation>().eq(Conversation::getSessionId, sessionId).orderByAsc(Conversation::getCreatedAt));
        Map<String, Object> result = new HashMap<>();
        result.put("total", conversationPage.getTotal());
        result.put("page", page);
        result.put("page_size", pageSize);
        result.put("messages", conversationPage.getRecords());
        return result;
    }

    @Override
    public List<Conversation> listByMistakeId(String mistakeId) {
        return conversationMapper.selectList(
            new LambdaQueryWrapper<Conversation>()
                .eq(Conversation::getMistakeId, mistakeId)
                .orderByAsc(Conversation::getCreatedAt)
        );
    }
}
