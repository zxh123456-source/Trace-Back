<template>
    <div class="login-page">
        <div class="card-wrapper">
            <div class="card-header">
                <h2 class="card-title">欢迎回来</h2>
                <p class="card-subtitle">请登录您的账户</p>
            </div>
            <el-form :model="form" class="login-form">
                <el-form-item>
                    <div class="input-wrapper">
                        <el-icon class="input-icon"><Message /></el-icon>
                        <el-input 
                            v-model="form.username" 
                            placeholder="邮箱" 
                            class="login-input"
                            prefix-icon="Message"
                        />
                    </div>
                </el-form-item>
                <el-form-item>
                    <div class="input-wrapper">
                        <el-icon class="input-icon"><Lock /></el-icon>
                        <el-input 
                            v-model="form.password" 
                            type="password" 
                            placeholder="密码" 
                            class="login-input"
                            prefix-icon="Lock"
                        />
                    </div>
                </el-form-item>
                <el-form-item class="form-actions">
                    <el-checkbox v-model="form.remember">记住我</el-checkbox>
                    <a href="#" class="forgot-link">忘记密码？</a>
                </el-form-item>
                <el-form-item>
                    <el-button 
                        type="primary" 
                        class="login-btn"
                        @click="handleLogin"
                        :loading="loading"
                    >
                        登录
                    </el-button>
                </el-form-item>
            </el-form>
            <div class="card-footer">
                <p>还没有账户？</p>
                <router-link to="/auth/register" class="register-link">立即注册</router-link>
            </div>
        </div>
    </div>
</template>
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '@/api/frontend'
import { Message, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const form = ref({
    username: 'guest@guest.com',
    password: '123456',
    remember: false
})

const handleLogin = () => {
    if (!form.value.username || !form.value.password) {
        ElMessage.error('请填写用户名和密码')
        return
    }
    
    loading.value = true
    
    login({
        email: form.value.username,  // 前端显示"用户名"，实际传 email
        password: form.value.password
    }).then(res => {
        console.log('登录响应:', res)
        // 响应拦截器对登录请求直接返回完整响应 {code, message, data}
        if (res && res.code === 200 && res.data && res.data.token) {
            localStorage.setItem('token', res.data.token)
            // 保存用户信息，包含 userType（默认普通用户=1）
            localStorage.setItem('userInfo', JSON.stringify({ 
                userId: res.data.user_id, 
                username: res.data.username,
                userType: 1  // 普通用户
            }))
            localStorage.setItem('userId', res.data.user_id)
            
            // 清除首次登录标记，确保下次登录时会自动创建会话
            localStorage.removeItem('firstLoginSessionCreated')
            
            ElMessage.success('登录成功')
            router.push('/consultation')
        } else {
            ElMessage.error(res.message || '登录失败，请检查用户名和密码')
        }
    }).catch(error => {
            console.error('登录失败:', error)
            ElMessage.error('登录失败，请检查用户名和密码')
        }).finally(() => {
        loading.value = false
    })
}
</script>
<style lang="scss" scoped>
.login-page {
    width: 100%;
    max-width: 420px;
    
    .card-wrapper {
        background: var(--bg-light);
        border-radius: 20px;
        padding: 48px;
        border: 1px solid var(--border-color);
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3), 0 0 40px rgba(99, 102, 241, 0.1);
        
        .card-header {
            text-align: center;
            margin-bottom: 40px;
            
            .card-title {
                font-size: 28px;
                font-weight: 700;
                color: var(--text-primary);
                margin-bottom: 8px;
            }
            
            .card-subtitle {
                font-size: 14px;
                color: var(--text-muted);
            }
        }
        
        .login-form {
            .input-wrapper {
                position: relative;
                
                .input-icon {
                    position: absolute;
                    left: 16px;
                    top: 50%;
                    transform: translateY(-50%);
                    color: var(--text-muted);
                    font-size: 16px;
                    z-index: 1;
                }
                
                .login-input {
                    padding-left: 48px;
                    background-color: var(--bg-card) !important;
                    border-color: var(--border-color) !important;
                    
                    .el-input__inner {
                        color: var(--text-primary) !important;
                        background-color: transparent !important;
                    }
                }
            }
            
            .form-actions {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 24px;
                
                .el-checkbox {
                    --el-checkbox-label-color: var(--text-secondary);
                    
                    .el-checkbox__input.is-checked .el-checkbox__inner {
                        background-color: var(--primary-color);
                        border-color: var(--primary-color);
                    }
                }
                
                .forgot-link {
                    color: var(--primary-light);
                    font-size: 14px;
                    text-decoration: none;
                    
                    &:hover {
                        text-decoration: underline;
                    }
                }
            }
            
            .login-btn {
                width: 100%;
                height: 48px;
                font-size: 16px;
                font-weight: 600;
                background: linear-gradient(135deg, var(--primary-color), var(--secondary-color)) !important;
                border: none !important;
                
                &:hover {
                    background: linear-gradient(135deg, var(--primary-dark), var(--primary-color)) !important;
                }
            }
        }
        
        .card-footer {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 8px;
            margin-top: 32px;
            padding-top: 24px;
            border-top: 1px solid var(--border-color);
            
            p {
                color: var(--text-muted);
                font-size: 14px;
            }
            
            .register-link {
                color: var(--primary-light);
                font-size: 14px;
                font-weight: 500;
                text-decoration: none;
                
                &:hover {
                    text-decoration: underline;
                }
            }
        }
    }
}
</style>
