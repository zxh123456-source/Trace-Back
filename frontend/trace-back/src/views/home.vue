<template>
    <div class="home-container">
       <div class="content">
        <div class="text">
                <h2 class="title">
                    追溯心灵的足迹<br/>
                    <span class="highlight-text">探索内心的本源</span>
                </h2>
                <p class="description">
                    在时光的长河中追溯，在心灵的深处探索，TraceBack助你找回真实的自我。
                </p>
                <div class="hero-actions">
                    <el-button size="large" @click="goToLogin">开始溯源之旅</el-button>
                    <el-button size="large" style="border-color: #fff" color="transparent">记录心灵轨迹</el-button>
                </div>
        </div>
        <div class="robot">
            <el-image style="width: 150px; height: 150px;" :src="iconUrl" alt="溯源机器人" class="robot-image" />
        </div>
       </div>
    </div>
     
</template>
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const iconUrl = new URL('@/assets/images/robot-fill.png', import.meta.url).href

const goToLogin = () => {
  router.push('/auth/login')
}
</script>

<style lang="scss" scoped>
    .home-container {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #06b6d4 100%);
    color: white;
    padding: 5rem 0;
    min-height: 100vh;
    width: 100%;
    position: absolute;
    top: 0;
    left: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    .content {
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 30px;
        .text {
            width: 500px;
            .title {
                font-size: 45px;
                font-weight: bold;
                margin-bottom: 15px;
                .highlight-text {
                    background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    background-clip: text;
                }
            }
            .hero-actions {
                margin-top: 30px;
            }
        }
        .robot {
            display: flex;
            justify-content: center;
            align-items: center;
            width: 260px;
            height: 260px;
            border-radius: 50%;
            border: 2px solid rgba(255, 255, 255, 0.2);
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.15) 0%, rgba(255, 255, 255, 0.05) 100%);
            box-shadow: 0 15px 35px rgba(99, 102, 241, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.3);
        }
    }
}

</style>