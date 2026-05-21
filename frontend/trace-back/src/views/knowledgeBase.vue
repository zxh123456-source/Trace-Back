<template>
    <div class="knowledge-base-container">
        <!-- 页面头部 -->
        <div class="page-header">
            <h1>私人知识库</h1>
            <p>管理您的私人学习资料，支持文档上传和知识搜索</p>
        </div>

        <!-- 上传区域 -->
        <div class="upload-section">
            <el-card class="upload-card">
                <div class="upload-header">
                    <el-icon><Upload /></el-icon>
                    <span>上传文档</span>
                </div>
                <div 
                    class="upload-area" 
                    :class="{ 'drag-over': isDragOver }"
                    @dragover.prevent="isDragOver = true"
                    @dragleave="isDragOver = false"
                    @drop.prevent="handleDrop"
                    @click="triggerFileInput"
                >
                    <input 
                        ref="fileInput" 
                        type="file" 
                        class="file-input"
                        accept=".pdf,.txt,.md,.docx"
                        @change="handleFileSelect"
                    />
                    <el-icon class="upload-icon"><Folder /></el-icon>
                    <p>点击或拖拽文件到此处上传</p>
                    <p class="hint">支持 PDF、TXT、Markdown、DOCX 格式</p>
                </div>
                <div class="upload-info">
                    <el-tag type="info">上传的文档将仅对您可见</el-tag>
                </div>
            </el-card>
        </div>

        <!-- 上传表单弹窗 -->
        <el-dialog 
            v-model="showUploadForm" 
            title="文件信息填写" 
            :width="dialogWidth"
            :before-close="closeUploadForm"
            class="upload-form-dialog"
        >
            <el-form :model="uploadForm" label-width="100px" class="upload-form">
                <el-form-item label="文件名称" prop="fileName">
                    <el-input v-model="uploadForm.fileName" disabled class="disabled-input" />
                </el-form-item>
                <el-form-item label="标题" prop="title">
                    <el-input v-model="uploadForm.title" placeholder="请输入文档标题" />
                </el-form-item>
                <el-form-item label="章节" prop="chapter">
                    <el-input v-model="uploadForm.chapter" placeholder="请输入所属章节" />
                </el-form-item>
                <el-form-item label="难度" prop="difficulty">
                    <el-select v-model="uploadForm.difficulty" placeholder="请选择难度">
                        <el-option label="简单" value="easy" />
                        <el-option label="中等" value="medium" />
                        <el-option label="困难" value="hard" />
                    </el-select>
                </el-form-item>
                <el-form-item label="标签" prop="tags">
                    <el-input v-model="uploadForm.tagsInput" placeholder="多个标签用逗号分隔" />
                </el-form-item>
                <el-form-item label="来源" prop="source">
                    <el-input v-model="uploadForm.source" placeholder="请输入来源（如书名）" />
                </el-form-item>
                <el-form-item label="页码" prop="page">
                    <el-input v-model.number="uploadForm.page" type="number" placeholder="请输入页码" />
                </el-form-item>
                <el-form-item label="是否私有">
                    <el-switch v-model="uploadForm.isPrivate" active-text="私有" inactive-text="公共" />
                </el-form-item>
            </el-form>
            <template #footer>
                <el-button @click="closeUploadForm">取消</el-button>
                <el-button type="primary" @click="confirmUpload">确认上传</el-button>
            </template>
        </el-dialog>

        <!-- 标签页切换 -->
        <div class="tab-section">
            <el-tabs v-model="activeTab" @tab-change="switchTab" class="knowledge-tabs">
                <el-tab-pane label="知识列表" name="knowledge">
                    <span class="tab-count">{{ knowledgeList.length }}</span>
                </el-tab-pane>
                <el-tab-pane label="文件管理" name="files">
                    <span class="tab-count">{{ fileList.length }}</span>
                </el-tab-pane>
            </el-tabs>
            <el-button @click="refreshList" icon="Refresh" class="refresh-btn">刷新</el-button>
        </div>

        <!-- 搜索区域 -->
        <div v-if="activeTab === 'knowledge'" class="search-section">
            <el-input 
                v-model="searchQuery" 
                placeholder="搜索知识点..." 
                class="search-input"
                @keyup.enter="handleSearch"
            >
                <template #append>
                    <el-button @click="handleSearch" type="primary">搜索</el-button>
                </template>
            </el-input>
            <el-select 
                v-model="searchScope" 
                placeholder="搜索范围" 
                class="scope-select"
            >
                <el-option label="全部" value="all" />
                <el-option label="私人知识" :value="true" />
                <el-option label="公共知识" :value="false" />
            </el-select>
        </div>

        <!-- 知识列表 -->
        <div class="knowledge-list">
            <el-card v-for="item in knowledgeList" :key="item.knowledge_id" class="knowledge-card">
                <div class="knowledge-header">
                    <div class="knowledge-title">
                        <el-icon v-if="item.is_private" class="private-icon"><Lock /></el-icon>
                        <el-icon v-else class="public-icon"><Message /></el-icon>
                        <span>{{ item.title }}</span>
                    </div>
                    <el-tag :type="item.is_private ? 'warning' : 'success'">
                        {{ item.is_private ? '私人' : '公共' }}
                    </el-tag>
                </div>
                <div class="knowledge-content">
                    <p>{{ item.content?.slice(0, 200) }}{{ item.content?.length > 200 ? '...' : '' }}</p>
                </div>
                <div class="knowledge-footer">
                    <div class="knowledge-meta">
                        <span class="meta-item">
                            <el-icon><DataAnalysis /></el-icon>
                            {{ item.source || '未知来源' }}
                        </span>
                        <span class="meta-item">
                            <el-icon><Clock /></el-icon>
                            {{ formatDate(item.created_at) }}
                        </span>
                    </div>
                    <div class="knowledge-tags">
                        <el-tag 
                            v-for="tag in (item.tags || []).slice(0, 3)" 
                            :key="tag" 
                            size="small"
                        >
                            {{ tag }}
                        </el-tag>
                    </div>
                </div>
                <div class="knowledge-actions">
                    <el-button @click="viewDetail(item)" text type="primary">查看详情</el-button>
                    <el-button 
                        @click="deleteKnowledge(item.knowledge_id)" 
                        text type="danger"
                    >删除</el-button>
                </div>
            </el-card>
        </div>

        <!-- 文件列表 -->
        <div v-if="activeTab === 'files'" class="file-list">
            <el-card v-for="file in fileList" :key="file.id" class="file-card">
                <div class="file-header">
                    <div class="file-icon">
                        <el-icon><Document /></el-icon>
                    </div>
                    <div class="file-info">
                        <div class="file-name">{{ file.fileName }}</div>
                        <div class="file-meta">
                            <span>{{ formatFileSize(file.fileSize) }}</span>
                            <span>{{ formatDate(file.createdAt) }}</span>
                        </div>
                    </div>
                    <div class="file-tags">
                        <el-tag :type="file.source === 'private' ? 'warning' : 'success'" size="small">
                            {{ file.source === 'private' ? '私有' : '公共' }}
                        </el-tag>
                    </div>
                </div>
                <div class="file-actions">
                    <el-button @click="viewFileDetail(file)" text type="primary">查看详情</el-button>
                    <el-button @click="deleteFile(file)" text type="danger">删除</el-button>
                </div>
            </el-card>
        </div>

        <!-- 空状态 -->
        <div v-if="knowledgeList.length === 0 && activeTab === 'knowledge'" class="empty-state">
            <el-icon><Folder /></el-icon>
            <p>暂无知识内容</p>
            <p class="hint">上传文档或搜索知识点开始学习</p>
        </div>

        <!-- 文件列表空状态 -->
        <div v-if="fileList.length === 0 && activeTab === 'files'" class="empty-state">
            <el-icon><Folder /></el-icon>
            <p>暂无上传文件</p>
            <p class="hint">上传文档开始构建您的知识库</p>
        </div>

        <!-- 详情弹窗 -->
        <el-dialog 
            v-model="showDetail" 
            title="知识详情" 
            width="800px"
            :before-close="closeDetail"
        >
            <div v-if="currentKnowledge" class="detail-content">
                <div class="detail-header">
                    <div class="detail-title">
                        <el-icon v-if="currentKnowledge.is_private" class="private-icon"><Lock /></el-icon>
                        <el-icon v-else class="public-icon"><Message /></el-icon>
                        <span>{{ currentKnowledge.title }}</span>
                    </div>
                    <el-tag :type="currentKnowledge.is_private ? 'warning' : 'success'">
                        {{ currentKnowledge.is_private ? '私人知识' : '公共知识' }}
                    </el-tag>
                </div>
                <div class="detail-meta">
                    <span v-if="currentKnowledge.chapter" class="meta-item">
                        <el-icon><Folder /></el-icon>
                        {{ currentKnowledge.chapter }}
                    </span>
                    <span v-if="currentKnowledge.difficulty" class="meta-item">
                        <el-icon><PieChart /></el-icon>
                        {{ currentKnowledge.difficulty }}
                    </span>
                    <span v-if="currentKnowledge.source" class="meta-item">
                        <el-icon><DataAnalysis /></el-icon>
                        {{ currentKnowledge.source }}
                    </span>
                    <span v-if="currentKnowledge.page" class="meta-item">
                        <el-icon><Calendar /></el-icon>
                        第 {{ currentKnowledge.page }} 页
                    </span>
                </div>
                <div class="detail-tags">
                    <el-tag 
                        v-for="tag in (currentKnowledge.tags || [])" 
                        :key="tag" 
                        size="small"
                    >
                        {{ tag }}
                    </el-tag>
                </div>
                <div class="detail-body">
                    <p>{{ currentKnowledge.content }}</p>
                </div>
            </div>
        </el-dialog>

        <!-- 上传进度弹窗 -->
        <el-dialog
            v-model="showUploadProgress"
            title="上传进度"
            :close-on-click-modal="false"
            :show-close="false"
        >
            <el-progress :percentage="uploadProgress" />
            <p class="progress-text">{{ uploadProgress }}%</p>
        </el-dialog>

        <!-- 文件详情弹窗 -->
        <el-dialog
            v-model="showFileDetailDialog"
            title="文件详情"
            width="800px"
            :before-close="() => { showFileDetailDialog = false; currentFileDetail = null }"
        >
            <div v-loading="fileDetailLoading" v-if="currentFileDetail" class="file-detail-content">
                <div class="file-detail-info">
                    <div class="file-detail-row">
                        <label>文件名称</label>
                        <span>{{ currentFileDetail.fileName }}</span>
                    </div>
                    <div class="file-detail-row" v-if="currentFileDetail.fileType">
                        <label>文件类型</label>
                        <span>{{ currentFileDetail.fileType }}</span>
                    </div>
                    <div class="file-detail-row" v-if="currentFileDetail.fileSize">
                        <label>文件大小</label>
                        <span>{{ formatFileSize(currentFileDetail.fileSize) }}</span>
                    </div>
                    <div class="file-detail-row" v-if="currentFileDetail.createdAt">
                        <label>上传时间</label>
                        <span>{{ formatDate(currentFileDetail.createdAt) }}</span>
                    </div>
                </div>
                <div class="file-detail-content-section" v-if="currentFileDetail.content">
                    <label>文件内容</label>
                    <div class="file-content-preview">{{ currentFileDetail.content }}</div>
                </div>
            </div>
        </el-dialog>
    </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { 
    Upload, 
    Folder, 
    Lock, 
    Message, 
    Clock, 
    Document,
    PieChart,
    DataAnalysis,
    Calendar,
    Refresh
} from '@element-plus/icons-vue'
import { searchKnowledge, uploadFile, getKnowledgeInfo, submitKnowledge, getFileList, deleteFile as deleteFileApi, getFileContent, getFileContentFromPython, deleteKnowledgeApi } from '@/api/frontend'
import { ElMessage, ElMessageBox } from 'element-plus'

// 搜索相关
const searchQuery = ref('')
const searchScope = ref('all')
const knowledgeList = ref([])

// 文件列表相关
const fileList = ref([])
const activeTab = ref('knowledge') // 'knowledge' | 'files'

// 文件上传相关
const isDragOver = ref(false)
const fileInput = ref(null)
const showUploadProgress = ref(false)
const uploadProgress = ref(0)
const showUploadForm = ref(false)
const dialogWidth = ref('500px')
const currentFile = ref(null)

// 上传表单
const uploadForm = reactive({
    fileName: '',
    title: '',
    chapter: '',
    difficulty: 'medium',
    tagsInput: '',
    source: '',
    page: null,
    isPrivate: true
})

// 详情弹窗
const showDetail = ref(false)
const currentKnowledge = reactive({})

// 文件详情弹窗
const showFileDetailDialog = ref(false)
const currentFileDetail = ref(null)
const fileDetailLoading = ref(false)

// 加载知识库列表
const loadKnowledgeList = () => {
    const userId = localStorage.getItem('userId') || 'user_001'
    searchKnowledge({
        query: '',
        top_k: 20,
        user_id: userId
    }).then(res => {
        if (res && res.results && Array.isArray(res.results)) {
            knowledgeList.value = res.results
        } else {
            knowledgeList.value = []
        }
    }).catch(error => {
        console.error('获取知识库失败:', error)
        knowledgeList.value = []
        ElMessage.error('获取知识库失败，请稍后重试')
    })
}

// 加载文件列表
const loadFileList = () => {
    // 获取用户ID（优先从localStorage获取，开发测试时使用测试用户）
    const userId = localStorage.getItem('userId') || '7a948901-9f87-4037-a94c-d03490a58a0e'
    console.log('当前用户ID:', userId)
    
    getFileList({
        user_id: userId,
        page: 1,
        page_size: 20
    }).then(res => {
        console.log('文件列表响应:', res)
        if (res && res.files && Array.isArray(res.files)) {
            fileList.value = res.files
        } else {
            fileList.value = []
        }
    }).catch(error => {
        console.error('获取文件列表失败:', error)
        fileList.value = []
        ElMessage.error('获取文件列表失败，请稍后重试')
    })
}

// 触发文件选择
const triggerFileInput = () => {
    fileInput.value?.click()
}

// 处理文件选择
const handleFileSelect = (event) => {
    const file = event.target.files?.[0]
    if (file) {
        prepareUpload(file)
    }
}

// 处理拖拽上传
const handleDrop = (event) => {
    isDragOver.value = false
    const file = event.dataTransfer?.files?.[0]
    if (file) {
        prepareUpload(file)
    }
}

// 准备上传 - 弹出表单
const prepareUpload = (file) => {
    // 检查文件类型
    const validTypes = ['application/pdf', 'text/plain', 'text/markdown', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
    if (!validTypes.includes(file.type) && !['.pdf', '.txt', '.md', '.docx'].includes(file.name.split('.').pop().toLowerCase())) {
        ElMessage.error('不支持的文件格式，请上传 PDF、TXT、Markdown 或 DOCX 文件')
        return
    }
    
    // 保存当前文件
    currentFile.value = file
    
    // 初始化表单
    uploadForm.fileName = file.name
    uploadForm.title = file.name.replace(/\.[^/.]+$/, '')
    uploadForm.chapter = ''
    uploadForm.difficulty = 'medium'
    uploadForm.tagsInput = ''
    uploadForm.source = ''
    uploadForm.page = null
    uploadForm.isPrivate = true
    
    // 显示表单弹窗
    showUploadForm.value = true
}

// 关闭上传表单
const closeUploadForm = () => {
    showUploadForm.value = false
    currentFile.value = null
}

// 确认上传
    const confirmUpload = async () => {
        if (!currentFile.value) {
            ElMessage.error('未选择文件')
            return
        }
        
        showUploadForm.value = false
        showUploadProgress.value = true
        uploadProgress.value = 0
        
        // 模拟上传进度
        const progressInterval = setInterval(() => {
            uploadProgress.value += Math.random() * 30
            if (uploadProgress.value >= 90) {
                uploadProgress.value = 90
                clearInterval(progressInterval)
            }
        }, 300)
        
        try {
            const userId = localStorage.getItem('userId') || 'default_user'
            
            // 1. 先上传文件到Java后端
            const fileFormData = new FormData()
            fileFormData.append('file', currentFile.value)
            fileFormData.append('user_id', userId)
            fileFormData.append('is_private', uploadForm.isPrivate)
            
            const uploadResult = await uploadFile(fileFormData)
            console.log('文件上传结果:', uploadResult)
            
            // Java后端返回格式: { code: 200, data: { fileId, fileName, filePath, ... } }
            const fileRecord = uploadResult?.data || uploadResult
            const fileId = fileRecord?.fileId || fileRecord?.file_id || ''
            const fileName = fileRecord?.fileName || fileRecord?.file_name || currentFile.value.name
            
            if (!fileId) {
                throw new Error('文件上传失败，未获取到文件ID')
            }
            
            console.log(`文件上传成功: fileId=${fileId}, fileName=${fileName}`)
            
            // 将标签字符串转为数组
            const tagsArray = uploadForm.tagsInput 
                ? uploadForm.tagsInput.split(',').map(tag => tag.trim()).filter(tag => tag) 
                : []
            
            // 2. 提交知识资料到Python后端（使用file_id）
            const knowledgeData = {
                user_id: userId,
                title: uploadForm.title || fileName.replace(/\.[^/.]+$/, ''),
                chapter: uploadForm.chapter,
                difficulty: uploadForm.difficulty,
                tags: tagsArray,
                source: uploadForm.source || fileName,
                page: uploadForm.page,
                is_private: uploadForm.isPrivate,
                file_id: fileId
            }
            
            console.log('提交知识数据:', knowledgeData)
            const submitResult = await submitKnowledge(knowledgeData)
            console.log('提交知识结果:', submitResult)
            
            clearInterval(progressInterval)
            uploadProgress.value = 100
            
            setTimeout(() => {
                showUploadProgress.value = false
                ElMessage.success('文件上传成功！知识已添加到私人知识库')

                // 刷新知识列表和文件列表
                loadKnowledgeList()
                loadFileList()

                // 清空表单
                currentFile.value = null
            }, 500)
            
        } catch (error) {
            console.error('上传失败:', error)
            clearInterval(progressInterval)
            showUploadProgress.value = false
            ElMessage.error('上传失败，请重试: ' + (error.message || error))
            currentFile.value = null
        }
    }

// 搜索知识点
const handleSearch = async () => {
    if (!searchQuery.value.trim()) {
        // 显示默认数据
        loadKnowledgeList()
        return
    }

    try {
        const userId = localStorage.getItem('userId') || 'user_001'
        const result = await searchKnowledge({
            query: searchQuery.value,
            top_k: 10,
            user_id: userId
        })
        
        if (result.results && Array.isArray(result.results)) {
            knowledgeList.value = result.results
        } else {
            knowledgeList.value = []
        }
    } catch (error) {
        ElMessage.error('搜索失败，请重试')
        knowledgeList.value = []
    }
}

// 查看详情
const viewDetail = async (item) => {
    try {
        const userId = localStorage.getItem('userId') || 'default_user'
        // 从API获取详情
        const result = await getKnowledgeInfo(item.knowledge_id, userId)
        Object.assign(currentKnowledge, result)
        showDetail.value = true
    } catch (error) {
        console.error('获取详情失败:', error)
        // 如果API失败，使用本地数据
        Object.assign(currentKnowledge, item)
        showDetail.value = true
    }
}

// 关闭详情
const closeDetail = () => {
    showDetail.value = false
    Object.keys(currentKnowledge).forEach(key => delete currentKnowledge[key])
}

// 删除知识
const deleteKnowledge = async (knowledgeId) => {
    try {
        await ElMessageBox.confirm(
            '确定要删除这条知识吗？删除后无法恢复。',
            '确认删除',
            {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning'
            }
        )

        await deleteKnowledgeApi(knowledgeId)
        knowledgeList.value = knowledgeList.value.filter(item => item.knowledge_id !== knowledgeId)
        ElMessage.success('删除成功')
    } catch (error) {
        if (error !== 'cancel') {
            ElMessage.error('删除失败')
        }
    }
}

// 格式化日期
const formatDate = (dateStr) => {
    if (!dateStr) return ''
    const date = new Date(dateStr)
    return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
    })
}

// 格式化文件大小
const formatFileSize = (bytes) => {
    if (!bytes || bytes === 0) return '0 B'
    const k = 1024
    const sizes = ['B', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// 查看文件详情
const viewFileDetail = async (file) => {
    const fileId = file.fileId || file.id
    fileDetailLoading.value = true
    showFileDetailDialog.value = true
    currentFileDetail.value = { fileName: file.fileName, fileType: file.fileType, createdAt: file.createdAt, fileSize: file.fileSize }

    try {
        // DOCX/PDF文件走Python后端解析，其他走Java后端
        const fileName = (file.fileName || '').toLowerCase()
        const needsPython = fileName.endsWith('.docx') || fileName.endsWith('.pdf')
        let result
        if (needsPython) {
            const resp = await getFileContentFromPython(fileId)
            result = resp?.data || resp  // pythonService返回完整响应，取data字段
        } else {
            result = await getFileContent(fileId)
        }
        if (result) {
            currentFileDetail.value = {
                fileName: result.file_name || file.fileName,
                fileType: result.file_type || file.fileType,
                filePath: result.file_path || '',
                content: result.content || '无法读取文件内容',
                userId: result.user_id || '',
                createdAt: result.created_at || file.createdAt
            }
        }
    } catch (error) {
        console.error('获取文件内容失败:', error)
        currentFileDetail.value = {
            ...currentFileDetail.value,
            content: '获取文件内容失败: ' + (error.message || '未知错误')
        }
    } finally {
        fileDetailLoading.value = false
    }
}

// 删除文件
const deleteFile = async (file) => {
    try {
        await ElMessageBox.confirm(
            '确定要删除这个文件吗？删除后相关知识也会被移除。',
            '确认删除',
            {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning'
            }
        )
        
        // 调用后端删除接口
        const fileId = file.fileId || file.id
        await deleteFileApi(fileId)
        
        // 从列表中移除
        fileList.value = fileList.value.filter(item => item.id !== file.id)
        ElMessage.success('删除成功')
    } catch (error) {
        console.error('删除文件失败:', error)
        if (error.message !== 'cancel') {
            ElMessage.error('删除失败，请稍后重试')
        } else {
            ElMessage.info('已取消删除')
        }
    }
}

// 切换标签页
const switchTab = (tab) => {
    activeTab.value = tab
    if (tab === 'files') {
        loadFileList()
    }
}

// 刷新列表
const refreshList = () => {
    if (activeTab.value === 'knowledge') {
        loadKnowledgeList()
    } else {
        loadFileList()
    }
}

// 初始化
onMounted(() => {
    loadKnowledgeList()
    loadFileList()
})
</script>

<style lang="scss" scoped>
.knowledge-base-container {
    padding: 32px;
    min-height: 100vh;
    width: 100%;
    background: linear-gradient(135deg, #fafbfc 0%, #f7f9fc 50%, #f2f6fa 100%);
    box-sizing: border-box;

    .page-header {
        margin-bottom: 24px;
        padding: 24px 32px;
        background: linear-gradient(135deg, #06b6d4 0%, #10b981 50%, #14b8a6 100%);
        border-radius: 16px;
        box-shadow: 0 8px 32px rgba(6, 182, 212, 0.3);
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

    .upload-section {
        margin-bottom: 24px;
    }

    .upload-card {
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 50%, #f1f5f9 100%);
        border: 1px solid #e8f5ec;
    }

    .upload-header {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 600;
        color: #374151;
        margin-bottom: 16px;
    }

    .upload-area {
        border: 2px dashed #a8d5ba;
        border-radius: 12px;
        padding: 40px;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s ease;
        background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 50%, #d1fae5 100%);

        &:hover {
            border-color: #10b981;
            background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 50%, #86efac 100%);
        }

        &.drag-over {
            border-color: #059669;
            background: linear-gradient(135deg, #bbf7d0 0%, #86efac 50%, #4ade80 100%);
        }
    }

    .file-input {
        display: none;
    }

    .upload-icon {
        font-size: 48px;
        color: #9ca3af;
        margin-bottom: 16px;
    }

    .upload-area p {
        margin: 0 0 8px 0;
        color: #374151;
        font-size: 14px;
    }

    .hint {
        color: #9ca3af !important;
        font-size: 12px !important;
    }

    .upload-info {
        margin-top: 16px;
        text-align: center;
    }

    .tab-section {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 24px;

        .knowledge-tabs {
            flex: 1;

            :deep(.el-tabs__header) {
                margin: 0;
            }

            :deep(.el-tabs__item) {
                font-size: 14px;
                font-weight: 500;
                padding: 12px 24px;
                position: relative;
            }

            .tab-count {
                background: #10b981;
                color: #ffffff;
                font-size: 12px;
                padding: 2px 8px;
                border-radius: 10px;
                margin-left: 8px;
            }
        }

        .refresh-btn {
            margin-left: 16px;
        }
    }

    .search-section {
        display: flex;
        gap: 16px;
        align-items: center;
        margin-bottom: 24px;

        .search-input {
            width: 400px;
        }

        .scope-select {
            width: 150px;
        }
    }

    .knowledge-list {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
        gap: 20px;
        max-height: calc(100vh - 380px);
        overflow-y: auto;
        padding-right: 8px;
        
        &::-webkit-scrollbar {
            width: 6px;
        }
        &::-webkit-scrollbar-track {
            background: transparent;
        }
        &::-webkit-scrollbar-thumb {
            background: #d1d5db;
            border-radius: 3px;
            &:hover {
                background: #9ca3af;
            }
        }
    }

    .knowledge-card {
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
        overflow: hidden;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        background: linear-gradient(135deg, #fefefe 0%, #fafbfc 50%, #f5f7fa 100%);
        border: 1px solid #e8f5ec;

        &:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 24px rgba(16, 185, 129, 0.15);
            background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 50%, #d1fae5 100%);
        }
    }

    .knowledge-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
    }

    .knowledge-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 600;
        color: #1f2937;
    }

    .private-icon {
        color: #f59e0b;
    }

    .public-icon {
        color: #10b981;
    }

    .knowledge-content {
        margin-bottom: 16px;
        p {
            margin: 0;
            color: #4b5563;
            font-size: 14px;
            line-height: 1.6;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }
    }

    .knowledge-footer {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        padding-bottom: 12px;
        border-bottom: 1px solid #e5e7eb;
    }

    .knowledge-meta {
        display: flex;
        flex-direction: column;
        gap: 4px;
    }

    .meta-item {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 12px;
        color: #6b7280;
    }

    .knowledge-tags {
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
    }

    .knowledge-actions {
        display: flex;
        gap: 8px;
        justify-content: flex-end;
        margin-top: 12px;
    }

    .file-list {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
        gap: 20px;
        max-height: calc(100vh - 380px);
        overflow-y: auto;
        padding-right: 8px;

        &::-webkit-scrollbar {
            width: 6px;
        }
        &::-webkit-scrollbar-track {
            background: transparent;
        }
        &::-webkit-scrollbar-thumb {
            background: #d1d5db;
            border-radius: 3px;
            &:hover {
                background: #9ca3af;
            }
        }
    }

    .file-card {
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
        overflow: hidden;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        background: linear-gradient(135deg, #fefefe 0%, #fafbfc 50%, #f5f7fa 100%);
        border: 1px solid #e8f5ec;

        &:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 24px rgba(16, 185, 129, 0.15);
        }
    }

    .file-header {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 16px;
        padding-bottom: 16px;
        border-bottom: 1px solid #e5e7eb;
    }

    .file-icon {
        font-size: 40px;
        color: #10b981;
        width: 50px;
        height: 50px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
        border-radius: 12px;
    }

    .file-info {
        flex: 1;
    }

    .file-name {
        font-size: 15px;
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 4px;
    }

    .file-meta {
        display: flex;
        gap: 12px;
        font-size: 12px;
        color: #6b7280;
    }

    .file-tags {
        margin-left: auto;
    }

    .file-actions {
        display: flex;
        gap: 8px;
        justify-content: flex-end;
    }

    .empty-state {
        text-align: center;
        padding: 60px 0;

        :deep(.el-icon) {
            font-size: 64px;
            color: #d1d5db;
            margin-bottom: 16px;
        }

        p {
            margin: 0 0 8px 0;
            color: #6b7280;
            font-size: 16px;
        }

        .hint {
            font-size: 14px !important;
        }
    }

    .detail-content {
        .detail-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
            padding-bottom: 16px;
            border-bottom: 1px solid #e5e7eb;
        }

        .detail-title {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 20px;
            font-weight: 600;
            color: #1f2937;
        }

        .detail-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            margin-bottom: 16px;
        }

        .detail-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 20px;
        }

        .detail-body {
            p {
                margin: 0;
                color: #374151;
                font-size: 15px;
                line-height: 1.8;
                white-space: pre-wrap;
            }
        }
    }

    .file-detail-content {
        .file-detail-info {
            margin-bottom: 20px;
            padding-bottom: 20px;
            border-bottom: 1px solid #e5e7eb;
        }

        .file-detail-row {
            display: flex;
            align-items: center;
            margin-bottom: 12px;

            label {
                width: 80px;
                font-size: 14px;
                font-weight: 500;
                color: #6b7280;
                flex-shrink: 0;
            }

            span {
                font-size: 14px;
                color: #374151;
            }
        }

        .file-detail-content-section {
            label {
                display: block;
                font-size: 14px;
                font-weight: 500;
                color: #6b7280;
                margin-bottom: 12px;
            }

            .file-content-preview {
                background: #f9fafb;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                padding: 16px;
                max-height: 400px;
                overflow-y: auto;
                font-size: 14px;
                color: #374151;
                line-height: 1.8;
                white-space: pre-wrap;
                word-break: break-word;
            }
        }
    }

    .progress-text {
        text-align: center;
        margin-top: 12px;
        color: #6b7280;
        font-size: 14px;
    }

    .upload-form-dialog {
        :deep(.el-dialog) {
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(16, 185, 129, 0.2);
            background: linear-gradient(135deg, #ffffff 0%, #fafbfc 50%, #f1f5f9 100%);
            border: 1px solid #e8f5ec;
        }

        :deep(.el-dialog__header) {
            background: linear-gradient(135deg, #06b6d4 0%, #10b981 50%, #14b8a6 100%);
            border-radius: 16px 16px 0 0;
            padding: 20px 24px;

            .el-dialog__title {
                color: #ffffff;
                font-size: 18px;
                font-weight: 600;
            }

            .el-dialog__close {
                color: rgba(255, 255, 255, 0.8);
                &:hover {
                    color: #ffffff;
                }
            }
        }

        :deep(.el-dialog__body) {
            padding: 24px;
        }

        :deep(.el-dialog__footer) {
            padding: 16px 24px;
            border-top: 1px solid #e5e7eb;
            display: flex;
            justify-content: flex-end;
            gap: 12px;
        }
    }

    .upload-form {
        .disabled-input {
            background: #f3f4f6;
            cursor: not-allowed;
            color: #6b7280;
        }

        :deep(.el-form-item) {
            margin-bottom: 20px;

            .el-form-item__label {
                color: #374151;
                font-weight: 500;
            }

            .el-input, .el-select {
                width: 100%;
            }
        }
    }
}
</style>