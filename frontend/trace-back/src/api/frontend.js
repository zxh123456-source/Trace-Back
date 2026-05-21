import { service, pythonService } from '@/utils/request'
import { fetchEventSource } from '@microsoft/fetch-event-source'

// ==================== 用户相关 API（调用Java后端）====================
export const register = (data) => {
    return service.post('/users/register', data)
}

export const login = (data) => {
    return service.post('/users/login', data)
}

export const getUserInfo = (userId) => {
    return service.get(`/users/${userId}`)
}

export const updateUserInfo = (userId, data) => {
    return service.put(`/users/${userId}`, data)
}

// ==================== 会话管理 API（调用Java后端）====================
export const getSessionList = (params) => {
    return service.get('/sessions', { params })
}

export const createSession = (data) => {
    return service.post('/sessions', data)
}

export const updateSession = (sessionId, data) => {
    return service.put(`/sessions/${sessionId}`, data)
}

export const deleteSession = (sessionId) => {
    return service.delete(`/sessions/${sessionId}`)
}

export const updateSessionMode = (sessionId, mode) => {
    return service.put(`/sessions/${sessionId}/mode`, { mode })
}

export const switchSession = (userId, sessionId) => {
    return service.post('/sessions/switch', { user_id: userId, session_id: sessionId })
}

// ==================== 消息/历史记录 API（调用Java后端）====================
export const getMessages = (params) => {
    return service.get('/messages', { params })
}

// 根据错题ID查询对话
export const getMessagesByMistake = (mistakeId) => {
    return service.get(`/messages/mistake/${mistakeId}`)
}

// ==================== 错题管理 API（调用Java后端）====================
export const getMistakes = (params) => {
    const newParams = { ...params }
    // 转换参数名：userId -> user_id
    if (newParams.userId !== undefined) {
        newParams.user_id = newParams.userId
        delete newParams.userId
    }
    return service.get('/mistakes/list', { params: newParams })
}

// 根据会话ID查询错题列表
export const getMistakesBySession = (sessionId) => {
    return service.get(`/mistakes/session/${sessionId}`)
}

export const deleteMistake = (mistakeId) => {
    return service.delete(`/mistakes/${mistakeId}`)
}

export const getMistakeStatistics = (userId) => {
    return service.get('/mistakes/statistics', { params: { user_id: userId } })
}

export const updateMistakeStatus = (id, status) => {
    return service.put(`/mistakes/${id}/status`, { status })
}

// ==================== 文件上传 API（调用Java后端）====================
export const uploadFile = (data) => {
    return service.post('/files/upload', data, {
        headers: { 'Content-Type': 'multipart/form-data' }
    })
}

// 获取文件列表（调用Java后端）
export const getFileList = (params) => {
    return service.get('/files', { params })
}

// 获取文件内容（调用Java后端）
export const getFileContent = (fileId) => {
    return service.get(`/files/${fileId}/content`)
}

// 获取文件内容（调用Python后端，用于DOCX/PDF等需要解析的文件）
export const getFileContentFromPython = (fileId) => {
    return pythonService.get(`/knowledge/file-content/${fileId}`)
}

// 删除文件（调用Java后端）
export const deleteFile = (fileId) => {
    return service.delete(`/files/${fileId}`)
}

// ==================== 知识库 API（调用Python后端，优先异步版本）====================

// 搜索知识点（异步版本）- 推荐前端使用
export const searchKnowledge = (data) => {
    return pythonService.post('/knowledge/search-async', data)
}

// 获取知识详情（异步版本）- 推荐前端使用
export const getKnowledgeInfo = (knowledgeId, userId) => {
    return pythonService.get(`/knowledge/${knowledgeId}/async`, { params: { user_id: userId } })
}

// 提交知识资料（异步版本）- 推荐前端使用
export const submitKnowledge = (data) => {
    return pythonService.post('/knowledge/submit-async', data)
}

// 删除知识
export const deleteKnowledgeApi = (knowledgeId) => {
    return pythonService.delete(`/knowledge/${knowledgeId}`)
}

// ==================== AI 对话 API（调用Python后端，异步版本作为SSE备选）====================

/**
 * 普通对话（异步版本）
 * 作为SSE流式接口的备选方案
 * @param {Object} data - 请求数据
 * @param {string} data.user_id - 用户ID
 * @param {string} data.session_id - 会话ID
 * @param {string} data.user_input - 用户输入
 */
export const normalChatAsync = (data) => {
    return pythonService.post('/chat/normal-chat-async', data)
}

/**
 * 引导对话（异步版本）
 * 作为SSE流式接口的备选方案
 * @param {Object} data - 请求数据
 * @param {string} data.user_id - 用户ID
 * @param {string} data.session_id - 会话ID
 * @param {string} data.user_input - 用户输入
 */
export const guideChatAsync = (data) => {
    return pythonService.post('/chat/guide-chat-async', data)
}

// ==================== 会话管理 API（调用Java后端）新增====================
export const getSessionCache = (sessionId) => {
    return service.get(`/sessions/${sessionId}/cache`)
}

export const saveSessionCache = (sessionId, cacheData) => {
    return service.put(`/sessions/${sessionId}/cache`, { cache: JSON.stringify(cacheData) })
}

export const clearSessionCache = (sessionId) => {
    return service.delete(`/sessions/${sessionId}/cache`)
}

export const saveMistakeFromCache = (sessionId) => {
    return service.post(`/mistakes/from-cache`, { session_id: sessionId })
}

// ==================== AI 对话 API（调用Python后端，使用SSE流式接口）====================

/**
 * 统一对话（SSE流式版本）
 * 使用fetch配合ReadableStream实现真正的流式输出
 * @param {Object} data - 请求数据
 * @param {Object} callbacks - 回调函数
 * @param {Function} callbacks.onMessage - 收到消息时的回调
 * @param {Function} callbacks.onEnd - 流式结束时的回调
 * @param {Function} callbacks.onError - 出错时的回调
 * @returns {Function} - 取消函数
 */
export const chatStream = (data, callbacks) => {
    // 使用相对路径，通过Vite代理转发到Python后端
    const url = '/api/chat/stream';
    
    // 创建AbortController用于取消请求
    const controller = new AbortController();
    const signal = controller.signal;
    
    // SSE解析状态机
    let buffer = '';
    let currentEvent = null;
    
    const parseSSE = (chunk) => {
        buffer += chunk;
        const messages = [];
        
        while (true) {
            const lineEnd = buffer.indexOf('\n');
            if (lineEnd === -1) break;
            
            const line = buffer.substring(0, lineEnd).trim();
            buffer = buffer.substring(lineEnd + 1);
            
            if (line === '') {
                // 空行表示消息结束
                if (currentEvent) {
                    messages.push(currentEvent);
                    currentEvent = null;
                }
            } else if (line.startsWith('event:')) {
                // 事件类型
                currentEvent = currentEvent || {};
                currentEvent.type = line.substring(6).trim();
            } else if (line.startsWith('data:')) {
                // 事件数据
                currentEvent = currentEvent || {};
                currentEvent.data = (currentEvent.data || '') + line.substring(5);
            }
        }
        
        return messages;
    };
    
    const processMessages = (messages) => {
        messages.forEach(msg => {
            const eventType = msg.type || 'message';
            const eventData = msg.data;
            
            try {
                if (eventType === 'end') {
                    const endData = JSON.parse(eventData);
                    callbacks?.onEnd?.(endData);
                } else if (eventType === 'error') {
                    callbacks?.onError?.(eventData);
                } else if (eventType === 'message') {
                    callbacks?.onMessage?.(eventData);
                } else if (eventType === 'status') {
                    const statusData = JSON.parse(eventData);
                    callbacks?.onStatus?.(statusData);
                }
            } catch (e) {
                console.error('解析SSE消息失败:', e);
                callbacks?.onError?.(`解析消息失败: ${e.message}`);
            }
        });
    };
    
    // 发起流式请求
    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'token': localStorage.getItem('token') || ''
        },
        body: JSON.stringify(data),
        signal: signal,
        cache: 'no-cache'
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const reader = response.body.getReader();
        const decoder = new TextDecoder('utf-8');
        
        const readStream = async () => {
            try {
                const { done, value } = await reader.read();
                
                if (done) {
                    // 处理剩余的buffer
                    const remainingMessages = parseSSE('');
                    processMessages(remainingMessages);
                    // 如果没有收到end事件，也调用onEnd
                    console.log('SSE流已关闭');
                    return;
                }
                
                const chunk = decoder.decode(value, { stream: true });
                const messages = parseSSE(chunk);
                processMessages(messages);
                
                // 继续读取
                readStream();
            } catch (e) {
                console.error('读取SSE流失败:', e);
                callbacks?.onError?.(`连接错误: ${e.message}`);
            }
        };
        
        readStream();
    })
    .catch(e => {
        console.error('SSE请求失败:', e);
        callbacks?.onError?.(`请求失败: ${e.message}`);
    });
    
    // 返回取消函数
    return () => {
        controller.abort();
    };
}

/**
 * 确认保存错题（异步版本）
 * 推荐前端使用，异步处理不阻塞UI
 * @param {Object} data - 请求数据
 * @param {string} data.user_id - 用户ID
 * @param {string} data.session_id - 会话ID
 * @param {boolean} data.confirm - 是否确认保存
 * @param {Array} data.knowledge_points - 相关知识点
 */
export const confirmSaveMistake = (data) => {
    return pythonService.post('/chat/confirm-save-async', data)
}

/**
 * 重置会话
 * 强制结束当前进行中的流程
 * @param {Object} data - 请求数据
 * @param {string} data.user_id - 用户ID
 * @param {string} data.session_id - 会话ID
 */
export const resetSession = (data) => {
    return pythonService.post('/chat/reset', data)
}

// ==================== 统计分析 API（调用Java后端）====================
export const getMyMistakeTags = (userId) => {
    return service.get('/statistics/my-mistake-tags', { params: { user_id: userId } })
}

export const getMyActivitySummary = (userId) => {
    return service.get('/statistics/my-activity-summary', { params: { user_id: userId } })
}