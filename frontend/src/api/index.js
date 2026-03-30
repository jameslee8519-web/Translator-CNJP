import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const msg = err.response?.data?.detail || err.message || 'リクエストが失敗しました'
    return Promise.reject(new Error(msg))
  }
)

export const translateApi = {
  translate: (data) => api.post('/translate', data),
  detectLanguage: (text) => api.post('/detect-language', { text }),
}

export const historyApi = {
  list: (params) => api.get('/history', { params }),
  get: (id) => api.get(`/history/${id}`),
  revise: (id, revised_text) => api.post(`/history/${id}/revise`, { revised_text }),
  toggleFavorite: (id) => api.post(`/history/${id}/favorite`),
  delete: (id) => api.delete(`/history/${id}`),
}

export const glossaryApi = {
  list: (params) => api.get('/glossary', { params }),
  create: (data) => api.post('/glossary', data),
  update: (id, data) => api.put(`/glossary/${id}`, data),
  delete: (id) => api.delete(`/glossary/${id}`),
}

export const modelsApi = {
  list: () => api.get('/models'),
  create: (data) => api.post('/models', data),
  update: (id, data) => api.put(`/models/${id}`, data),
  delete: (id) => api.delete(`/models/${id}`),
  test: (id) => api.post(`/models/${id}/test`),
}

export default api
