import axios from 'axios'
import { getSessionId } from '../utils/session'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 60000  // 增加到60秒，给BLIP模型更多处理时间
})

export const analysisAPI = {
  // 分析图片（新的三步骤流程）
  async analyzeImage(imageData) {
    try {
      // 创建FormData
      const formData = new FormData()

      // 如果是base64格式，需要转换为文件
      if (imageData.image.startsWith('data:')) {
        const response = await fetch(imageData.image)
        const blob = await response.blob()
        formData.append('image', blob, 'image.jpg')
      } else {
        formData.append('image', imageData.image)
      }

      if (imageData.description) {
        formData.append('user_text', imageData.description)
      }

      // 添加session_id
      const sessionId = getSessionId()
      formData.append('session_id', sessionId)

      const response = await api.post('/analysis/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })

      return response.data
    } catch (error) {
      console.error('分析图片失败:', error)
      throw error
    }
  },

  // 上传图片进行分析（保持向后兼容）
  uploadImage(formData) {
    return api.post('/analysis/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  // 获取分析历史
  getHistory(sessionId) {
    return api.get(`/analysis/history/${sessionId}`)
  },

  // 获取分析详情
  getDetail(analysisId) {
    return api.get(`/analysis/detail/${analysisId}`)
  },

  // 清除会话数据
  clearSession(sessionId) {
    return api.delete(`/analysis/clear/${sessionId}`)
  }
}

export default api