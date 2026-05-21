<template>
  <div>
    <PageHead title="知识库管理" />
    <el-table :data="tableData" style="width: 100%">
        <el-table-column label="文件ID" width="120" >
            <template #default="scope">
               <el-avatar icon="document">{{scope.row.id}}</el-avatar>
            </template>
        </el-table-column>
        <el-table-column label="文件信息" >
            <template #default="scope">
              <div class="session-title"> {{scope.row.fileName}}</div>
              <div class="session-preview"> {{scope.row.description || '暂无描述'}}</div>
            </template>
         </el-table-column>
         <el-table-column prop="fileSize" label="文件大小" width="120" />
         <el-table-column prop="uploadTime" label="上传时间" width="150" />
         <el-table-column prop="status" label="状态" width="100" >
            <template #default="scope">
               <el-tag :type="scope.row.status === 'active' ? 'success' : 'warning'">
                  {{ scope.row.status === 'active' ? '已启用' : '未启用' }}
               </el-tag>
            </template>
         </el-table-column>
         <el-table-column label="操作" width="120" >
            <template #default="scope">
               <el-button type="primary" text @click="viewFileDetail(scope.row)">详情</el-button>
               <el-button type="danger" text @click="deleteFile(scope.row)">删除</el-button>
            </template>
          </el-table-column>
         </el-table>
         <el-pagination
            style="margin-top: 25px;"
            v-model:current-page="pagination.currentPage"
            v-model:page-size="pagination.size"
            :total="pagination.total"
            layout="prev, pager, next"
            @change="handleChange"
         />
         <el-dialog
          v-model="showDetailDialog"
          title="文件详情"
          width="70%"
         :close-on-click-modal="false"

          >
        <div class="session-detail">
          <div class="detail-header">
            <div class="detail-row">
              <div class="detail-label">文件名:</div>
              <div class="detail-value">{{ fileDetail.fileName }}</div>     
            </div>
            <div class="detail-row">
              <div class="detail-label">文件大小:</div>
              <div class="detail-value">{{ fileDetail.fileSize }}</div>     
            </div>
            <div class="detail-row">
              <div class="detail-label">上传时间:</div>
              <div class="detail-value">{{ fileDetail.uploadTime }}</div>     
            </div>
            <div class="detail-row">
              <div class="detail-label">状态:</div>
              <div class="detail-value">
                <el-tag :type="fileDetail.status === 'active' ? 'success' : 'warning'">
                  {{ fileDetail.status === 'active' ? '已启用' : '未启用' }}
               </el-tag>
              </div>     
            </div>
            <div class="detail-row">
              <div class="detail-label">描述:</div>
              <div class="detail-value">{{ fileDetail.description || '暂无描述' }}</div>     
            </div>
         </div>
          <div class="messages-container">
            <div class="messages-header">
              <h4>文件内容预览</h4>
            </div>
            <div class="messages-list" v-loading="loadingContent">
                <div class="file-content">
                  {{ fileContent }}
                </div>
             </div>
        </div>     
      </div>   
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
      </template>
        </el-dialog>
  </div>
</template>

<script setup>
import { ref,reactive,onMounted } from 'vue'
import PageHead from '@/components/PageHead.vue'
import { getKnowledgeBaseList, getFileDetail, deleteKnowledgeFile } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const tableData=ref([])


const pagination=reactive({
  currentPage:1,
  size:10,
  total:0
})

//文件详情
const fileDetail=ref({})
const fileContent=ref('')
const loadingContent=ref(false)
const showDetailDialog=ref(false)


const viewFileDetail=(row)=>{  
  loadingContent.value=true
  showDetailDialog.value=true
  fileDetail.value=row
    getFileDetail(row.id).then(res=>{
      loadingContent.value=false
      fileContent.value=res.content || '暂无内容预览'
    }).catch(() => {
      loadingContent.value=false
      fileContent.value='暂无内容预览'
    })
  }

const deleteFile=(row)=>{
  ElMessageBox.confirm('确定要删除该文件吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    deleteKnowledgeFile(row.id).then(() => {
      ElMessage.success('删除成功')
      handleSearch()
    }).catch(() => {
      ElMessage.error('删除失败')
    })
  })
}

const handleChange=(page)=>{
  pagination.currentPage=page
  handleSearch()
}

const handleSearch= async (formData)=>{
    getKnowledgeBaseList(pagination).then(res=>{
       const {records,total}=res
       tableData.value=records
       pagination.total=total
  }).catch(() => {
    // 使用Mock数据
    tableData.value = [
      { id: 'KB001', fileName: '数学公式汇总.md', description: '高中数学常用公式整理', fileSize: '12.5 KB', uploadTime: '2024-01-15 10:30', status: 'active' },
      { id: 'KB002', fileName: '物理知识点笔记.pdf', description: '力学和电磁学重点归纳', fileSize: '256.8 KB', uploadTime: '2024-01-14 15:20', status: 'active' },
      { id: 'KB003', fileName: '英语词汇表.txt', description: '高考英语核心词汇', fileSize: '45.2 KB', uploadTime: '2024-01-13 09:15', status: 'inactive' },
      { id: 'KB004', fileName: '化学方程式大全.docx', description: '高中化学全部方程式', fileSize: '189.3 KB', uploadTime: '2024-01-12 14:45', status: 'active' },
      { id: 'KB005', fileName: '历史事件时间线.xlsx', description: '中国近现代史时间线', fileSize: '89.6 KB', uploadTime: '2024-01-11 11:00', status: 'active' },
    ]
    pagination.total = 5
  })
 
}



onMounted(()=>{
     handleSearch()
})

</script>

<style lang="scss" scoped>

 .session-title {
    font-weight: 500;
    color: #333;
    margin-bottom: 4px;
  }
  .session-preview {
    font-size: 13px;
    color: #666;
    margin-bottom: 4px;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  :deep(.session-detail) {
    max-height: 70vh;
    overflow-y: auto;
    .detail-header {
      margin-bottom: 20px;
      padding: 16px;
      background: #f8f9fa;
      border-radius: 8px;
      border: 1px solid #e9ecef;
    }

    .detail-row {
      display: flex;
      align-items: center;
      margin-bottom: 8px;
      :last-child {
        margin-bottom: 0;
      }
      .detail-label {
        font-weight: 500;
        color: #495057;
        min-width: 80px;
        margin-right: 8px;
      }

      .detail-value {
        color: #333;
      }
    }
  }
  .messages-container {
    margin-top: 20px;
    .messages-header {
      margin-bottom: 16px;
      h4 {
        margin: 0;
        color: #333;
        font-size: 16px;
        font-weight: 500;
      }
    }
    .messages-list {
      max-height: 400px;
      overflow-y: auto;
      border: 1px solid #e9ecef;
      border-radius: 8px;
      padding: 16px;
      background: #fff;
      
      .file-content {
        color: #333;
        line-height: 1.8;
        white-space: pre-wrap;
        font-size: 14px;
        font-family: 'Courier New', Courier, monospace;
        word-break: break-all;
      }
    }
  }
</style>
