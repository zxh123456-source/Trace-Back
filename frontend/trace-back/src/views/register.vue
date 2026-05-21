<template>
    <div class="register-page">
        <div class="card-wrapper">
            <div class="card-header">
                <h2 class="card-title">创建账户</h2>
                <p class="card-subtitle">开启您的溯源之旅</p>
            </div>
            <el-form :model="form" class="register-form">
                <el-form-item>
                    <div class="input-wrapper">
                        <el-icon class="input-icon"><User /></el-icon>
                        <el-input 
                            v-model="form.username" 
                            placeholder="用户名" 
                            class="register-input"
                            prefix-icon="User"
                        />
                    </div>
                </el-form-item>
                <el-form-item>
                    <div class="input-wrapper">
                        <el-icon class="input-icon"><Message /></el-icon>
                        <el-input 
                            v-model="form.email" 
                            type="email" 
                            placeholder="邮箱" 
                            class="register-input"
                            prefix-icon="Mail"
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
                            class="register-input"
                            prefix-icon="Lock"
                        />
                    </div>
                </el-form-item>
                <el-form-item>
                    <div class="input-wrapper">
                        <el-icon class="input-icon"><Lock /></el-icon>
                        <el-input 
                            v-model="form.confirmPassword" 
                            type="password" 
                            placeholder="确认密码" 
                            class="register-input"
                            prefix-icon="Lock"
                        />
                    </div>
                </el-form-item>
                <el-form-item class="form-actions">
                    <el-checkbox v-model="form.agreed">
                        我已阅读并同意<a href="#" class="terms-link">服务条款</a>和<a href="#" class="terms-link">隐私政策</a>
                    </el-checkbox>
                </el-form-item>
                <el-form-item>
                    <el-button 
                        type="primary" 
                        class="register-btn"
                        @click="handleRegister"
                    >
                        注册
                    </el-button>
                </el-form-item>
            </el-form>
            <div class="card-footer">
                <p>已有账户？</p>
                <router-link to="/auth/login" class="login-link">立即登录</router-link>
            </div>
        </div>
    </div>
</template>
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '@/api/frontend'
import { User, Message, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const form = ref({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
    agreed: false
})

const handleRegister = () => {
    if (!form.value.username || !form.value.email || !form.value.password) {
        ElMessage.error('请填写完整信息')
        return
    }
    if (form.value.password !== form.value.confirmPassword) {
        ElMessage.error('两次输入的密码不一致')
        return
    }
    if (!form.value.agreed) {
        ElMessage.error('请先阅读并同意服务条款和隐私政策')
        return
    }
    
    loading.value = true
    
    register({
        username: form.value.username,
        email: form.value.email,
        password: form.value.password
    }).then(res => {
        console.log('注册响应:', res)
        // 响应拦截器已经处理了 code，成功时直接返回用户数据
        if (res && res.userId) {
            ElMessage.success('注册成功，请登录')
            router.push('/auth/login')
        } else {
            ElMessage.error('注册失败')
        }
    }).catch(error => {
        console.error('注册失败:', error)
        ElMessage.error('注册失败，请稍后重试')
    }).finally(() => {
        loading.value = false
    })
}
</script>
<style lang="scss" scoped>
.register-page {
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
        
        .register-form {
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
                
                .register-input {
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
                margin-bottom: 24px;
                
                .el-checkbox {
                    --el-checkbox-label-color: var(--text-secondary);
                    
                    .el-checkbox__input.is-checked .el-checkbox__inner {
                        background-color: var(--primary-color);
                        border-color: var(--primary-color);
                    }
                }
                
                .terms-link {
                    color: var(--primary-light);
                    text-decoration: none;
                    
                    &:hover {
                        text-decoration: underline;
                    }
                }
            }
            
            .register-btn {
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
            
            .login-link {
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
