<template>
  <div class="analysis-result">
    <div class="result-header">
      <h2>分析结果</h2>
      <p class="session-id">会话ID: {{ result.session_id }}</p>
    </div>
    
    <!-- AI描述 -->
    <div class="result-section">
      <h3>AI识别描述</h3>
      <p class="ai-description">{{ result.ai_description }}</p>
    </div>
    
    <!-- 识别的食物 -->
    <div class="result-section">
      <h3>识别的食物</h3>
      <div class="food-list">
        <span
          v-for="food in result.recognized_foods"
          :key="food"
          class="food-tag"
        >
          {{ food }}
        </span>
      </div>
    </div>
    
    <!-- 营养分析 -->
    <div class="result-section">
      <h3>营养分析</h3>
      <div class="nutrition-grid">
        <div
          v-for="nutrition in result.nutrition_analysis"
          :key="nutrition.food_name"
          class="nutrition-card"
        >
          <h4>{{ nutrition.food_name }}</h4>
          <div class="nutrition-details">
            <div class="nutrition-item">
              <span class="label">热量:</span>
              <span class="value">{{ nutrition.calories || 'N/A' }} kcal</span>
            </div>
            <div class="nutrition-item">
              <span class="label">蛋白质:</span>
              <span class="value">{{ nutrition.protein || 'N/A' }} g</span>
            </div>
            <div class="nutrition-item">
              <span class="label">脂肪:</span>
              <span class="value">{{ nutrition.fat || 'N/A' }} g</span>
            </div>
            <div class="nutrition-item">
              <span class="label">碳水化合物:</span>
              <span class="value">{{ nutrition.carbohydrates || 'N/A' }} g</span>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 总营养汇总 -->
    <div class="result-section">
      <h3>总营养汇总</h3>
      <div class="total-nutrition">
        <div class="total-item">
          <div class="total-label">总热量</div>
          <div class="total-value">{{ result.total_nutrition.calories || 0 }} kcal</div>
        </div>
        <div class="total-item">
          <div class="total-label">总蛋白质</div>
          <div class="total-value">{{ result.total_nutrition.protein || 0 }} g</div>
        </div>
        <div class="total-item">
          <div class="total-label">总脂肪</div>
          <div class="total-value">{{ result.total_nutrition.fat || 0 }} g</div>
        </div>
        <div class="total-item">
          <div class="total-label">总碳水化合物</div>
          <div class="total-value">{{ result.total_nutrition.carbohydrate || 0 }} g</div>
        </div>
      </div>
    </div>
    
    <!-- 分析信息 -->
    <div class="result-section">
      <h3>分析信息</h3>
      <div class="analysis-info">
        <p><strong>食物数量:</strong> {{ result.food_count }}</p>
        <p><strong>图片文件:</strong> {{ result.image_filename }}</p>
        <p><strong>分析时间:</strong> {{ formatDate(result.created_at) }}</p>
      </div>
    </div>
    
    <div class="result-actions">
      <button @click="$emit('reset')" class="reset-btn">
        重新分析
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AnalysisResult',
  props: {
    result: {
      type: Object,
      required: true
    }
  },
  emits: ['reset'],
  methods: {
    formatDate(dateString) {
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN')
    }
  }
}
</script>

<style scoped>
.analysis-result {
  width: 100%;
  max-width: 800px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.result-header {
  text-align: center;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #f0f0f0;
}

.result-header h2 {
  color: #333;
  margin-bottom: 0.5rem;
}

.session-id {
  color: #666;
  font-size: 0.9rem;
}

.result-section {
  margin-bottom: 2rem;
}

.result-section h3 {
  color: #333;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #eee;
}

.ai-description {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  border-left: 4px solid #667eea;
  font-style: italic;
  color: #555;
}

.food-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.food-tag {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 500;
}

.nutrition-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.nutrition-card {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 1.5rem;
  border: 1px solid #e9ecef;
}

.nutrition-card h4 {
  color: #333;
  margin-bottom: 1rem;
  text-align: center;
  font-size: 1.1rem;
}

.nutrition-details {
  display: grid;
  gap: 0.5rem;
}

.nutrition-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 0;
  border-bottom: 1px solid #eee;
}

.nutrition-item:last-child {
  border-bottom: none;
}

.label {
  font-weight: 500;
  color: #666;
}

.value {
  font-weight: 600;
  color: #333;
}

.total-nutrition {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
}

.total-item {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1.5rem;
  border-radius: 12px;
  text-align: center;
}

.total-label {
  font-size: 0.9rem;
  opacity: 0.9;
  margin-bottom: 0.5rem;
}

.total-value {
  font-size: 1.5rem;
  font-weight: 700;
}

.analysis-info {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.analysis-info p {
  margin: 0.5rem 0;
  color: #555;
}

.result-actions {
  text-align: center;
  margin-top: 2rem;
  padding-top: 1rem;
  border-top: 1px solid #eee;
}

.reset-btn {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
  color: white;
  border: none;
  padding: 1rem 2rem;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.reset-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(40, 167, 69, 0.4);
}
</style>