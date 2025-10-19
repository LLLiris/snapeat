import api from './analysis.js'

export const planAPI = {
  // 生成个性化健康方案
  generatePlan(data) {
    return api.post('/plan/generate', data)
  },

  // 流式生成个性化健康方案
  async generatePlanStream(data, onChunk, onComplete, onError) {
    try {
      const response = await fetch('http://localhost:8000/api/v1/plan/generate-stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder('utf-8', { fatal: false, ignoreBOM: true })
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()

        if (done) {
          // 处理剩余的缓冲区内容
          if (buffer.trim()) {
            const lines = buffer.split('\n')
            for (const line of lines) {
              if (line.startsWith('data: ')) {
                const data = line.slice(6)
                if (data.trim() && data !== '[DONE]') {
                  onChunk && onChunk(data)
                }
              }
            }
          }
          onComplete && onComplete()
          break
        }

        // 解码字节流为文本，确保UTF-8正确处理
        const chunk = decoder.decode(value, { stream: true })
        buffer += chunk

        // 按行处理，保留不完整的行在缓冲区中
        const lines = buffer.split('\n')
        buffer = lines.pop() || '' // 保留最后一行（可能不完整）

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6) // 移除 'data: ' 前缀

            if (data === '[DONE]') {
              onComplete && onComplete()
              return
            }

            if (data.trim()) {
              try {
                // 尝试解析JSON数据
                const jsonData = JSON.parse(data)
                onChunk && onChunk(jsonData)
              } catch (e) {
                // 如果不是JSON，按文本处理
                console.log('非JSON数据:', data)
                onChunk && onChunk(data)
              }
            }
          }
        }
      }
    } catch (error) {
      console.error('流式生成方案失败:', error)
      onError && onError(error)
    }
  },

  // 获取用户的方案列表
  getPlanList(sessionId) {
    return api.get(`/plan/list/${sessionId}`)
  },

  // 获取方案详情
  getPlanDetail(planId) {
    return api.get(`/plan/detail/${planId}`)
  },

  // 删除方案
  deletePlan(planId) {
    return api.delete(`/plan/${planId}`)
  },

  // 下载PDF报告
  async downloadPDF(planId) {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/plan/${planId}/pdf`, {
        method: 'GET',
        headers: {
          'Accept': 'application/pdf',
        }
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      // 获取PDF文件的blob数据
      const blob = await response.blob()

      // 创建下载链接
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url

      // 设置文件名
      const timestamp = new Date().toISOString().slice(0, 19).replace(/[:-]/g, '')
      link.download = `健康方案报告_${timestamp}.pdf`

      // 触发下载
      document.body.appendChild(link)
      link.click()

      // 清理
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)

      return { success: true, message: 'PDF下载成功' }
    } catch (error) {
      console.error('下载PDF失败:', error)
      throw error
    }
  }
}