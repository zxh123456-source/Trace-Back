/**
 * 错题统计工具函数
 * 所有统计计算均在前端完成，无需后端支持
 */

/**
 * 统计错题总数
 * @param {Array} mistakes - 错题列表
 * @returns {number} 错题总数
 */
export const countTotalMistakes = (mistakes) => {
  return mistakes?.length || 0
}

/**
 * 统计待复习错题数量
 * @param {Array} mistakes - 错题列表
 * @returns {number} 待复习数量
 */
export const countPendingReview = (mistakes) => {
  return mistakes?.filter(m => m.status === 'pending_review').length || 0
}

/**
 * 统计已掌握错题数量
 * @param {Array} mistakes - 错题列表
 * @returns {number} 已掌握数量
 */
export const countMastered = (mistakes) => {
  return mistakes?.filter(m => m.status === 'mastered').length || 0
}

/**
 * 计算正确率
 * @param {Array} mistakes - 错题列表
 * @returns {number} 正确率（百分比）
 */
export const calculateCorrectRate = (mistakes) => {
  const total = countTotalMistakes(mistakes)
  if (total === 0) return 0
  const mastered = countMastered(mistakes)
  return Math.round((mastered / total) * 100)
}

/**
 * 按标签统计错题数量
 * @param {Array} mistakes - 错题列表
 * @returns {Array} 标签统计数组 [{ name, value }]
 */
export const countByTags = (mistakes) => {
  const tagMap = {}
  
  mistakes?.forEach(mistake => {
    if (mistake.tags) {
      const tags = typeof mistake.tags === 'string' 
        ? mistake.tags.split(',').map(t => t.trim()).filter(Boolean)
        : mistake.tags
      
      tags.forEach(tag => {
        tagMap[tag] = (tagMap[tag] || 0) + 1
      })
    }
  })
  
  return Object.entries(tagMap)
    .map(([name, value]) => ({ name, value }))
    .sort((a, b) => b.value - a.value)
}

/**
 * 按类型统计错题数量
 * @param {Array} mistakes - 错题列表
 * @returns {Array} 类型统计数组 [{ name, value }]
 */
export const countByType = (mistakes) => {
  const typeMap = {}
  
  mistakes?.forEach(mistake => {
    const type = mistake.type || 'other'
    typeMap[type] = (typeMap[type] || 0) + 1
  })
  
  return Object.entries(typeMap)
    .map(([name, value]) => ({ name, value }))
    .sort((a, b) => b.value - a.value)
}

/**
 * 按日期统计错题数量（最近7天）
 * @param {Array} mistakes - 错题列表
 * @returns {Array} 日期统计数组 [{ date, count }]
 */
export const countByDate = (mistakes) => {
  const dateMap = {}
  const today = new Date()
  
  // 初始化最近7天的日期
  for (let i = 6; i >= 0; i--) {
    const date = new Date(today)
    date.setDate(date.getDate() - i)
    const dateStr = formatDate(date)
    dateMap[dateStr] = 0
  }
  
  mistakes?.forEach(mistake => {
    if (mistake.createdAt) {
      const dateStr = formatDate(new Date(mistake.createdAt))
      if (dateMap[dateStr] !== undefined) {
        dateMap[dateStr]++
      }
    }
  })
  
  return Object.entries(dateMap)
    .map(([date, count]) => ({ date, count }))
}

/**
 * 简单日期格式化
 * @param {Date} date - 日期对象
 * @returns {string} YYYY-MM-DD 格式的日期
 */
const formatDate = (date) => {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

/**
 * 获取错题统计概览
 * @param {Array} mistakes - 错题列表
 * @returns {Object} 统计概览对象
 */
export const getMistakeStatsOverview = (mistakes) => {
  return {
    total: countTotalMistakes(mistakes),
    pendingReview: countPendingReview(mistakes),
    mastered: countMastered(mistakes),
    correctRate: calculateCorrectRate(mistakes),
    tagDistribution: countByTags(mistakes),
    typeDistribution: countByType(mistakes),
    dailyTrend: countByDate(mistakes)
  }
}

/**
 * 搜索错题（前端过滤）
 * @param {Array} mistakes - 错题列表
 * @param {string} keyword - 搜索关键字
 * @returns {Array} 过滤后的错题列表
 */
export const searchMistakes = (mistakes, keyword) => {
  if (!keyword) return mistakes || []
  
  const lowerKeyword = keyword.toLowerCase()
  
  return mistakes?.filter(mistake => {
    const titleMatch = mistake.title?.toLowerCase().includes(lowerKeyword)
    const contentMatch = mistake.content?.toLowerCase().includes(lowerKeyword)
    const tagsMatch = typeof mistake.tags === 'string' 
      ? mistake.tags.toLowerCase().includes(lowerKeyword)
      : false
    
    return titleMatch || contentMatch || tagsMatch
  }) || []
}

/**
 * 过滤错题状态
 * @param {Array} mistakes - 错题列表
 * @param {string} status - 状态过滤条件
 * @returns {Array} 过滤后的错题列表
 */
export const filterByStatus = (mistakes, status) => {
  if (!status) return mistakes || []
  return mistakes?.filter(m => m.status === status) || []
}

/**
 * 过滤错题类型
 * @param {Array} mistakes - 错题列表
 * @param {string} type - 类型过滤条件
 * @returns {Array} 过滤后的错题列表
 */
export const filterByType = (mistakes, type) => {
  if (!type) return mistakes || []
  return mistakes?.filter(m => m.type === type) || []
}
