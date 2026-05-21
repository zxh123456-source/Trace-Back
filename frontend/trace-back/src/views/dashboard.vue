<template>
  <div class="dashboard-container">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card>
          <div class="card-content">
              <div class="avatar users">
                <el-image style="width: 40px;height: 40px;" :src="iconUrl1" />
              </div>
              <div class="info"> 
                <p class="title">总用户数</p>
                <p class="number">{{aiData.systemOverview.totalUsers}}</p>
                <p class="subtitle-title">活跃用户：{{aiData.systemOverview.activeUsers}}</p>
              </div>
              
          </div>
        </el-card>
       </el-col>
      <el-col :span="6">
        <el-card>
          <div class="card-content">
              <div class="avatar like">
                <el-image style="width: 40px;height: 40px;" :src="iconUrl2" />
              </div>
              <div class="info"> 
                <p class="title">错题总数</p>
                <p class="number">{{aiData.systemOverview?.totalWrongQuestions || 0}}</p>
                <p class="subtitle-title">今日新增：{{aiData.systemOverview?.todayNewWrongQuestions || 0}}</p> 
              </div>    
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="card-content">
              <div class="avatar comments">
                <el-image style="width: 40px;height: 40px;" :src="iconUrl3" />
              </div>
              <div class="info"> 
                <p class="title">咨询会话</p>
                <p class="number">{{aiData.systemOverview?.totalSessions || 0}}</p>
                <p class="subtitle-title">今日新增：{{aiData.systemOverview?.todayNewSessions || 0}}</p> 
              </div>    
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="card-content">
              <div class="avatar smile">
                <el-image style="width: 40px;height: 40px;" :src="iconUrl4" />
              </div>
              <div class="info"> 
                <p class="title">正确率</p>
                <p class="number">{{aiData.systemOverview?.correctRate || 0}}%</p>
                <p class="subtitle-title">已掌握：{{aiData.systemOverview?.masteredCount || 0}} 题</p> 
              </div>    
          </div>
        </el-card>
      </el-col>
      
    </el-row>
    <el-row style="margin-top: 20px;" :gutter="20">
      <el-col :span="12">
        <el-card style="width:100%" >
          <template #header>
            <div class="card-header">错题趋势分析</div>
          </template>
          <div class="chart-content">
            <div ref="wrongQuestionChartRef" style="width: 100%; height: 100%;"></div>
          </div>
        </el-card>

      </el-col>
      <el-col :span="12">
        <el-card style="width:100%">
          <template #header>
            <div class="card-header">咨询会话统计</div>
          </template>
          <div class="chart-content">
            <div class="consultation-stats">
              <div class="stat-item">
                <div class="stat-label">总会话数</div>
                <div class="stat-value">{{aiData.consultationStats?.totalSessions || 0}}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">平均时长</div>
                <div class="stat-value">{{aiData.consultationStats?.avgDurationMinutes || 0}}</div>
              </div>
              <div class="stat-item">
                <div class="stat-label">咨询次数</div>
                <div class="stat-value">{{aiData.systemOverview?.activeUsers || 0}}</div>
              </div>
            </div>
            <div ref="consultationChartRef" style="width: 100%; height: 260px;"></div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-row style="margin-top: 20px;">
      <el-card style="width:100%" >
        <template #header>
          <div class="card-header">用户活跃度趋势</div>
        </template>
        <div class="chart-content">
          <div ref="userActivityChartRef" style="width: 100%; height: 260px;"></div>
        </div>
      </el-card>
    </el-row>
  </div>
</template>
<script setup>
import { ref ,onMounted} from 'vue'
import {getAnalyticsOverview} from '@/api/admin'
import * as echarts from 'echarts'


const iconUrl1=new URL('@/assets/images/users.png',import.meta.url).href
const iconUrl2=new URL('@/assets/images/like.png',import.meta.url).href
const iconUrl3=new URL('@/assets/images/comments.png',import.meta.url).href
const iconUrl4=new URL('@/assets/images/smile.png',import.meta.url).href

// Mock数据 - 用于后端未运行时展示页面
const mockData = {
  systemOverview: {
    totalUsers: 1258,
    activeUsers: 326,
    totalWrongQuestions: 2345,
    todayNewWrongQuestions: 45,
    totalSessions: 3421,
    todayNewSessions: 89,
    correctRate: 82,
    masteredCount: 1876
  },
  wrongQuestionTrend: [
    { date: '01-01', wrongCount: 45, reviewCount: 32 },
    { date: '01-02', wrongCount: 52, reviewCount: 38 },
    { date: '01-03', wrongCount: 38, reviewCount: 28 },
    { date: '01-04', wrongCount: 58, reviewCount: 42 },
    { date: '01-05', wrongCount: 48, reviewCount: 35 },
    { date: '01-06', wrongCount: 62, reviewCount: 48 },
    { date: '01-07', wrongCount: 55, reviewCount: 41 }
  ],
  consultationStats: {
    totalSessions: 3421,
    avgDurationMinutes: 25,
    dailyTrend: [
      { date: '01-01', sessions: 45, users: 38 },
      { date: '01-02', sessions: 52, users: 44 },
      { date: '01-03', sessions: 38, users: 32 },
      { date: '01-04', sessions: 58, users: 49 },
      { date: '01-05', sessions: 48, users: 41 },
      { date: '01-06', sessions: 62, users: 54 },
      { date: '01-07', sessions: 55, users: 47 }
    ]
  },
  userActivity: [
    { date: '01-01', activeUsers: 180, newUsers: 25, wrongQuestionUsers: 120, consultationUsers: 45 },
    { date: '01-02', activeUsers: 205, newUsers: 32, wrongQuestionUsers: 135, consultationUsers: 52 },
    { date: '01-03', activeUsers: 175, newUsers: 18, wrongQuestionUsers: 115, consultationUsers: 38 },
    { date: '01-04', activeUsers: 220, newUsers: 38, wrongQuestionUsers: 145, consultationUsers: 58 },
    { date: '01-05', activeUsers: 195, newUsers: 28, wrongQuestionUsers: 130, consultationUsers: 48 },
    { date: '01-06', activeUsers: 245, newUsers: 45, wrongQuestionUsers: 165, consultationUsers: 62 },
    { date: '01-07', activeUsers: 215, newUsers: 35, wrongQuestionUsers: 150, consultationUsers: 55 }
  ]
}

const aiData = ref(mockData)


//初始化图表
const initCharts=()=>{
  initWrongQuestionChart()
  initConsultationChart()
  initUserActivityChart()
}


//错题趋势
let wrongQuestionChart = null
const wrongQuestionChartRef = ref(null)
const initWrongQuestionChart=()=>{
  if(!wrongQuestionChartRef.value)return
  //销毁现有图表
  if(wrongQuestionChart){
    wrongQuestionChart.dispose()
  }
  //创建实例
  wrongQuestionChart = echarts.init(wrongQuestionChartRef.value)
  //获取错题趋势数据
  const TrendData=aiData.value.wrongQuestionTrend
  //配置项
  const option = {
  title: {
    text: '错题趋势分析',
    textStyle: {
      fontSize: 16,
      fontWeight: 600,
      color: '#2d3436'
    },
    left: 'center',
    top: 10
  },
  tooltip: { // 提示框
    trigger: 'axis', // 触发类型：坐标轴触发
    borderColor: '#22c55e',
    borderWidth: 1,
    textStyle: {
      color: '#2d3436'
    }
  },
  legend: { // 图例组件
    data: ['错题数量', '复习数量'],
    top: 40
  },
  grid: { // 设置显示容器位置
    left: '3%',
    right: '4%',
    bottom: '3%',
    top: 80
  },
  xAxis: {
    type: 'category',
    data: TrendData.map(item => item.date),
    axisLine: {
      lineStyle: {
        color: 'rgba(34, 197, 94, 0.3)'
      }
    }
  },
  yAxis: [
    {
      type: 'value',
      name: '错题数量',
      position: 'left',
      axisLabel: {
        color: '#636e72'
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(34, 197, 94, 0.3)'
        }
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(34, 197, 94, 0.1)'
        }
      }
    },
    {
      type: 'value',
      name: '复习数量',
      position: 'right',
      axisLabel: {
        color: '#636e72'
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(34, 197, 94, 0.3)'
        }
      },
      splitLine: {
        show: false
      }
    }
  ],
  series: [
    {
      name: '错题数量',
      type: 'line', // 折线图
      data: TrendData.map(item => item.wrongCount),
      smooth: true, // 平滑曲线
      lineStyle: {
        width: 3,
        color: '#ffeaa7'
      },
      itemStyle: {
        color: '#ffeaa7'
      }
    },
    {
      name: '复习数量',
      type: 'line', // 折线图
      data: TrendData.map(item => item.reviewCount),
      smooth: true,
      lineStyle: {
        width: 3,
        color: '#22c55e'
      },
      itemStyle: {
        color: '#22c55e'
      }
    }
  ]
}
  wrongQuestionChart.setOption(option)
}


//咨询会话统计
let consultationChart = null
const consultationChartRef = ref(null)
const initConsultationChart = () => {
  if(!consultationChartRef.value)return
  //销毁现有图表
  if(consultationChart){
    consultationChart.dispose()
  }
   //创建实例
  consultationChart = echarts.init(consultationChartRef.value)
  //获取数据
  const dailyTrend=aiData.value.consultationStats.dailyTrend
  const option = {
  title: {
    text: '咨询活动统计',
    textStyle: {
      fontSize: 16,
      fontWeight: 600,
      color: '#2d3436'
    },
    left: 'center',
    top: 10
  },
  tooltip: {
    trigger: 'axis',
    backgroundColor: 'rgba(255, 255, 255, 0.95)',
    borderColor: '#fab1a0',
    borderWidth: 1,
    textStyle: {
      color: '#2d3436'
    }
  },
  legend: {
    data: ['会话数量', '参与用户数'],
    top: 40,
    textStyle: {
      color: '#636e72'
    }
  },
  grid: {
    left: '3%',
    right: '4%',
    bottom: '3%',
    top: 80,
    containLabel: true
  },
  xAxis: {
    type: 'category',
    data: dailyTrend.map(item => item.date),
    axisLine: {
      lineStyle: {
        color: 'rgba(244, 162, 97, 0.3)'
      }
    },
    axisLabel: {
      color: '#636e72'
    }
  },
  yAxis: {
    type: 'value',
    axisLabel: {
      color: '#636e72'
    },
    axisLine: {
      lineStyle: {
        color: 'rgba(244, 162, 97, 0.3)'
      }
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(244, 162, 97, 0.1)'
      }
    }
  },
  series: [
    {
      name: '会话数量',
      type: 'bar',
      data: dailyTrend.map(item => item.sessionCount),
      itemStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: '#74b9ff' },
            { offset: 1, color: '#0984e3' }
          ]
        }
      },
      barWidth: '40%'
    },
    {
      name: '参与用户数',
      type: 'bar',
      data: dailyTrend.map(item => item.userCount),
      itemStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: '#fdcb6e' },
            { offset: 1, color: '#f39c12' }
          ]
        }
      },
      barWidth: '40%'
    }
  ]
}
  consultationChart.setOption(option)
}


//用户趋势统计
let userActivityChart = null
const userActivityChartRef = ref(null)
const initUserActivityChart = () => {
  if(!userActivityChartRef.value)return
  //销毁现有图表
  if(userActivityChart){
    userActivityChart.dispose()
  }
   //创建实例
  userActivityChart = echarts.init(userActivityChartRef.value)
  //获取数据
  const activityData=aiData.value.userActivity
 const option = {
  title: {
    text: '用户活跃度趋势',
    textStyle: {
      fontSize: 16,
      fontWeight: 600,
      color: '#2d3436'
    },
    left: 'center',
    top: 10
  },
  tooltip: {
    trigger: 'axis',
    backgroundColor: 'rgba(255, 255, 255, 0.95)',
    borderColor: '#fab1a0',
    borderWidth: 1,
    textStyle: {
      color: '#2d3436'
    }
  },
  legend: {
    data: ['活跃用户', '新增用户', '日记用户', '咨询用户'],
    top: 40,
    textStyle: {
      color: '#636e72'
    }
  },
  grid: {
    left: '3%',
    right: '4%',
    bottom: '3%',
    top: 80,
    containLabel: true
  },
  xAxis: {
    type: 'category',
    data: activityData.map(item => item.date),
    axisLine: {
      lineStyle: {
        color: 'rgba(244, 162, 97, 0.3)'
      }
    },
    axisLabel: {
      color: '#636e72'
    }
  },
  yAxis: {
    type: 'value',
    axisLabel: {
      color: '#636e72'
    },
    axisLine: {
      lineStyle: {
        color: 'rgba(244, 162, 97, 0.3)'
      }
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(244, 162, 97, 0.1)'
      }
    }
  },
  series: [
    {
      name: '活跃用户',
      type: 'line',
      data: activityData.map(item => item.activeUsers),
      smooth: true,
      lineStyle: {
        width: 3,
        color: '#a29bfe'
      },
      itemStyle: {
        color: '#a29bfe'
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(162, 155, 254, 0.4)' },
            { offset: 1, color: 'rgba(162, 155, 254, 0.1)' }
          ]
        }
      }
    },
    {
      name: '新增用户',
      type: 'line',
      data: activityData.map(item => item.newUsers),
      smooth: true,
      lineStyle: {
        width: 3,
        color: '#fdcb6e'
      },
      itemStyle: {
        color: '#fdcb6e'
      }
    },
    {
      name: '日记用户',
      type: 'line',
      data: activityData.map(item => item.diaryUsers),
      smooth: true,
      lineStyle: {
        width: 3,
        color: '#00b894'
      },
      itemStyle: {
        color: '#00b894'
      }
    },
    {
      name: '咨询用户',
      type: 'line',
      data: activityData.map(item => item.consultationUsers),
      smooth: true,
      lineStyle: {
        width: 3,
        color: '#fab1a0'
      },
      itemStyle: {
        color: '#fab1a0'
      }
    }
  ]
}

  userActivityChart.setOption(option)
}






onMounted(() => {
    // 先使用mock数据初始化图表
    initCharts()
    // 尝试从API获取真实数据，如果失败则保持mock数据
    getAnalyticsOverview().then(res => {
        console.log('API数据:', res)
        // 只有当API返回有效数据时才更新
        if (res && Object.keys(res).length > 0) {
            aiData.value = { ...mockData, ...res }
            initCharts()
        }
    }).catch(err => {
        console.log('API调用失败，使用mock数据:', err)
    })
})


</script>

<style lang="scss" scoped>
.dashboard-container {
  min-height: calc(100vh - 60px);
  padding: 24px;
  background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 50%, #d1fae5 100%);

  :deep(.el-card) {
    background: linear-gradient(135deg, #ffffff 0%, #fafbfc 50%, #f1f5f9 100%);
    border: 1px solid #d1fae5;
    border-radius: 16px;
    box-shadow: 0 4px 20px rgba(34, 197, 94, 0.1);
    transition: all 0.3s ease;

    &:hover {
      box-shadow: 0 8px 30px rgba(34, 197, 94, 0.15);
      transform: translateY(-2px);
    }
  }

  :deep(.el-card__header) {
    background: linear-gradient(135deg, #22c55e 0%, #16a34a 50%, #15803d 100%);
    border-radius: 16px 16px 0 0;
    padding: 16px 20px;
    margin: -1px -1px 0 -1px;
  }

  .card-content {
    display: flex;
    align-items: center;
    padding: 16px;
    .avatar {
      margin-right: 16px;
      width: 70px;
      height: 70px;
      border-radius: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 4px 15px rgba(34, 197, 94, 0.2);
      &.users {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
      }
      &.like {
        background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
      }
      &.comments {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
      }
      &.smile {
        background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%);
      }
    }
    .info {
      flex: 1;
      .title {
        font-size: 14px;
        color: #64748b;
        margin-bottom: 6px;
        font-weight: 500;
      }
      .number {
        font-size: 32px;
        font-weight: 800;
        color: #1f2937;
        margin-bottom: 4px;
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }
      .subtitle-title {
        font-size: 12px;
        color: #94a3b8;
      }
    }
  }
  .chart-content {
    padding: 24px;
    height: 300px;
    position: relative;

    canvas {
      width: 100% !important;
      height: 100% !important;
    }

    .consultation-stats {
      display: flex;
      justify-content: space-around;
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 1px solid #e5e7eb;

      .stat-item {
        text-align: center;

        .stat-label {
          font-size: 13px;
          color: #64748b;
          margin-bottom: 8px;
          font-weight: 500;
        }

        .stat-value {
          font-size: 28px;
          font-weight: 800;
          background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
        }
      }
    }
  }
  
  .card-header {
    font-size: 16px;
    font-weight: 600;
    color: #ffffff;
  }
}
</style>