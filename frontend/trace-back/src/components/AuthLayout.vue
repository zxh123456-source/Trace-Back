<template>
    <div class="auth-layout">
        <div class="left-section">
            <div class="feature-card">
                <div class="logo-section">
                    <div class="logo-icon">
                        <el-icon class="icon-inner"><DataAnalysis /></el-icon>
                    </div>
                    <h1 class="brand-title">TraceBack</h1>
                    <p class="brand-subtitle">溯源系统</p>
                </div>
                <div class="features">
                    <div class="feature-item">
                        <el-icon class="feature-icon"><Lock /></el-icon>
                        <div class="feature-content">
                            <h3>安全可靠</h3>
                            <p>企业级数据加密保护</p>
                        </div>
                    </div>
                    <div class="feature-item">
                        <el-icon class="feature-icon"><Timer /></el-icon>
                        <div class="feature-content">
                            <h3>高效溯源</h3>
                            <p>快速定位问题根源</p>
                        </div>
                    </div>
                    <div class="feature-item">
                        <el-icon class="feature-icon"><Platform /></el-icon>
                        <div class="feature-content">
                            <h3>智能分析</h3>
                            <p>AI驱动的数据分析</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <div class="right-section">
            <router-view></router-view>
        </div>
    </div>
</template>
<script setup>
import { DataAnalysis, Lock, Timer, Platform } from '@element-plus/icons-vue'
</script>
<style lang="scss" scoped>
.auth-layout {
    height: 100vh;
    display: flex;
    background: linear-gradient(135deg, var(--bg-color) 0%, #1e1b4b 50%, var(--bg-color) 100%);
    
    .left-section {
        flex: 1;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 60px;
        
        .feature-card {
            width: 100%;
            max-width: 420px;
            
            .logo-section {
                text-align: center;
                margin-bottom: 60px;
                
                .logo-icon {
                    width: 80px;
                    height: 80px;
                    margin: 0 auto 20px;
                    background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
                    border-radius: 20px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    box-shadow: 0 8px 30px rgba(99, 102, 241, 0.4);
                    
                    .icon-inner {
                        font-size: 40px;
                        color: #fff;
                    }
                }
                
                .brand-title {
                    font-size: 40px;
                    font-weight: 700;
                    background: linear-gradient(135deg, var(--primary-light), var(--accent-color));
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    background-clip: text;
                    margin-bottom: 8px;
                }
                
                .brand-subtitle {
                    font-size: 16px;
                    color: var(--text-muted);
                    letter-spacing: 2px;
                }
            }
            
            .features {
                display: flex;
                flex-direction: column;
                gap: 24px;
                
                .feature-item {
                    display: flex;
                    align-items: center;
                    gap: 16px;
                    padding: 20px;
                    background: rgba(30, 41, 59, 0.6);
                    border-radius: 12px;
                    border: 1px solid var(--border-color);
                    transition: all 0.3s ease;
                    
                    &:hover {
                        transform: translateX(8px);
                        border-color: var(--primary-color);
                        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.2);
                    }
                    
                    .feature-icon {
                        width: 48px;
                        height: 48px;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        background: linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(139, 92, 246, 0.2));
                        border-radius: 12px;
                        font-size: 24px;
                        color: var(--primary-light);
                    }
                    
                    .feature-content {
                        h3 {
                            font-size: 16px;
                            font-weight: 600;
                            color: var(--text-primary);
                            margin-bottom: 4px;
                        }
                        
                        p {
                            font-size: 13px;
                            color: var(--text-muted);
                        }
                    }
                }
            }
        }
    }
    
    .right-section {
        flex: 1;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 60px;
        background: rgba(30, 41, 59, 0.3);
        backdrop-filter: blur(10px);
    }
}
</style>
