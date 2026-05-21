<template>
    <div class="frontend-layout"> 
        <div class="sidebar">
            <!-- AI助手信息卡片 -->
            <div class="card ai-assistant-card">
                <div class="ai-assistant-info">
                    <div class="breathing-circle">
                        <el-icon class="ai-icon"><Message /></el-icon>
                    </div>
                    <h3 class="assistant-name">TraceBack AI助手</h3>
                    <div class="online-status">
                        <div class="status-dot"></div>
                        <span>溯源服务中</span>
                    </div>
                </div>
            </div>
            
            <!-- 导航菜单卡片 -->
            <div class="card nav-menu-card">
                <div class="nav-menu">
                    <div class="nav-title">导航菜单</div>
                    <div class="nav-items">
                        <router-link to="/consultation" class="nav-item" :class="{active: currentRoute === '/consultation'}">
                            <el-icon><Message /></el-icon>
                            <span>AI助手</span>
                        </router-link>
                        <router-link to="/wrong-questions" class="nav-item" :class="{active: currentRoute === '/wrong-questions'}">
                            <el-icon><Document /></el-icon>
                            <span>错题管理</span>
                        </router-link>
                        <router-link to="/knowledge-base" class="nav-item" :class="{active: currentRoute === '/knowledge-base'}">
                            <el-icon><Folder /></el-icon>
                            <span>私人知识库</span>
                        </router-link>
                        <router-link to="/history" class="nav-item" :class="{active: currentRoute === '/history'}">
                            <el-icon><Clock /></el-icon>
                            <span>历史记录</span>
                        </router-link>
                        <router-link to="/profile" class="nav-item" :class="{active: currentRoute === '/profile'}">
                            <el-icon><User /></el-icon>
                            <span>个人中心</span>
                        </router-link>
                    </div>
                </div>
            </div>
        </div>
        <div class="main-content">
            <router-view></router-view>
        </div>
    </div>
</template>
<script setup>
import { useRouter, useRoute } from 'vue-router'
import { ref, computed, onMounted } from 'vue'
import { logout } from '@/api/admin'
import { Message, Document, Folder, Clock, User } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const isLoggedIn = ref(false)

const currentRoute = computed(() => route.path)

const handleLogout = () => {
    logout().then(() => {
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        localStorage.removeItem('currentSessionId')
        localStorage.removeItem('firstLoginSessionCreated')
        router.push('/auth/login')
    }).catch(() => {
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        localStorage.removeItem('currentSessionId')
        localStorage.removeItem('firstLoginSessionCreated')
        router.push('/auth/login')
    })
}

onMounted(() => {
    isLoggedIn.value = localStorage.getItem('token') !== null
})
</script>
<style lang="scss" scoped>
.frontend-layout {
    min-height: 100vh;
    display: flex;
    background-color: #f5f5f5;
    
    .sidebar {
        width: 240px;
        min-height: 100vh;
        background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
        padding: 16px;
        display: flex;
        flex-direction: column;
        position: fixed;
        left: 0;
        top: 0;
        gap: 16px;
        
        .card {
            background: white;
            border-radius: 16px;
            padding: 20px;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
        }
        
        .ai-assistant-card {
            background: linear-gradient(135deg, #ffffff 0%, #fef3c7 100%);
            padding: 24px 16px;
            
            .ai-assistant-info {
                text-align: center;
                
                .breathing-circle {
                    width: 72px;
                    height: 72px;
                    margin: 0 auto 12px;
                    background: linear-gradient(135deg, #f97316 0%, #fb923c 100%);
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    box-shadow: 0 8px 24px rgba(249, 115, 22, 0.3);
                    animation: breathing 3s ease-in-out infinite;
                    
                    .ai-icon {
                        font-size: 32px;
                        color: #fff;
                    }
                }
                
                .assistant-name {
                    font-size: 18px;
                    font-weight: 700;
                    color: #ea580c;
                    margin: 0 0 8px 0;
                }
                
                .online-status {
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    gap: 6px;
                    font-size: 13px;
                    color: #16a34a;
                    
                    .status-dot {
                        width: 8px;
                        height: 8px;
                        background-color: #16a34a;
                        border-radius: 50%;
                        animation: pulse 2s ease-in-out infinite;
                    }
                }
            }
        }
        
        .nav-menu-card {
            flex: 1;
            
            .nav-menu {
                .nav-title {
                    font-size: 13px;
                    font-weight: 600;
                    color: #94a3b8;
                    margin-bottom: 12px;
                    padding-left: 8px;
                }
                
                .nav-items {
                    display: flex;
                    flex-direction: column;
                    gap: 4px;
                    
                    .nav-item {
                        display: flex;
                        align-items: center;
                        gap: 12px;
                        padding: 12px 14px;
                        border-radius: 12px;
                        color: #64748b;
                        font-size: 14px;
                        font-weight: 500;
                        text-decoration: none;
                        transition: all 0.2s ease;
                        
                        .el-icon {
                            font-size: 18px;
                            color: inherit;
                        }
                        
                        &:hover {
                            background-color: #f1f5f9;
                            color: #475569;
                        }
                        
                        &.active {
                            background: linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%);
                            color: #fff;
                            box-shadow: 0 4px 16px rgba(139, 92, 246, 0.3);
                            
                            .el-icon {
                                color: #fff;
                            }
                        }
                    }
                }
            }
        }
        
        .auth-card {
            .auth-section {
                display: flex;
                flex-direction: column;
                gap: 10px;
                
                .auth-link {
                    padding: 11px 16px;
                    border-radius: 8px;
                    color: #64748b;
                    font-size: 14px;
                    font-weight: 500;
                    text-decoration: none;
                    text-align: center;
                    transition: all 0.2s ease;
                    
                    &:hover {
                        background-color: #f1f5f9;
                    }
                    
                    &.register-btn {
                        .el-button {
                            width: 100%;
                            background: linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%);
                            border: none;
                            font-weight: 500;
                            &:hover {
                                background: linear-gradient(135deg, #7c3aed 0%, #8b5cf6 100%);
                            }
                        }
                    }
                }
                
                .logout-btn {
                    width: 100%;
                    padding: 11px 16px;
                    border-radius: 8px;
                    background-color: rgba(239, 68, 68, 0.1);
                    border: 1px solid rgba(239, 68, 68, 0.2);
                    color: #ef4444;
                    font-size: 14px;
                    font-weight: 500;
                    text-align: center;
                    transition: all 0.2s ease;
                    
                    &:hover {
                        background-color: rgba(239, 68, 68, 0.15);
                    }
                }
            }
        }
    }
    
    .main-content {
        flex: 1;
        margin-left: 240px;
        min-height: 100vh;
    }
}

@keyframes breathing {
    0%, 100% {
        transform: scale(1);
        box-shadow: 0 8px 24px rgba(249, 115, 22, 0.3);
    }
    50% {
        transform: scale(1.05);
        box-shadow: 0 12px 32px rgba(249, 115, 22, 0.4);
    }
}

@keyframes pulse {
    0%, 100% {
        opacity: 1;
    }
    50% {
        opacity: 0.5;
    }
}
</style>