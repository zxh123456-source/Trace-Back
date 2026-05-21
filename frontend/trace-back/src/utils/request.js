import axios from 'axios'
import { ElMessage } from 'element-plus'

// ==================== Java后端请求实例 ====================
const service = axios.create({
    baseURL: '/api', // 请求前缀（Java后端）
    timeout: 30000, // 请求超时时间（30秒）
})

// 请求拦截器
service.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token')
        if (token) {
            config.headers['token'] = token
        }
        // 调试日志：记录请求信息
        console.log('===== Java后端请求 =====')
        console.log('URL:', config.baseURL + (config.url || ''))
        console.log('Method:', config.method)
        console.log('Data:', config.data)
        console.log('Params:', config.params)
        return config
    },
    (error) => {
        return Promise.reject(error)
    }
)

// 响应拦截器
service.interceptors.response.use(
    (response) => {
        const { data, config } = response
        console.log('Java后端响应:', data);

        // 1. 登录请求：返回完整的data
        if (config.url?.includes('/login')) {
            return data;
        }

        // 2. Python后端接口直接返回（无code包装）
        if (config.url?.includes('/chat/') || config.url?.includes('/knowledge/')) {
            return data;
        }

        // 3. DELETE请求特殊处理（响应体可能为空）
        if (config.method === 'delete') {
            // DELETE请求成功时，data可能为空或只有code
            if (!data || typeof data !== 'object') {
                return data;
            }
            // 如果有code字段，按标准格式处理
            if (data.code !== undefined) {
                if (String(data.code) === '200') {
                    return data.data !== undefined ? data.data : null
                } else if (String(data.code) === '-1') {
                    ElMessage.error(data.message || data.msg || '操作失败')
                    return Promise.reject(new Error(data.message || data.msg || '操作失败'))
                }
            }
            return data;
        }

        // 4. 其他Java后端请求：兼容code的字符串/数字类型
        if (data && typeof data === 'object' && String(data.code) === '200') {
            return data.data !== undefined ? data.data : null
        }

        // 5. code=-1：业务错误处理（不清除token，只显示错误提示）
        if (data && typeof data === 'object' && String(data.code) === '-1') {
            // 检查是否是认证相关错误（token无效、过期等）
            const authErrorKeywords = ['token', '登录', '认证', '权限', '过期', 'invalid', 'expired', 'Unauthorized']
            const isAuthError = authErrorKeywords.some(keyword => 
                (data.message || data.msg || '').toLowerCase().includes(keyword.toLowerCase())
            )
            
            if (isAuthError) {
                localStorage.removeItem('token')
                localStorage.removeItem('userInfo')
                localStorage.removeItem('userId')
                localStorage.removeItem('currentSessionId')
                localStorage.removeItem('firstLoginSessionCreated')
                ElMessage.error(data.message || data.msg || '登录过期，请重新登录')
                window.location.href = '/auth/login'
            } else {
                // 业务错误：只显示错误提示，不清除token
                ElMessage.error(data.message || data.msg || '操作失败')
            }
            // 抛出异常，让前端Promise的catch能捕获到
            return Promise.reject(new Error(data.message || data.msg || '操作失败'))
        }

        // 6. 其他情况：直接返回data
        return data || []
    },
    (error) => {
        console.error('Java后端请求错误:', error);
        ElMessage.error('网络异常，请稍后重试')
        return Promise.reject(error)
    }
)

// ==================== Python后端请求实例 ====================
const pythonService = axios.create({
    baseURL: '/api', // 请求前缀（Python后端，通过nginx/api网关转发）
    timeout: 30000, // 请求超时时间（AI对话可能较长）
})

// 请求拦截器
pythonService.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token')
        if (token) {
            config.headers['token'] = token
        }
        return config
    },
    (error) => {
        return Promise.reject(error)
    }
)

// 响应拦截器
pythonService.interceptors.response.use(
    (response) => {
        const { data, config } = response
        console.log('Python后端响应:', data);

        // Python后端接口直接返回原始数据（无统一code包装）
        return data;
    },
    (error) => {
        console.error('Python后端请求错误:', error);
        if (error.response && error.response.data) {
            const msg = error.response.data.message || error.response.data.detail || '请求失败'
            ElMessage.error(msg)
        } else if (error.response && error.response.status === 400) {
            ElMessage.error('会话状态冲突，请先完成当前流程')
        } else {
            ElMessage.error('网络异常，请稍后重试')
        }
        return Promise.reject(error)
    }
)

export { service, pythonService }
export default service