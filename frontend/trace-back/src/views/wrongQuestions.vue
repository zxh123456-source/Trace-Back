<template>
    <div class="wrong-questions-container">
        <div class="page-header">
            <h1>错题管理</h1>
            <p>查看和管理您的错题记录</p>
        </div>
        
        <div class="stats-cards">
            <div class="stat-card">
                <div class="stat-icon error-icon">
                    <el-icon><PieChart /></el-icon>
                </div>
                <div class="stat-info">
                    <div class="stat-value">{{ wrongQuestions.length }}</div>
                    <div class="stat-label">错题总数</div>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon review-icon">
                    <el-icon><Refresh /></el-icon>
                </div>
                <div class="stat-info">
                    <div class="stat-value">{{ pendingReviewCount }}</div>
                    <div class="stat-label">待复习</div>
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-icon mastered-icon">
                    <el-icon><DataAnalysis /></el-icon>
                </div>
                <div class="stat-info">
                    <div class="stat-value">{{ masteredCount }}</div>
                    <div class="stat-label">已掌握</div>
                </div>
            </div>
        </div>

        <div class="filter-bar">
            <el-select v-model="filterStatus" placeholder="筛选状态" class="filter-select">
                <el-option label="全部" value="all" />
                <el-option label="待复习" value="pending" />
                <el-option label="已掌握" value="mastered" />
            </el-select>
            <el-input 
                v-model="searchKeyword" 
                placeholder="搜索题目..." 
                class="search-input"
            />
        </div>

        <div class="questions-list">
            <div 
                v-for="question in filteredQuestions" 
                :key="question.id" 
                class="question-card"
                :class="{mastered: question.status === 'mastered'}"
            >
                <div class="question-header">
                    <span class="question-type">{{ getQuestionTypeName(question.type) }}</span>
                    <span class="question-status" :class="isPendingStatus(question.status) ? 'pending' : question.status">
                        {{ isPendingStatus(question.status) ? '待复习' : '已掌握' }}
                    </span>
                </div>
                <div class="question-content">
                    <p>{{ question.content }}</p>
                </div>
                <div class="question-meta">
                    <span class="meta-item">
                        <el-icon><Calendar /></el-icon>
                        {{ question.createdAt }}
                    </span>
                    <span class="meta-item">
                        <el-icon><Document /></el-icon>
                        {{ question.category }}
                    </span>
                </div>
                <div class="question-actions">
                    <el-button size="small" @click="reviewQuestion(question)">
                        <el-icon><Message /></el-icon>
                        查看详情
                    </el-button>
                    <el-button 
                        size="small" 
                        type="primary" 
                        v-if="isPendingStatus(question.status)"
                        @click="markAsMastered(question)"
                    >
                        <el-icon><DataAnalysis /></el-icon>
                        标记掌握
                    </el-button>
                    <el-button 
                        size="small" 
                        type="warning" 
                        v-if="question.status === 'mastered'"
                        @click="markAsPending(question)"
                    >
                        <el-icon><Refresh /></el-icon>
                        忘记掌握
                    </el-button>
                    <el-button 
                        size="small" 
                        type="danger" 
                        @click="deleteQuestion(question)"
                    >
                        <el-icon><Delete /></el-icon>
                        删除
                    </el-button>
                </div>
            </div>

            <div v-if="filteredQuestions.length === 0" class="empty-state">
                <el-icon class="empty-icon"><Inbox /></el-icon>
                <p>暂无错题记录</p>
            </div>
        </div>

        <!-- 查看详情弹窗 -->
        <Teleport to="body">
            <div v-if="showDetailModal" class="modal-overlay" @click="closeDetailModal">
                <div class="modal-content detail-modal" @click.stop>
                    <div class="modal-header">
                        <h3>题目详情</h3>
                        <el-button @click="closeDetailModal" class="close-btn">
                            <el-icon><X /></el-icon>
                        </el-button>
                    </div>
                    <div class="modal-body" v-if="selectedQuestion">
                        <div class="detail-section">
                            <label>题目类型</label>
                            <span>{{ getQuestionTypeName(selectedQuestion.type) }}</span>
                        </div>
                        <div class="detail-section">
                            <label>题目内容</label>
                            <p>{{ selectedQuestion.content }}</p>
                        </div>
                        <div class="detail-section">
                            <label>错误上下文</label>
                            <p class="wrong-answer">{{ selectedQuestion.errorContext || '暂无' }}</p>
                        </div>
                        <div class="detail-section">
                            <label>知识点总结</label>
                            <p>{{ selectedQuestion.knowledgeSummary || '暂无' }}</p>
                        </div>
                        <div class="detail-section">
                            <label>检索知识来源</label>
                            <p class="knowledge-source">{{ selectedQuestion.knowledgeSource || '暂无' }}</p>
                        </div>
                        <div class="detail-section">
                            <label>来源文件</label>
                            <span class="file-name">{{ selectedQuestion.fileName || '暂无' }}</span>
                        </div>
                        <div class="detail-section">
                            <label>知识点章节</label>
                            <span>{{ selectedQuestion.chapter || '暂无' }}</span>
                        </div>
                        <div class="detail-section">
                            <label>难度等级</label>
                            <span :class="'difficulty-tag difficulty-' + (selectedQuestion.difficulty || 'unknown')">
                                {{ getDifficultyName(selectedQuestion.difficulty) }}
                            </span>
                        </div>
                        <div class="detail-section">
                            <label>知识点ID</label>
                            <span class="knowledge-id">{{ selectedQuestion.knowledgeId || '暂无' }}</span>
                        </div>
                        <div class="detail-section">
                            <label>匹配分数</label>
                            <span class="match-score">{{ selectedQuestion.matchScore ? selectedQuestion.matchScore.toFixed(2) : '0.00' }}</span>
                        </div>
                        <div class="detail-section">
                            <label>标签</label>
                            <div class="tags-container">
                                <span v-for="(tag, index) in (selectedQuestion.tags || '').split(',').filter(t => t.trim())" 
                                      :key="index" 
                                      class="tag-item">
                                    {{ tag.trim() }}
                                </span>
                                <span v-if="!selectedQuestion.tags || !selectedQuestion.tags.trim()" class="text-muted">暂无</span>
                            </div>
                        </div>
                        <div class="detail-section">
                            <label>相关知识</label>
                            <p class="related-knowledge">{{ selectedQuestion.relatedKnowledge || '暂无' }}</p>
                        </div>
                        <div class="detail-section">
                            <label>答案分析</label>
                            <p>{{ selectedQuestion.answerAnalysis || '暂无' }}</p>
                        </div>
                        <div class="detail-section">
                            <label>创建时间</label>
                            <span>{{ formatDateTime(selectedQuestion.createdAt) }}</span>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <el-button @click="closeDetailModal">关闭</el-button>
                    </div>
                </div>
            </div>
        </Teleport>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { 
    PieChart, 
    Refresh, 
    DataAnalysis, 
    Calendar,  
    Message, 
    Delete,
    Document
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getMistakes, deleteMistake, updateMistakeStatus } from '@/api/frontend'

// 调试日志
console.log('=== wrongQuestions.vue 加载中 ===')

// 错题数据（从API获取）
const wrongQuestions = ref([])
const loading = ref(false)

const filterStatus = ref('all')
const searchKeyword = ref('')
const showDetailModal = ref(false)
const selectedQuestion = ref(null)

// 判断是否为待复习状态（兼容旧数据的 pending_review）
const isPendingStatus = (status) => {
    return status === 'pending' || status === 'pending_review'
}

// 计算属性
const pendingReviewCount = computed(() => 
    wrongQuestions.value.filter(q => isPendingStatus(q.status)).length
)

const masteredCount = computed(() => 
    wrongQuestions.value.filter(q => q.status === 'mastered').length
)

const filteredQuestions = computed(() => {
    let result = wrongQuestions.value
    
    if (filterStatus.value !== 'all') {
        if (filterStatus.value === 'pending') {
            // 筛选待复习状态（兼容旧数据）
            result = result.filter(q => isPendingStatus(q.status))
        } else {
            result = result.filter(q => q.status === filterStatus.value)
        }
    }
    
    if (searchKeyword.value) {
        const keyword = searchKeyword.value.toLowerCase()
        result = result.filter(q => 
            q.content.toLowerCase().includes(keyword) ||
            q.category.toLowerCase().includes(keyword)
        )
    }
    
    return result
})

// 方法
const getQuestionTypeName = (type) => {
    const types = {
        single: '单选题',
        multiple: '多选题',
        judge: '判断题',
        fill: '填空题'
    }
    return types[type] || '其他'
}

const getDifficultyName = (difficulty) => {
    const difficulties = {
        easy: '简单',
        medium: '中等',
        hard: '困难',
        expert: '专家'
    }
    return difficulties[difficulty] || (difficulty || '未知')
}

const formatDateTime = (dateTime) => {
    if (!dateTime) return '暂无'
    // 处理不同格式的日期时间字符串
    const date = new Date(dateTime)
    if (isNaN(date.getTime())) return '暂无'
    
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    
    return `${year}-${month}-${day} ${hours}:${minutes}`
}

const reviewQuestion = (question) => {
    selectedQuestion.value = question
    showDetailModal.value = true
}

const closeDetailModal = () => {
    showDetailModal.value = false
    selectedQuestion.value = null
}

const markAsMastered = (question) => {
    updateMistakeStatus(question.id, 'mastered').then(res => {
        question.status = 'mastered'
        ElMessage.success('已标记为掌握')
    }).catch(error => {
        console.error('标记掌握失败:', error)
        ElMessage.error('标记失败')
    })
}

const markAsPending = (question) => {
    updateMistakeStatus(question.id, 'pending').then(res => {
        question.status = 'pending'
        ElMessage.success('已重新标记为待复习')
    }).catch(error => {
        console.error('标记待复习失败:', error)
        ElMessage.error('标记失败')
    })
}

const deleteQuestion = (question) => {
    deleteMistake(question.id).then(res => {
        const index = wrongQuestions.value.findIndex(q => q.id === question.id)
        if (index !== -1) {
            wrongQuestions.value.splice(index, 1)
            ElMessage.success('删除成功')
        }
    }).catch(error => {
        console.error('删除错题失败:', error)
        ElMessage.error('删除失败')
    })
}

const loadMistakes = () => {
    loading.value = true
    const userId = localStorage.getItem('userId') || 'default_user'
    getMistakes({ user_id: userId }).then(res => {
        console.log('获取错题列表响应:', res);
        // 响应拦截器已提取data，res直接是Page对象
        // Page对象包含: records, total, size, current等字段
        const data = res || {}
        const records = data.records || []
        wrongQuestions.value = records
        console.log('解析后的错题列表:', wrongQuestions.value);
    }).catch(error => {
        console.error('获取错题列表失败:', error)
        wrongQuestions.value = []
        ElMessage.error('获取错题列表失败，请稍后重试')
    }).finally(() => {
        loading.value = false
    })
}

onMounted(() => {
    console.log('=== wrongQuestions.vue 挂载成功 ===')
    loadMistakes()
})
</script>

<style scoped>
.wrong-questions-container {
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
    background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #6b8dd6 100%);
    border-radius: 16px;
    box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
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

.stats-cards {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-bottom: 24px;
    .stat-card {
        background: white;
        border-radius: 16px;
        padding: 20px;
        display: flex;
        align-items: center;
        gap: 16px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
        .stat-icon {
            width: 48px;
            height: 48px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            &.error-icon {
                background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
                color: #dc2626;
            }
            &.review-icon {
                background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
                color: #2563eb;
            }
            &.mastered-icon {
                background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%);
                color: #16a34a;
            }
        }
        .stat-info {
            .stat-value {
                font-size: 28px;
                font-weight: 700;
                color: #1f2937;
                margin-bottom: 4px;
            }
            .stat-label {
                font-size: 14px;
                color: #6b7280;
            }
        }
    }
}

.filter-bar {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
    .filter-select {
        width: 160px;
    }
    .search-input {
        width: 280px;
    }
}

.questions-list {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
    
    .question-card {
        background: white;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
        &:hover {
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
        }
        &.mastered {
            border-left: 4px solid #16a34a;
        }
        .question-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
            .question-type {
                padding: 4px 12px;
                background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
                color: white;
                border-radius: 20px;
                font-size: 12px;
                font-weight: 500;
            }
            .question-status {
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 12px;
                font-weight: 500;
                &.pending {
                    background: #fef3c7;
                    color: #d97706;
                }
                &.mastered {
                    background: #dcfce7;
                    color: #16a34a;
                }
            }
        }
        .question-content {
            margin-bottom: 12px;
            p {
                font-size: 15px;
                color: #374151;
                line-height: 1.6;
                margin: 0;
                display: -webkit-box;
                -webkit-line-clamp: 3;
                -webkit-box-orient: vertical;
                overflow: hidden;
            }
        }
        .question-meta {
            display: flex;
            gap: 16px;
            margin-bottom: 16px;
            .meta-item {
                display: flex;
                align-items: center;
                gap: 4px;
                font-size: 13px;
                color: #9ca3af;
                el-icon {
                    font-size: 14px;
                }
            }
        }
        .question-actions {
            display: flex;
            gap: 10px;
            justify-content: flex-end;
        }
    }
    .empty-state {
        grid-column: span 2;
        text-align: center;
        padding: 60px 0;
        .empty-icon {
            font-size: 48px;
            color: #cbd5e1;
            margin-bottom: 16px;
        }
        p {
            font-size: 16px;
            color: #9ca3af;
        }
    }
}

/* 弹窗样式 */
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
    animation: fadeIn 0.2s ease;
}
.modal-content {
    width: 90%;
    max-width: 600px;
    background: white;
    border-radius: 16px;
    overflow: hidden;
    animation: slideUp 0.3s ease;
    &.detail-modal {
        width: 800px;
        max-width: 90vw;
        height: 600px;
        max-height: 85vh;
        display: flex;
        flex-direction: column;
    }
    .modal-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 24px 32px;
        border-bottom: 1px solid #f3f4f6;
        h3 {
            font-size: 20px;
            font-weight: 600;
            color: #1f2937;
            margin: 0;
        }
        .close-btn {
            padding: 6px;
            border: none;
            background: transparent;
            color: #9ca3af;
            &:hover {
                color: #374151;
                background: #f3f4f6;
            }
        }
    }
    .modal-body {
        padding: 32px;
        flex: 1;
        overflow-y: auto;
        overflow-x: hidden;
        .detail-section {
            margin-bottom: 28px;
            label {
                display: block;
                font-size: 14px;
                font-weight: 500;
                color: #6b7280;
                margin-bottom: 12px;
            }
            p {
                font-size: 16px;
                color: #374151;
                line-height: 1.6;
                margin: 0;
                &.wrong-answer {
                    color: #dc2626;
                    background: #fef2f2;
                    padding: 12px;
                    border-radius: 8px;
                }
                &.correct-answer {
                    color: #16a34a;
                    background: #f0fdf4;
                    padding: 12px;
                    border-radius: 8px;
                }
                &.knowledge-source {
                    color: #3b82f6;
                    background: #eff6ff;
                    padding: 12px;
                    border-radius: 8px;
                    font-style: italic;
                }
            }
            span {
                font-size: 15px;
                color: #374151;
            }
            .tags-container {
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
            }
            .tag-item {
                padding: 4px 12px;
                background: #e0e7ff;
                color: #4338ca;
                border-radius: 16px;
                font-size: 13px;
            }
            .text-muted {
                color: #9ca3af;
                font-size: 14px;
            }
            p.related-knowledge {
                color: #6366f1;
                background: #f0f1ff;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
            }
        }
    }
    .modal-footer {
        padding: 16px 24px;
        border-top: 1px solid #f3f4f6;
        display: flex;
        justify-content: flex-end;
    }
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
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

@media (max-width: 768px) {
    .stats-cards {
        grid-template-columns: 1fr;
    }
    .questions-list {
        grid-template-columns: 1fr;
        .empty-state {
            grid-column: span 1;
        }
    }
    .filter-bar {
        flex-direction: column;
        .filter-select, .search-input {
            width: 100%;
        }
    }
}
</style>
