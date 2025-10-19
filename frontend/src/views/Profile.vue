<template>
  <div class="profile-container">
    <!-- 个人信息卡片 -->
    <div class="profile-card">
      <div class="card-header">
        <div class="header-content">
          <h2 class="card-title">个人档案</h2>
          <p class="card-subtitle">管理您的健康信息和营养目标</p>
        </div>
        <div class="header-actions">
          <button class="action-button" @click="toggleEdit">
            {{ isEditing ? '保存' : '编辑' }}
          </button>
          <button class="action-button secondary" @click="confirmClearSession">
            重置
          </button>
        </div>
      </div>

      <div class="profile-content">
        <!-- 健康目标 -->
        <div class="info-section">
          <h3 class="section-title">健康目标</h3>
          <div class="goal-selector">
            <select 
              v-if="isEditing" 
              class="goal-select" 
              v-model="healthGoal">
              <option value="健康减重">健康减重</option>
              <option value="增肌塑形">增肌塑形</option>
              <option value="维持体重">维持体重</option>
              <option value="营养均衡">营养均衡</option>
              <option value="控制血糖">控制血糖</option>
              <option value="改善体质">改善体质</option>
            </select>
            <div v-else class="goal-display">{{ healthGoal || '健康减重' }}</div>
          </div>
        </div>

        <!-- 身体数据 -->
        <div class="info-section">
          <h3 class="section-title">身体数据</h3>
          <div class="metrics-grid">
            <div class="metric-item">
              <label class="metric-label">身高 (cm)</label>
              <input 
                class="metric-input" 
                type="number" 
                :disabled="!isEditing" 
                v-model.number="heightCm"
                placeholder="170"
                min="100"
                max="250" />
            </div>
            <div class="metric-item">
              <label class="metric-label">体重 (kg)</label>
              <input 
                class="metric-input" 
                type="number" 
                :disabled="!isEditing" 
                v-model.number="weightKg"
                placeholder="65"
                min="30"
                max="200" />
            </div>
            <div class="metric-item">
              <label class="metric-label">年龄</label>
              <input 
                class="metric-input" 
                type="number" 
                :disabled="!isEditing" 
                v-model.number="age"
                placeholder="25"
                min="10"
                max="120" />
            </div>
            <div class="metric-item">
              <label class="metric-label">性别</label>
              <select 
                class="metric-input" 
                :disabled="!isEditing" 
                v-model="gender">
                <option value="">请选择性别</option>
                <option value="male">男</option>
                <option value="female">女</option>
              </select>
            </div>
            <div class="metric-item">
              <label class="metric-label">您的日常活动水平</label>
              <select 
                class="metric-input" 
                :disabled="!isEditing" 
                v-model.number="activityLevel">
                <option :value="1.2">久坐 / 基本不运动 - 办公室工作，很少或没有体育锻炼</option>
                <option :value="1.375">轻度活跃 - 每周进行1-3天的轻度运动或体力工作</option>
                <option :value="1.55">中度活跃 (推荐) - 每周进行3-5天的中等强度运动</option>
                <option :value="1.725">非常活跃 - 每周进行6-7天的高强度运动</option>
                <option :value="1.9">极其活跃 - 从事高强度体力劳动或专业训练</option>
              </select>
            </div>
            <div class="metric-item dietary-preferences-item">
              <label class="metric-label">饮食偏好</label>
              <!-- 展示模式：标签形式 -->
              <div v-if="!isEditing" class="dietary-preferences-display">
                <div v-if="dietaryPreferences.length > 0 || allergens" class="preferences-tags">
                  <span 
                    v-for="preference in dietaryPreferences" 
                    :key="preference" 
                    class="preference-tag"
                  >
                    {{ getPreferenceLabel(preference) }}
                  </span>
                  <span v-if="allergens" class="preference-tag allergen-tag">
                    过敏源: {{ allergens }}
                  </span>
                </div>
                <div v-else class="no-preferences">
                  暂无特殊饮食偏好
                </div>
              </div>
              <!-- 编辑模式：多选框 -->
              <div v-else class="dietary-preferences-edit">
                <div class="checkbox-group">
                  <label class="checkbox-item">
                    <input 
                      type="checkbox" 
                      value="vegetarian" 
                      v-model="dietaryPreferences"
                      class="checkbox-input"
                    />
                    <span class="checkbox-label">素食 (Vegetarian)</span>
                  </label>
                  <label class="checkbox-item">
                    <input 
                      type="checkbox" 
                      value="vegan" 
                      v-model="dietaryPreferences"
                      class="checkbox-input"
                    />
                    <span class="checkbox-label">严格素食 (Vegan)</span>
                  </label>
                  <label class="checkbox-item">
                    <input 
                      type="checkbox" 
                      value="gluten-free" 
                      v-model="dietaryPreferences"
                      class="checkbox-input"
                    />
                    <span class="checkbox-label">无麸质 (Gluten-Free)</span>
                  </label>
                  <label class="checkbox-item">
                    <input 
                      type="checkbox" 
                      value="low-carb" 
                      v-model="dietaryPreferences"
                      class="checkbox-input"
                    />
                    <span class="checkbox-label">低碳水 (Low-Carb)</span>
                  </label>
                </div>
                <div class="allergens-section">
                  <label class="allergen-label">其他过敏源:</label>
                  <input 
                    v-model="allergens" 
                    type="text" 
                    class="allergen-input"
                    placeholder="例如：坚果、海鲜、乳制品等"
                  />
                </div>
              </div>
            </div>
            <div class="metric-item">
              <label class="metric-label">目标体重 (kg)</label>
              <input 
                class="metric-input" 
                type="number" 
                :disabled="!isEditing" 
                v-model.number="targetWeightKg"
                placeholder="60"
                min="30"
                max="200" />
            </div>
            <div class="metric-item">
              <label class="metric-label">BMI</label>
              <div class="metric-display">{{ bmi }}</div>
            </div>
          </div>
        </div>

        <!-- 营养目标 -->
        <div class="info-section">
          <h3 class="section-title">每日营养目标</h3>
          <div class="nutrition-grid">
            <div class="nutrition-item">
              <label class="nutrition-label">热量 (kcal)</label>
              <input 
                class="nutrition-input" 
                type="number" 
                :disabled="!isEditing" 
                v-model.number="nutritionGoals.calories"
                placeholder="2000"
                min="800"
                max="5000" />
            </div>
            <div class="nutrition-item">
              <label class="nutrition-label">蛋白质 (g)</label>
              <input 
                class="nutrition-input" 
                type="number" 
                :disabled="!isEditing" 
                v-model.number="nutritionGoals.protein"
                placeholder="60"
                min="20"
                max="300" />
            </div>
            <div class="nutrition-item">
              <label class="nutrition-label">脂肪 (g)</label>
              <input 
                class="nutrition-input" 
                type="number" 
                :disabled="!isEditing" 
                v-model.number="nutritionGoals.fat"
                placeholder="55"
                min="10"
                max="200" />
            </div>
          </div>
          <div class="nutrition-tips" v-if="isEditing">
            <div class="tips-content">
              <h4>营养建议</h4>
              <ul>
                <li>蛋白质：建议每公斤体重摄入1.2-1.6g</li>
                <li>脂肪：建议占总热量的20-35%</li>
                <li>热量：基于您的身高体重和目标自动计算</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- AI健康引擎卡片 -->
    <div class="ai-engine-card">
      <div class="card-header">
        <div class="header-content">
          <h2 class="card-title">AI健康引擎</h2>
          <p class="card-subtitle">基于科学公式为您量身定制健康目标</p>
        </div>
      </div>

      <div class="engine-content">
        <!-- 代谢数据 -->
        <div class="metabolism-section">
          <h3 class="section-title">代谢数据</h3>
          <div class="metabolism-cards">
            <div class="metabolism-card">
              <div class="card-info">
                <div class="card-value">{{ calculatedBMR }}</div>
                <div class="card-unit">kcal/天</div>
                <div class="card-label">基础代谢率</div>
                <div class="card-desc">维持生命所需的基础热量</div>
              </div>
            </div>
            
            <div class="metabolism-card">
              <div class="card-info">
                <div class="card-value">{{ calculatedTDEE }}</div>
                <div class="card-unit">kcal/天</div>
                <div class="card-label">每日总消耗</div>
                <div class="card-desc">考虑活动量的实际消耗</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 智能推荐 -->
        <div class="recommendations-section">
          <h3 class="section-title">智能推荐</h3>
          <div class="goal-selector-section">
            <label class="selector-label">选择健康目标：</label>
            <select v-model="selectedHealthGoal" @change="updateNutritionGoals" class="goal-select">
              <option value="健康减重">健康减重</option>
              <option value="增肌塑形">增肌塑形</option>
              <option value="维持体重">维持体重</option>
              <option value="营养均衡">营养均衡</option>
              <option value="控制血糖">控制血糖</option>
              <option value="改善体质">改善体质</option>
            </select>
          </div>

          <div class="recommended-goals">
            <div class="goal-card">
              <div class="goal-info">
                <div class="goal-value" :class="{ 'updating': isUpdatingGoals }">
                  {{ recommendedGoals.calories }}
                </div>
                <div class="goal-unit">kcal</div>
                <div class="goal-label">推荐热量</div>
              </div>
            </div>

            <div class="goal-card">
              <div class="goal-info">
                <div class="goal-value" :class="{ 'updating': isUpdatingGoals }">
                  {{ recommendedGoals.protein }}
                </div>
                <div class="goal-unit">g</div>
                <div class="goal-label">推荐蛋白质</div>
              </div>
            </div>

            <div class="goal-card">
              <div class="goal-info">
                <div class="goal-value" :class="{ 'updating': isUpdatingGoals }">
                  {{ recommendedGoals.fat }}
                </div>
                <div class="goal-unit">g</div>
                <div class="goal-label">推荐脂肪</div>
              </div>
            </div>
          </div>

          <div class="goal-explanation">
            <div class="explanation-content">
              <h4>目标说明</h4>
              <p>{{ getGoalExplanation() }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 健康档案卡片 -->
    <div class="health-archive-card">
      <div class="card-header">
        <div class="header-content">
          <h2 class="card-title">健康档案</h2>
          <p class="card-subtitle">您的完整营养分析历史与AI健康建议</p>
        </div>
        <div class="header-actions">
          <select v-model="historyFilter" @change="filterHistory" class="filter-select">
            <option value="all">全部记录</option>
            <option value="today">今天</option>
            <option value="week">本周</option>
            <option value="month">本月</option>
          </select>
        </div>
      </div>

      <div class="archive-content">
        <!-- 加载状态 -->
        <div class="loading-state" v-if="isLoading">
          <div class="loading-spinner"></div>
          <p>正在加载健康档案...</p>
        </div>

        <!-- 错误状态 -->
        <div class="error-state" v-else-if="errorMessage">
          <div class="error-icon">⚠️</div>
          <p class="error-message">{{ errorMessage }}</p>
          <button class="retry-button" @click="loadHistoryRecords">重新加载</button>
        </div>

        <!-- 健康档案记录列表 -->
        <div class="archive-list" v-else-if="filteredHistory.length > 0">
          <div 
            class="archive-record" 
            v-for="record in filteredHistory" 
            :key="record.id"
            :class="{ 'expanded': expandedRecords.includes(record.id) }"
          >
            <!-- 记录卡片主体 -->
            <div class="record-card" @click="toggleRecordExpansion(record.id)">
              <!-- 左侧：时间戳 -->
              <div class="record-timestamp">
                <div class="timestamp-day">{{ formatDay(record.created_at) }}</div>
                <div class="timestamp-month">{{ formatMonth(record.created_at) }}</div>
              </div>
              
              <!-- 中部：核心信息 -->
              <div class="record-core-info">
                <!-- 食物图片缩略图 -->
                <div class="food-thumbnail">
                  <img 
                    v-if="record.image_url" 
                    :src="record.image_url" 
                    :alt="record.recognized_foods ? record.recognized_foods.join('、') : '食物图片'"
                    class="thumbnail-image"
                    @error="handleImageError"
                  />
                  <div v-else class="thumbnail-placeholder">
                    <span class="placeholder-icon">🍽️</span>
                  </div>
                </div>
                
                <!-- 食物信息 -->
                <div class="food-info">
                  <h4 class="food-names">
                    {{ (record.recognized_foods || []).join('、') || '未识别食物' }}
                  </h4>
                  <p class="analysis-time">{{ formatDetailTime(record.created_at) }}</p>
                  
                  <!-- 核心营养素徽章 -->
                  <div class="nutrition-badges">
                    <span class="nutrition-badge calories">
                      {{ Math.round(record.total_calories || 0) }} kcal
                    </span>
                    <span class="nutrition-badge protein">
                      {{ Math.round(record.total_protein || 0) }}g 蛋白质
                    </span>
                    <span class="nutrition-badge carbs">
                      {{ Math.round(record.total_carbohydrates || 0) }}g 碳水
                    </span>
                  </div>
                </div>
              </div>
              
              <!-- 右侧：操作指示器 -->
              <div class="record-indicator">
                <div class="expand-arrow" :class="{ 'rotated': expandedRecords.includes(record.id) }">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="9,18 15,12 9,6"></polyline>
                  </svg>
                </div>
              </div>
            </div>

            <!-- 详情视图（展开内容） -->
            <div class="record-details" v-if="expandedRecords.includes(record.id)">
              <div class="details-content">
                <!-- 完整营养分析 -->
                <div class="nutrition-analysis">
                  <h5 class="analysis-title">
                    <span class="title-icon">📊</span>
                    营养成分分析
                  </h5>
                  <div class="nutrition-grid">
                    <div class="nutrition-item">
                      <span class="nutrition-label">热量</span>
                      <span class="nutrition-value">{{ Math.round(record.total_calories || 0) }} kcal</span>
                    </div>
                    <div class="nutrition-item">
                      <span class="nutrition-label">蛋白质</span>
                      <span class="nutrition-value">{{ Math.round(record.total_protein || 0) }} g</span>
                    </div>
                    <div class="nutrition-item">
                      <span class="nutrition-label">碳水化合物</span>
                      <span class="nutrition-value">{{ Math.round(record.total_carbohydrates || 0) }} g</span>
                    </div>
                    <div class="nutrition-item">
                      <span class="nutrition-label">脂肪</span>
                      <span class="nutrition-value">{{ Math.round(record.total_fat || 0) }} g</span>
                    </div>
                    <div class="nutrition-item">
                      <span class="nutrition-label">纤维</span>
                      <span class="nutrition-value">{{ Math.round(record.total_fiber || 0) }} g</span>
                    </div>
                    <div class="nutrition-item">
                      <span class="nutrition-label">糖分</span>
                      <span class="nutrition-value">{{ Math.round(record.total_sugar || 0) }} g</span>
                    </div>
                  </div>
                </div>

                <!-- AI健康建议 -->
                <div class="health-suggestions" v-if="record.ai_analysis">
                  <h5 class="analysis-title">
                    <span class="title-icon">🤖</span>
                    AI个性化建议
                  </h5>
                  <div class="suggestions-content">
                    <div class="suggestion-section" v-if="record.ai_analysis.nutritional_analysis">
                      <h6 class="suggestion-subtitle">营养评估</h6>
                      <p class="suggestion-text">{{ record.ai_analysis.nutritional_analysis }}</p>
                    </div>
                    <div class="suggestion-section" v-if="record.ai_analysis.health_suggestions">
                      <h6 class="suggestion-subtitle">健康建议</h6>
                      <p class="suggestion-text">{{ record.ai_analysis.health_suggestions }}</p>
                    </div>
                    <div class="suggestion-section" v-if="record.ai_analysis.professional_advice">
                      <h6 class="suggestion-subtitle">专业建议</h6>
                      <p class="suggestion-text">{{ record.ai_analysis.professional_advice }}</p>
                    </div>
                  </div>
                </div>

                <!-- 食物详情 -->
                <div class="food-details" v-if="record.food_items && record.food_items.length > 0">
                  <h5 class="analysis-title">
                    <span class="title-icon">🍽️</span>
                    食物详情
                  </h5>
                  <div class="food-items-list">
                    <div 
                      class="food-item" 
                      v-for="(item, index) in record.food_items" 
                      :key="index"
                    >
                      <div class="food-item-header">
                        <span class="food-item-name">{{ item.name || '未知食物' }}</span>
                        <span class="food-item-confidence" v-if="item.confidence">
                          置信度: {{ Math.round(item.confidence * 100) }}%
                        </span>
                      </div>
                      <div class="food-item-nutrition" v-if="item.nutrition">
                        <span class="item-nutrition-detail">
                          {{ Math.round(item.nutrition.calories || 0) }}kcal, 
                          {{ Math.round(item.nutrition.protein || 0) }}g蛋白质, 
                          {{ Math.round(item.nutrition.carbohydrates || 0) }}g碳水
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div class="empty-state" v-else>
          <div class="empty-icon">📋</div>
          <p class="empty-title">暂无健康档案记录</p>
          <p class="empty-subtitle">开始您的第一次营养分析，建立专属健康档案</p>
          <button class="start-button" @click="startAnalysis">
            <span class="button-icon">🚀</span>
            开始分析
          </button>
        </div>
      </div>
    </div>

    <!-- Toast 提示 -->
    <div v-if="showToast" :class="['toast', toastType]">
      <div class="toast-content">
        <span class="toast-message">{{ toastMessage }}</span>
      </div>
    </div>
  </div>
</template>

<script>
import { analysisAPI } from '../api/analysis'
import { getSessionId, resetSession } from '../utils/session'
import { eventBus } from '../utils/eventBus'

export default {
  name: 'Profile',
  data() {
    return {
      // 编辑状态
      isEditing: false,
      
      // 个人信息
      healthGoal: '',
      heightCm: 170,
      weightKg: 65,
      targetWeightKg: 60,
      
      // 营养目标
      nutritionGoals: {
        calories: 2000,
        protein: 60,
        fat: 55
      },
      
      // AI健康引擎
      selectedHealthGoal: '',
      recommendedGoals: {
        calories: 2000,
        protein: 60,
        fat: 55
      },
      isUpdatingGoals: false,
      
      // 用户基本信息
      age: 25,
      gender: 'female',
      activityLevel: 1.375,
      dietaryPreferences: [], // 饮食偏好数组
      allergens: '', // 过敏源
      
      // 历史记录
      historyFilter: 'all',
      historyRecords: [],
      expandedRecords: [], // 跟踪展开的记录ID
      isLoading: false,
      errorMessage: '',
      
      // 提示信息
      showToast: false,
      toastMessage: '',
      toastType: 'success'
    }
  },
  
  computed: {
    bmi() {
      const h = Number(this.heightCm)
      const w = Number(this.weightKg)
      if (!h || !w) return '—'
      const heightInM = h / 100
      return (w / (heightInM * heightInM)).toFixed(1)
    },
    
    calculatedBMR() {
      const height = Number(this.heightCm)
      const weight = Number(this.weightKg)
      const age = Number(this.age)
      
      if (!height || !weight || !age) return '—'
      
      let bmr
      if (this.gender === 'male') {
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
      } else {
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
      }
      
      return Math.round(bmr)
    },
    
    calculatedTDEE() {
      const bmr = this.calculatedBMR
      if (bmr === '—') return '—'
      return Math.round(bmr * this.activityLevel)
    },
    
    filteredHistory() {
      const now = new Date()
      return this.historyRecords.filter(record => {
        const recordDate = new Date(record.created_at)
        
        switch (this.historyFilter) {
          case 'today':
            return recordDate.toDateString() === now.toDateString()
          case 'week':
            const weekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
            return recordDate >= weekAgo
          case 'month':
            const monthAgo = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000)
            return recordDate >= monthAgo
          default:
            return true
        }
      })
    }
  },
  
  mounted() {
    this.loadUserProfile()
    this.loadHistoryRecords()
    
    // 监听档案更新事件
    eventBus.on('profile-updated', this.handleProfileUpdate)
  },

  beforeDestroy() {
    // 清理事件监听器
    eventBus.off('profile-updated', this.handleProfileUpdate)
  },
  
  methods: {
    loadUserProfile() {
      // 优先从统一的 healthProfile 对象加载
      const healthProfileStr = localStorage.getItem('healthProfile')
      let healthProfile = null
      
      if (healthProfileStr) {
        try {
          healthProfile = JSON.parse(healthProfileStr)
        } catch (e) {
          console.warn('解析 healthProfile 失败:', e)
        }
      }
      
      if (healthProfile) {
        // 从 healthProfile 对象加载数据
        this.healthGoal = healthProfile.healthGoal || '健康减重'
        this.heightCm = healthProfile.heightCm || 170
        this.weightKg = healthProfile.weightKg || 65
        this.targetWeightKg = healthProfile.targetWeightKg || 60
        this.age = healthProfile.age || 25
        // 处理性别值的兼容性：将旧的中文值转换为英文值
        if (healthProfile.gender === '男') {
          this.gender = 'male'
        } else if (healthProfile.gender === '女') {
          this.gender = 'female'
        } else {
          this.gender = healthProfile.gender || 'female'
        }
        this.activityLevel = healthProfile.activityLevel || 1.55
        this.dietaryPreferences = healthProfile.dietaryPreferences || []
        this.allergens = healthProfile.allergens || ''
        
        if (healthProfile.nutritionGoals) {
          this.nutritionGoals = { ...this.nutritionGoals, ...healthProfile.nutritionGoals }
          this.recommendedGoals = { ...this.nutritionGoals }
        }
      } else {
        // 兼容性：从旧的分散存储方式加载（用于迁移）
        const healthGoal = localStorage.getItem('health_goal') || localStorage.getItem('healthGoal')
        const heightCm = localStorage.getItem('height_cm') || localStorage.getItem('height')
        const weightKg = localStorage.getItem('weight_kg') || localStorage.getItem('weight')
        const targetWeightKg = localStorage.getItem('target_weight_kg') || localStorage.getItem('targetWeight')
        const age = localStorage.getItem('age')
        const gender = localStorage.getItem('gender')
        const activityLevel = localStorage.getItem('activity_level')
        const dietaryPreferences = localStorage.getItem('dietary_preferences')
        const allergens = localStorage.getItem('allergens')
        const savedGoals = localStorage.getItem('nutrition_goals')

        this.healthGoal = healthGoal || '健康减重'
        this.heightCm = heightCm ? Number(heightCm) : 170
        this.weightKg = weightKg ? Number(weightKg) : 65
        this.targetWeightKg = targetWeightKg ? Number(targetWeightKg) : 60
        this.age = age ? Number(age) : 25
        // 处理性别值的兼容性：将旧的中文值转换为英文值
        if (gender === '男') {
          this.gender = 'male'
        } else if (gender === '女') {
          this.gender = 'female'
        } else {
          this.gender = gender || 'female'
        }
        this.activityLevel = activityLevel ? Number(activityLevel) : 1.55
        
        if (dietaryPreferences) {
          try {
            this.dietaryPreferences = JSON.parse(dietaryPreferences)
          } catch (e) {
            console.warn('解析饮食偏好失败:', e)
            this.dietaryPreferences = []
          }
        }
        
        this.allergens = allergens || ''

        if (savedGoals) {
          try {
            this.nutritionGoals = { ...this.nutritionGoals, ...JSON.parse(savedGoals) }
            this.recommendedGoals = { ...this.nutritionGoals }
          } catch (e) {
            console.warn('解析营养目标失败:', e)
          }
        }
        
        // 迁移到新的存储格式
        this.saveProfile()
      }
      
      this.selectedHealthGoal = this.healthGoal
    },

    toggleEdit() {
      if (this.isEditing) {
        this.saveProfile()
      }
      this.isEditing = !this.isEditing
    },

    saveProfile() {
      // 构建统一的 healthProfile 对象
      const healthProfile = {
        healthGoal: this.healthGoal,
        heightCm: this.heightCm,
        weightKg: this.weightKg,
        targetWeightKg: this.targetWeightKg,
        age: this.age,
        gender: this.gender,
        activityLevel: this.activityLevel,
        dietaryPreferences: this.dietaryPreferences,
        allergens: this.allergens,
        nutritionGoals: this.nutritionGoals
      }
      
      // 保存到统一的 healthProfile 对象
      localStorage.setItem('healthProfile', JSON.stringify(healthProfile))
      
      // 保持兼容性：同时保存到旧的键名（可选，用于向后兼容）
      localStorage.setItem('health_goal', this.healthGoal)
      localStorage.setItem('height_cm', String(this.heightCm))
      localStorage.setItem('weight_kg', String(this.weightKg))
      localStorage.setItem('target_weight_kg', String(this.targetWeightKg))
      localStorage.setItem('age', String(this.age))
      localStorage.setItem('gender', this.gender)
      localStorage.setItem('activity_level', String(this.activityLevel))
      localStorage.setItem('dietary_preferences', JSON.stringify(this.dietaryPreferences))
      localStorage.setItem('allergens', this.allergens)
      localStorage.setItem('nutrition_goals', JSON.stringify(this.nutritionGoals))
      
      this.showToastMessage('个人档案已保存', 'success')
    },

    getPreferenceLabel(preference) {
      const labels = {
        'vegetarian': '素食',
        'vegan': '严格素食',
        'gluten-free': '无麸质',
        'low-carb': '低碳水'
      }
      return labels[preference] || preference
    },

    confirmClearSession() {
      if (confirm('确定要重置所有数据吗？这将清除您的个人信息和历史记录。')) {
        this.clearSession()
      }
    },

    clearSession() {
      console.log('=== Profile.vue clearSession 开始执行 ===')
      console.log('清除前的 localStorage 键:', Object.keys(localStorage))
      
      // 先清除所有数据
      localStorage.clear()
      console.log('localStorage.clear() 执行完成')
      console.log('清除后的 localStorage 键:', Object.keys(localStorage))
      
      // 然后重新生成session_id
      resetSession()
      console.log('resetSession() 执行完成')
      
      // 重置本组件的数据为空状态，不设置默认值
      this.healthGoal = ''
      this.heightCm = null
      this.weightKg = null
      this.targetWeightKg = null
      this.age = null
      this.gender = ''
      this.activityLevel = null
      this.dietaryPreferences = []
      this.allergens = ''
      this.nutritionGoals = {
        calories: 0,
        protein: 0,
        fat: 0
      }
      this.recommendedGoals = {
        calories: 0,
        protein: 0,
        fat: 0
      }
      
      // 先通知其他组件用户数据已重置，让它们重新加载状态
      console.log('发送 user-reset 事件')
      eventBus.emit('user-reset')
      
      // 重新加载历史记录（应该为空）
      this.loadHistoryRecords()
      this.showToastMessage('数据已重置', 'success')
      console.log('=== Profile.vue clearSession 完成 ===')
    },

    updateNutritionGoals() {
      this.isUpdatingGoals = true
      
      // 根据选择的健康目标更新推荐值
      const tdee = this.calculatedTDEE
      if (tdee !== '—') {
        switch (this.selectedHealthGoal) {
          case '健康减重':
            this.recommendedGoals.calories = Math.round(tdee * 0.8)
            this.recommendedGoals.protein = Math.round(this.weightKg * 1.4)
            this.recommendedGoals.fat = Math.round(this.recommendedGoals.calories * 0.25 / 9)
            break
          case '增肌塑形':
            this.recommendedGoals.calories = Math.round(tdee * 1.1)
            this.recommendedGoals.protein = Math.round(this.weightKg * 1.6)
            this.recommendedGoals.fat = Math.round(this.recommendedGoals.calories * 0.3 / 9)
            break
          case '维持体重':
            this.recommendedGoals.calories = Math.round(tdee)
            this.recommendedGoals.protein = Math.round(this.weightKg * 1.2)
            this.recommendedGoals.fat = Math.round(this.recommendedGoals.calories * 0.3 / 9)
            break
          default:
            this.recommendedGoals.calories = Math.round(tdee)
            this.recommendedGoals.protein = Math.round(this.weightKg * 1.2)
            this.recommendedGoals.fat = Math.round(this.recommendedGoals.calories * 0.3 / 9)
        }
      }
      
      setTimeout(() => {
        this.isUpdatingGoals = false
      }, 500)
    },

    getGoalExplanation() {
      const explanations = {
        '健康减重': '通过适度的热量缺口和充足的蛋白质摄入，帮助您健康地减少体重。',
        '增肌塑形': '提供充足的热量和蛋白质，支持肌肉生长和身体塑形。',
        '维持体重': '保持当前体重，确保营养均衡和身体健康。',
        '营养均衡': '注重各类营养素的均衡摄入，维护整体健康。',
        '控制血糖': '通过合理的营养搭配，帮助稳定血糖水平。',
        '改善体质': '全面提升身体素质，增强免疫力和活力。'
      }
      return explanations[this.selectedHealthGoal] || '根据您的目标制定个性化营养方案。'
    },

    async loadHistoryRecords() {
      this.isLoading = true
      this.errorMessage = ''
      
      try {
        const sessionId = getSessionId()
        console.log('Profile页面使用的Session ID:', sessionId)
        
        const response = await analysisAPI.getHistory(sessionId)
        console.log('Profile页面API响应:', response)
        
        // 处理axios响应格式，与Home.vue保持一致
        const data = response.data || response
        console.log('Profile页面处理后的数据:', data)
        
        if (data && data.records && Array.isArray(data.records)) {
          console.log('Profile页面找到记录数量:', data.records.length)
          // 为每条记录添加详细信息
          this.historyRecords = data.records.map(record => ({
            ...record,
            // 确保营养信息完整
            total_calories: record.total_calories || 0,
            total_protein: record.total_protein || 0,
            total_fat: record.total_fat || 0,
            total_carbs: record.total_carbs || 0,
            // 添加图片URL，与Home.vue保持一致的路径
            image_url: record.image_filename ? `/uploads/${record.image_filename}` : null,
            // 初始化详细信息为空，点击时再加载
            detailInfo: null,
            isLoadingDetail: false
          }))
          console.log('Profile页面历史记录加载成功:', this.historyRecords)
        } else {
          this.historyRecords = []
          console.log('Profile页面API返回数据格式不正确或无记录:', data)
        }
      } catch (error) {
        this.errorMessage = '加载历史记录失败，请检查网络连接'
        console.error('Profile页面加载记录失败:', error)
        console.error('Profile页面错误详情:', error.response?.data || error.message)
        this.historyRecords = []
      } finally {
        this.isLoading = false
      }
    },

    // 加载记录详细信息
    async loadRecordDetail(record) {
      if (record.detailInfo) {
        return // 已经加载过了
      }

      record.isLoadingDetail = true
      
      try {
        const response = await analysisAPI.getDetail(record.id)
        
        if (response) {
          // 处理详细的营养分析数据
          const nutritionAnalysis = response.nutrition_analysis || {}
          
          record.detailInfo = {
            // AI分析结果
            ai_description: response.ai_description || '',
            
            // 详细营养分析
            nutrition_analysis: nutritionAnalysis.recognized_foods || [],
            
            // AI个性化建议（从营养分析中提取或生成）
            ai_suggestions: this.generateAISuggestions(response),
            
            // 专业健康建议
            health_advice: this.generateHealthAdvice(response),
            
            // 总营养信息
            total_nutrition: nutritionAnalysis.total_nutrition || {
              calories: record.total_calories || 0,
              protein: record.total_protein || 0,
              fat: record.total_fat || 0,
              carbohydrates: record.total_carbs || 0
            }
          }
        }
      } catch (error) {
        console.error('加载详细信息失败:', error)
        record.detailInfo = {
          ai_description: '加载详细信息失败',
          nutrition_analysis: [],
          ai_suggestions: [],
          health_advice: [],
          total_nutrition: {}
        }
      } finally {
        record.isLoadingDetail = false
      }
    },

    // 生成AI个性化建议
    generateAISuggestions(analysisData) {
      const suggestions = []
      const totalNutrition = analysisData.nutrition_analysis?.total_nutrition || {}
      const calories = totalNutrition.calories || 0
      const protein = totalNutrition.protein || 0
      const carbs = totalNutrition.carbohydrates || 0
      const fat = totalNutrition.fat || 0

      // 基于营养成分生成建议
      if (calories > 600) {
        suggestions.push({
          type: 'warning',
          title: '热量提醒',
          content: '这餐热量较高，建议搭配适量运动消耗多余热量。'
        })
      } else if (calories < 200) {
        suggestions.push({
          type: 'info',
          title: '营养补充',
          content: '这餐热量较低，可以适当增加健康脂肪或蛋白质。'
        })
      }

      if (protein > 25) {
        suggestions.push({
          type: 'success',
          title: '蛋白质充足',
          content: '蛋白质含量丰富，有助于肌肉合成和维持。'
        })
      } else if (protein < 10) {
        suggestions.push({
          type: 'warning',
          title: '蛋白质不足',
          content: '建议增加优质蛋白质来源，如鸡蛋、鱼类或豆制品。'
        })
      }

      if (carbs > 60) {
        suggestions.push({
          type: 'info',
          title: '碳水化合物',
          content: '碳水化合物含量较高，建议搭配膳食纤维丰富的蔬菜。'
        })
      }

      return suggestions
    },

    // 生成专业健康建议
    generateHealthAdvice(analysisData) {
      const advice = []
      const recognizedFoods = analysisData.recognized_foods || []

      // 基于识别的食物类型给出建议
      if (recognizedFoods.some(food => food.toLowerCase().includes('bread'))) {
        advice.push({
          category: '主食建议',
          content: '选择全谷物面包可以提供更多膳食纤维和B族维生素。'
        })
      }

      if (recognizedFoods.some(food => food.toLowerCase().includes('milk'))) {
        advice.push({
          category: '乳制品',
          content: '牛奶是优质蛋白质和钙的良好来源，有助于骨骼健康。'
        })
      }

      if (recognizedFoods.some(food => ['fruit', 'apple', 'banana', 'orange'].some(f => food.toLowerCase().includes(f)))) {
        advice.push({
          category: '水果摄入',
          content: '水果富含维生素C和抗氧化物质，建议每天摄入2-3份。'
        })
      }

      // 通用健康建议
      advice.push({
        category: '饮食平衡',
        content: '建议每餐都包含蛋白质、碳水化合物和健康脂肪，保持营养均衡。'
      })

      advice.push({
        category: '饮水提醒',
        content: '记得在餐后30分钟后适量饮水，有助于消化和营养吸收。'
      })

      return advice
    },

    filterHistory() {
      // 过滤逻辑在computed中处理
    },

    // 切换记录展开/收起状态
    async toggleRecordExpansion(recordId) {
      const index = this.expandedRecords.indexOf(recordId)
      if (index > -1) {
        // 如果已展开，则收起
        this.expandedRecords.splice(index, 1)
      } else {
        // 如果未展开，则展开
        this.expandedRecords.push(recordId)
        
        // 查找对应的记录并加载详细信息
        const record = this.historyRecords.find(r => r.id === recordId)
        if (record && !record.detailInfo) {
          await this.loadRecordDetail(record)
        }
      }
    },

    // 处理图片加载错误
    handleImageError(event) {
      event.target.style.display = 'none'
      event.target.parentNode.querySelector('.thumbnail-placeholder').style.display = 'flex'
    },

    // 格式化详细时间
    formatDetailTime(timestamp) {
      const date = new Date(timestamp)
      return date.toLocaleString('zh-CN', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    },

    startAnalysis() {
      this.$router.push({ name: 'Analyze' })
    },

    formatDay(timestamp) {
      return new Date(timestamp).getDate()
    },

    formatMonth(timestamp) {
      const months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
      return months[new Date(timestamp).getMonth()]
    },

    formatTime(timestamp) {
      const date = new Date(timestamp)
      const now = new Date()
      const diffHours = Math.floor((now - date) / (1000 * 60 * 60))
      
      if (diffHours < 1) {
        return '刚刚'
      } else if (diffHours < 24) {
        return `${diffHours}小时前`
      } else {
        return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
      }
    },

    showToastMessage(message, type = 'success') {
      this.toastMessage = message
      this.toastType = type
      this.showToast = true
      
      setTimeout(() => {
        this.showToast = false
      }, 3000)
    },

    // 处理档案更新事件
    async handleProfileUpdate() {
      console.log('收到档案更新事件，刷新健康档案数据')
      await this.loadHistoryRecords()
      this.showToastMessage('数据已更新', 'success')
    }
  }
}
</script>

<style scoped>
/* 全局容器 */
.profile-container {
  max-width: 100%;
  margin: 0 auto;
  padding: 0 20px;
  background-color: #F7F8FA;
  min-height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Helvetica Neue', Helvetica, Arial, sans-serif;
}

/* 卡片通用样式 */
.profile-card,
.ai-engine-card,
.history-card {
  background: white;
  border-radius: 16px;
  padding: 32px;
  margin-bottom: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(0, 0, 0, 0.04);
}

/* 卡片头部 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #f1f3f4;
}

.header-content {
  flex: 1;
}

.card-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.card-subtitle {
  font-size: 1rem;
  color: #6b7280;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.action-button {
  background: #1E3A8A;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-button:hover {
  background: #1e40af;
  transform: translateY(-1px);
}

.action-button.secondary {
  background: #f3f4f6;
  color: #6b7280;
}

.action-button.secondary:hover {
  background: #e5e7eb;
  color: #374151;
}

/* 信息区块 */
.info-section {
  margin-bottom: 32px;
}

.section-title {
  font-size: 1.2rem;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 20px 0;
}

/* 目标选择器 */
.goal-selector {
  margin-bottom: 16px;
}

.goal-select {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 1rem;
  background: white;
  color: #1a1a1a;
  transition: border-color 0.3s ease;
}

.goal-select:focus {
  outline: none;
  border-color: #1E3A8A;
  box-shadow: 0 0 0 3px rgba(30, 58, 138, 0.1);
}

.goal-display {
  padding: 12px 16px;
  background: #f9fafb;
  border-radius: 8px;
  font-size: 1rem;
  color: #1a1a1a;
  font-weight: 500;
}

/* 指标网格 */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.metric-item {
  display: flex;
  flex-direction: column;
}

.metric-label {
  font-size: 0.9rem;
  color: #6b7280;
  margin-bottom: 8px;
  font-weight: 500;
}

.metric-input {
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.metric-input:focus {
  outline: none;
  border-color: #1E3A8A;
  box-shadow: 0 0 0 3px rgba(30, 58, 138, 0.1);
}

.metric-input:disabled {
  background: #f9fafb;
  color: #6b7280;
}

.metric-display {
  padding: 12px 16px;
  background: #f9fafb;
  border-radius: 8px;
  font-size: 1rem;
  color: #1E3A8A;
  font-weight: 600;
}

/* 饮食偏好样式 */
.dietary-preferences-item {
  grid-column: 1 / -1;
}

.dietary-preferences-display {
  margin-top: 8px;
}

.preferences-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.preference-tag {
  background: #e0f2fe;
  color: #0277bd;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 500;
  border: 1px solid #b3e5fc;
}

.allergen-tag {
  background: #fff3e0;
  color: #f57c00;
  border-color: #ffcc02;
}

.no-preferences {
  color: #9ca3af;
  font-style: italic;
  padding: 12px 16px;
  background: #f9fafb;
  border-radius: 8px;
}

.dietary-preferences-edit {
  margin-top: 8px;
}

.checkbox-group {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 8px;
  border-radius: 6px;
  transition: background-color 0.2s ease;
}

.checkbox-item:hover {
  background: #f8fafc;
}

.checkbox-input {
  margin-right: 8px;
  width: 16px;
  height: 16px;
  accent-color: #1E3A8A;
}

.checkbox-label {
  font-size: 0.9rem;
  color: #374151;
  user-select: none;
}

.allergens-section {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #e5e7eb;
}

.allergen-label {
  display: block;
  font-size: 0.9rem;
  color: #6b7280;
  margin-bottom: 8px;
  font-weight: 500;
}

.allergen-input {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.allergen-input:focus {
  outline: none;
  border-color: #1E3A8A;
  box-shadow: 0 0 0 3px rgba(30, 58, 138, 0.1);
}

/* 营养目标网格 */
.nutrition-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.nutrition-item {
  display: flex;
  flex-direction: column;
}

.nutrition-label {
  font-size: 0.9rem;
  color: #6b7280;
  margin-bottom: 8px;
  font-weight: 500;
}

.nutrition-input {
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.nutrition-input:focus {
  outline: none;
  border-color: #1E3A8A;
  box-shadow: 0 0 0 3px rgba(30, 58, 138, 0.1);
}

.nutrition-input:disabled {
  background: #f9fafb;
  color: #6b7280;
}

/* 营养建议 */
.nutrition-tips {
  background: #f0f9ff;
  border-radius: 12px;
  padding: 20px;
  border-left: 4px solid #1E3A8A;
}

.tips-content h4 {
  font-size: 1rem;
  color: #1E3A8A;
  margin: 0 0 12px 0;
  font-weight: 600;
}

.tips-content ul {
  margin: 0;
  padding-left: 20px;
  color: #374151;
}

.tips-content li {
  font-size: 0.9rem;
  margin-bottom: 4px;
}

/* 代谢数据卡片 */
.metabolism-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.metabolism-card {
  background: #f8fafc;
  border-radius: 12px;
  padding: 24px;
  border: 1px solid #e2e8f0;
}



.card-info {
}

.card-value {
  font-size: 2rem;
  font-weight: 700;
  color: #1E3A8A;
  margin: 0;
  line-height: 1.2;
}

.card-unit {
  font-size: 0.9rem;
  color: #6b7280;
  margin: 0 0 8px 0;
}

.card-label {
  font-size: 1.1rem;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 4px 0;
}

.card-desc {
  font-size: 0.9rem;
  color: #6b7280;
  margin: 0;
}

/* 目标选择器区域 */
.goal-selector-section {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.selector-label {
  font-size: 1rem;
  color: #374151;
  font-weight: 500;
  white-space: nowrap;
}

/* 推荐目标卡片 */
.recommended-goals {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.goal-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #e5e7eb;
  transition: all 0.3s ease;
}

.goal-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}



.goal-info {
}

.goal-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: #1E3A8A;
  margin: 0;
  line-height: 1.2;
  transition: all 0.3s ease;
}

.goal-value.updating {
  opacity: 0.6;
  transform: scale(0.95);
}

.goal-unit {
  font-size: 0.8rem;
  color: #6b7280;
  margin: 0 0 4px 0;
}

.goal-label {
  font-size: 0.9rem;
  font-weight: 500;
  color: #374151;
  margin: 0;
}

/* 目标说明 */
.goal-explanation {
  background: #f9fafb;
  border-radius: 12px;
  padding: 20px;
}

.explanation-content h4 {
  font-size: 1rem;
  color: #1a1a1a;
  margin: 0 0 8px 0;
  font-weight: 600;
}

.explanation-content p {
  font-size: 0.9rem;
  color: #6b7280;
  margin: 0;
  line-height: 1.5;
}

/* 历史记录 */
.filter-select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 0.9rem;
  background: white;
  color: #374151;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.history-item {
  background: #f9fafb;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #e5e7eb;
}

.history-item:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  background: white;
}

.item-date {
  text-align: center;
  margin-right: 20px;
  min-width: 60px;
}

.date-day {
  font-size: 1.5rem;
  font-weight: 700;
  color: #1E3A8A;
  line-height: 1;
}

.date-month {
  font-size: 0.8rem;
  color: #6b7280;
  margin-top: 2px;
}

.item-image {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  background: #e5e7eb;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  font-size: 1.2rem;
}

.item-info {
  flex: 1;
}

.item-title {
  font-size: 1rem;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 4px 0;
}

.item-time {
  font-size: 0.8rem;
  color: #6b7280;
  margin: 0 0 8px 0;
}

.nutrition-tag {
  font-size: 0.8rem;
  padding: 4px 8px;
  background: #1E3A8A;
  color: white;
  border-radius: 6px;
  font-weight: 500;
}

.item-arrow {
  font-size: 1.2rem;
  color: #d1d5db;
  margin-left: 12px;
}

/* 状态样式 */
.loading-state,
.error-state,
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #6b7280;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #f3f4f6;
  border-top: 3px solid #1E3A8A;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}



.retry-button,
.start-button {
  background: #1E3A8A;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  margin-top: 16px;
  transition: all 0.3s ease;
}

.retry-button:hover,
.start-button:hover {
  background: #1e40af;
  transform: translateY(-1px);
}



.empty-title {
  font-size: 1.1rem;
  color: #1a1a1a;
  margin: 0 0 8px 0;
  font-weight: 500;
}

.empty-subtitle {
  font-size: 0.9rem;
  color: #6b7280;
  margin: 0 0 20px 0;
}

/* Toast 提示 */
.toast {
  position: fixed;
  top: 80px;
  right: 20px;
  background: white;
  border-radius: 8px;
  padding: 16px 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  border-left: 4px solid #1E3A8A;
  animation: slideIn 0.3s ease;
}

.toast.error {
  border-left-color: #dc2626;
}

.toast-content {
  display: flex;
  align-items: center;
  gap: 12px;
}



.toast-message {
  font-size: 0.9rem;
  color: #374151;
  font-weight: 500;
}

@keyframes slideIn {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .profile-container {
    padding: 0 16px;
  }
  
  .profile-card,
  .ai-engine-card,
  .history-card {
    padding: 24px;
    margin-bottom: 24px;
  }
  
  .card-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .metrics-grid,
  .nutrition-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .metabolism-cards,
  .recommended-goals {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .goal-selector-section {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .history-item {
    padding: 16px;
  }
  
  .item-date {
    margin-right: 16px;
    min-width: 50px;
  }
}

@media (max-width: 480px) {
  .card-title {
    font-size: 1.3rem;
  }
  
  .metabolism-card,
  .goal-card {
    text-align: center;
  }
}

/* ===== 健康档案样式 ===== */
.health-archive-card {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  margin-bottom: 24px;
}

.archive-content {
  padding: 24px;
}

/* 档案记录列表 */
.archive-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.archive-record {
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
  background: white;
}

.archive-record:hover {
  border-color: #1E3A8A;
  box-shadow: 0 4px 12px rgba(30, 58, 138, 0.1);
}

.archive-record.expanded {
  border-color: #1E3A8A;
  box-shadow: 0 8px 25px rgba(30, 58, 138, 0.15);
}

/* 记录卡片主体 */
.record-card {
  display: flex;
  align-items: center;
  padding: 20px;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.record-card:hover {
  background-color: #f8fafc;
}

.archive-record.expanded .record-card {
  background-color: #f0f9ff;
  border-bottom: 1px solid #e0e7ff;
}

/* 左侧：时间戳 */
.record-timestamp {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 60px;
  margin-right: 20px;
  padding: 8px;
  background: linear-gradient(135deg, #1E3A8A, #3B82F6);
  border-radius: 12px;
  color: white;
  text-align: center;
}

.timestamp-day {
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1;
}

.timestamp-month {
  font-size: 0.75rem;
  font-weight: 500;
  opacity: 0.9;
  margin-top: 2px;
}

/* 中部：核心信息 */
.record-core-info {
  display: flex;
  align-items: center;
  flex: 1;
  gap: 16px;
}

/* 食物缩略图 */
.food-thumbnail {
  position: relative;
  width: 64px;
  height: 64px;
  border-radius: 12px;
  overflow: hidden;
  background: #f3f4f6;
  flex-shrink: 0;
}

.thumbnail-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.record-card:hover .thumbnail-image {
  transform: scale(1.05);
}

.thumbnail-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f3f4f6, #e5e7eb);
  color: #6b7280;
}

.placeholder-icon {
  font-size: 1.5rem;
}

/* 食物信息 */
.food-info {
  flex: 1;
  min-width: 0;
}

.food-names {
  font-size: 1.1rem;
  font-weight: 600;
  color: #111827;
  margin: 0 0 4px 0;
  line-height: 1.3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.analysis-time {
  font-size: 0.875rem;
  color: #6b7280;
  margin: 0 0 8px 0;
}

/* 营养徽章 */
.nutrition-badges {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.nutrition-badge {
  display: inline-block;
  padding: 4px 8px;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 500;
  white-space: nowrap;
}

.nutrition-badge.calories {
  background: #fef3c7;
  color: #92400e;
}

.nutrition-badge.protein {
  background: #dbeafe;
  color: #1e40af;
}

.nutrition-badge.carbs {
  background: #d1fae5;
  color: #065f46;
}

/* 右侧：操作指示器 */
.record-indicator {
  margin-left: 16px;
  display: flex;
  align-items: center;
}

.expand-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #f3f4f6;
  color: #6b7280;
  transition: all 0.3s ease;
}

.expand-arrow:hover {
  background: #e5e7eb;
  color: #374151;
}

.expand-arrow.rotated {
  transform: rotate(90deg);
  background: #1E3A8A;
  color: white;
}

/* 详情视图 */
.record-details {
  border-top: 1px solid #e0e7ff;
  background: #f8fafc;
  animation: slideDown 0.3s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    max-height: 0;
  }
  to {
    opacity: 1;
    max-height: 1000px;
  }
}

.details-content {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* 分析标题 */
.analysis-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 1.1rem;
  font-weight: 600;
  color: #111827;
  margin: 0 0 16px 0;
}

.title-icon {
  font-size: 1.2rem;
}

/* 营养分析网格 */
.nutrition-analysis .nutrition-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
}

.nutrition-analysis .nutrition-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.nutrition-label {
  font-size: 0.875rem;
  color: #6b7280;
  font-weight: 500;
}

.nutrition-value {
  font-size: 0.875rem;
  color: #111827;
  font-weight: 600;
}

/* AI健康建议 */
.health-suggestions {
  background: linear-gradient(135deg, #f0f9ff, #e0f2fe);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #bae6fd;
}

.suggestions-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.suggestion-section {
  background: white;
  border-radius: 8px;
  padding: 16px;
  border-left: 4px solid #1E3A8A;
}

.suggestion-subtitle {
  font-size: 0.9rem;
  font-weight: 600;
  color: #1E3A8A;
  margin: 0 0 8px 0;
}

.suggestion-text {
  font-size: 0.875rem;
  color: #374151;
  line-height: 1.6;
  margin: 0;
}

/* 食物详情 */
.food-details {
  background: #f9fafb;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #e5e7eb;
}

.food-items-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.food-item {
  background: white;
  border-radius: 8px;
  padding: 16px;
  border: 1px solid #e5e7eb;
}

.food-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.food-item-name {
  font-weight: 600;
  color: #111827;
  font-size: 0.9rem;
}

.food-item-confidence {
  font-size: 0.75rem;
  color: #6b7280;
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
}

.item-nutrition-detail {
  font-size: 0.8rem;
  color: #6b7280;
}

/* 错误状态优化 */
.error-state {
  text-align: center;
  padding: 40px 20px;
  color: #6b7280;
}

.error-icon {
  font-size: 3rem;
  margin-bottom: 16px;
}

.error-message {
  font-size: 1rem;
  margin-bottom: 20px;
  color: #374151;
}

.retry-button {
  background: #1E3A8A;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.retry-button:hover {
  background: #1e40af;
}

/* 空状态优化 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 20px;
  opacity: 0.6;
}

.empty-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #374151;
  margin: 0 0 8px 0;
}

.empty-subtitle {
  font-size: 1rem;
  color: #6b7280;
  margin: 0 0 24px 0;
}

.start-button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(135deg, #1E3A8A, #3B82F6);
  color: white;
  border: none;
  padding: 14px 28px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(30, 58, 138, 0.3);
}

.start-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(30, 58, 138, 0.4);
}

.button-icon {
  font-size: 1.1rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .archive-content {
    padding: 16px;
  }
  
  .record-card {
    padding: 16px;
  }
  
  .record-timestamp {
    min-width: 50px;
    margin-right: 12px;
  }
  
  .timestamp-day {
    font-size: 1.25rem;
  }
  
  .food-thumbnail {
    width: 56px;
    height: 56px;
  }
  
  .record-core-info {
    gap: 12px;
  }
  
  .nutrition-badges {
    gap: 6px;
  }
  
  .nutrition-badge {
    font-size: 0.7rem;
    padding: 3px 6px;
  }
  
  .details-content {
    padding: 16px;
    gap: 20px;
  }
  
  .nutrition-analysis .nutrition-grid {
    grid-template-columns: 1fr;
    gap: 8px;
  }
  
  .suggestions-content {
    gap: 12px;
  }
  
  .suggestion-section {
    padding: 12px;
  }
}

@media (max-width: 480px) {
  .record-card {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .record-timestamp {
    align-self: flex-start;
    margin-right: 0;
  }
  
  .record-core-info {
    width: 100%;
  }
  
  .record-indicator {
    align-self: flex-end;
    margin-left: 0;
    margin-top: -40px;
  }
  
  .food-names {
    white-space: normal;
    overflow: visible;
    text-overflow: unset;
  }
  
  .nutrition-badges {
    flex-wrap: wrap;
  }
}
</style>