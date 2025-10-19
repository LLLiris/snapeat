<template>
  <div class="test-api">
    <h1>API测试页面</h1>
    
    <div class="test-section">
      <h2>当前Session ID</h2>
      <p>{{ currentSessionId }}</p>
      <button @click="generateNewSession">生成新Session ID</button>
    </div>
    
    <div class="test-section">
      <h2>测试已知Session ID</h2>
      <select v-model="selectedSessionId">
        <option value="">选择一个已知的Session ID</option>
        <option value="935ca979-f756-449d-b725-f9b66699b948">935ca979-f756-449d-b725-f9b66699b948 (2条记录)</option>
        <option value="897d6d84-4ce0-4d74-a15f-30a6e2ea459c">897d6d84-4ce0-4d74-a15f-30a6e2ea459c (2条记录)</option>
        <option value="cd1e1e34-12b6-40b7-ae42-8145f947897d">cd1e1e34-12b6-40b7-ae42-8145f947897d (6条记录)</option>
      </select>
      <button @click="testKnownSession" :disabled="!selectedSessionId">测试已知Session</button>
    </div>
    
    <div class="test-section">
      <h2>API测试结果</h2>
      <div v-if="loading">加载中...</div>
      <div v-else-if="error" class="error">错误: {{ error }}</div>
      <div v-else-if="result">
        <h3>API响应:</h3>
        <pre>{{ JSON.stringify(result, null, 2) }}</pre>
      </div>
    </div>
    
    <div class="test-section">
      <h2>直接API调用测试</h2>
      <button @click="testDirectAPI">直接调用API</button>
    </div>
  </div>
</template>

<script>
import { getSessionId, resetSession } from '../utils/session'
import { analysisAPI } from '../api/analysis'
import axios from 'axios'

export default {
  name: 'TestAPI',
  data() {
    return {
      currentSessionId: '',
      selectedSessionId: '',
      loading: false,
      error: null,
      result: null
    }
  },
  mounted() {
    this.currentSessionId = getSessionId()
  },
  methods: {
    generateNewSession() {
      resetSession()
      this.currentSessionId = getSessionId()
    },
    
    async testKnownSession() {
      this.loading = true
      this.error = null
      this.result = null
      
      try {
        console.log('测试Session ID:', this.selectedSessionId)
        const response = await analysisAPI.getHistory(this.selectedSessionId)
        console.log('API响应:', response)
        this.result = response.data || response
      } catch (err) {
        console.error('API调用失败:', err)
        this.error = err.message
      } finally {
        this.loading = false
      }
    },
    
    async testDirectAPI() {
      this.loading = true
      this.error = null
      this.result = null
      
      try {
        // 直接调用API，不通过封装
        const sessionId = this.selectedSessionId || this.currentSessionId
        console.log('直接API调用，Session ID:', sessionId)
        
        const response = await axios.get(`/api/v1/analysis/history/${sessionId}`)
        console.log('直接API响应:', response)
        this.result = response.data
      } catch (err) {
        console.error('直接API调用失败:', err)
        this.error = err.response?.data?.detail || err.message
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.test-api {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.test-section {
  margin-bottom: 30px;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 8px;
}

.test-section h2 {
  margin-top: 0;
  color: #333;
}

button {
  padding: 10px 20px;
  margin: 10px 5px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

select {
  padding: 8px;
  margin: 10px;
  width: 400px;
}

.error {
  color: red;
  font-weight: bold;
}

pre {
  background-color: #f5f5f5;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
  white-space: pre-wrap;
}
</style>