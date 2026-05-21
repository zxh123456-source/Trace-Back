<template>
  <div class="navbar">
      <div class="flex-box">
        <el-button @click="handleCollapse">
          <el-icon ><Expand /></el-icon>
        </el-button>
        <p class="page-title">{{ route.meta.title }}</p>
      </div>
      <div class="flex-box">
        <el-dropdown @command="handleCommand">
          <div class="flex-box">
              <el-avatar src="https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png"  />
              <p class="user-name">{{ userName || '管理员' }}</p>
              <el-icon ><ArrowDown /></el-icon>
         </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="layout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
  </div>
</template>
<script setup>
import {useAdminStore} from '@/stores/admin'
import {ref, computed} from 'vue'
import {useRouter,useRoute} from 'vue-router'
import {ElMessageBox} from 'element-plus'
import {logout} from '@/api/admin'
import { Expand, ArrowDown } from '@element-plus/icons-vue'

const router=useRouter()
const route=useRoute()

const userName = computed(() => {
  const userInfo = localStorage.getItem('userInfo')
  if (userInfo) {
    try {
      return JSON.parse(userInfo).username || '管理员'
    } catch {
      return '管理员'
    }
  }
  return '管理员'
})

const handleCommand=(command)=>{
  if(command==='layout'){
    ElMessageBox.confirm('确定退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      logout().then(res=>{
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        localStorage.removeItem('currentSessionId')
        localStorage.removeItem('firstLoginSessionCreated')
        return router.push('/auth/login')
      })
    })
  }
}
const handleCollapse=()=>{
  useAdminStore().toggleCollapse()
}
</script>
<style lang="scss" scoped>
.navbar {
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 24px;
    background: linear-gradient(90deg, var(--bg-light) 0%, rgba(99, 102, 241, 0.05) 100%);
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    border-bottom: 1px solid var(--border-color);
    
    .flex-box {
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    .page-title {
        font-size: 22px;
        font-weight: 600;
        margin-left: 16px;
        color: var(--text-primary);
    }
    
    .user-name {
        color: var(--text-secondary);
        margin: 0 8px;
        font-size: 14px;
    }
}
</style>
