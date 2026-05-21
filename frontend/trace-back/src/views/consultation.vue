<template>
    <div class="consultation-container">
       <div class="sidebar">
             <!--AI助手信息-->
             <div class="ai-assistant-info">
                <div class="breathing-circle">
                    <el-image  :src="iconUrl" alt="AI助手" style="width: 25px; height: 25px;" />
                </div>
                    <h3 class="assistant-name">TraceBack AI助手</h3>
                    <div class="online-status">
                    <div class="status-dot"></div>
                        溯源服务中 
                    </div>
             </div>
            <!--导航菜单-->
            <div class="nav-menu">
                <div class="nav-title">导航菜单</div>
                <div class="nav-items">
                    <div @click="navigateTo('/consultation')" class="nav-item" :class="{active: currentRoute === '/consultation'}">
                        <el-icon><Message /></el-icon>
                        <span>AI助手</span>
                    </div>
                    <div @click="navigateTo('/wrong-questions')" class="nav-item" :class="{active: currentRoute === '/wrong-questions'}">
                        <el-icon><Document /></el-icon>
                        <span>错题管理</span>
                    </div>
                    <div @click="navigateTo('/knowledge-base')" class="nav-item" :class="{active: currentRoute === '/knowledge-base'}">
                        <el-icon><Folder /></el-icon>
                        <span>私人知识库</span>
                    </div>
                    <div @click="navigateTo('/history')" class="nav-item" :class="{active: currentRoute === '/history'}">
                        <el-icon><Clock /></el-icon>
                        <span>历史记录</span>
                    </div>
                    <div @click="navigateTo('/profile')" class="nav-item" :class="{active: currentRoute === '/profile'}">
                        <el-icon><User /></el-icon>
                        <span>个人中心</span>
                    </div>
                </div>
            </div>
            <!--会话列表-->
            <div class="session-history">
                <div class="section-header">
                    <el-icon class="section-icon"><List /></el-icon>
                    <span class="section-title">会话列表</span>
                </div>
                <div class="session-list">
                    <div v-for="session in sessionList" :key="session.id"  @click="handleSessionCLick(session)" class="session-item">
                        <div class="session-info">
                            <div class="session-title">
                                <span>{{session.sessionTitle}}</span>
                                <div class="session-meta">
                                    <span class="session-time">{{session.startedAt}}</span>
                                </div>
                                <div class="session-preview">
                                    {{ session.lastMessageContent || session.lastMessage || '暂无对话' }}
                                </div>
                                <div class="session-stats">
                                <span>
                                    <el-icon>
                                            <Document />
                                    </el-icon>
                                    {{session.messageCount ||0}}
                                </span>
                                <span>
                                    <el-icon>
                                            <Clock />
                                    </el-icon>
                                    {{session.durationMinutes ||0}}
                                </span>
                            </div>
                            </div>
                            <div class="session-actions">
                                <el-button text type="danger" size="mini" @click="handleDeleteSession(session.id)">
                                    <el-icon>
                                        <Delete />
                                    </el-icon>
                                </el-button>
                            </div>
                    </div>
                </div>
            </div>
            </div>
        </div >
         <!--主要对话-->
         <div class="chat-main">
            <div class="chat-header">
                <div class="header-left">
                    <div class="chat-avatar">
                        <el-image  :src="iconUrl1"  style="width: 30px; height: 30px;" />
                    </div>
                    <div class="chat-info">
                        <h2>AI助手</h2>
                        <p>您的AI</p>
                    </div>
                    <!-- 模式标签 -->
                    <div :class="getModeClass()" class="mode-badge">
                        <span class="mode-indicator"></span>
                        <span class="mode-text">{{ getModeName() }}</span>
                    </div>
                </div>
                <div class="header-right">
                    <!-- 模式切换按钮（会话结束时显示） -->
                    <el-button 
                        v-if="sessionEnded" 
                        @click="openConfirmModal"
                        class="switch-mode-btn"
                        :icon="RefreshIcon"
                    >
                        切换模式
                    </el-button>
                    <el-button circle @click="createNewFrontendSession" title="新建会话">
                        <el-icon>
                            <Plus />
                        </el-icon>
                    </el-button>
                    <!-- 学习状态展示（仅引导模式显示） -->
                    <div v-if="currentMode === 'guide'" class="status-indicator">
                        <div class="status-badge" :class="learningStatus || 'empty'">
                            {{ getStatusText(learningStatus) }}
                        </div>
                        <div class="status-log-toggle" @click="showStatusLogs = !showStatusLogs" title="查看状态日志">
                            <el-icon><List /></el-icon>
                            <span v-if="learningStatusLogs.length > 0">({{ learningStatusLogs.length }})</span>
                        </div>
                        <!-- 日志列表弹窗 -->
                        <div class="status-log-dropdown" v-if="showStatusLogs">
                            <div class="log-header">学习状态日志</div>
                            <div class="log-list">
                                <div v-for="log in learningStatusLogs" :key="log.id" class="log-item">
                                    <span class="log-time">{{ log.timestamp }}</span>
                                    <span class="log-status" :class="log.status || 'empty'">{{ log.statusText }}</span>
                                    <span class="log-action">{{ log.action }}</span>
                                    <span class="log-detail">{{ log.detail }}</span>
                                </div>
                                <div v-if="learningStatusLogs.length === 0" class="log-empty">
                                    暂无日志记录
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <!--对话内容-->
            <div class="chat-messages">
                <div class="message-item ai-message" v-if="messages.length===0">
                    <div class="message-avatar">
                        <el-image  :src="iconUrl"  style="width: 18px; height: 18px" />
                    </div>
                    <div class="message-content">
                        <div class="message-bubble">
                             <p>欢迎来到苏格拉底式引导学习系统！我将通过提问与对话，引导您深入思考、自我反思，帮助您在错误溯源与知识巩固中获得成长。让我们开始探索吧！</p>
                        </div>
                        <div class="message-time">
                            刚刚
                        </div>  
                    </div>
                </div>
                <!--消息列表-->
                <div  v-for="(msg, index) in messages" :key="msg.id" class="message-item" :class="msg.senderType===1?'user-message':'ai-message'">
                    <div class="message-avatar">
                            <el-image v-if="msg.senderType===1" :src="iconUrl2" style="width: 18px; height: 18px"></el-image>
                            <el-image v-if="msg.senderType===2" :src="iconUrl" style="width: 18px; height: 18px"></el-image>
                    </div>
                    <div class="message-content">
                        <div class="message-bubble"> 

                            <!--ai思考中-->
                            <div v-if="msg.senderType===2 && isAiTyping && !msg.content" class="typing-indicator">
                                <div class="typing-dot"></div>
                                <div class="typing-dot"></div>
                                <div class="typing-dot"></div>
                            </div>
                        
                        <!--ai错误提示-->
                            <div v-else-if="msg.isError" class="error-message">
                                 <p>{{msg.content}}</p>
                            </div>
                        <!---ai正常回复-->
                            <MarkdownRenderer v-else-if="msg.senderType ===2 && !msg.isError" :content="msg.content" :is-ai-message="true" />
                           <p v-else-if="msg.content" v-html="formatMessageContent(msg.content)"> </p>
                            </div>
                            <div class="message-time">
                                {{msg.senderType===2 && isAiTyping?'正在输入...':msg.createdAt}}
                            </div>
                            
                            <!-- AI消息下方的操作按钮（仅在最后一条消息显示，且仅在引导学习模式下） -->
                            <div v-if="msg.senderType === 2 && !msg.isError && !isAiTyping && index === messages.length - 1 && currentMode === 'guide'" class="message-actions">
                                <!-- guiding状态：显示完成学习和放弃学习按钮 -->
                                <template v-if="learningStatus === 'guiding'">
                                    <el-button 
                                        type="primary" 
                                        @click="handleCompleteLearning"
                                        :loading="buttonLoading"
                                        class="action-btn primary-btn"
                                    >
                                        完成学习
                                    </el-button>
                                    <el-button 
                                        @click="handleAbandonLearning"
                                        :loading="buttonLoading"
                                        class="action-btn secondary-btn"
                                    >
                                        放弃学习
                                    </el-button>
                                </template>
                                
                                <!-- summarizing状态：显示确认保存和取消保存按钮 -->
                                <template v-else-if="learningStatus === 'summarizing'">
                                    <el-button 
                                        type="primary" 
                                        @click="handleConfirmSave"
                                        :loading="buttonLoading"
                                        class="action-btn primary-btn"
                                    >
                                        确认保存
                                    </el-button>
                                    <el-button 
                                        @click="handleCancelSave"
                                        :loading="buttonLoading"
                                        class="action-btn secondary-btn"
                                    >
                                        取消保存
                                    </el-button>
                                </template>
                                
                                <!-- abandoned/saved/空状态：不显示任何按钮（用户通过加号新建会话） -->
                                <template v-else-if="learningStatus === 'abandoned' || learningStatus === 'saved' || !learningStatus">
                                    <!-- 不显示按钮，用户通过右上角加号新建会话 -->
                                </template>
                            </div>
                    </div>
                </div>
        
            </div>
                <!--消息输入区域-->
                <div class="chat-input">
                    <div class="input-container">
                        <el-input 
                        v-model="userMessage" 
                        placeholder="请输入您的问题" 
                        type="textarea"
                        :rows="3"
                        :disabled="isAiTyping"
                        clearable 
                        @keydown="handleKeydown"
                        class="message-input"
                        maxlength="500"
                        />
                        <div class="input-footer">
                        <span>按Enter发送</span>    
                        <span>{{ userMessage.length}}/500</span>    
                        </div>
                    </div>
                    <el-button :disabled="!userMessage.trim()||userMessage.length>500 " type="primary" class="send-btn" @click="sendMessage">
                        <el-icon>
                            <Promotion />
                        </el-icon>
                    </el-button>
                </div> 
         </div>
     </div>
    
    <!-- 模式切换确认弹窗 - 使用 Element Plus Dialog -->
    <el-dialog 
        v-model="showConfirmModal" 
        title="切换模式" 
        width="420px" 
        :close-on-click-modal="false"
        :close-on-press-escape="false"
        :show-close="false"
        class="switch-mode-dialog"
    >
        <div class="dialog-content">
            <div class="dialog-icon confirm-icon">
                <el-icon :size="48"><Refresh /></el-icon>
            </div>
            <p>确定要切换到<span class="highlight-text">{{ currentMode === 'learning' ? '普通问答' : '引导学习' }}</span>模式吗？</p>
            <p class="dialog-hint">当前学习进度已保存，切换后可以{{ currentMode === 'learning' ? '自由提问' : '继续学习' }}。</p>
        </div>
        <template #footer>
            <el-button @click="closeConfirmModal" class="cancel-btn">取消</el-button>
            <el-button type="primary" @click="confirmSwitchMode" class="confirm-btn">确认切换</el-button>
        </template>
    </el-dialog>

    <!-- 拒绝切换弹窗 - 使用 Element Plus Dialog -->
    <el-dialog 
        v-model="showRejectModal" 
        title="无法切换模式" 
        width="420px" 
        :close-on-click-modal="false"
        :close-on-press-escape="false"
        :show-close="false"
        class="reject-dialog"
    >
        <div class="dialog-content">
            <div class="dialog-icon reject-icon">
                <el-icon :size="48"><Warning /></el-icon>
            </div>
            <p class="reject-reason">{{ rejectReason }}</p>
            <div class="reject-suggestion">
                <ul>
                    <li v-if="isAiTyping">等待AI助手回复完成</li>
                    <li v-if="learningStatus === 'guiding'">完成或放弃当前学习</li>
                    <li v-if="learningStatus === 'summarizing'">确认保存或取消保存错题</li>
                </ul>
            </div>
        </div>
        <template #footer>
            <el-button type="primary" @click="closeRejectModal" class="confirm-btn">知道了</el-button>
        </template>
    </el-dialog>

</template>
<script setup>
import {ref,onMounted, computed} from 'vue'
import { Document, Delete, Message, Refresh as RefreshIcon, Clock, Folder, User, List, Plus, Warning } from '@element-plus/icons-vue'
import { useRouter, useRoute } from 'vue-router'
import { createSession, updateSession, getSessionList, deleteSession, updateSessionMode, getMessages, chatStream, getSessionCache, saveSessionCache, clearSessionCache, saveMistakeFromCache, switchSession as switchSessionApi } from '@/api/frontend'
import { ElMessage } from 'element-plus'
import MarkdownRenderer from '@/components/MarkdownRenderer.vue'
import { fetchEventSource } from '@microsoft/fetch-event-source'

const iconUrl = new URL('@/assets/images/robot-fill.png', import.meta.url).href
const iconUrl1 = new URL('@/assets/images/like.png', import.meta.url).href
const iconUrl2 = new URL('@/assets/images/users.png', import.meta.url).href

const router = useRouter?.()
const route = useRoute?.()

const currentRoute = computed(() => route?.path || '')

const navigateTo = (path) => {
    router?.push(path)
}

//当前会话对象
const currentSession=ref(null)
const sessionList=ref([])
//定义对话消息
const messages = ref([])
//定义用户输入消息
const userMessage=ref('')
//定义AI是否正在发送消息
const isAiTyping=ref(false)
//学习状态: guiding(引导中), summarizing(总结中), abandoned(已放弃), saved(已保存), ''(无状态)
const learningStatus=ref('')  // 初始为空状态，在引导模式下发送消息时自动设置为guiding

// 学习状态日志列表
const learningStatusLogs = ref([])

// 获取状态显示文本
const getStatusText = (status) => {
    const statusMap = {
        '': '无状态',
        'guiding': '引导中',
        'summarizing': '总结中',
        'saved': '已保存',
        'abandoned': '已放弃'
    }
    return statusMap[status] || status
}

// 添加学习状态日志
const addStatusLog = (status, action, detail = '') => {
    const log = {
        id: Date.now(),
        timestamp: new Date().toLocaleString(),
        status: status,
        action: action,
        detail: detail,
        statusText: getStatusText(status)
    }
    learningStatusLogs.value.push(log)
    console.log(`=== 学习状态日志 === ${log.timestamp} | ${log.statusText} | ${log.action} | ${log.detail}`)
}
//按钮加载状态
const buttonLoading=ref(false)
//当前模式: 'normal'(普通问答), 'guide'(引导学习)
const currentMode=ref('guide')
// 确认弹窗是否显示
const showConfirmModal=ref(false)
// 拒绝弹窗是否显示
const showRejectModal=ref(false)
// 拒绝原因
const rejectReason=ref('')

// 是否显示状态日志列表
const showStatusLogs = ref(false)

// 会话是否结束（根据模式和学习状态动态计算）
// - 普通模式：默认结束，可以切换
// - 学习模式：学习状态为空、saved、abandoned时可以切换
const sessionEnded = computed(() => {
    const result = currentMode.value === 'normal' || 
                   learningStatus.value === 'saved' || 
                   learningStatus.value === 'abandoned' ||
                   !learningStatus.value
    console.log('=== sessionEnded计算结果 ===', {
        currentMode: currentMode.value,
        learningStatus: learningStatus.value,
        result: result
    })
    return result
})

//新建会话
const createNewFrontendSession=()=>{
    // 获取用户ID（优先从localStorage获取，开发测试时使用测试用户）
    const userId = localStorage.getItem('userId') || '7a948901-9f87-4037-a94c-d03490a58a0e'
    const now = new Date()
    // 格式化创建时间作为临时标题：YYYY-MM-DD HH:mm
    const createTimeStr = `${now.getFullYear()}-${String(now.getMonth()+1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')} ${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`
    const sessionParams={
        user_id: userId,
        title: createTimeStr,
        mode: currentMode.value,
        createdAt: now.toISOString()
    }
    
    console.log('===== 创建会话参数 =====')
    console.log('currentMode.value:', currentMode.value)
    console.log('sessionParams:', sessionParams)
    
    createSession(sessionParams).then(res=>{
        if (!res || (Array.isArray(res) && res.length === 0)) {
            ElMessage.error('创建会话失败')
            return
        }
        
        const sessionId = res.sessionId || res.id
        const sessionData={
            sessionId: sessionId,
            status: res.status || 'ACTIVE',
            sessionTitle: res.title || createTimeStr,
            lastMessageContent: '',
            messageCount: 0,
            startedAt: res.createdAt || res.startedAt || createTimeStr,
            createTime: createTimeStr  // 保存创建时间，用于后续生成标题
        }
        
        currentSession.value=sessionData
        messages.value = []
        userMessage.value = ''
        learningStatus.value = ''  // 清空学习状态，只有用户发送消息后才设置为guiding
        
        // 保存会话ID到localStorage
        localStorage.setItem('currentSessionId', sessionId)
        
        // 标记首次登录会话已创建（下次登录前不再自动创建）
        localStorage.setItem('firstLoginSessionCreated', 'true')
        
        getSessionPage()
        ElMessage.success('会话创建成功')
    }).catch(error => {
        console.error('创建会话失败:', error)
        ElMessage.error('创建会话失败，请稍后重试')
    })
}

//定义处理键盘事件
const handleKeydown=(e)=>{
    if(e.key==='Enter'&&!e.shiftKey){
       e.preventDefault()
       sendMessage()
    }
}

//用户发送信息
const sendMessage=async ()=>{
    if(!userMessage.value.trim())return

    if(isAiTyping.value){
        ElMessage.error('AI助手正在处理中，请稍后')
        return
    }

    if(!currentSession.value){
        ElMessage.warning('请先点击新建会话开始对话')
        return
    }

    const userInput=userMessage.value.trim()
    userMessage.value=''//清除对话框内容

    //创建用户消息对象
    const userMessageObj={
        id:Date.now(),
        content:userInput,
        senderType:1, // 1表示用户
        createdAt:new Date().toLocaleString()
    }

    //添加用户消息到消息列表
    messages.value.push(userMessageObj)

    //更新当前会话的最后一条消息和消息计数
    if(currentSession.value){
        currentSession.value.lastMessageContent=userInput
        currentSession.value.messageCount=(currentSession.value.messageCount || 0)+1
        
        // 确保会话ID被保存到localStorage
        localStorage.setItem('currentSessionId', currentSession.value.sessionId)
        
        // 如果是第一条消息，更新会话标题为"创建时间 + 第一句对话的前6个字"
        if (currentSession.value.messageCount === 1 && currentSession.value.createTime) {
            const firstSixChars = userInput.substring(0, 6) // 获取前6个字
            const newTitle = `${currentSession.value.createTime} ${firstSixChars}`
            currentSession.value.sessionTitle = newTitle
            // 调用后端接口更新会话标题
            try {
                await updateSession(currentSession.value.sessionId, { title: newTitle })
                console.log('会话标题更新成功:', newTitle)
            } catch (e) {
                console.error('更新会话标题失败:', e)
            }
        }
    }

    startAIResponse(currentSession.value.sessionId, userInput)
}


//AI回复
const startAIResponse=async (sessionId,userMessage)=>{
    console.log('=== AI回复开始 ===');
    console.log('会话ID:', sessionId);
    console.log('用户消息:', userMessage);
    console.log('当前模式:', currentMode.value);
    console.log('当前learningStatus:', learningStatus.value);
    
    if(isAiTyping.value){
        ElMessage.error('AI助手回复中...')
        return
    }
    isAiTyping.value=true;

    const aiMessage={
        id:`ai_${Date.now()}_${Math.random().toString(36).substr(2,9)}`,
        senderType:2,
        content:'',
        createdAt:new Date().toLocaleString()
    }
    messages.value.push(aiMessage);

    const userId = localStorage.getItem('userId') || 'default_user';
    
    try {
        // 关键修改：在设置学习状态之前，先检查并清除缓存
        // 如果引导模式下学习状态不是guiding，先清除缓存
        if (currentMode.value === 'guide' && learningStatus.value !== 'guiding') {
            console.log(`=== 学习状态不是guiding(${learningStatus.value})，清除会话缓存 ===`);
            try {
                await clearSessionCache(sessionId);
                console.log('=== 缓存清除成功 ===');
            } catch (e) {
                console.warn('清除缓存失败:', e);
            }
        }
        
        // 现在再设置学习状态为guiding（仅当状态为空或已结束时）
        if (currentMode.value === 'guide' && 
            (!learningStatus.value || learningStatus.value === 'saved' || learningStatus.value === 'abandoned')) {
            console.log('=== 设置学习状态为guiding ===');
            learningStatus.value = 'guiding';
            addStatusLog('guiding', '开始学习', '用户发送消息，进入引导学习模式');
        }
        
        // 1. 先获取历史对话
        let history = []
        try {
            console.log('=== 开始获取历史记录 ===');
            const historyRes = await getMessages({ session_id: sessionId })
            const records = historyRes?.messages || historyRes?.data?.messages || []
            history = records.map(msg => ({
                role: msg.sender === 'user' ? 'user' : 'assistant',
                content: msg.message
            }))
            console.log('=== 获取历史记录成功 ===');
            console.log('历史记录数量:', history.length);
        } catch (e) {
            console.warn('获取历史对话失败:', e)
        }

        // 2. 根据模式和学习状态决定是否获取缓存
        let cachedKnowledge = null
        // 只有在引导模式且学习状态为guiding时才获取缓存
        if (currentMode.value === 'guide' && learningStatus.value === 'guiding') {
            try {
                console.log('=== 开始获取会话缓存 ===');
                // 注意：响应拦截器已经处理过，返回的直接是data.data（缓存字符串）
                const cacheRes = await getSessionCache(sessionId)
                console.log('缓存响应数据:', cacheRes);
                console.log('缓存响应类型:', typeof cacheRes);
                // 后端返回的是JSON字符串，需要解析为对象
                const cacheData = cacheRes || null
                console.log('缓存数据:', cacheData);
                console.log('缓存数据类型:', typeof cacheData);
                if (cacheData && typeof cacheData === 'string') {
                    console.log('缓存是字符串，开始解析JSON...');
                    cachedKnowledge = JSON.parse(cacheData)
                    console.log('JSON解析结果:', cachedKnowledge);
                } else if (cacheData && typeof cacheData === 'object') {
                    console.log('缓存已经是对象');
                    cachedKnowledge = cacheData
                }
                console.log('=== 获取会话缓存成功 ===');
                console.log('最终缓存内容:', cachedKnowledge ? Object.keys(cachedKnowledge) : null);
            } catch (e) {
                console.warn('获取缓存失败:', e)
                cachedKnowledge = null
            }
        }

        // 3. 准备请求参数
        const chatData = {
            user_id: userId,
            session_id: sessionId,
            mode: currentMode.value,
            query: userMessage,
            history: history,
            cached_knowledge: cachedKnowledge
        }

        console.log('=== 准备发送到Python后端的数据 ===');
        console.log('chatData:', chatData);
        console.log('cached_knowledge类型:', typeof chatData.cached_knowledge);
        console.log('cached_knowledge值:', chatData.cached_knowledge);

        // 4. 调用流式接口（使用回调方式）
        let receivedChunkCount = 0
        console.log('=== 开始建立SSE流式连接 ===');

        const cancelStream = chatStream(chatData, {
            onMessage: (data) => {
                const currentAiMessage = messages.value[messages.value.length - 1];
                currentAiMessage.content += data;
                receivedChunkCount++;
                console.log(`收到第${receivedChunkCount}个流式数据块，长度: ${data.length}`);
                console.log(`当前AI回复内容: ${currentAiMessage.content.length} 字符`);
            },
            onEnd: (endData) => {
                console.log('=== 流式响应结束 ===');
                console.log('结束数据:', endData);
                console.log('当前learningStatus:', learningStatus.value);
                
                isAiTyping.value = false;
                
                // 引导模式下保存缓存，但只有学习状态为guiding时才保存
                // 如果学习已经结束（saved或abandoned），不保存缓存
                if (currentMode.value === 'guide' && 
                    learningStatus.value === 'guiding' && 
                    endData?.cached_knowledge) {
                    console.log('=== 开始保存会话缓存 ===');
                    console.log('待保存的缓存内容:', Object.keys(endData.cached_knowledge));
                    saveSessionCache(sessionId, endData.cached_knowledge).then(res => {
                        console.log('=== 缓存保存成功 ===');
                    }).catch(e => {
                        console.error('保存缓存失败:', e)
                    })
                } else if (currentMode.value === 'guide' && learningStatus.value !== 'guiding') {
                    console.log('=== 学习已结束，跳过缓存保存 ===');
                }
                
                // 更新状态
                if (endData?.status) {
                    learningStatus.value = endData.status;
                }
                
                console.log('=== 消息保存成功 ===');
                console.log('会话ID:', sessionId);
                console.log('用户消息:', userMessage);
                const currentAiMessage = messages.value[messages.value.length - 1];
                console.log('AI回复长度:', currentAiMessage?.content?.length || 0);
            },
            onError: (error) => {
                console.error('=== SSE流式错误 ===');
                console.error('错误信息:', error);
                isAiTyping.value = false;
                const currentAiMessage = messages.value[messages.value.length - 1];
                if (currentAiMessage) {
                    currentAiMessage.content = `错误: ${error}`;
                }
                ElMessage.error('AI助手回复失败: ' + error);
            },
            onStatus: (statusData) => {
                if (statusData.status) {
                    learningStatus.value = statusData.status;
                    console.log('学习状态更新:', statusData.status);
                }
            }
        });
        
        console.log('=== SSE流式连接已建立 ===');
        
    } catch (error) {
        handleError(error || 'AI回复失败');
    }
}

//处理错误回复
const handleError=(error)=>{
    const aiMessage=messages.value[messages.value.length-1]
    if(aiMessage){
    aiMessage.content=error.message || 'AI助手回复失败'
    }
    isAiTyping.value=false
    ElMessage.error('AI回复失败，请重试')
}

//学习操作按钮处理
const handleCompleteLearning=()=>{
    buttonLoading.value=true
    const sessionId = currentSession.value?.sessionId || ''
    
    console.log('=== 开始完成学习 ===');
    console.log('会话ID:', sessionId);
    
    // 点击完成学习后，状态变为summarizing
    // 注意：这里不清除缓存，缓存需要保留到保存错题之后再清除
    learningStatus.value = 'summarizing'
    addStatusLog('summarizing', '完成学习', '用户点击完成学习，进入总结阶段');
    buttonLoading.value=false
    ElMessage.info('已进入总结阶段')
}

// 清除学习状态（保存、放弃后调用）
const clearLearningStatus = () => {
    console.log('=== 清除学习状态 ===');
    addStatusLog('', '清除状态', '学习流程结束，清除学习状态');
    learningStatus.value = '';
}

const handleAbandonLearning=()=>{
    buttonLoading.value=true
    const sessionId = currentSession.value?.sessionId || ''
    
    console.log('=== 开始放弃学习 ===');
    console.log('会话ID:', sessionId);
    
    // 调用Java后端接口清空缓存
    clearSessionCache(sessionId).then(res => {
        console.log('=== 会话缓存清除成功 ===');
        console.log('清除缓存响应:', res);
        // 放弃学习后清除学习状态
        addStatusLog('', '放弃学习', '用户点击放弃学习，清除缓存和状态');
        clearLearningStatus();
        buttonLoading.value=false
        ElMessage.info('已放弃学习')
    }).catch(error => {
        console.error('放弃学习失败:', error)
        buttonLoading.value=false
        // 缓存清除失败时，保持学习状态不变，提示用户重试
        ElMessage.error('放弃学习失败，请重试')
    })
}

const handleConfirmSave=()=>{
    buttonLoading.value=true
    const sessionId = currentSession.value?.sessionId || ''
    
    // 先获取会话缓存，检查是否为空
    getSessionCache(sessionId).then(cacheData => {
        console.log('=== 获取会话缓存 ===');
        console.log('缓存数据:', cacheData);
        
        // 检查缓存是否为空（会话第一轮时缓存为空）
        if (!cacheData || Object.keys(cacheData).length === 0) {
            throw new Error('会话第一轮无法保存错题');
        }
        
        // 调用Java后端接口保存错题
        return saveMistakeFromCache(sessionId);
    }).then(res => {
        console.log('=== 错题保存成功，开始清除会话缓存 ===');
        // 保存成功后主动清除会话缓存，确保下次引导学习重新进行RAG检索
        clearSessionCache(sessionId).then(() => {
            console.log('=== 会话缓存清除成功 ===');
            // 确认保存后清除学习状态
            addStatusLog('', '确认保存', '用户点击确认保存，错题已保存，清除缓存和状态');
            clearLearningStatus();
            buttonLoading.value=false
            ElMessage.success('保存成功！')
        }).catch(clearError => {
            console.error('清除缓存失败:', clearError)
            // 缓存清除失败不影响保存结果
            addStatusLog('', '确认保存', '用户点击确认保存，错题已保存，清除状态（缓存清除失败）');
            clearLearningStatus();
            buttonLoading.value=false
            ElMessage.success('保存成功！')
        })
    }).catch(error => {
        console.error('保存错题失败:', error)
        buttonLoading.value=false
        // 区分错误类型：会话第一轮无法保存错题 vs 其他错误
        if (error.message === '会话第一轮无法保存错题') {
            ElMessage.error(error.message)
        } else {
            ElMessage.error('保存失败')
        }
    })
}

const handleCancelSave=()=>{
    buttonLoading.value=true
    const sessionId = currentSession.value?.sessionId || ''
    
    console.log('=== 开始取消保存 ===');
    console.log('会话ID:', sessionId);
    
    // 调用Java后端接口清空缓存
    clearSessionCache(sessionId).then(res => {
        console.log('=== 会话缓存清除成功 ===');
        // 取消保存后清除学习状态
        addStatusLog('', '取消保存', '用户点击取消保存，清除缓存和状态');
        clearLearningStatus();
        buttonLoading.value=false
        ElMessage.info('已取消保存')
    }).catch(error => {
        console.error('取消保存失败:', error)
        buttonLoading.value=false
        // 缓存清除失败时，保持学习状态不变，提示用户重试
        ElMessage.error('取消保存失败，请重试')
    })
}

// 模式切换相关方法
const openConfirmModal=()=>{
    console.log('=== 切换模式按钮点击 ===');
    console.log('当前sessionEnded:', sessionEnded.value);
    console.log('当前learningStatus:', learningStatus.value);
    console.log('当前isAiTyping:', isAiTyping.value);
    console.log('当前currentMode:', currentMode.value);
    console.log('showConfirmModal之前:', showConfirmModal.value);
    console.log('showRejectModal之前:', showRejectModal.value);
    
    // 检查是否有AI对话正在进行
    if (isAiTyping.value) {
        console.log('阻止切换: AI正在输入');
        rejectReason.value = 'AI助手正在处理中，请等待回复完成后再切换模式'
        showRejectModal.value = true
        return
    }
    
    // 检查是否有学习正在进行
    if (learningStatus.value === 'guiding') {
        console.log('阻止切换: 学习正在进行');
        rejectReason.value = '当前有学习正在进行中，请先完成或放弃当前学习'
        showRejectModal.value = true
        return
    }
    
    // 检查是否有未保存的错题
    if (learningStatus.value === 'summarizing') {
        console.log('阻止切换: 有未保存的错题');
        rejectReason.value = '当前有未保存的错题，请先确认保存或取消保存'
        showRejectModal.value = true
        return
    }
    
    console.log('允许切换，显示确认弹窗');
    showConfirmModal.value = true;
}

const closeRejectModal=()=>{
    showRejectModal.value = false
    rejectReason.value = ''
}

const closeConfirmModal=()=>{
    showConfirmModal.value=false
}

const confirmSwitchMode=()=>{
    console.log('=== confirmSwitchMode 开始 ===');
    console.log('当前currentMode:', currentMode.value);
    console.log('当前currentSession:', currentSession.value);
    
    // 直接切换模式，不调用重置接口
    doSwitchMode()
}

const doSwitchMode=()=>{
    console.log('=== doSwitchMode 开始 ===');
    console.log('切换前currentMode:', currentMode.value);
    
    const sessionId = currentSession.value?.sessionId || ''
    console.log('会话ID:', sessionId);
    
    // 检查会话ID是否有效
    if (!sessionId) {
        console.error('=== 模式切换失败 ===');
        console.error('错误原因: 会话ID为空，请先创建会话');
        ElMessage.error('请先创建会话再切换模式');
        showConfirmModal.value = false;
        return;
    }
    
    // 计算新模式
    const newMode = currentMode.value === 'guide' ? 'normal' : 'guide'
    console.log('计算的新模式:', newMode);
    
    // 切换模式前清除缓存，确保下次引导重新执行RAG检索
    clearSessionCache(sessionId).then((clearResult) => {
        console.log('=== 模式切换前缓存清除成功 ===');
        console.log('clearSessionCache返回结果:', clearResult);
        
        // 调用后端更新会话模式
        console.log('=== 开始调用updateSessionMode ===');
        console.log('参数: sessionId=', sessionId, ', mode=', newMode);
        return updateSessionMode(sessionId, newMode)
    }).then((modeResult) => {
        console.log('=== 后端模式更新成功 ===');
        console.log('updateSessionMode返回结果:', modeResult);
        
        // 更新前端模式
        currentMode.value = newMode
        console.log('切换后currentMode:', currentMode.value);
        
        // 如果切换到学习模式，设置学习状态为空，让用户发送消息时自动设置为guiding
        if (currentMode.value === 'guide') {
            learningStatus.value = ''
            console.log('切换到学习模式，设置learningStatus为空');
        }
        
        showConfirmModal.value = false
        console.log('showConfirmModal设置为false');
        console.log('当前模式名称:', getModeName());
        
        ElMessage.success(`已切换到${currentMode.value === 'guide' ? '引导学习' : '普通问答'}模式`)
    }).catch(error => {
        console.error('=== 模式切换失败 ===');
        console.error('错误信息:', error);
        console.error('错误堆栈:', error.stack);
        // 失败时也更新前端模式，但提示用户
        currentMode.value = newMode
        if (currentMode.value === 'guide') {
            learningStatus.value = ''
        }
        showConfirmModal.value = false
        ElMessage.warning(`模式切换成功，但后端更新失败: ${error.message || '未知错误'}`)
    })
}

// 获取模式名称
const getModeName=()=>{
    const name = currentMode.value === 'guide' ? '引导学习' : '普通问答'
    console.log('getModeName返回:', name, ', 当前currentMode:', currentMode.value);
    return name
}

// 获取模式样式类
const getModeClass=()=>{
    // 将模式名称转换为对应的CSS类名（guiding对应learning）
    const modeClass = currentMode.value === 'guide' ? 'learning' : currentMode.value
    return `mode-badge ${modeClass}`
}

//获取会话列表
const getSessionPage=()=>{
    console.log('开始获取会话列表');
    const userId = localStorage.getItem('userId') || 'default_user'
    return getSessionList({
        user_id: userId,
        page: 1,
        page_size: 100
    }).then(res=>{
        console.log('获取会话列表响应:', res);
        // Java后端返回格式: { code: 200, data: { total, sessions } }
        const data = res?.data || {};
        // 后端返回的字段是 sessions，不是 records
        const records = data.sessions || data.records || [];
        
        console.log('会话记录数:', records.length);
        console.log('原始会话记录:', records);
        
        // 为会话列表中的会话添加必要字段，确保status字段被保留
        sessionList.value = records.map(session => ({
            ...session,
            id: session.id || session.sessionId,
            sessionId: session.sessionId || session.id,
            sessionTitle: session.title || '未命名会话',
            lastMessageContent: session.lastMessageContent || session.lastMessage || '暂无对话',
            messageCount: session.messageCount || 0,
            startedAt: session.createdAt || session.created_at || new Date().toLocaleString(),
            status: session.status || 'closed'  // 确保status字段存在
        }));
        console.log('会话列表:', sessionList.value);
        console.log('会话状态列表:', sessionList.value.map(s => ({id: s.id, status: s.status})));
  }).catch(error => {
    console.error('获取会话列表失败:', error);
    sessionList.value = [];
    ElMessage.error('获取会话列表失败，请稍后重试');
    throw error;
  })
}

//获取会话数据
const handleSessionCLick=async (session)=>{
    console.log('=== handleSessionCLick 开始 ===', session)
    const sessionId = session.sessionId || session.id;
    const userId = localStorage.getItem('userId') || 'default_user'

    try {
        // 1. 调用后端接口切换会话（将目标会话设为active，原active会话自动关闭）
        await switchSessionApi(userId, sessionId)
        console.log('后端会话切换成功')
    } catch (e) {
        console.warn('后端切换会话失败，继续加载消息:', e)
    }

    // 2. 恢复会话模式
    const sessionMode = session.mode || 'normal'
    currentMode.value = sessionMode
    console.log('恢复会话模式:', sessionMode)

    // 3. 重置学习状态
    learningStatus.value = ''
    learningStatusLogs.value = []

    // 4. 加载消息
    try {
        const res = await getMessages({ session_id: sessionId })
        console.log('获取消息列表:', res);
        const data = res?.data || {};
        const records = data.messages || [];

        if (records.length > 0) {
            messages.value = records.map((msg, index) => ({
                id: msg.id || index + 1,
                senderType: msg.sender === 'user' ? 1 : 2,
                content: msg.message,
                createdAt: msg.createdAt || msg.created_at || new Date().toLocaleString()
            }));
        } else {
            messages.value = [];
        }
    } catch (error) {
        console.error('获取消息列表失败:', error);
        messages.value = [];
        ElMessage.error('获取消息列表失败，请稍后重试');
    }

    // 5. 更新当前会话对象
    currentSession.value = {
        sessionId: sessionId,
        status: 'active',
        sessionTitle: session.sessionTitle || session.title || '会话',
        mode: sessionMode
    };

    // 6. 更新localStorage中的当前会话ID
    localStorage.setItem('currentSessionId', sessionId)

    // 7. 刷新会话列表，更新active状态
    getSessionPage()

    console.log('=== handleSessionCLick 完成 ===')
}

//删除会话
const handleDeleteSession=(sessionId)=>{
    deleteSession(sessionId).then(res=>{
        ElMessage.success('删除成功')
        // 如果删除的是当前会话，清除localStorage
        if (currentSession.value && currentSession.value.sessionId === sessionId) {
            localStorage.removeItem('currentSessionId')
            currentSession.value = null
            messages.value = []
        }
        getSessionPage()
    }).catch(error => {
        console.error('删除会话失败:', error)
        ElMessage.error('删除会话失败')
    })
}

//简单换行逻辑
const formatMessageContent =(content)=>{
    return content.replace(/\n/g, '<br>')
}


//生命周期钩子
//页面一显示出来，只获取会话列表
onMounted(()=>{
    console.log('===== onMounted 开始 =====')
    console.log('localStorage - currentSessionId:', localStorage.getItem('currentSessionId'))
    console.log('localStorage - firstLoginCreated:', localStorage.getItem('firstLoginSessionCreated'))
    
    // 获取会话列表（异步）
    getSessionPage().then(() => {
        console.log('会话列表长度:', sessionList.value.length)
        console.log('完整会话列表:', JSON.stringify(sessionList.value, null, 2))
        
        // 从会话列表中查找状态为 active 的会话（后端存储为小写）
        const activeSession = sessionList.value.find(session => session.status === 'active')
        
        console.log('找到的活跃会话:', activeSession)
        
        if (activeSession) {
            // 有活跃会话，恢复它
            const sessionId = activeSession.sessionId || `session_${activeSession.id}`
            const sessionMode = activeSession.mode || 'normal'
            console.log('恢复活跃会话:', sessionId, ', 模式:', sessionMode)
            
            // 恢复会话模式
            currentMode.value = sessionMode
            
            getMessages({ session_id: sessionId }).then(res=>{
                console.log('获取消息响应:', res)
                const data = res?.data || {}
                const records = data.messages || []
                
                if (records.length > 0) {
                    messages.value = records.map((msg, index) => ({
                        id: msg.id || index + 1,
                        senderType: msg.sender === 'user' ? 1 : 2,
                        content: msg.message,
                        createdAt: msg.createdAt || msg.created_at || new Date().toLocaleString()
                    }))
                    currentSession.value = {
                        sessionId: sessionId,
                        status: 'ACTIVE',
                        sessionTitle: activeSession.sessionTitle || activeSession.title || '会话',
                        mode: sessionMode
                    }
                    console.log('会话恢复成功，消息数:', messages.value.length)
                } else {
                    // 会话存在但没有消息
                    console.log('会话存在但没有消息')
                    currentSession.value = {
                        sessionId: sessionId,
                        status: 'ACTIVE',
                        sessionTitle: activeSession.sessionTitle || activeSession.title || '空会话',
                        mode: sessionMode
                    }
                }
            }).catch(error => {
                console.error('恢复会话失败:', error)
                // 尝试从会话列表中获取第一个会话
                fallbackToFirstSession()
            })
        } else {
            // 没有活跃会话，检查是否是首次登录
            const firstLoginCreated = localStorage.getItem('firstLoginSessionCreated')
            
            console.log('没有活跃会话，firstLoginCreated:', firstLoginCreated)
            
            if (!firstLoginCreated) {
                // 首次登录，自动创建会话
                console.log('首次登录，创建新会话')
                createNewFrontendSession()
            } else if (sessionList.value && sessionList.value.length > 0) {
                // 非首次登录，有会话列表，使用第一个会话
                fallbackToFirstSession()
            } else {
                // 非首次登录，但没有会话，等待用户创建
                console.log('非首次登录，没有会话，等待用户操作')
            }
        }
    }).catch(error => {
        console.error('获取会话列表失败:', error)
        // 获取会话列表失败，检查是否需要自动创建会话
        const firstLoginCreated = localStorage.getItem('firstLoginSessionCreated')
        if (!firstLoginCreated) {
            createNewFrontendSession()
        }
    })
})

// 回退到会话列表中的第一个会话
const fallbackToFirstSession = () => {
    console.log('尝试回退到第一个会话')
    if (sessionList.value && sessionList.value.length > 0) {
        // 使用会话列表中的第一个会话
        const firstSession = sessionList.value[0]
        const sessionId = firstSession.sessionId || `session_${firstSession.id}`
        console.log('回退到会话:', sessionId)
        
        getMessages({ session_id: sessionId }).then(res=>{
            const data = res?.data || {}
            const records = data.messages || []
            
            if (records.length > 0) {
                messages.value = records.map((msg, index) => ({
                    id: msg.id || index + 1,
                    senderType: msg.sender === 'user' ? 1 : 2,
                    content: msg.message,
                    createdAt: msg.createdAt || msg.created_at || new Date().toLocaleString()
                }))
            } else {
                messages.value = []
            }
            
            currentSession.value = {
                sessionId: sessionId,
                status: 'ACTIVE',
                sessionTitle: firstSession.sessionTitle || firstSession.title || '会话'
            }
        }).catch(error => {
            console.error('回退到第一个会话失败:', error)
        })
    } else {
        console.log('会话列表为空')
    }
}


</script>


<style lang="scss" scoped>
.consultation-container {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    display: flex;
    gap: 0;
    padding: 0;
    margin: 0;
    .sidebar {
        width: 320px;
        height: 100%;
        overflow-y: hidden;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        padding: 20px;
        box-sizing: border-box;
        display: flex;
        flex-direction: column;
        gap: 16px;
        .ai-assistant-info {
            margin-bottom: 20px;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 252, 248, 0.95) 100%);
            border-radius: 16px;
            padding: 16px;
            box-shadow: 0 8px 32px rgba(251, 146, 60, 0.06), 0 2px 8px rgba(0, 0, 0, 0.04);
            border: 1px solid rgba(251, 146, 60, 0.08);
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
            .breathing-circle {
                width: 60px;
                height: 60px;
                background: linear-gradient(135deg, #fb923c 0%, #f59e0b 100%);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                margin: 0 auto 12px;
                animation: breathing 4s ease-in-out infinite;
                box-shadow: 0 6px 24px rgba(251, 146, 60, 0.25);
                position: relative;
            }
            .assistant-name {
                font-size: 16px;
                font-weight: 700;
                background: linear-gradient(135deg, #fb923c, #f59e0b);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                text-align: center;
                background-clip: text;
                margin: 0 0 12px;
            }
            .online-status {
                display: flex;
                align-items: center;
                justify-content: center;
                color: #059669;
                font-size: 12px;
                font-weight: 600;
                .status-dot {
                    width: 8px;
                    height: 8px;
                    background: #059669;
                    border-radius: 50%;
                    margin-right: 8px;
                    animation: pulse 2s infinite;
                    box-shadow: 0 0 8px rgba(5, 150, 105, 0.4);
                }
            }
        }
        .nav-menu {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 16px;
            padding: 12px;
            margin-bottom: 20px;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
            .nav-title {
                font-size: 12px;
                font-weight: 600;
                color: #94a3b8;
                margin-bottom: 8px;
                padding-left: 8px;
            }
            .nav-items {
                display: flex;
                flex-direction: column;
                gap: 4px;
                .nav-item {
                    display: flex;
                    align-items: center;
                    gap: 10px;
                    padding: 10px 12px;
                    border-radius: 10px;
                    cursor: pointer;
                    transition: all 0.2s ease;
                    font-size: 14px;
                    color: #475569;
                    &:hover {
                        background: #f1f5f9;
                        color: #334155;
                    }
                    &.active {
                        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
                        color: white;
                        el-icon {
                            color: white;
                        }
                    }
                    el-icon {
                        width: 18px;
                        height: 18px;
                        color: #64748b;
                    }
                }
            }
        }
        .session-history {
            background: white;
            border-radius: 16px;
            padding: 16px;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
            margin-bottom: 0;
            min-height: 0;
            flex: 1;
            display: flex;
            flex-direction: column;
            .section-header {
                display: flex;
                align-items: center;
                gap: 8px;
                padding: 12px 16px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 12px;
                margin-bottom: 16px;
                box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
            }
            .section-icon {
                color: #ffffff;
                font-size: 18px;
            }
            .section-title {
                font-size: 16px;
                font-weight: 600;
                color: #ffffff;
                margin: 0;
            }
            .session-list {
                overflow-y: auto;
                flex: 1;
                min-height: 0;
                scrollbar-width: thin;
                scrollbar-color: rgba(64, 150, 255, 0.3) transparent;
                &::-webkit-scrollbar {
                    width: 6px;
                }
                &::-webkit-scrollbar-track {
                    background: transparent;
                }
                &::-webkit-scrollbar-thumb {
                    background: rgba(99, 102, 241, 0.3);
                    border-radius: 3px;
                    &:hover {
                        background: rgba(99, 102, 241, 0.5);
                    }
                }
                .session-item {
                    position: relative;
                    display: flex;
                    align-items: flex-start;
                    gap: 12px;
                    padding: 12px;
                    margin-bottom: 8px;
                    border-radius: 12px;
                    cursor: pointer;
                    transition: all 0.3s ease;
                    border: 2px solid transparent;
                    &:hover {
                        background: #f8f9ff;
                        border-color: #e6f0ff;
                    }
                    &.active {
                        background: #e6f0ff;
                        border-color: #4096ff;
                    }
                    .session-info {
                        flex: 1;
                        .session-title {
                            font-weight: 500;
                            font-size: 14px;
                            color: #333;
                            margin-bottom: 4px;
                            white-space: nowrap;
                            overflow: hidden;
                            text-overflow: ellipsis;
                            .session-meta {
                                display: flex;
                                align-items: center;
                                gap: 8px;
                                margin-bottom: 6px;
                                .session-time {
                                    font-size: 12px;
                                    color: #999;
                                }
                            }
                            .session-preview {
                                width: 200px;
                                font-size: 12px;
                                color: #666;
                                margin-bottom: 6px;
                                white-space: nowrap;
                                overflow: hidden;
                                text-overflow: ellipsis;
                            }
                            .session-stats {
                                display: flex;
                                align-items: center;
                                gap: 12px;
                                span {
                                    font-size: 12px;
                                    color: #999;
                                    display: flex;
                                    align-items: center;
                                    gap: 4px;
                                }
                            }
                        }
                        .session-actions {
                            position: absolute;
                            top: 10px;
                            right: 12px;
                        }
                    }
                }
                .no-sessions-text {
                    text-align: center;
                    font-size: 14px;
                    color: #999;
                }
            }
        }
    }
    .chat-main {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(255, 252, 250, 0.98) 100%);
        border-radius: 0;
        box-shadow: none;
        border: none;
        backdrop-filter: blur(10px);
        display: flex;
        flex-direction: column;
        overflow: hidden;
        flex: 1;
        height: 100%;
        .chat-header {
            background: linear-gradient(135deg, #fb923c 0%, #f59e0b 100%);
            color: white;
            padding: 16px 24px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            position: relative;
            flex-shrink: 0;
            height: 56px;
            .header-left {
                display: flex;
                align-items: center;
                gap: 16px;
                .chat-avatar {
                    width: 40px;
                    height: 40px;
                    background: rgba(255, 255, 255, 0.25);
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
                    position: relative;
                    z-index: 1;
                }
                .chat-info {
                    h2 {
                        font-size: 18px;
                        font-weight: 700;
                        margin-bottom: 2px;
                    }
                    p {
                        font-size: 12px;
                        opacity: 0.8;
                    }
                }
                /* 模式标签 */
                .mode-badge {
                    display: flex;
                    align-items: center;
                    gap: 7px;
                    padding: 7px 16px;
                    border-radius: 20px;
                    font-size: 13px;
                    font-weight: 600;
                    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
                    transition: all 0.25s ease;
                    &:hover {
                        transform: translateY(-1px);
                        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
                    }
                    .mode-indicator {
                        width: 9px;
                        height: 9px;
                        border-radius: 50%;
                        animation: pulse 2s ease-in-out infinite;
                    }
                    &.normal {
                        background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
                        color: #1D4ED8;
                        .mode-indicator {
                            background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%);
                        }
                    }
                    &.learning {
                        background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%);
                        color: #B45309;
                        .mode-indicator {
                            background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
                        }
                    }
                }
            }
            .header-right {
                display: flex;
                align-items: center;
                gap: 12px;
                .switch-mode-btn {
                    padding: 8px 20px !important;
                    border-radius: 20px !important;
                    background: rgba(255, 255, 255, 0.9) !important;
                    border: 1px solid rgba(255, 255, 255, 0.6) !important;
                    color: #92400e !important;
                    font-size: 13px !important;
                    font-weight: 600 !important;
                    transition: all 0.3s ease !important;
                    cursor: pointer;
                    position: relative;
                    z-index: 10;
                    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
                    &:hover {
                        background: #FFFFFF !important;
                        border-color: #FFFFFF !important;
                        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.15) !important;
                        transform: translateY(-2px);
                    }
                    &:active {
                        transform: translateY(0);
                    }
                    &:disabled {
                        background: rgba(255, 255, 255, 0.5) !important;
                        border-color: rgba(255, 255, 255, 0.3) !important;
                        cursor: not-allowed;
                        color: rgba(146, 64, 14, 0.5) !important;
                    }
                    .el-icon {
                        margin-right: 6px;
                    }
                }
            }
        }
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 24px 0;
            margin: 0 24px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.02) 0%, rgba(255, 252, 248, 0.05) 100%);
            min-height: 0;
            scrollbar-width: thin;
            scrollbar-color: rgba(251, 146, 60, 0.3) transparent;
            &::-webkit-scrollbar {
                width: 6px;
            }
            &::-webkit-scrollbar-track {
                background: transparent;
            }
            &::-webkit-scrollbar-thumb {
                background: rgba(251, 146, 60, 0.3);
                border-radius: 3px;
                &:hover {
                    background: rgba(251, 146, 60, 0.5);
                }
            }
            .message-item {
                display: flex;
                align-items: flex-start;
                gap: 12px;
                width: 100%;
                max-width: 100%;
                .message-avatar {
                    width: 32px;
                    height: 32px;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 14px;
                    color: white;
                    flex-shrink: 0;
                }
                &.ai-message {
                    justify-content: flex-start;
                    .message-avatar {
                        background: linear-gradient(135deg, #fb923c, #f59e0b);
                        box-shadow: 0 4px 12px rgba(251, 146, 60, 0.3);
                    }
                    .message-content {
                        .message-bubble {
                            border-radius: 0 16px 16px 16px;
                        }
                    }
                }
                &.user-message {
                    justify-content: flex-end;
                    .message-avatar {
                        order: 2;
                        background: linear-gradient(135deg, #6366f1, #4f46e5);
                        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
                    }
                    .message-content {
                        order: 1;
                        .message-bubble {
                            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
                            color: white;
                            border-radius: 16px 0 16px 16px;
                            border: 1px solid rgba(99, 102, 241, 0.3);
                            box-shadow: 0 4px 16px rgba(99, 102, 241, 0.2);
                        }
                    }
                }
                .message-content {
                    max-width: 50%;
                    width: fit-content;
                    min-width: 80px;
                    .message-bubble {
                            background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 252, 248, 0.95) 100%);
                            border-radius: 16px;
                            padding: 12px 16px;
                            position: relative;
                            animation: fadeInUp 0.4s ease-out;
                            border: 1px solid rgba(251, 146, 60, 0.1);
                            box-shadow: 0 4px 16px rgba(251, 146, 60, 0.05);
                            color: #1f2937;
                            word-break: break-word;
                            white-space: pre-wrap;
                        .typing-indicator {
                            display: flex;
                            gap: 4px;
                            padding: 8px 0;
                            .typing-dot {
                                width: 8px;
                                height: 8px;
                                background: #ccc;
                                border-radius: 50%;
                                animation: typing 1.5s ease-in-out infinite;
                                &:nth-child(2) {
                                    animation-delay: 0.2s;
                                }
                                &:nth-child(3) {
                                    animation-delay: 0.4s;
                                }   
                            }
                        }
                        /* 错误消息样式 */
                        .error-message {
                            background: linear-gradient(135deg, #FEF2F2 0%, #FECACA 100%);
                            border: 1px solid #F87171;
                            border-radius: 12px;
                            padding: 12px 16px;
                            color: #991B1B;
                            font-weight: 500;
                            display: flex;
                            align-items: center;
                            gap: 8px;
                        }
                    }
                    .message-time {
                        font-size: 12px;
                        color: #999;
                        margin-top: 4px;
                    }
                    /* 消息操作按钮区域 */
                    .message-actions {
                        display: flex;
                        gap: 12px;
                        margin-top: 16px;
                        padding-top: 16px;
                        border-top: 1px solid rgba(0, 0, 0, 0.05);
                        justify-content: flex-start;
                        .action-btn {
                            padding: 8px 20px;
                            border-radius: 8px;
                            font-size: 14px;
                            font-weight: 500;
                            transition: all 0.2s ease;
                            min-width: 100px;
                            &:active {
                                transform: scale(0.98);
                            }
                            &.primary-btn {
                                background: linear-gradient(135deg, #4F46E5 0%, #6366F1 100%);
                                border: none;
                                color: #fff;
                                &:hover {
                                    background: linear-gradient(135deg, #4338CA 0%, #5B21B6 100%);
                                }
                            }
                            &.secondary-btn {
                                background: #F3F4F6;
                                border: 1px solid #E5E7EB;
                                color: #374151;
                                &:hover {
                                    background: #E5E7EB;
                                }
                            }
                            &.reset-btn {
                                background: transparent;
                                border: 1px solid #D1D5DB;
                                color: #6B7280;
                                &:hover {
                                    background: #F3F4F6;
                                    color: #374151;
                                }
                            }
                        }
                    }
                }
            }
        }
        .chat-input {
            border-top: 1px solid rgba(251, 146, 60, 0.1);
            padding: 20px 24px;
            display: flex;
            gap: 12px;
            align-items: flex-end;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.5) 0%, rgba(255, 252, 248, 0.7) 100%);
            backdrop-filter: blur(10px);
            flex-shrink: 0;
            .input-container {
                flex: 1;
            }
            .input-footer {
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-size: 12px;
                color: #78716c;
                font-weight: 500;
            }
            .send-btn {
                height: 60px;
                width: 60px;
                border-radius: 16px;
                background: linear-gradient(135deg, #fb923c 0%, #f59e0b 100%) !important;
                border: none !important;
                box-shadow: 0 6px 20px rgba(251, 146, 60, 0.25);
                transition: all 0.3s ease;
            }

        }

    }
    /* 模式切换弹窗样式 */
    .switch-mode-dialog, .reject-dialog {
        .el-dialog__header {
            padding: 24px 24px 16px;
            text-align: center;
            border-bottom: none;
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
            .el-dialog__title {
                color: #FFFFFF;
                font-size: 18px;
                font-weight: 600;
            }
            .el-dialog__headerbtn {
                display: none;
            }
        }
        .el-dialog__body {
            padding: 24px;
            text-align: center;
        }
        .el-dialog__footer {
            padding: 16px 24px 24px;
            text-align: center;
            border-top: none;
        }
    }
    
    .reject-dialog {
        .el-dialog__header {
            background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        }
    }
    
    .dialog-content {
        .dialog-icon {
            width: 64px;
            height: 64px;
            margin: 0 auto 16px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 28px;
            
            &.confirm-icon {
                background: rgba(99, 102, 241, 0.15);
                color: #6366f1;
            }
            &.reject-icon {
                background: rgba(245, 158, 11, 0.15);
                color: #f59e0b;
            }
        }
        p {
            margin: 0 0 12px 0;
            font-size: 15px;
            color: #374151;
            line-height: 1.7;
            
            .highlight-text {
                color: #6366f1;
                font-weight: 600;
            }
            &.dialog-hint {
                color: #9CA3AF;
                font-size: 13px;
                margin: 0;
            }
            &.reject-reason {
                color: #dc2626;
                font-weight: 500;
                margin-bottom: 16px;
            }
        }
        .reject-suggestion {
            text-align: left;
            background: #FEF3C7;
            border-radius: 12px;
            padding: 16px;
            p {
                margin: 0 0 8px 0;
                font-size: 13px;
                color: #92400e;
            }
            ul {
                margin: 0;
                padding-left: 20px;
                li {
                    font-size: 13px;
                    color: #b45309;
                    margin-bottom: 4px;
                    &:last-child {
                        margin-bottom: 0;
                    }
                }
            }
        }
    }
    
    .cancel-btn {
        padding: 8px 24px;
        border-radius: 8px;
        background: #F3F4F6;
        color: #6B7280;
        border: none;
        &:hover {
            background: #E5E7EB;
        }
    }
    
    .confirm-btn {
        padding: 8px 24px;
        border-radius: 8px;
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        border: none;
        color: #FFFFFF;
        &:hover {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        }
    }
    
    .reject-dialog {
        .confirm-btn {
            background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
            &:hover {
                background: linear-gradient(135deg, #d97706 0%, #b45309 100%);
            }
        }
    }
    
    @keyframes fadeIn {
        from {
            opacity: 0;
        }
        to {
            opacity: 1;
        }
    }
    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
            transform: scale(1);
        }
        50% {
            opacity: 0.6;
            transform: scale(1.1);
        }
    }

    /* 学习状态指示器样式 */
    .status-indicator {
        display: flex;
        align-items: center;
        gap: 8px;
        position: relative;
        .status-badge {
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 500;
            background: #F3F4F6;
            color: #6B7280;
            &.guiding {
                background: rgba(59, 130, 246, 0.15);
                color: #3B82F6;
            }
            &.summarizing {
                background: rgba(139, 92, 246, 0.15);
                color: #8B5CF6;
            }
            &.saved {
                background: rgba(16, 185, 129, 0.15);
                color: #10B981;
            }
            &.abandoned {
                background: rgba(239, 68, 68, 0.15);
                color: #EF4444;
            }
            &.empty {
                background: #F3F4F6;
                color: #9CA3AF;
            }
        }
        .status-log-toggle {
            display: flex;
            align-items: center;
            gap: 4px;
            padding: 4px 8px;
            border-radius: 8px;
            cursor: pointer;
            color: #6B7280;
            font-size: 13px;
            transition: all 0.2s ease;
            &:hover {
                background: rgba(0, 0, 0, 0.05);
                color: #374151;
            }
        }
        .status-log-dropdown {
            position: absolute;
            top: calc(100% + 8px);
            right: 0;
            min-width: 320px;
            background: #FFFFFF;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
            border: 1px solid #E5E7EB;
            z-index: 100;
            overflow: hidden;
            animation: slideUp 0.2s ease;
            .log-header {
                padding: 12px 16px;
                background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
                color: #FFFFFF;
                font-size: 14px;
                font-weight: 600;
            }
            .log-list {
                max-height: 300px;
                overflow-y: auto;
                .log-item {
                    display: flex;
                    flex-wrap: wrap;
                    align-items: flex-start;
                    gap: 8px;
                    padding: 10px 16px;
                    border-bottom: 1px solid #F3F4F6;
                    &:hover {
                        background: #F9FAFB;
                    }
                    &:last-child {
                        border-bottom: none;
                    }
                    .log-time {
                        font-size: 11px;
                        color: #9CA3AF;
                        font-family: monospace;
                    }
                    .log-status {
                        padding: 2px 8px;
                        border-radius: 12px;
                        font-size: 11px;
                        font-weight: 500;
                        background: #F3F4F6;
                        color: #6B7280;
                        &.guiding {
                            background: rgba(59, 130, 246, 0.15);
                            color: #3B82F6;
                        }
                        &.summarizing {
                            background: rgba(139, 92, 246, 0.15);
                            color: #8B5CF6;
                        }
                        &.saved {
                            background: rgba(16, 185, 129, 0.15);
                            color: #10B981;
                        }
                        &.abandoned {
                            background: rgba(239, 68, 68, 0.15);
                            color: #EF4444;
                        }
                        &.empty {
                            background: #F3F4F6;
                            color: #9CA3AF;
                        }
                    }
                    .log-action {
                        font-size: 12px;
                        font-weight: 600;
                        color: #374151;
                    }
                    .log-detail {
                        font-size: 11px;
                        color: #6B7280;
                        flex: 1;
                    }
                }
                .log-empty {
                    padding: 20px;
                    text-align: center;
                    color: #9CA3AF;
                    font-size: 13px;
                }
            }
        }
    }

}

</style>