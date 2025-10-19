<template>
  <div class="home-container">
    <!-- 顶部问候区域 -->
    <div class="greeting-area">
      <div class="logo-section">
        <h1 class="app-logo">膳知</h1>
        <h2 class="main-greeting">{{ personalizedGreeting }}</h2>
        <p class="sub-greeting" v-if="healthQuote">{{ healthQuote }}</p>
        <p class="sub-greeting" v-else>开始记录您今天的营养之旅</p>
      </div>
      <div class="date-section">
        <p class="current-date">{{ currentDate }}</p>
      </div>
    </div>

    <!-- 新用户引导区域 -->
    <div v-if="isNewUser" class="new-user-section">
      <NewUserGuide 
        @profile-saved="onProfileSaved"
        @skip-setup="onSkipSetup"
      />
    </div>

    <!-- 老用户营养概览区域 -->
    <div v-else class="nutrition-section">
      <h3 class="section-title">今日营养概览</h3>
      
      <!-- 三个营养卡片 -->
      <div class="nutrition-cards">
        <div class="nutrition-card">
          <div class="progress-ring">
            <CircularProgress
              :percentage="caloriesProgress"
              :size="100"
              color="#1E3A8A"
              :current="todayNutrition.calories"
              :target="goals.calories"
              unit="kcal"
              label=""
            />
          </div>
          <div class="card-info">
            <h4 class="nutrition-name">热量</h4>
            <div class="nutrition-value">{{ Math.round(todayNutrition.calories) }} / {{ goals.calories }}</div>
            <div class="nutrition-percentage">{{ Math.round(caloriesProgress) }}%</div>
          </div>
        </div>

        <div class="nutrition-card">
          <div class="progress-ring">
            <CircularProgress
              :percentage="proteinProgress"
              :size="100"
              color="#1E3A8A"
              :current="todayNutrition.protein"
              :target="goals.protein"
              unit="g"
              label=""
            />
          </div>
          <div class="card-info">
            <h4 class="nutrition-name">蛋白质</h4>
            <div class="nutrition-value">{{ Math.round(todayNutrition.protein) }} / {{ goals.protein }}</div>
            <div class="nutrition-percentage">{{ Math.round(proteinProgress) }}%</div>
          </div>
        </div>

        <div class="nutrition-card">
          <div class="progress-ring">
            <CircularProgress
              :percentage="fatProgress"
              :size="100"
              color="#1E3A8A"
              :current="todayNutrition.fat"
              :target="goals.fat"
              unit="g"
              label=""
            />
          </div>
          <div class="card-info">
            <h4 class="nutrition-name">脂肪</h4>
            <div class="nutrition-value">{{ Math.round(todayNutrition.fat) }} / {{ goals.fat }}</div>
            <div class="nutrition-percentage">{{ Math.round(fatProgress) }}%</div>
          </div>
        </div>
      </div>

      <!-- 总结性反馈卡片 -->
      <div class="summary-card">
        <div class="summary-content">
          <span class="summary-text">{{ getCaloriesMessage() }}</span>
        </div>
      </div>

      <!-- 开始记录按钮 -->
      <div class="action-section">
        <button class="record-button" @click="startAnalysis">
          <div class="button-content">
            <h3>继续记录今日饮食</h3>
            <p>拍照识别食物，更新您的营养进度</p>
          </div>
          <div class="button-arrow">→</div>
        </button>
      </div>
    </div>

    <!-- 最近分析记录 -->
    <div class="recent-section">
      <div class="section-header">
        <h3 class="section-title">最近分析记录</h3>
        <button class="view-all-button" @click="viewAllRecords">查看全部</button>
      </div>
      
      <!-- Session管理工具 -->
      <div class="session-manager">
        <div class="session-info">
          <div class="session-id-display">
            <span class="label">当前Session ID:</span>
            <code class="session-id">{{ currentSessionId }}</code>
          </div>
        </div>
        
        <div class="session-controls">
          <div class="control-group">
            <label class="control-label">
              <i class="icon">🔄</i>
              切换历史记录
            </label>
            <div class="select-wrapper">
              <select v-model="selectedSessionId" @change="loadRecentRecords" class="session-select">
                <option value="">使用当前Session ID</option>
                <option value="935ca979-f756-449d-b725-f9b66699b948">Session 1 (2条记录)</option>
                <option value="897d6d84-4ce0-4d74-a15f-30a6e2ea459c">Session 2 (2条记录)</option>
                <option value="cd1e1e34-12b6-40b7-ae42-8145f947897d">Session 3 (6条记录)</option>
              </select>
            </div>
            <button @click="loadRecentRecords" class="refresh-btn">
              <i class="icon">🔄</i>
              刷新记录
            </button>
          </div>
        </div>
      </div>
      
      <!-- 加载状态 -->
      <div class="loading-state" v-if="isLoading">
        <div class="loading-spinner"></div>
        <p>正在加载最近记录...</p>
      </div>

      <!-- 错误状态 -->
      <div class="error-state" v-else-if="errorMessage">
        <div class="error-icon">⚠️</div>
        <p>{{ errorMessage }}</p>
        <button class="retry-button" @click="loadRecentRecords">重试</button>
      </div>

      <!-- 记录列表 -->
      <div class="records-list" v-else-if="recentRecords.length > 0">
        <div 
          class="record-item" 
          v-for="record in recentRecords" 
          :key="record.id"
          @click="viewRecordDetail(record)"
        >
          <div class="record-content">
            <div class="record-header">
              <span class="meal-time">{{ getMealTime(record.created_at) }}</span>
              <span class="record-time">{{ formatTime(record.created_at) }}</span>
            </div>
            <div class="record-main">
              <h4 class="food-description">{{ getFoodDescription(record) }}</h4>
              <div class="nutrition-assessment">
                <span class="assessment-tag" :class="getNutritionAssessmentClass(record)">
                  {{ getNutritionAssessment(record) }}
                </span>
              </div>
            </div>
          </div>
          <div class="record-arrow">›</div>
        </div>
      </div>

      <!-- 优雅的空状态 -->
      <div class="empty-state" v-else @click="startAnalysis">
        <div class="empty-icon">📝</div>
        <p class="empty-title">您的营养日记还是空的</p>
        <p class="empty-subtitle">AI记录今天的第一餐，一键开始！</p>
        <div class="empty-action">
          <span>点击这里开始 →</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { analysisAPI } from '../api/analysis'
import CircularSlider from '../components/CircularSlider.vue'
import CircularProgress from '../components/CircularProgress.vue'
import NewUserGuide from '../components/NewUserGuide.vue'
import { getSessionId } from '../utils/session'
import { eventBus } from '../utils/eventBus'

export default {
  name: 'Home',
  components: {
    CircularSlider,
    CircularProgress,
    NewUserGuide
  },
  data() {
    return {
      // 用户状态
      isNewUser: true,
      userProfile: {
        healthGoal: '',
        heightCm: null,
        weightKg: null,
        targetWeightKg: null
      },
      
      // 目标设定
      goals: {
        calories: 2000,
        protein: 60,
        fat: 55
      },
      
      // 今日营养数据
      todayNutrition: {
        calories: 0,
        protein: 0,
        fat: 0
      },
      
      // 健康名言
      healthQuote: '',
      
      // 现有数据
      recentRecords: [],
      isLoading: false,
      errorMessage: '',
      
      // 调试相关
      currentSessionId: '',
      selectedSessionId: '',
      
      // 计算属性需要的数据
      circumference: 2 * Math.PI * 34
    }
  },
  computed: {
    dynamicGreeting() {
      const hour = new Date().getHours()
      if (hour < 12) {
        return '早上好！'
      } else if (hour < 18) {
        return '中午好！'
      } else {
        return '晚上好！'
      }
    },
    
    currentDate() {
      return new Date().toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        weekday: 'long'
      })
    },

    // 判断是否为新用户
    isUserProfileComplete() {
      return this.userProfile.goal && 
             this.userProfile.height && 
             this.userProfile.weight
    },

    // 计算营养进度百分比
    caloriesProgress() {
      return this.goals.calories > 0 ? Math.min((this.todayNutrition.calories / this.goals.calories) * 100, 100) : 0
    },

    proteinProgress() {
      return this.goals.protein > 0 ? Math.min((this.todayNutrition.protein / this.goals.protein) * 100, 100) : 0
    },

    fatProgress() {
      return this.goals.fat > 0 ? Math.min((this.todayNutrition.fat / this.goals.fat) * 100, 100) : 0
    },

    // 个性化问候语
    personalizedGreeting() {
      if (!this.isUserProfileComplete) {
        return this.dynamicGreeting + ' 欢迎开始您的健康之旅！'
      }
      
      const goalText = {
        '健康减重': '坚持就是胜利，今天也要加油！',
        '增肌塑形': '每一次努力都在塑造更好的自己！',
        '维持体重': '保持良好的生活习惯，继续加油！',
        '营养均衡': '均衡营养，健康生活每一天！',
        '控制血糖': '合理饮食，血糖管理很重要！',
        '改善体质': '循序渐进，体质改善指日可待！'
      }
      
      return this.dynamicGreeting + ' ' + (goalText[this.userProfile.healthGoal] || '今天也要健康饮食哦！')
    }
  },
  
  async mounted() {
    console.log('=== Home.vue mounted 开始 ===')
    console.log('初始 localStorage 键:', Object.keys(localStorage))
    console.log('初始 localStorage 内容:')
    for (let key of Object.keys(localStorage)) {
      console.log(`  ${key}: ${localStorage.getItem(key)}`)
    }
    
    this.loadUserProfile()
    this.loadGoalsFromStorage()
    this.currentSessionId = getSessionId()
    await this.loadTodayNutrition()
    await this.loadHealthQuote()
    await this.loadRecentRecords()
    
    // 监听档案更新事件
    eventBus.on('profile-updated', this.handleProfileUpdate)
    // 监听用户重置事件
    eventBus.on('user-reset', this.handleUserReset)
    
    console.log('=== Home.vue mounted 完成 ===')
    console.log('最终 isNewUser:', this.isNewUser)
  },

  async activated() {
    // 当从其他页面返回时刷新数据
    await this.loadTodayNutrition()
    await this.loadRecentRecords()
  },

  beforeDestroy() {
    // 清理事件监听器
    eventBus.off('profile-updated', this.handleProfileUpdate)
    eventBus.off('user-reset', this.handleUserReset)
  },
  
  methods: {
    // 加载用户档案
    loadUserProfile() {
      const healthGoal = localStorage.getItem('health_goal') || localStorage.getItem('healthGoal')
      const heightCm = localStorage.getItem('height_cm') || localStorage.getItem('height')
      const weightKg = localStorage.getItem('weight_kg') || localStorage.getItem('weight')
      const targetWeightKg = localStorage.getItem('target_weight_kg') || localStorage.getItem('targetWeight')

      // 调试信息
      console.log('=== loadUserProfile 调试信息 ===')
      console.log('healthGoal:', healthGoal)
      console.log('heightCm:', heightCm)
      console.log('weightKg:', weightKg)
      console.log('localStorage 所有键:', Object.keys(localStorage))

      // 判断是否为新用户：检查localStorage中是否有任何用户数据
      this.isNewUser = !healthGoal || !heightCm || !weightKg
      console.log('isNewUser 计算结果:', this.isNewUser)
      
      if (this.isNewUser) {
        // 新用户：不设置默认值，保持空状态
        this.userProfile = {
          goal: null,
          height: null,
          weight: null,
          targetWeight: null
        }
      } else {
        // 老用户：加载已保存的数据
        this.userProfile = {
          goal: healthGoal,
          height: Number(heightCm),
          weight: Number(weightKg),
          targetWeight: targetWeightKg ? Number(targetWeightKg) : null
        }
      }
    },

    // 加载目标设定
    loadGoalsFromStorage() {
      console.log('=== loadGoalsFromStorage 调试信息 ===')
      console.log('当前 isNewUser:', this.isNewUser)
      
      // 如果是新用户，重置为空值
      if (this.isNewUser) {
        console.log('检测到新用户，重置营养目标为0')
        this.goals = {
          calories: 0,
          protein: 0,
          fat: 0
        }
        console.log('重置后的 goals:', this.goals)
        return
      }
      
      // 优先从新的nutrition_goals加载
      const savedGoals = localStorage.getItem('nutrition_goals')
      if (savedGoals) {
        try {
          this.goals = { ...this.goals, ...JSON.parse(savedGoals) }
        } catch (e) {
          console.warn('解析营养目标失败:', e)
        }
      } else {
        // 兼容旧的nutritionGoals
        const oldGoals = localStorage.getItem('nutritionGoals')
        if (oldGoals) {
          try {
            this.goals = { ...this.goals, ...JSON.parse(oldGoals) }
          } catch (e) {
            console.warn('解析旧营养目标失败:', e)
          }
        }
      }
    },
    
    // 加载今日营养数据
    async loadTodayNutrition() {
      try {
        const sessionId = getSessionId()
        const response = await analysisAPI.getHistory(sessionId)
        
        // 处理axios响应格式
        const data = response.data || response
        
        if (data && data.records && Array.isArray(data.records)) {
          // 计算今日总营养
          const today = new Date().toDateString()
          const todayRecords = data.records.filter(record => {
            const recordDate = new Date(record.created_at).toDateString()
            return recordDate === today
          })
          
          // 累计今日营养数据
          this.todayNutrition = {
            calories: 0,
            protein: 0,
            fat: 0
          }
          
          todayRecords.forEach(record => {
            this.todayNutrition.calories += record.total_calories || 0
            this.todayNutrition.protein += record.total_protein || 0
            this.todayNutrition.fat += record.total_fat || 0
          })
          
          console.log('今日营养数据加载成功:', this.todayNutrition)
        } else {
          console.log('暂无营养记录')
        }
      } catch (error) {
        console.warn('获取今日营养数据失败:', error)
        // 使用默认值，不显示错误给用户
        this.todayNutrition = {
          calories: 0,
          protein: 0,
          fat: 0
        }
      }
    },

    // 保存目标设定
    saveGoals() {
      // 保存到新的统一键名
      localStorage.setItem('nutrition_goals', JSON.stringify(this.goals))
      // 兼容旧键名
      localStorage.setItem('nutritionGoals', JSON.stringify(this.goals))
      localStorage.setItem('calorieGoal', String(this.goals.calories))
      localStorage.setItem('proteinGoal', String(this.goals.protein))
      localStorage.setItem('fatGoal', String(this.goals.fat))
    },
    
    // 获取健康名言
    async loadHealthQuote() {
      try {
        // 这里可以集成Kimi API，暂时使用本地名言库
        const quotes = [
          '健康的身体是灵魂的客厅，病弱的身体是灵魂的监狱。',
          '均衡饮食，适量运动，是健康生活的基石。',
          '每一餐都是对身体的投资，选择营养就是选择健康。',
          '身体是革命的本钱，营养是健康的基础。',
          '合理膳食，规律作息，让生活更美好。'
        ]
        
        // 每天显示不同的名言
        const today = new Date().getDate()
        this.healthQuote = quotes[today % quotes.length]
      } catch (error) {
        console.error('获取健康名言失败:', error)
      }
    },
    
    // 加载最近记录
    async loadRecentRecords() {
      this.isLoading = true
      this.errorMessage = ''
      
      try {
        // 检查是否有session_id，优先使用选择的session_id
        const sessionId = this.selectedSessionId || getSessionId()
        console.log('当前使用的Session ID:', sessionId)
        console.log('选择的Session ID:', this.selectedSessionId)
        
        // 调用实际的API获取历史记录
        const response = await analysisAPI.getHistory(sessionId)
        console.log('API响应:', response)
        
        // 处理axios响应格式
        const data = response.data || response
        console.log('处理后的数据:', data)
        
        if (data && data.records && Array.isArray(data.records)) {
          console.log('找到记录数量:', data.records.length)
          // 只显示最近的3条记录
          this.recentRecords = data.records.slice(0, 3).map(record => ({
            id: record.id,
            ai_description: record.ai_description || '未知食物',
            recognized_foods: record.recognized_foods || [],
            food_name: record.ai_description || '未知食物',
            image_url: record.image_filename ? `/uploads/${record.image_filename}` : '/api/placeholder/80/80',
            total_calories: record.total_calories || 0,
            total_protein: record.total_protein || 0,
            total_carbs: record.total_carbs || 0,
            total_fat: record.total_fat || 0,
            created_at: record.created_at
          }))
          console.log('最近记录加载成功:', this.recentRecords)
        } else {
          this.recentRecords = []
          console.log('API返回数据格式不正确或无记录:', data)
        }
        
      } catch (error) {
        this.errorMessage = '加载最近记录失败，请检查网络连接'
        console.error('加载记录失败:', error)
        console.error('错误详情:', error.response?.data || error.message)
        this.recentRecords = []
      } finally {
        this.isLoading = false
      }
    },
    
    startAnalysis() {
      this.$router.push({ name: 'Analyze' })
    },

    // 处理档案更新事件
    async handleProfileUpdate() {
      console.log('收到档案更新事件，刷新首页数据')
      await this.loadTodayNutrition()
      await this.loadRecentRecords()
    },

    // 处理用户重置事件
    async handleUserReset() {
      console.log('=== handleUserReset 被调用 ===')
      console.log('收到用户重置事件，重新加载用户状态')
      // 重新加载用户档案和目标设定
      this.loadUserProfile()
      this.loadGoalsFromStorage()
      // 重新加载营养数据
      await this.loadTodayNutrition()
      await this.loadRecentRecords()
      console.log('=== handleUserReset 完成 ===')
    },


    
    viewAllRecords() {
      this.$router.push({ name: 'Profile' })
    },
    
    viewRecordDetail(record) {
      console.log('查看记录详情:', record)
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

    // 获取用餐时间标签
    getMealTime(timestamp) {
      const date = new Date(timestamp)
      const hour = date.getHours()
      const today = new Date()
      const isToday = date.toDateString() === today.toDateString()
      const yesterday = new Date(today.getTime() - 24 * 60 * 60 * 1000)
      const isYesterday = date.toDateString() === yesterday.toDateString()
      
      let mealType = ''
      if (hour >= 6 && hour < 10) {
        mealType = '早餐'
      } else if (hour >= 10 && hour < 14) {
        mealType = '午餐'
      } else if (hour >= 14 && hour < 18) {
        mealType = '下午茶'
      } else if (hour >= 18 && hour < 22) {
        mealType = '晚餐'
      } else {
        mealType = '夜宵'
      }
      
      if (isToday) {
        return `今日${mealType}`
      } else if (isYesterday) {
        return `昨日${mealType}`
      } else {
        return `${date.getMonth() + 1}月${date.getDate()}日${mealType}`
      }
    },

    // 获取食物描述
    getFoodDescription(record) {
      if (record.recognized_foods && record.recognized_foods.length > 0) {
        // 如果有识别的食物列表，取前2个主要食物
        const mainFoods = record.recognized_foods.slice(0, 2)
        return mainFoods.join('、')
      } else if (record.food_name) {
        return record.food_name
      } else if (record.ai_description) {
        // 从AI描述中提取食物名称，简化描述
        const description = record.ai_description
        if (description.length > 20) {
          return description.substring(0, 20) + '...'
        }
        return description
      }
      return '未知食物'
    },

    // 获取营养评价
    getNutritionAssessment(record) {
      const calories = record.total_calories || 0
      const protein = record.total_protein || 0
      const carbs = record.total_carbs || 0
      const fat = record.total_fat || 0
      
      // 基于营养成分给出评价
      if (calories < 100) {
        return '热量较低'
      } else if (calories > 800) {
        return '热量偏高'
      } else if (protein > 20) {
        return '蛋白质充足'
      } else if (carbs > 50) {
        return '碳水偏高'
      } else if (fat > 30) {
        return '脂肪偏高'
      } else if (protein >= 10 && carbs <= 40 && fat <= 20) {
        return '营养均衡'
      } else {
        return '营养适中'
      }
    },

    // 获取营养评价的样式类
    getNutritionAssessmentClass(record) {
      const assessment = this.getNutritionAssessment(record)
      
      if (assessment.includes('均衡') || assessment.includes('充足')) {
        return 'assessment-good'
      } else if (assessment.includes('偏高') || assessment.includes('偏低')) {
        return 'assessment-warning'
      } else {
        return 'assessment-normal'
      }
    },

    // 新用户引导相关方法
    onProfileSaved() {
      // 设置为非新用户状态，显示营养概览
      this.isNewUser = false
      // 重新加载用户档案
      this.loadUserProfile()
      this.loadGoalsFromStorage()
      // 重新加载今日营养数据
      this.loadTodayNutrition()
    },

    onSkipSetup() {
      // 用户选择跳过设置，设置为非新用户状态
      this.isNewUser = false
    },

    // 健康状态相关方法
    getCaloriesStatus() {
      const progress = this.caloriesProgress
      if (progress < 50) return 'status-low'
      if (progress < 80) return 'status-good'
      if (progress <= 100) return 'status-excellent'
      return 'status-over'
    },

    getCaloriesIcon() {
      return ''
    },

    getCaloriesMessage() {
      const progress = this.caloriesProgress
      const remaining = this.goals.calories - this.todayNutrition.calories
      
      if (progress < 50) {
        return `还需摄入 ${Math.round(remaining)} kcal，加油！`
      } else if (progress < 80) {
        return `进展不错！还差 ${Math.round(remaining)} kcal 达标`
      } else if (progress <= 100) {
        return `即将达标！还有 ${Math.round(remaining)} kcal`
      } else {
        return `已超出目标 ${Math.round(-remaining)} kcal，注意控制`
      }
    }
  }
}
</script>

<style scoped>
/* 全局容器 */
.home-container {
  max-width: 100%;
  margin: 0 auto;
  padding: 0 20px;
  background-color: #F7F8FA;
  min-height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Helvetica Neue', Helvetica, Arial, sans-serif;
}

/* 顶部问候区域 */
.greeting-area {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 40px 0;
  margin-bottom: 40px;
}

.logo-section {
  flex: 1;
}

.app-logo {
  font-size: 2rem;
  font-weight: 700;
  color: #1E3A8A;
  margin: 0 0 20px 0;
  letter-spacing: 1px;
}

.main-greeting {
  font-size: 1.8rem;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 12px 0;
  line-height: 1.3;
}

.sub-greeting {
  font-size: 1rem;
  color: #6b7280;
  margin: 0;
  line-height: 1.5;
}

.date-section {
  text-align: right;
}

.current-date {
  font-size: 0.9rem;
  color: #6b7280;
  margin: 0;
}

/* 新用户引导区域 */
.new-user-section {
  margin-bottom: 40px;
}

/* 营养概览区域 */
.nutrition-section {
  margin-bottom: 60px;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 30px 0;
  text-align: left;
}

/* 营养卡片 */
.nutrition-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
  margin-bottom: 30px;
}

.nutrition-card {
  background: white;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(0, 0, 0, 0.04);
  display: flex;
  align-items: center;
  gap: 24px;
  transition: all 0.3s ease;
}

.nutrition-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.progress-ring {
  flex-shrink: 0;
}

.card-info {
  flex: 1;
}

.nutrition-name {
  font-size: 1.2rem;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.nutrition-value {
  font-size: 1.8rem;
  font-weight: 300;
  color: #1E3A8A;
  margin: 0 0 4px 0;
  line-height: 1.2;
}

.nutrition-percentage {
  font-size: 1rem;
  color: #6b7280;
  margin: 0;
}

/* 总结性反馈卡片 */
.summary-card {
  background: white;
  border-radius: 16px;
  padding: 24px 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(0, 0, 0, 0.04);
  margin-bottom: 40px;
  text-align: center;
}

.summary-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.summary-text {
  font-size: 1.1rem;
  font-weight: 500;
  color: #1E3A8A;
}

/* 行动区域 */
.action-section {
  margin-bottom: 60px;
}

.record-button {
  width: 100%;
  background: #1E3A8A;
  color: white;
  border: none;
  border-radius: 16px;
  padding: 24px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 20px rgba(30, 58, 138, 0.2);
}

.record-button:hover {
  background: #1e40af;
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(30, 58, 138, 0.3);
}

.button-content h3 {
  font-size: 1.2rem;
  font-weight: 600;
  margin: 0 0 4px 0;
}

.button-content p {
  font-size: 0.9rem;
  opacity: 0.9;
  margin: 0;
}

.button-arrow {
  font-size: 1.5rem;
  font-weight: bold;
  transition: transform 0.3s ease;
}

.record-button:hover .button-arrow {
  transform: translateX(4px);
}

/* 最近记录区域 */
.recent-section {
  margin-bottom: 40px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.view-all-button {
  background: none;
  border: none;
  color: #1E3A8A;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  padding: 8px 16px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.view-all-button:hover {
  background-color: rgba(30, 58, 138, 0.1);
  transform: translateY(-1px);
}

/* 记录列表 */
.records-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.record-item {
  background: white;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(0, 0, 0, 0.04);
}

.record-item:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.record-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.meal-time {
  font-size: 0.9rem;
  font-weight: 600;
  color: #1E3A8A;
}

.record-time {
  font-size: 0.8rem;
  color: #6b7280;
}

.record-main {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.food-description {
  font-size: 1rem;
  font-weight: 500;
  color: #1a1a1a;
  margin: 0;
  line-height: 1.4;
}

.nutrition-assessment {
  display: flex;
  align-items: center;
}

.assessment-tag {
  font-size: 0.8rem;
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 500;
  display: inline-block;
}

.assessment-good {
  background: #dcfce7;
  color: #166534;
}

.assessment-warning {
  background: #fef3c7;
  color: #92400e;
}

.assessment-normal {
  background: #f3f4f6;
  color: #6b7280;
}

.record-arrow {
  font-size: 1.2rem;
  color: #d1d5db;
  margin-left: 12px;
}

/* 加载状态 */
.loading-state {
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

/* 错误状态 */
.error-state {
  text-align: center;
  padding: 60px 20px;
  color: #6b7280;
}

.error-icon {
  font-size: 3rem;
  margin-bottom: 16px;
}

.retry-button {
  background: #1E3A8A;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 0.9rem;
  cursor: pointer;
  margin-top: 12px;
  transition: background-color 0.2s;
}

.retry-button:hover {
  background: #1e40af;
}

/* Session管理工具样式 */
.session-manager {
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 20px;
  margin: 16px 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.session-info {
  margin-bottom: 16px;
}

.session-id-display {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.session-id-display .label {
  font-weight: 600;
  color: #374151;
  font-size: 0.9rem;
}

.session-id {
  background: #1f2937;
  color: #10b981;
  padding: 6px 12px;
  border-radius: 6px;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 0.8rem;
  border: 1px solid #374151;
  word-break: break-all;
}

.session-controls {
  border-top: 1px solid #e5e7eb;
  padding-top: 16px;
}

.control-group {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.control-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 500;
  color: #374151;
  font-size: 0.9rem;
  min-width: 120px;
}

.control-label .icon {
  font-size: 1rem;
}

.select-wrapper {
  flex: 1;
  min-width: 200px;
}

.session-select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  background: white;
  font-size: 0.9rem;
  color: #374151;
  transition: all 0.2s ease;
}

.session-select:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.refresh-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.refresh-btn:hover {
  background: linear-gradient(135deg, #2563eb 0%, #1e40af 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.refresh-btn:active {
  transform: translateY(0);
}

.refresh-btn .icon {
  font-size: 0.9rem;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 16px;
  border: 2px dashed rgba(30, 58, 138, 0.2);
  cursor: pointer;
  transition: all 0.3s ease;
}

.empty-state:hover {
  transform: translateY(-2px);
  border-color: rgba(30, 58, 138, 0.4);
  background: rgba(30, 58, 138, 0.02);
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 16px;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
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

.empty-action {
  color: #1E3A8A;
  font-weight: 600;
  font-size: 0.9rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .home-container {
    padding: 0 16px;
  }
  
  .greeting-area {
    flex-direction: column;
    gap: 20px;
    padding: 30px 0;
    margin-bottom: 30px;
  }
  
  .date-section {
    text-align: left;
  }
  
  .nutrition-cards {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .nutrition-card {
    padding: 24px;
    flex-direction: column;
    text-align: center;
    gap: 16px;
  }
  
  .record-button {
    padding: 20px 24px;
  }
  
  .section-title {
    font-size: 1.3rem;
  }
  
  /* Session管理工具移动端样式 */
  .session-manager {
    padding: 16px;
    margin: 12px 0;
  }
  
  .control-group {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  
  .control-label {
    min-width: auto;
    justify-content: center;
  }
  
  .select-wrapper {
    min-width: auto;
  }
  
  .session-id {
    font-size: 0.7rem;
    padding: 4px 8px;
  }
}

@media (max-width: 480px) {
  .nutrition-card {
    padding: 20px;
  }
  
  .empty-state {
    padding: 40px 16px;
  }
  
  .empty-icon {
    font-size: 3rem;
  }
  
  /* Session管理工具小屏幕样式 */
  .session-manager {
    padding: 12px;
  }
  
  .session-id-display {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .session-id {
    width: 100%;
    text-align: center;
  }
}
</style>