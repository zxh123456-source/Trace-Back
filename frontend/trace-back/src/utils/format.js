import dayjs from 'dayjs'
import 'dayjs/locale/zh-cn'

dayjs.locale('zh-cn')

/**
 * 格式化时间
 * @param {string|Date} date - 日期对象或字符串
 * @param {string} format - 格式化字符串，默认 'YYYY-MM-DD HH:mm:ss'
 * @returns {string} 格式化后的时间字符串
 */
export const formatDate = (date, format = 'YYYY-MM-DD HH:mm:ss') => {
  if (!date) return '-'
  return dayjs(date).format(format)
}

/**
 * 格式化相对时间（如：刚刚、5分钟前、3天前）
 * @param {string|Date} date - 日期对象或字符串
 * @returns {string} 相对时间字符串
 */
export const formatRelativeTime = (date) => {
  if (!date) return '-'
  const now = dayjs()
  const diff = now.diff(dayjs(date), 'minute')
  
  if (diff < 1) return '刚刚'
  if (diff < 60) return `${diff}分钟前`
  if (diff < 1440) return `${Math.floor(diff / 60)}小时前`
  if (diff < 43200) return `${Math.floor(diff / 1440)}天前`
  return dayjs(date).format('YYYY-MM-DD')
}

/**
 * 格式化时间为日期（不含时间）
 * @param {string|Date} date - 日期对象或字符串
 * @returns {string} 格式化后的日期字符串
 */
export const formatDateOnly = (date) => {
  if (!date) return '-'
  return dayjs(date).format('YYYY-MM-DD')
}

/**
 * 格式化时间为时分秒
 * @param {string|Date} date - 日期对象或字符串
 * @returns {string} 格式化后的时间字符串
 */
export const formatTimeOnly = (date) => {
  if (!date) return '-'
  return dayjs(date).format('HH:mm:ss')
}

/**
 * 计算两个日期之间的天数
 * @param {string|Date} startDate - 开始日期
 * @param {string|Date} endDate - 结束日期
 * @returns {number} 天数差
 */
export const getDaysBetween = (startDate, endDate) => {
  return dayjs(endDate).diff(dayjs(startDate), 'day')
}
