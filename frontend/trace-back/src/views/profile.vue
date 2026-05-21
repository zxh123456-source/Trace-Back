<template>
    <div class="profile-container">
        <!-- 页面头部 -->
        <div class="page-header">
            <h1>个人中心</h1>
            <p>管理您的个人信息和学习数据</p>
        </div>

        <div class="profile-content">
            <!-- 左侧：个人信息卡片 -->
            <div class="left-panel">
                <div class="card user-info-card">
                    <div class="card-header">
                        <el-icon><User /></el-icon>
                        <span>个人信息</span>
                    </div>
                    <div class="card-body">
                        <div class="avatar-section">
                            <div class="avatar-wrapper">
                                <el-image 
                                    :src="userInfo.avatar || defaultAvatar" 
                                    alt="头像" 
                                    class="avatar"
                                />
                                <label class="avatar-upload-btn">
                                    <input type="file" accept="image/*" @change="handleAvatarUpload" class="upload-input" />
                                    <el-icon class="upload-icon"><Camera /></el-icon>
                                </label>
                            </div>
                        </div>
                        
                        <div class="info-item">
                            <label>用户名</label>
                            <div class="input-wrapper">
                                <el-input 
                                    v-model="userInfo.username" 
                                    :disabled="!isEditing"
                                    class="info-input"
                                />
                            </div>
                        </div>
                        
                        <div class="info-item">
                            <label>邮箱</label>
                            <div class="input-wrapper">
                                <el-input 
                                    v-model="userInfo.email" 
                                    :disabled="!isEditing"
                                    class="info-input"
                                />
                            </div>
                        </div>
                        
                        <div class="info-item">
                            <label>手机号</label>
                            <div class="input-wrapper">
                                <el-input 
                                    v-model="userInfo.phone" 
                                    :disabled="!isEditing"
                                    class="info-input"
                                />
                            </div>
                        </div>
                        
                        <div class="info-item">
                            <label>年龄</label>
                            <div class="input-wrapper">
                                <el-input 
                                    v-model="userInfo.age" 
                                    type="number"
                                    :disabled="!isEditing"
                                    class="info-input"
                                />
                            </div>
                        </div>
                        
                        <div class="info-item">
                            <label>性别</label>
                            <div class="input-wrapper" v-if="isEditing">
                                <el-select v-model="userInfo.gender" class="info-input">
                                    <el-option label="男" value="male" />
                                    <el-option label="女" value="female" />
                                    <el-option label="保密" value="secret" />
                                </el-select>
                            </div>
                            <span class="info-value" v-else>
                                {{ getGenderText(userInfo.gender) }}
                            </span>
                        </div>
                        
                        <div class="info-item">
                            <label>注册时间</label>
                            <span class="info-value">{{ userInfo.registerTime }}</span>
                        </div>
                        
                        <div class="action-buttons">
                            <el-button 
                                v-if="!isEditing" 
                                type="primary" 
                                @click="startEditing"
                            >
                                <el-icon><Edit /></el-icon>
                                编辑资料
                            </el-button>
                            <template v-else>
                                <el-button type="primary" @click="saveProfile">
                                    <el-icon><Check /></el-icon>
                                    保存
                                </el-button>
                                <el-button @click="cancelEditing">
                                <el-icon><Close /></el-icon>
                                取消
                            </el-button>
                            </template>
                        </div>
                        
                        <div class="logout-section">
                            <el-button 
                                type="danger" 
                                plain
                                @click="handleLogout"
                            >
                                <el-icon><Refresh /></el-icon>
                                退出登录
                            </el-button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- 右侧：统计信息和图表 -->
            <div class="right-panel">
                <!-- 学习统计卡片 -->
                <div class="card stats-card">
                    <div class="card-header">
                        <el-icon><DataAnalysis /></el-icon>
                        <span>学习统计</span>
                    </div>
                    <div class="card-body">
                        <div class="stats-grid">
                            <div class="stat-item">
                                <div class="stat-icon blue-icon">
                                    <el-icon><Document /></el-icon>
                                </div>
                                <div class="stat-content">
                                    <div class="stat-value">{{ stats.totalQuestions }}</div>
                                    <div class="stat-label">总答题数</div>
                                </div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-icon red-icon">
                                    <el-icon><Refresh /></el-icon>
                                </div>
                                <div class="stat-content">
                                    <div class="stat-value">{{ stats.wrongQuestions }}</div>
                                    <div class="stat-label">错题数</div>
                                </div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-icon green-icon">
                                    <el-icon><DataAnalysis /></el-icon>
                                </div>
                                <div class="stat-content">
                                    <div class="stat-value">{{ stats.correctRate }}%</div>
                                    <div class="stat-label">正确率</div>
                                </div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-icon purple-icon">
                                    <el-icon><PieChart /></el-icon>
                                </div>
                                <div class="stat-content">
                                    <div class="stat-value">{{ stats.sessionCount }}</div>
                                    <div class="stat-label">会话数</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 学习趋势折线图 -->
                <div class="card chart-card">
                    <div class="card-header">
                        <el-icon><PieChart /></el-icon>
                        <span>学习趋势分析</span>
                    </div>
                    <div class="card-body">
                        <div class="line-chart-container">
                            <div class="chart-y-axis">
                                <span>10</span>
                                <span>8</span>
                                <span>6</span>
                                <span>4</span>
                                <span>2</span>
                                <span>0</span>
                            </div>
                            <div class="line-chart-area">
                                <svg viewBox="0 0 700 200" class="line-chart-svg">
                                    <!-- 网格线 -->
                                    <line v-for="i in 6" :key="'h-'+i" x1="0" :y1="i * 40 - 40" x2="700" :y2="i * 40 - 40" stroke="#e2e8f0" stroke-dasharray="4,4" />
                                    <!-- 坐标轴 -->
                                    <line x1="0" y1="200" x2="700" y2="200" stroke="#9ca3af" />
                                    <!-- 折线 -->
                                    <path :d="lineChartPath" fill="none" stroke="#6366f1" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
                                    <!-- 数据点 -->
                                    <circle 
                                        v-for="(point, index) in lineChartPoints" 
                                        :key="'point-'+index"
                                        :cx="point.x" 
                                        :cy="point.y" 
                                        r="6" 
                                        fill="#6366f1" 
                                        stroke="white" 
                                        stroke-width="2"
                                    />
                                    <!-- 渐变填充 -->
                                    <path :d="areaChartPath" fill="url(#areaGradient)" />
                                    <defs>
                                        <linearGradient id="areaGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                                            <stop offset="0%" stop-color="#6366f1" stop-opacity="0.3" />
                                            <stop offset="100%" stop-color="#6366f1" stop-opacity="0.05" />
                                        </linearGradient>
                                    </defs>
                                </svg>
                                <div class="chart-x-axis">
                                    <span v-for="(label, index) in weekLabels" :key="index">{{ label }}</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 错题类型条形图 -->
                <div class="card bar-chart-card">
                    <div class="card-header">
                        <el-icon><PieChart /></el-icon>
                        <span>错题类型分布</span>
                    </div>
                    <div class="card-body">
                        <div class="bar-chart-container">
                            <div 
                                v-for="item in wrongQuestionDistribution" 
                                :key="item.type"
                                class="bar-item"
                            >
                                <div class="bar-label">{{ item.label }}</div>
                                <div class="bar-track">
                                    <div 
                                        class="bar-fill" 
                                        :style="{ 
                                            width: (item.count / maxWrongCount * 100) + '%', 
                                            backgroundColor: item.color 
                                        }"
                                    ></div>
                                </div>
                                <div class="bar-value">{{ item.count }}</div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 最近会话 -->
                <div class="card session-card">
                    <div class="card-header">
                        <el-icon><Clock /></el-icon>
                        <span>最近会话</span>
                        <router-link to="/consultation" class="view-all">查看全部</router-link>
                    </div>
                    <div class="card-body">
                        <div v-if="recentSessions.length > 0" class="session-list">
                            <div 
                                v-for="session in recentSessions" 
                                :key="session.id"
                                class="session-item"
                                @click="goToSession(session.id)"
                            >
                                <div class="session-icon">
                                    <el-icon><PieChart /></el-icon>
                                </div>
                                <div class="session-info">
                                    <div class="session-title">{{ session.sessionTitle }}</div>
                                    <div class="session-preview">{{ session.lastMessageContent }}</div>
                                </div>
                                <div class="session-time">{{ session.startedAt }}</div>
                            </div>
                        </div>
                        <div v-else class="empty-state">
                            <el-icon><Document /></el-icon>
                            <p>暂无会话记录</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
    User, Camera, Edit, Check, Close, DataAnalysis, Document, 
    Refresh, PieChart, Clock
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUserInfo, updateUserInfo, getMistakes, getSessionList } from '@/api/frontend'

// 默认头像
const defaultAvatar = new URL('@/assets/images/user.jpg', import.meta.url).href

// 用户信息（从API获取）
const userInfo = ref({
    id: '',
    username: '',
    email: '',
    phone: '',
    age: null,
    gender: '',
    registerTime: '',
    avatar: ''
})
const loading = ref(false)

const isEditing = ref(false)

// 路由实例
const router = useRouter()

// 学习统计
const stats = ref({
    totalQuestions: 0,
    wrongQuestions: 0,
    correctRate: 0,
    sessionCount: 0
})

// 错题类型分布
const wrongQuestionDistribution = ref([
    { type: 'single', label: '单选题', count: 0, color: '#6366f1' },
    { type: 'multiple', label: '多选题', count: 0, color: '#8b5cf6' },
    { type: 'judge', label: '判断题', count: 0, color: '#a855f7' },
    { type: 'fill', label: '填空题', count: 0, color: '#d946ef' }
])

// 最近会话
const recentSessions = ref([])

// 一周标签
const weekLabels = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

// 折线图数据（近7天学习数量）
const dailyStudyData = ref([0, 0, 0, 0, 0, 0, 0])

// 加载统计数据
const loadStats = () => {
    const userId = localStorage.getItem('userId') || 'default_user'
    // 获取错题列表来统计 - Java后端返回格式: { code: 200, data: { total, records } }
    // 响应拦截器已提取data，所以res直接是data内容
    getMistakes({ userId }).then(res => {
        const data = res || {}
        const mistakes = data.records || []
        stats.value.wrongQuestions = mistakes.length
        
        // 统计各类型错题数量
        const typeCount = { single: 0, multiple: 0, judge: 0, fill: 0 }
        mistakes.forEach(m => {
            const type = m.type || 'single'
            if (typeCount[type] !== undefined) {
                typeCount[type]++
            }
        })
        
        wrongQuestionDistribution.value = [
            { type: 'single', label: '单选题', count: typeCount.single, color: '#6366f1' },
            { type: 'multiple', label: '多选题', count: typeCount.multiple, color: '#8b5cf6' },
            { type: 'judge', label: '判断题', count: typeCount.judge, color: '#a855f7' },
            { type: 'fill', label: '填空题', count: typeCount.fill, color: '#d946ef' }
        ]
    }).catch(error => {
        console.error('获取统计数据失败:', error)
        ElMessage.warning('获取统计数据失败，部分数据可能不完整')
    })
    
    // 获取会话数量 - Java后端返回格式: { code: 200, data: { total, records } }
    // 响应拦截器已提取data，所以res直接是data内容
    getSessionList({ user_id: userId, page: 1, page_size: 100 }).then(res => {
        const data = res || {}
        const sessionList = data.records || []
        stats.value.sessionCount = sessionList.length
        
        // 获取最近3个会话
        recentSessions.value = sessionList.slice(0, 3).map(session => ({
            id: session.id || session.sessionId,
            sessionTitle: session.title || '未命名会话',
            lastMessageContent: '',
            startedAt: formatDate(session.createdAt || session.created_at)
        }))
    }).catch(error => {
        console.error('获取会话列表失败:', error)
        ElMessage.warning('获取会话列表失败，部分数据可能不完整')
    })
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

// 计算折线图数据点
const lineChartPoints = computed(() => {
    const maxValue = 10
    const width = 700
    const height = 200
    const padding = 0
    
    return dailyStudyData.value.map((value, index) => ({
        x: padding + (index * (width - padding * 2)) / (dailyStudyData.value.length - 1),
        y: height - (value / maxValue) * height
    }))
})

// 计算折线路径
const lineChartPath = computed(() => {
    const points = lineChartPoints.value
    if (points.length === 0) return ''
    
    return points.map((point, index) => 
        `${index === 0 ? 'M' : 'L'} ${point.x} ${point.y}`
    ).join(' ')
})

// 计算面积路径
const areaChartPath = computed(() => {
    const points = lineChartPoints.value
    if (points.length === 0) return ''
    
    const linePath = points.map((point, index) => 
        `${index === 0 ? 'M' : 'L'} ${point.x} ${point.y}`
    ).join(' ')
    
    return `${linePath} L ${points[points.length - 1].x} 200 L 0 200 Z`
})

// 计算最大错题数
const maxWrongCount = computed(() => {
    return Math.max(...wrongQuestionDistribution.value.map(item => item.count))
})

// 获取性别文本
const getGenderText = (gender) => {
    const map = {
        male: '男',
        female: '女',
        secret: '保密'
    }
    return map[gender] || '保密'
}

// 头像上传处理
const handleAvatarUpload = (event) => {
    const file = event.target.files[0]
    if (file) {
        const reader = new FileReader()
        reader.onload = (e) => {
            userInfo.value.avatar = e.target.result
            ElMessage.success('头像上传成功')
        }
        reader.readAsDataURL(file)
    }
}

// 开始编辑
const startEditing = () => {
    isEditing.value = true
}

// 保存资料
const saveProfile = async () => {
    try {
        const userId = localStorage.getItem('userId') || 'default_user'
        await updateUserInfo(userId, {
            username: userInfo.value.username,
            email: userInfo.value.email,
            phone: userInfo.value.phone,
            age: userInfo.value.age,
            gender: userInfo.value.gender,
            avatar: userInfo.value.avatar
        })
        isEditing.value = false
        ElMessage.success('资料保存成功')
    } catch (error) {
        console.error('保存资料失败:', error)
        ElMessage.error('保存失败，请稍后重试')
    }
}

// 取消编辑
const cancelEditing = () => {
    isEditing.value = false
    // 从服务器重新获取数据
    loadUserInfo()
}

// 跳转到会话
const goToSession = (sessionId) => {
    // 实际应用中应该跳转到对应会话
    ElMessage.info(`打开会话 ${sessionId}`)
}

// 退出登录
const handleLogout = async () => {
    try {
        await ElMessageBox.confirm(
            '确定要退出登录吗？',
            '提示',
            {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning'
            }
        )
        // 清除本地存储的token等信息
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        localStorage.removeItem('userId')
        
        // 清除会话相关标记
        localStorage.removeItem('currentSessionId')
        localStorage.removeItem('firstLoginSessionCreated')
        
        // 跳转到登录页面
        window.location.href = 'http://localhost:5173/auth/login'
    } catch (error) {
        // 用户取消退出
    }
}

const loadUserInfo = () => {
    loading.value = true
    const userId = localStorage.getItem('userId') || 'default_user'
    // Java后端返回格式: { code: 200, data: { userId, username, email, ... } }
    // 响应拦截器已提取data，所以res直接是data内容
    getUserInfo(userId).then(res => {
        const data = res || {}
        userInfo.value = {
            id: data.id || data.userId || '',
            username: data.username || data.name || '',
            email: data.email || '',
            phone: data.phone || '',
            age: data.age || null,
            gender: data.gender || '',
            registerTime: data.registerTime || data.createdAt || '',
            avatar: data.avatar || ''
        }
    }).catch(error => {
        console.error('获取用户信息失败:', error)
        ElMessage.error('获取用户信息失败，请稍后重试')
    }).finally(() => {
        loading.value = false
    })
}

onMounted(() => {
    console.log('Profile page mounted')
    loadUserInfo()
    loadStats()
})
</script>

<style lang="scss" scoped>
.profile-container {
    padding: 32px;
    margin-left: 20px;
    min-height: 100vh;
    width: calc(100% - 20px);
    background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    box-sizing: border-box;
}

.page-header {
    margin-bottom: 24px;
    padding: 24px 32px;
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
    border-radius: 16px;
    box-shadow: 0 8px 32px rgba(99, 102, 241, 0.3);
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

    h1 {
        font-size: 32px;
        font-weight: 800;
        color: #ffffff;
        margin: 0 0 8px 0;
        text-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
        position: relative;
        z-index: 1;
    }

    p {
        font-size: 15px;
        color: rgba(255, 255, 255, 0.9);
        margin: 0;
        position: relative;
        z-index: 1;
    }
}

.profile-content {
    display: flex;
    gap: 24px;
}

.left-panel {
    width: 360px;
    flex-shrink: 0;
}

.right-panel {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.card {
    background: white;
    border-radius: 16px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
    overflow: hidden;

    .card-header {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 16px 20px;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-bottom: 1px solid #e2e8f0;
        
        el-icon {
            color: #6366f1;
            font-size: 18px;
        }
        
        span {
            font-size: 16px;
            font-weight: 600;
            color: #1f2937;
        }
        
        .view-all {
            margin-left: auto;
            font-size: 13px;
            color: #6366f1;
            text-decoration: none;
            
            &:hover {
                text-decoration: underline;
            }
        }
    }

    .card-body {
        padding: 20px;
    }
}

.user-info-card {
    .avatar-section {
        text-align: center;
        margin-bottom: 24px;
        
        .avatar-wrapper {
            position: relative;
            display: inline-block;
            
            .avatar {
                width: 120px;
                height: 120px;
                border-radius: 50%;
                border: 4px solid #e2e8f0;
                object-fit: cover;
            }
            
            .avatar-upload-btn {
                position: absolute;
                bottom: 4px;
                right: 4px;
                width: 36px;
                height: 36px;
                background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
                transition: all 0.3s ease;
                
                &:hover {
                    transform: scale(1.1);
                    box-shadow: 0 6px 16px rgba(99, 102, 241, 0.5);
                }
                
                .upload-input {
                    display: none;
                }
                
                .upload-icon {
                    color: white;
                    font-size: 16px;
                }
            }
        }
    }
    
    .info-item {
        margin-bottom: 16px;
        
        label {
            display: block;
            font-size: 13px;
            font-weight: 500;
            color: #6b7280;
            margin-bottom: 8px;
        }
        
        .input-wrapper {
            .info-input {
                width: 100%;
            }
        }
        
        .info-value {
            font-size: 15px;
            color: #374151;
        }
    }
    
    .action-buttons {
        display: flex;
        gap: 10px;
        margin-top: 24px;
        justify-content: flex-end;
    }
    
    .logout-section {
        margin-top: 16px;
        padding-top: 16px;
        border-top: 1px solid #e2e8f0;
        
        :deep(.el-button) {
            width: 100%;
            justify-content: center;
        }
    }
}

.stats-card {
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 16px;
    }
    
    .stat-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 16px;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-radius: 12px;
        
        .stat-icon {
            width: 44px;
            height: 44px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            
            &.blue-icon {
                background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
                color: #2563eb;
            }
            
            &.red-icon {
                background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
                color: #dc2626;
            }
            
            &.green-icon {
                background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%);
                color: #16a34a;
            }
            
            &.purple-icon {
                background: linear-gradient(135deg, #e9d5ff 0%, #d8b4fe 100%);
                color: #7c3aed;
            }
        }
        
        .stat-content {
            .stat-value {
                font-size: 24px;
                font-weight: 700;
                color: #1f2937;
                margin-bottom: 2px;
            }
            
            .stat-label {
                font-size: 12px;
                color: #6b7280;
            }
        }
    }
}

.chart-card {
    .line-chart-container {
        display: flex;
        height: 220px;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-radius: 12px;
        padding: 16px;
    }
    
    .chart-y-axis {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        padding-right: 12px;
        border-right: 1px solid #e2e8f0;
        
        span {
            font-size: 12px;
            color: #6b7280;
            text-align: right;
        }
    }
    
    .line-chart-area {
        flex: 1;
        padding-left: 12px;
        display: flex;
        flex-direction: column;
        
        .line-chart-svg {
            flex: 1;
            width: 100%;
        }
        
        .chart-x-axis {
            display: flex;
            justify-content: space-between;
            padding-top: 8px;
            
            span {
                font-size: 12px;
                color: #6b7280;
            }
        }
    }
}

.bar-chart-card {
    .bar-chart-container {
        display: flex;
        flex-direction: column;
        gap: 16px;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-radius: 12px;
        padding: 20px;
    }
    
    .bar-item {
        display: flex;
        align-items: center;
        gap: 12px;
        
        .bar-label {
            width: 60px;
            font-size: 13px;
            color: #374151;
            font-weight: 500;
        }
        
        .bar-track {
            flex: 1;
            height: 24px;
            background: #e2e8f0;
            border-radius: 12px;
            overflow: hidden;
            
            .bar-fill {
                height: 100%;
                border-radius: 12px;
                transition: width 0.5s ease;
                position: relative;
                
                &::after {
                    content: '';
                    position: absolute;
                    top: 0;
                    left: 0;
                    right: 0;
                    height: 50%;
                    background: linear-gradient(180deg, rgba(255,255,255,0.3) 0%, transparent 100%);
                    border-radius: 12px 12px 0 0;
                }
            }
        }
        
        .bar-value {
            width: 32px;
            font-size: 14px;
            font-weight: 600;
            color: #6366f1;
            text-align: right;
        }
    }
}

.session-card {
    .session-list {
        display: flex;
        flex-direction: column;
        gap: 12px;
    }
    
    .session-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-radius: 12px;
        cursor: pointer;
        transition: all 0.3s ease;
        
        &:hover {
            background: #e0e7ff;
            transform: translateX(4px);
        }
        
        .session-icon {
            width: 40px;
            height: 40px;
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 18px;
        }
        
        .session-info {
            flex: 1;
            
            .session-title {
                font-size: 14px;
                font-weight: 600;
                color: #1f2937;
                margin-bottom: 4px;
            }
            
            .session-preview {
                font-size: 13px;
                color: #6b7280;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }
        }
        
        .session-time {
            font-size: 12px;
            color: #9ca3af;
        }
    }
    
    .empty-state {
        text-align: center;
        padding: 32px 0;
        
        el-icon {
            font-size: 40px;
            color: #cbd5e1;
            margin-bottom: 12px;
        }
        
        p {
            font-size: 14px;
            color: #9ca3af;
            margin: 0;
        }
    }
}

@media (max-width: 1024px) {
    .profile-content {
        flex-direction: column;
    }
    
    .left-panel {
        width: 100%;
    }
    
    .stats-card .stats-grid {
        grid-template-columns: repeat(2, 1fr);
    }
    
    .chart-card .chart-container {
        flex-direction: column;
        text-align: center;
    }
    
    .chart-card .chart-legend {
        flex-direction: row;
        flex-wrap: wrap;
        justify-content: center;
    }
}

@media (max-width: 640px) {
    .stats-card .stats-grid {
        grid-template-columns: 1fr;
    }
}
</style>