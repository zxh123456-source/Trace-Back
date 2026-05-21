<template>
  <div class="backend-layout">
       <el-container class="main-container">
         <Sidebar />
       <el-container>
           <el-header>
            <Navbar />
          </el-header>
           <el-main class="main-content">
            <router-view class="content-container">
            </router-view>
           </el-main>
       </el-container>
       </el-container>
  </div>
</template>
<script setup>
import Sidebar from './Sidebar.vue'
import Navbar from './NavBar.vue'

</script>
<style lang="scss" scoped>
.backend-layout {
  height: 100vh;
  background-color: var(--bg-color);
  
  .el-header {
    height: 74px !important;
    background-color: var(--bg-light) !important;
  }
  
  .main-container {
    height: 100%;
    
    .content-container {
      padding: 24px;
      background-color: var(--bg-light);
      min-height: calc(100% - 74px);
      border-radius: 12px;
      margin: 16px;
      box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
  }
}
</style>
