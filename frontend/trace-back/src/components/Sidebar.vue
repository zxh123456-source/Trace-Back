<template>
  <el-aside :width="isCollapse ? '64px' : '264px'" class="sidebar">
      <el-menu
        :collapse="isCollapse"
        :collapse-transition="false"
        default-active="dashboard"
        @open="handleOpen"
        @close="handleClose"
        class="menu-style"
        mode="vertical"
      >

      <div class="brand">
        <div class="logo-wrapper">
          <div class="logo-icon">
            <el-icon class="icon-inner"><DataAnalysis /></el-icon>
          </div>
        </div>
        <div v-show="!isCollapse" class="info-card">
          <h1 class="brand-title">TraceBack</h1>
          <p class="brand-subtitle">溯源系统</p>
        </div>
      </div>
        <el-menu-item v-for="item in menuItems" :key="item.path" :index="item.path" @click="selectmenu(item)">
          <el-icon><component :is="getIconComponent(item.meta.icon)" /></el-icon>
          <span>{{ item.meta.title }}</span>
        </el-menu-item>
        

      </el-menu>
  </el-aside>   
</template>
<script setup>
import { useRouter } from 'vue-router'
import { useAdminStore } from '@/stores/admin'
import { computed } from 'vue'
import { DataAnalysis, PieChart, ChatLineSquare, Message, User } from '@element-plus/icons-vue'

const router = useRouter()

const isCollapse = computed(() => useAdminStore().isCollapse)

const menuItems = computed(() => {
  const adminRoute = router.options.routes.find(r => r.path === '/admin')
  return adminRoute?.children || []
})

const iconComponents = {
  PieChart,
  ChatLineSquare,
  Message,
  User
}

const getIconComponent = (iconName) => {
  return iconComponents[iconName] || PieChart
}

const selectmenu = (item) => {
  router.push(`/admin/${item.path}`)
}
</script>
<style lang="scss" scoped>
.sidebar {
  background: linear-gradient(180deg, var(--bg-light) 0%, var(--bg-color) 100%) !important;
  border-right: 1px solid var(--border-color);
}

.menu-style {
  height: 100%;
  padding-top: 16px;
  
  .brand {
    display: flex;
    align-items: center;
    padding: 16px;
    border-bottom: 1px solid var(--border-color);
    margin-bottom: 16px;
    
    .logo-wrapper {
      flex-shrink: 0;
      
      .logo-icon {
        width: 48px;
        height: 48px;
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4);
        
        .icon-inner {
          font-size: 24px;
          color: #fff;
        }
      }
    }
    
    .info-card {
      margin-left: 12px;
      
      .brand-title {
        font-size: 22px;
        font-weight: 700;
        margin-bottom: 4px;
        background: linear-gradient(135deg, var(--primary-light), var(--accent-color));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }
      
      .brand-subtitle {
        font-size: 12px;
        color: var(--text-muted);
        letter-spacing: 1px;
      }
    }
  }
}
</style>
