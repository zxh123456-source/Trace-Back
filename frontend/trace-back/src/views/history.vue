<template>
    <div class="history-container">
        <!-- 页面头部 -->
        <div class="page-header">
            <h1>历史记录</h1>
            <p>查看您的学习历史和错题对话记录</p>
        </div>

        <!-- 主体区域 -->
        <div class="main-content">
            <!-- 左侧会话列表 -->
            <div class="session-sidebar">
                <div class="sidebar-header">
                    <span>会话列表</span>
                    <span class="count">{{ sessions.length }}</span>
                </div>
                <div class="session-list">
                    <div 
                        v-for="session in sessions" 
                        :key="session.sessionId"
                        class="session-item"
                        :class="{ active: selectedSession?.sessionId === session.sessionId }"
                    >
                        <div class="session-info" @click="selectSession(session)">
                            <el-icon><Message /></el-icon>
                            <div class="session-detail">
                                <span class="session-title">{{ session.title }}</span>
                                <span class="session-time">{{ formatDate(session.createdAt) }}</span>
                            </div>
                        </div>
                        <div class="session-actions">
                            <span class="mistake-count">{{ session.mistakeCount }} 道错题</span>
                            <el-button 
                                @click.stop="deleteSessionRecord(session)" 
                                text type="danger" 
                                size="small"
                                title="删除会话"
                            >
                                <el-icon><Delete /></el-icon>
                            </el-button>
                        </div>
                    </div>
                </div>
                <div v-if="sessions.length === 0" class="empty-session">
                    <el-icon><Folder /></el-icon>
                    <p>暂无会话记录</p>
                </div>
            </div>

            <!-- 中间错题列表 -->
            <div class="mistake-panel">
                <div class="panel-header">
                    <span>错题列表</span>
                    <span v-if="selectedSession" class="session-name">{{ selectedSession.title }}</span>
                </div>
                <div v-if="selectedSession" class="mistake-list">
                    <div 
                        v-for="mistake in selectedSession.mistakes" 
                        :key="mistake.mistakeId"
                        class="mistake-item"
                        :class="{ active: selectedMistake?.mistakeId === mistake.mistakeId }"
                        @click="selectMistake(mistake)"
                    >
                        <div class="mistake-header">
                            <span class="mistake-title">{{ mistake.title }}</span>
                            <el-tag type="info">{{ mistake.status }}</el-tag>
                        </div>
                        <p class="mistake-preview">{{ mistake.content.slice(0, 50) }}...</p>
                        <div class="mistake-meta">
                            <span>{{ formatDate(mistake.createdAt) }}</span>
                            <span>{{ mistake.messageCount }} 条消息</span>
                        </div>
                    </div>
                </div>
                <div v-else class="empty-panel">
                    <el-icon><Calendar /></el-icon>
                    <p>请选择一个会话</p>
                </div>
                <div v-if="selectedSession && selectedSession.mistakes.length === 0" class="empty-panel">
                    <el-icon><Check /></el-icon>
                    <p>该会话暂无错题记录</p>
                </div>
            </div>

            <!-- 右侧对话详情 -->
            <div class="chat-panel">
                <div class="panel-header">
                    <span>对话详情</span>
                    <div class="actions">
                        <el-button 
                            v-if="selectedMistake" 
                            @click="deleteMistakeRecord" 
                            text type="danger"
                        >
                            <el-icon><Delete /></el-icon>
                            删除记录
                        </el-button>
                    </div>
                </div>
                <div v-if="selectedMistake" class="chat-content">
                    <div class="chat-messages">
                        <div 
                            v-for="(message, index) in selectedMistake.messages" 
                            :key="index"
                            class="message-item"
                            :class="{ 'is-user': message.sender === 'user' }"
                        >
                            <div class="message-avatar">
                                <el-icon v-if="message.sender === 'user'"><User /></el-icon>
                                <el-icon v-else><ChatLineSquare /></el-icon>
                            </div>
                            <div class="message-content">
                                <div class="message-sender">{{ message.sender === 'user' ? '我' : 'TraceBack AI' }}</div>
                                <div class="message-text">{{ message.message }}</div>
                                <div class="message-time">{{ formatTime(message.createdAt) }}</div>
                            </div>
                        </div>
                    </div>
                </div>
                <div v-else class="empty-chat">
                    <el-icon><Document /></el-icon>
                    <p>请选择一道错题查看对话详情</p>
                    <p class="hint">已完成引导且确认保存的错题才会生成历史记录</p>
                </div>
            </div>
        </div>

        <!-- 删除错题确认弹窗 -->
        <el-dialog 
            v-model="showDeleteConfirm" 
            title="确认删除" 
            width="400px"
        >
            <p>确定要删除这条错题记录吗？</p>
            <p class="warning-text">删除后将无法恢复。</p>
            <template #footer>
                <el-button @click="showDeleteConfirm = false">取消</el-button>
                <el-button @click="confirmDelete" type="danger">确认删除</el-button>
            </template>
        </el-dialog>

        <!-- 删除会话确认弹窗 -->
        <el-dialog 
            v-model="showDeleteSessionConfirm" 
            title="确认删除会话" 
            width="400px"
        >
            <p>确定要删除这个会话及其所有相关的错题记录吗？</p>
            <p class="warning-text">删除后将无法恢复，此操作将删除该会话下的所有错题和消息记录。</p>
            <template #footer>
                <el-button @click="showDeleteSessionConfirm = false">取消</el-button>
                <el-button @click="confirmDeleteSession" type="danger">确认删除</el-button>
            </template>
        </el-dialog>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { 
    Message, 
    Folder, 
    Calendar, 
    Check, 
    Delete,
    User,
    ChatLineSquare,
    Document
} from '@element-plus/icons-vue'
import { getSessionList, getMessages, getMessagesByMistake, getMistakesBySession, deleteMistake, deleteSession } from '@/api/frontend'
import { ElMessage } from 'element-plus'

// 会话列表
const sessions = ref([])
const selectedSession = ref(null)

// 错题列表
const selectedMistake = ref(null)

// 删除确认弹窗
const showDeleteConfirm = ref(false)

// 删除会话确认弹窗
const showDeleteSessionConfirm = ref(false)
const sessionToDelete = ref(null)

// 加载会话列表
const loadSessions = () => {
    const userId = localStorage.getItem('userId') || 'user_001'
    getSessionList({ user_id: userId, page: 1, page_size: 100 }).then(res => {
        // 响应拦截器已提取data，res直接是data内容
        const data = res || {}
        const sessionList = data.records || []
        sessions.value = sessionList.map(session => ({
            sessionId: session.sessionId || session.id,
            title: session.title || '未命名会话',
            createdAt: session.createdAt || session.created_at || new Date().toISOString(),
            mistakeCount: 0,
            mistakes: []
        }))
    }).catch(error => {
        console.error('获取会话列表失败:', error)
        sessions.value = []
        ElMessage.error('获取会话列表失败，请稍后重试')
    })
}

// 选择会话
const selectSession = async (session) => {
    selectedSession.value = session
    selectedMistake.value = null
    
    // 加载该会话的错题列表
    try {
        const res = await getMistakesBySession(session.sessionId)
        // 响应拦截器已提取data，res直接是data内容（数组）
        const mistakes = Array.isArray(res) ? res : []
        session.mistakes = mistakes.map(mistake => ({
            mistakeId: mistake.mistakeId || mistake.id,
            id: mistake.id,
            title: mistake.title || '未命名错题',
            content: mistake.content || '',
            status: mistake.status || 'pending_review',
            createdAt: mistake.createdAt || mistake.created_at || new Date().toISOString(),
            messageCount: 0,
            messages: []
        }))
        session.mistakeCount = session.mistakes.length
    } catch (error) {
        console.error('获取错题列表失败:', error)
        session.mistakes = []
        session.mistakeCount = 0
        ElMessage.error('获取错题列表失败')
    }
}

// 选择错题
const selectMistake = async (mistake) => {
    selectedMistake.value = mistake
    
    // 加载该错题的对话记录
    try {
        const res = await getMessagesByMistake(mistake.mistakeId)
        // 响应拦截器已提取data，res直接是data内容（数组）
        const messages = Array.isArray(res) ? res : []
        
        if (messages.length > 0) {
            mistake.messages = messages.map(msg => ({
                message: msg.message,
                sender: msg.sender || 'user',
                createdAt: msg.createdAt || msg.created_at || new Date().toISOString()
            }))
            mistake.messageCount = mistake.messages.length
        } else {
            // 如果根据mistakeId没查到，尝试根据sessionId查询会话消息
            if (selectedSession.value) {
                const sessionRes = await getMessages({ session_id: selectedSession.value.sessionId })
                // getMessages返回的是包含messages的对象（响应拦截器已提取data）
                const data = sessionRes || {}
                const sessionMessages = data.messages && Array.isArray(data.messages) ? data.messages : []
                if (sessionMessages.length > 0) {
                    mistake.messages = sessionMessages.map(msg => ({
                        message: msg.message,
                        sender: msg.sender || 'user',
                        createdAt: msg.createdAt || msg.created_at || new Date().toISOString()
                    }))
                    mistake.messageCount = mistake.messages.length
                } else {
                    mistake.messages = []
                    mistake.messageCount = 0
                }
            } else {
                mistake.messages = []
                mistake.messageCount = 0
            }
        }
    } catch (error) {
        console.error('获取对话记录失败:', error)
        // 尝试根据sessionId查询会话消息
        if (selectedSession.value) {
            try {
                const sessionRes = await getMessages({ session_id: selectedSession.value.sessionId })
                const data = sessionRes || {}
                const sessionMessages = data.messages && Array.isArray(data.messages) ? data.messages : []
                if (sessionMessages.length > 0) {
                    mistake.messages = sessionMessages.map(msg => ({
                        message: msg.message,
                        sender: msg.sender || 'user',
                        createdAt: msg.createdAt || msg.created_at || new Date().toISOString()
                    }))
                    mistake.messageCount = mistake.messages.length
                }
            } catch (e) {
                console.error('获取会话消息失败:', e)
            }
        }
    }
}

// 删除错题记录
const deleteMistakeRecord = () => {
    showDeleteConfirm.value = true
}

// 删除会话记录
const deleteSessionRecord = (session) => {
    sessionToDelete.value = session
    showDeleteSessionConfirm.value = true
}

// 确认删除错题
const confirmDelete = async () => {
    if (selectedMistake.value) {
        try {
            await deleteMistake(selectedMistake.value.id)
            // DELETE请求成功时响应拦截器会直接返回或抛出异常
            // 从本地数据中删除
            const sessionIndex = sessions.value.findIndex(
                s => s.sessionId === selectedSession.value?.sessionId
            )
            if (sessionIndex !== -1) {
                const mistakeIndex = sessions.value[sessionIndex].mistakes.findIndex(
                    m => m.mistakeId === selectedMistake.value?.mistakeId
                )
                if (mistakeIndex !== -1) {
                    sessions.value[sessionIndex].mistakes.splice(mistakeIndex, 1)
                    sessions.value[sessionIndex].mistakeCount = sessions.value[sessionIndex].mistakes.length
                }
            }
            
            selectedMistake.value = null
            showDeleteConfirm.value = false
            ElMessage.success('删除成功')
        } catch (error) {
            console.error('删除错题失败:', error)
            ElMessage.error('删除失败，请稍后重试')
        }
    }
}

// 确认删除会话
const confirmDeleteSession = async () => {
    if (sessionToDelete.value) {
        try {
            await deleteSession(sessionToDelete.value.sessionId)
            // DELETE请求成功时响应拦截器会直接返回或抛出异常
            // 从本地数据中删除
            const sessionIndex = sessions.value.findIndex(
                s => s.sessionId === sessionToDelete.value?.sessionId
            )
            if (sessionIndex !== -1) {
                sessions.value.splice(sessionIndex, 1)
            }
            
            // 如果删除的是当前选中的会话，清空选中状态
            if (selectedSession.value?.sessionId === sessionToDelete.value?.sessionId) {
                selectedSession.value = null
                selectedMistake.value = null
            }
            
            sessionToDelete.value = null
            showDeleteSessionConfirm.value = false
            ElMessage.success('会话删除成功')
        } catch (error) {
            console.error('删除会话失败:', error)
            ElMessage.error('删除失败，请稍后重试')
        }
    }
}

// 格式化日期
const formatDate = (dateStr) => {
    if (!dateStr) return ''
    const date = new Date(dateStr)
    const now = new Date()
    const diff = now.getTime() - date.getTime()
    const days = Math.floor(diff / (1000 * 60 * 60 * 24))
    
    if (days === 0) return '今天'
    if (days === 1) return '昨天'
    if (days < 7) return `${days}天前`
    
    return date.toLocaleDateString('zh-CN', {
        month: '2-digit',
        day: '2-digit'
    })
}

// 格式化时间
const formatTime = (dateStr) => {
    if (!dateStr) return ''
    const date = new Date(dateStr)
    return date.toLocaleTimeString('zh-CN', {
        hour: '2-digit',
        minute: '2-digit'
    })
}

// 初始化
onMounted(() => {
    loadSessions()
})
</script>

<style lang="scss" scoped>
.history-container {
    padding: 32px;
    min-height: 100vh;
    width: 100%;
    background: linear-gradient(135deg, #fafbfc 0%, #f7f9fc 50%, #f2f6fa 100%);
    box-sizing: border-box;

    .page-header {
        margin-bottom: 24px;
        padding: 24px 32px;
        background: linear-gradient(135deg, #f59e0b 0%, #ef4444 50%, #f97316 100%);
        border-radius: 16px;
        box-shadow: 0 8px 32px rgba(245, 158, 11, 0.3);
        position: relative;
        overflow: hidden;

        &::before {
            content: '';
            position: absolute;
            top: -50%;
            right: -20%;
            width: 200px;
            height: 200px;
            background: radial-gradient(circle, rgba(255, 255, 255, 0.15) 0%, transparent 70%);
            border-radius: 50%;
        }

        &::after {
            content: '';
            position: absolute;
            bottom: -30%;
            left: -10%;
            width: 150px;
            height: 150px;
            background: radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, transparent 70%);
            border-radius: 50%;
        }

        h1 {
            font-size: 32px;
            font-weight: 800;
            color: #ffffff;
            margin: 0 0 8px 0;
            text-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
            position: relative;
            z-index: 1;
            letter-spacing: 1px;
        }

        p {
            font-size: 15px;
            color: rgba(255, 255, 255, 0.9);
            margin: 0;
            position: relative;
            z-index: 1;
            font-weight: 400;
        }
    }

    .main-content {
        display: flex;
        gap: 20px;
        height: calc(100vh - 180px);
    }

    .session-sidebar {
        width: 280px;
        background: white;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }

    .sidebar-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px 20px;
        border-bottom: 1px solid #e5e7eb;
        font-size: 14px;
        font-weight: 600;
        color: #374151;

        .count {
            font-size: 12px;
            font-weight: normal;
            color: #6b7280;
            background: #f3f4f6;
            padding: 2px 8px;
            border-radius: 10px;
        }
    }

    .session-list {
        flex: 1;
        overflow-y: auto;
        padding: 8px;
    }

    .session-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 16px;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.2s ease;

        &:hover {
            background: #f3f4f6;
        }

        &.active {
            background: #dbeafe;
        }
    }

    .session-info {
        display: flex;
        align-items: center;
        gap: 12px;
        flex: 1;
        overflow: hidden;
    }

    :deep(.session-info .el-icon) {
        font-size: 20px;
        color: #6b7280;
        flex-shrink: 0;
    }

    .session-detail {
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }

    .session-title {
        font-size: 14px;
        font-weight: 500;
        color: #1f2937;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    .session-time {
        font-size: 12px;
        color: #9ca3af;
        margin-top: 2px;
    }

    .mistake-count {
        font-size: 12px;
        color: #6b7280;
        background: #f3f4f6;
        padding: 4px 8px;
        border-radius: 10px;
        margin-left: 8px;
    }

    .empty-session {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 40px 20px;
        color: #9ca3af;

        :deep(.el-icon) {
            font-size: 48px;
            margin-bottom: 12px;
        }

        p {
            margin: 0;
            font-size: 14px;
        }
    }

    .mistake-panel {
        width: 350px;
        background: white;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }

    .panel-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px 20px;
        border-bottom: 1px solid #e5e7eb;
        font-size: 14px;
        font-weight: 600;
        color: #374151;

        .session-name {
            font-size: 12px;
            font-weight: normal;
            color: #6b7280;
            background: #f3f4f6;
            padding: 2px 8px;
            border-radius: 4px;
        }
    }

    .mistake-list {
        flex: 1;
        overflow-y: auto;
        padding: 8px;
    }

    .mistake-item {
        padding: 12px;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.2s ease;
        border: 1px solid transparent;

        &:hover {
            background: #f9fafb;
        }

        &.active {
            background: #f0f9ff;
            border-color: #7dd3fc;
        }
    }

    .mistake-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
    }

    .mistake-title {
        font-size: 14px;
        font-weight: 600;
        color: #1f2937;
        flex: 1;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        margin-right: 8px;
    }

    .mistake-preview {
        margin: 0 0 8px 0;
        font-size: 12px;
        color: #6b7280;
        line-height: 1.4;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }

    .mistake-meta {
        display: flex;
        gap: 12px;
        font-size: 11px;
        color: #9ca3af;
    }

    .empty-panel {
        flex: 1;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 40px 20px;
        color: #9ca3af;

        :deep(.el-icon) {
            font-size: 48px;
            margin-bottom: 12px;
        }

        p {
            margin: 0;
            font-size: 14px;
        }
    }

    .chat-panel {
        flex: 1;
        background: white;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }

    .chat-panel .panel-header {
        justify-content: space-between;

        .actions {
            display: flex;
            gap: 8px;
        }
    }

    .chat-content {
        flex: 1;
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }

    .chat-messages {
        flex: 1;
        overflow-y: auto;
        padding: 20px;
        display: flex;
        flex-direction: column;
        gap: 16px;
    }

    .message-item {
        display: flex;
        gap: 12px;

        &.is-user {
            flex-direction: row-reverse;

            .message-content {
                align-items: flex-end;
            }

            .message-text {
                background: #3b82f6;
                color: white;
                border-radius: 12px 12px 0 12px;
            }
        }
    }

    .message-avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: #f3f4f6;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;

        :deep(.el-icon) {
            font-size: 20px;
            color: #6b7280;
        }
    }

    .message-content {
        display: flex;
        flex-direction: column;
        max-width: 70%;
    }

    .message-sender {
        font-size: 12px;
        color: #6b7280;
        margin-bottom: 4px;
    }

    .message-text {
        background: #f3f4f6;
        padding: 12px 16px;
        border-radius: 12px 12px 12px 0;
        font-size: 14px;
        color: #374151;
        line-height: 1.5;
        word-break: break-word;
    }

    .message-time {
        font-size: 11px;
        color: #9ca3af;
        margin-top: 4px;
    }

    .empty-chat {
        flex: 1;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 40px 20px;
        color: #9ca3af;

        :deep(.el-icon) {
            font-size: 64px;
            margin-bottom: 16px;
        }

        p {
            margin: 0 0 8px 0;
            font-size: 16px;
        }

        .hint {
            font-size: 14px !important;
            color: #d1d5db !important;
        }
    }

    .warning-text {
        color: #ef4444;
        font-size: 12px;
        margin-top: 8px !important;
    }
}
</style>