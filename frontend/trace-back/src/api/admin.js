import service from '@/utils/request'

export function login(data) {
    return service.post('/api/users/login', data)
}

export function register(data) {
    return service.post('/api/users/register', data)
}

export function getConsultationsPage(params) {
    return service.get('/api/sessions', { params })
}

export function getSessionDetail(sessionId) {
    return service.get('/api/messages', { params: { session_id: sessionId } })
}

export function getAnalyticsOverview() {
    return service.get('/data-analytics/overview')
}

export function getKnowledgeBaseList(params) {
    return service.get('/knowledge-base/files', { params })
}

export function getFileDetail(fileId) {
    return service.get(`/knowledge-base/files/${fileId}`)
}

export function deleteKnowledgeFile(fileId) {
    return service.delete(`/knowledge-base/files/${fileId}`)
}

export function logout() {
    return service.post('/user/logout')
}