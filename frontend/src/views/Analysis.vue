<template>
  <div class="analysis-page">
    <!-- 步骤指示器 -->
    <div class="steps-indicator">
      <div 
        v-for="(step, index) in steps" 
        :key="index"
        class="step-item"
        :class="{ 
          active: currentStep === index + 1, 
          completed: currentStep > index + 1 
        }"
      >
        <div class="step-number">{{ index + 1 }}</div>
        <div class="step-label">{{ step.label }}</div>
      </div>
    </div>

    <!-- 步骤一：上传与识别 -->
    <div v-if="currentStep === 1" class="step-content">
      <div class="step-header">
        <h2>上传食物图片</h2>
        <p>拍照或选择图片，让AI识别食物</p>
      </div>
      
      <div 
        class="upload-area glass-morphism" 
        :class="{ 
          'has-image': uploadedImage, 
          'drag-over': isDragOver,
          'scanning': isScanning
        }"
        @click="handleUploadAreaClick"
        @drop="handleDrop"
        @dragover="handleDragOver"
        @dragenter="handleDragEnter"
        @dragleave="handleDragLeave"
      >
        <!-- 上传占位符 -->
        <div v-if="!uploadedImage" class="upload-placeholder">
          <div class="upload-icon"></div>
          <h3 v-if="!isDragOver">点击或拖拽图片</h3>
          <h3 v-else>松开鼠标上传图片</h3>
          <p v-if="!isDragOver">支持 JPG、PNG 格式</p>
        </div>
        
        <!-- 图片预览区域 -->
        <div v-else class="image-preview-container">
          <div class="image-preview">
            <img :src="uploadedImage" alt="上传的图片" />
            <button class="change-image-btn" @click="triggerFileInput">更换图片</button>
            
            <!-- 声纳扫描动画层 -->
            <div v-if="isScanning" class="sonar-scan-overlay">
              <div class="scan-line"></div>
              <div class="scan-pulse"></div>
            </div>
          </div>
        </div>
        
        <input 
          ref="fileInput" 
          type="file" 
          accept="image/*" 
          @change="handleFileSelect" 
          style="display: none"
        />
      </div>
      
      <!-- 补充说明区域 - 滑入动画 -->
      <transition name="slide-in">
        <div v-if="uploadedImage && showAdditionalInput" class="additional-info-section">
          <div class="additional-info">
            <textarea 
              v-model="additionalDescription"
              placeholder="补充说明（如：这是200克的全麦面包和一杯脱脂牛奶）"
              class="description-input"
            ></textarea>
          </div>
          
          <div class="step-actions">
            <button 
              class="primary-btn confirm-recognize-btn" 
              @click="recognizeFood"
              :disabled="isRecognizing"
            >
              <span v-if="isRecognizing">
                <div class="loading-dots"></div>
                AI正在深度分析中...
              </span>
              <span v-else>确认并识别</span>
            </button>
          </div>
        </div>
      </transition>
    </div>

    <!-- 步骤二：确认与分析 -->
    <div v-if="currentStep === 2" class="step-content">
      <div class="step-header">
        <h2>确认识别结果</h2>
        <p>检查识别的食物，可以删除错误项或手动添加</p>
      </div>
      
      <div class="recognition-result">
        <div class="uploaded-image-display">
          <img :src="uploadedImage" alt="上传的图片" />
        </div>
        
        <div class="food-tags">
          <h3>识别到的食物：</h3>
          <div class="tags-container">
            <div 
              v-for="(food, index) in recognizedFoods" 
              :key="index"
              class="food-tag"
            >
              <span>{{ food.food_name }}</span>
              <button @click="removeFood(index)" class="remove-tag">×</button>
            </div>
          </div>
          
          <button class="add-food-btn" @click="showAddFoodModal = true">
            + 手动添加食物
          </button>
        </div>
        
        <!-- 动态营养构成旭日图 -->
        <SunburstChart 
          :nutrition-data="totalNutrition"
          :food-details="recognizedFoods"
        />
      </div>
      
      <div class="step-actions">
        <button class="secondary-btn" @click="goToStep(1)">上一步</button>
        <button class="primary-btn" @click="goToStep(3)">下一步：获取健康建议</button>
      </div>
    </div>

    <!-- 步骤三：个性化与生成 -->
    <div v-if="currentStep === 3" class="step-content">
      <div class="step-header">
        <h2>个性化设置</h2>
        <p>设置您的健康目标，获取专属建议</p>
      </div>
      
      <div class="personalization-form">
        <div class="form-group">
          <label>我的健康目标：</label>
          <select v-model="healthGoal" class="form-select">
            <option value="健康减重">健康减重</option>
            <option value="增肌塑形">增肌塑形</option>
            <option value="维持体重">维持体重</option>
            <option value="营养均衡">营养均衡</option>
            <option value="控制血糖">控制血糖</option>
            <option value="改善体质">改善体质</option>
          </select>
        </div>
        
        <div class="form-group">
          <label>饮食偏好：</label>
          <div class="checkbox-group">
            <label class="checkbox-item">
              <input type="checkbox" v-model="dietaryNeeds" value="vegetarian">
              <span>素食主义</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="dietaryNeeds" value="vegan">
              <span>纯素食</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="dietaryNeeds" value="keto">
              <span>生酮饮食</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="dietaryNeeds" value="low_carb">
              <span>低碳水</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="dietaryNeeds" value="high_protein">
              <span>高蛋白</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="dietaryNeeds" value="gluten_free">
              <span>无麸质</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="dietaryNeeds" value="dairy_free">
              <span>无乳制品</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="dietaryNeeds" value="low_sodium">
              <span>低钠</span>
            </label>
          </div>
        </div>
      </div>
      
      <div class="step-actions">
        <button class="secondary-btn" @click="goToStep(2)">上一步</button>
        <button 
          class="primary-btn generate-btn" 
          @click="generatePlan"
          :disabled="isGenerating"
        >
          <span v-if="isGenerating">您的专属AI顾问正在思考中...</span>
          <span v-else>生成我的专属方案</span>
        </button>
      </div>
    </div>

    <!-- AI生成的报告 -->
    <div v-if="currentStep === 4" class="step-content">
      <div class="report-header">
        <h2>您的专属健康方案</h2>
        <p v-if="isStreaming">AI正在为您量身定制方案...</p>
        <p v-else>基于AI分析为您量身定制</p>
      </div>
      
      <!-- 流式生成状态 -->
      <div v-if="isStreaming" class="streaming-indicator">
        <div class="typing-indicator">
          <span></span>
          <span></span>
          <span></span>
        </div>
        <span>AI正在思考中...</span>
      </div>
      
      <div class="report-content">
        <div class="report-section">
          <h3>针对性营养分析</h3>
          <div class="report-text streaming-text" v-html="formatReportText(streamingSections.health_analysis)"></div>
          <div v-if="isStreaming && streamingSections.health_analysis" class="cursor-blink">|</div>
        </div>
        
        <div class="report-section" v-if="streamingSections.diet_recommendations || !isStreaming">
          <h3>个性化食谱推荐</h3>
          <div class="report-text streaming-text" v-html="formatReportText(streamingSections.diet_recommendations)"></div>
          <div v-if="isStreaming && streamingSections.diet_recommendations" class="cursor-blink">|</div>
        </div>
        
        <div class="report-section" v-if="streamingSections.fitness_plan || !isStreaming">
          <h3>配套运动方案</h3>
          <div class="report-text streaming-text" v-html="formatReportText(streamingSections.fitness_plan)"></div>
          <div v-if="isStreaming && streamingSections.fitness_plan" class="cursor-blink">|</div>
        </div>
      </div>
      
      <div class="step-actions" v-if="!isStreaming">
        <button class="secondary-btn" @click="saveToProfile">保存到我的档案</button>
        <button 
          class="secondary-btn pdf-btn" 
          @click="downloadPDF"
          :disabled="!planId"
          :title="!planId ? '请先保存方案到档案' : '下载PDF报告'"
        >
          📄 下载PDF报告
        </button>
        <button class="primary-btn" @click="completeAnalysis">完成</button>
      </div>
    </div>

    <!-- 手动添加食物模态框 -->
    <div v-if="showAddFoodModal" class="modal-overlay" @click="showAddFoodModal = false">
      <div class="modal-content" @click.stop>
        <h3>添加食物</h3>
        <input 
          v-model="newFoodName" 
          placeholder="输入食物名称" 
          class="food-input"
          @keyup.enter="addFood"
        />
        <div class="modal-actions">
          <button @click="showAddFoodModal = false" class="secondary-btn">取消</button>
          <button @click="addFood" class="primary-btn">添加</button>
        </div>
      </div>
    </div>

    <!-- 加载遮罩 -->
    <div v-if="isRecognizing || (isGenerating && !isStreaming)" class="loading-overlay">
      <div class="loading-content">
        <div class="loading-spinner"></div>
        <h3 v-if="isRecognizing">AI正在深度分析图片...</h3>
        <h3 v-if="isGenerating && !isStreaming">AI正在生成专属方案...</h3>
        
        <div v-if="isRecognizing" class="loading-steps">
          <p class="loading-main-text">正在使用BLIP视觉模型识别食物，请耐心等待</p>
          <div class="loading-tips">
            <p>处理时间通常为30-60秒</p>
            <p>图片越清晰，识别越准确</p>
            <p>添加文字描述可提高识别精度</p>
          </div>
        </div>
        
        <p v-if="isGenerating && !isStreaming">正在根据您的需求定制健康建议</p>
      </div>
    </div>
  </div>
</template>

<script>
import { analysisAPI } from '@/api/analysis'
import { planAPI } from '@/api/plan'
import { eventBus } from '@/utils/eventBus'
import SunburstChart from '@/components/SunburstChart.vue'

export default {
  name: 'Analysis',
  components: {
    SunburstChart
  },
  data() {
    return {
      // 步骤控制
      currentStep: 1,
      steps: [
        { label: '上传识别' },
        { label: '确认分析' },
        { label: '个性化生成' }
      ],
      
      // 步骤一：上传
      uploadedImage: null,
      additionalDescription: '',
      isRecognizing: false,
      isDragOver: false,
      // 新增状态变量
      isScanning: false,
      showAdditionalInput: false,
      
      // 步骤二：确认
      recognizedFoods: [],
      totalNutrition: {
        calories: 0,
        protein: 0,
        carbs: 0,
        fat: 0
      },
      showAddFoodModal: false,
      newFoodName: '',
      
      // 步骤三：个性化
      healthGoal: '减重',
      dietaryNeeds: [],
      isGenerating: false,
      
      // 步骤四：结果
      generatedPlan: null,
      analysisId: null,
      planId: null,
      
      // 流式生成相关
      streamingText: '',
      isStreaming: false,
      streamingSections: {
        health_analysis: '',
        diet_recommendations: '',
        fitness_plan: ''
      }
    }
  },
  methods: {
    // 文件选择相关
    triggerFileInput() {
      console.log('triggerFileInput called')
      console.log('fileInput ref:', this.$refs.fileInput)
      if (this.$refs.fileInput) {
        this.$refs.fileInput.click()
        console.log('File input clicked')
      } else {
        console.error('File input ref not found')
      }
    },
    
    handleUploadAreaClick(event) {
      console.log('handleUploadAreaClick called')
      console.log('uploadedImage:', this.uploadedImage)
      console.log('Event target:', event.target)
      console.log('Current target:', event.currentTarget)
      
      // 只有在没有上传图片时才触发文件选择
      if (!this.uploadedImage) {
        console.log('Triggering file input...')
        this.triggerFileInput()
      } else {
        console.log('Image already uploaded, not triggering file input')
      }
    },
    
    handleFileSelect(event) {
      console.log('handleFileSelect called')
      console.log('event:', event)
      const file = event.target.files[0]
      console.log('Selected file:', file)
      if (file) {
        this.processFile(file)
      }
    },
    
    // 处理文件（统一处理拖拽和点击上传的文件）
    processFile(file) {
      if (!file.type.startsWith('image/')) {
        alert('请选择图片文件')
        return
      }
      
      const reader = new FileReader()
      reader.onload = (e) => {
        this.uploadedImage = e.target.result
        
        // 图片上传后立即启动声纳扫描动画
        this.startSonarScan()
      }
      reader.readAsDataURL(file)
    },
    
    // 启动声纳扫描动画
    startSonarScan() {
      this.isScanning = true
      
      // 声纳扫描持续3秒，为用户提供输入时间
      setTimeout(() => {
        this.isScanning = false
        // 扫描完成后显示补充说明文本框
        this.showAdditionalInput = true
      }, 3000)
    },
    
    // 拖拽相关方法
    handleDragOver(event) {
      console.log('handleDragOver called')
      event.preventDefault()
      this.isDragOver = true
    },
    
    handleDragEnter(event) {
      console.log('handleDragEnter called')
      event.preventDefault()
      this.isDragOver = true
    },
    
    handleDragLeave(event) {
      console.log('handleDragLeave called')
      event.preventDefault()
      this.isDragOver = false
    },
    
    handleDrop(event) {
      console.log('handleDrop called')
      console.log('event:', event)
      event.preventDefault()
      this.isDragOver = false
      
      const files = event.dataTransfer.files
      console.log('Dropped files:', files)
      if (files.length > 0) {
        console.log('Processing dropped file:', files[0])
        this.processFile(files[0])
      }
    },
    
    // 步骤控制
    goToStep(step) {
      this.currentStep = step
    },
    
    // 步骤一：识别食物
    async recognizeFood() {
      this.isRecognizing = true
      
      try {
        console.log('开始图片分析...')
        
        // 准备图片数据
        const imageData = {
          image: this.uploadedImage,
          description: this.additionalDescription
        }
        
        // 调用分析API，现在有60秒超时时间
        const result = await analysisAPI.analyzeImage(imageData)
        
        console.log('分析完成，处理结果...')
        
        // 处理识别结果 - 使用正确的字段名
        this.analysisId = result.analysis_id
        this.recognizedFoods = result.nutrition_analysis || []
        this.aiDescription = result.ai_description || ''
        
        // 映射后端字段到前端字段
        const backendNutrition = result.total_nutrition || {}
        this.totalNutrition = {
          calories: backendNutrition.calories || 0,
          protein: backendNutrition.protein || 0,
          carbs: backendNutrition.carbohydrate || 0,  // 后端字段名是carbohydrate
          fat: backendNutrition.fat || 0
        }
        
        console.log('识别成功，跳转到下一步')
        
        // 识别成功后，平滑过渡到步骤二
        setTimeout(() => {
          this.currentStep = 2
        }, 500) // 给用户一点时间看到成功状态
        
      } catch (error) {
        console.error('识别失败:', error)
        
        // 更友好的错误提示，特别处理超时错误
        let errorMessage = '识别失败，请重试'
        
        if (error.code === 'ECONNABORTED' && error.message.includes('timeout')) {
          errorMessage = 'AI分析超时，图片可能过于复杂。请尝试：\n1. 选择更清晰简单的图片\n2. 添加文字描述帮助识别\n3. 稍后重试'
        } else if (error.response) {
          switch (error.response.status) {
            case 400:
              errorMessage = '图片格式不正确，请重新选择'
              break
            case 413:
              errorMessage = '图片文件过大，请选择较小的图片'
              break
            case 500:
              errorMessage = 'AI服务暂时不可用，请稍后重试'
              break
            case 502:
            case 503:
            case 504:
              errorMessage = '服务器繁忙，请稍后重试'
              break
            default:
              errorMessage = `识别失败 (${error.response.status})，请重试`
          }
        } else if (error.request) {
          errorMessage = '网络连接失败，请检查网络后重试'
        }
        
        alert(errorMessage)
      } finally {
        this.isRecognizing = false
      }
    },
    
    // 步骤二：食物管理
    removeFood(index) {
      this.recognizedFoods.splice(index, 1)
      this.calculateTotalNutrition()
    },
    
    addFood() {
      if (this.newFoodName.trim()) {
        // 简单的食物添加，实际项目中应该从数据库搜索
        this.recognizedFoods.push({
          food_name: this.newFoodName.trim(),  // 使用与后端一致的字段名
          calories: 100, // 默认值，实际应该从数据库获取
          protein: 5,
          carbohydrate: 15,  // 使用与后端一致的字段名
          fat: 3
        })
        this.calculateTotalNutrition()
        this.newFoodName = ''
        this.showAddFoodModal = false
      }
    },
    
    calculateTotalNutrition() {
      this.totalNutrition = this.recognizedFoods.reduce((total, food) => ({
        calories: total.calories + (food.calories || 0),
        protein: total.protein + (food.protein || 0),
        carbs: total.carbs + (food.carbohydrate || 0),  // 后端字段名是carbohydrate
        fat: total.fat + (food.fat || 0)
      }), { calories: 0, protein: 0, carbs: 0, fat: 0 })
    },
    
    // 步骤三：生成方案
    async generatePlan() {
      this.isGenerating = true
      this.isStreaming = true
      this.streamingText = ''
      this.streamingSections = {
        health_analysis: '',
        diet_recommendations: '',
        fitness_plan: ''
      }
      
      // 立即跳转到结果页面显示流式生成
      this.currentStep = 4
      
      try {
        // 从 healthProfile 对象读取档案化数据
        let profileData = {}
        let nutritionGoals = { calories: null, protein: null, fat: null }
        
        const healthProfileStr = localStorage.getItem('healthProfile')
        if (healthProfileStr) {
          try {
            const healthProfile = JSON.parse(healthProfileStr)
            // 提取档案化数据
            profileData = {
              age: healthProfile.age,
              gender: healthProfile.gender,
              height_cm: healthProfile.heightCm,
              weight_kg: healthProfile.weightKg,
              target_weight_kg: healthProfile.targetWeightKg,
              activity_level: healthProfile.activityLevel
            }
            // 提取营养目标
            if (healthProfile.nutritionGoals) {
              nutritionGoals = {
                calories: healthProfile.nutritionGoals.calories,
                protein: healthProfile.nutritionGoals.protein,
                fat: healthProfile.nutritionGoals.fat
              }
            }
          } catch (e) {
            console.warn('解析 healthProfile 失败:', e)
          }
        }
        
        // 兼容性：如果没有 healthProfile，从旧的存储方式读取
        if (!healthProfileStr) {
          profileData = {
            age: localStorage.getItem('age') ? parseInt(localStorage.getItem('age')) : null,
            gender: localStorage.getItem('gender'),
            height_cm: localStorage.getItem('height_cm') ? parseInt(localStorage.getItem('height_cm')) : null,
            weight_kg: localStorage.getItem('weight_kg') ? parseInt(localStorage.getItem('weight_kg')) : null,
            target_weight_kg: localStorage.getItem('target_weight_kg') ? parseInt(localStorage.getItem('target_weight_kg')) : null,
            activity_level: localStorage.getItem('activity_level') ? parseFloat(localStorage.getItem('activity_level')) : null
          }
          
          const savedGoalsStr = localStorage.getItem('nutrition_goals')
          if (savedGoalsStr) {
            try {
              const parsed = JSON.parse(savedGoalsStr)
              nutritionGoals = {
                calories: parsed?.calories ?? null,
                protein: parsed?.protein ?? null,
                fat: parsed?.fat ?? null
              }
            } catch (e) {
              console.warn('解析营养目标失败:', e)
            }
          }
        }
        
        // 构建用户偏好对象（过滤掉null值）
        const userPreferences = {}
        if (nutritionGoals.calories !== null) userPreferences.calorie_goal = parseInt(nutritionGoals.calories)
        if (nutritionGoals.protein !== null) userPreferences.protein_goal = parseInt(nutritionGoals.protein)
        if (nutritionGoals.fat !== null) userPreferences.fat_goal = parseInt(nutritionGoals.fat)
        
        // 合并档案化数据和情景化数据
        const planData = {
          analysis_id: this.analysisId,
          // 情景化数据（来自当前页面）
          health_goal: this.healthGoal,
          dietary_needs: this.dietaryNeeds,
          // 档案化数据（来自 healthProfile）
          ...profileData,
          user_preferences: userPreferences
        }
        
        await planAPI.generatePlanStream(
          planData,
          (chunk) => {
            // 处理每个数据块
            if (typeof chunk === 'object' && chunk !== null) {
              // 处理JSON格式的数据
              this.handleJsonChunk(chunk)
            } else {
              // 处理文本格式的数据（兼容性）
              this.streamingText += chunk
              this.parseStreamingContent(chunk)
            }
          },
          () => {
            // 流式生成完成
            this.isStreaming = false
            this.isGenerating = false
            
            // 将流式内容转换为最终的结果格式
            this.generatedPlan = {
              health_analysis: this.streamingSections.health_analysis || '健康分析生成中...',
              diet_recommendations: this.streamingSections.diet_recommendations ? 
                this.streamingSections.diet_recommendations.split('\n').filter(line => line.trim()) : 
                ['膳食建议生成中...'],
              fitness_plan: this.streamingSections.fitness_plan || '运动方案生成中...'
            }
            
            console.log('流式生成完成', this.generatedPlan)
          },
          (error) => {
            // 处理错误
            console.error('流式生成失败:', error)
            this.isStreaming = false
            this.isGenerating = false
            alert('生成方案失败，请重试')
          }
        )
        
      } catch (error) {
        console.error('生成方案失败:', error)
        this.isStreaming = false
        this.isGenerating = false
        alert('生成方案失败，请重试')
      }
    },
    
    // 处理JSON格式的数据块
    handleJsonChunk(jsonData) {
      console.log('收到JSON数据:', jsonData)
      
      if (jsonData.stage && jsonData.content) {
        // 处理流式内容数据 - 实现逐字显示
        switch (jsonData.stage) {
          case 'nutrition_analysis':
            this.typewriterEffect('health_analysis', jsonData.content)
            break
          case 'diet_planning':
            // 如果是数组，转换为字符串
            let content = Array.isArray(jsonData.content) ? jsonData.content.join('\n') : jsonData.content
            this.typewriterEffect('diet_recommendations', content)
            break
          case 'fitness_planning':
            this.typewriterEffect('fitness_plan', jsonData.content)
            break
        }
      } else if (jsonData.stage && jsonData.completed) {
        // 处理阶段完成标记
        console.log(`${jsonData.stage} 阶段完成`)
      } else if (jsonData.message) {
        // 处理进度消息
        console.log('进度消息:', jsonData.message)
      } else if (jsonData.error) {
        // 处理错误
        console.error('生成错误:', jsonData.error)
        alert('生成方案时出现错误：' + jsonData.error)
      }
    },

    // 新增：打字机效果方法
    typewriterEffect(section, content) {
      if (!this.streamingSections[section]) {
        this.streamingSections[section] = ''
      }
      
      // 直接添加内容，避免逐字符处理导致的中文编码问题
      this.streamingSections[section] += content
      this.$forceUpdate() // 强制更新视图
    },

    // 解析流式内容到不同部分
    parseStreamingContent(chunk) {
      // 确保chunk是正确的UTF-8字符串
      if (typeof chunk !== 'string') {
        chunk = String(chunk)
      }
      
      // 根据标题分割内容到不同部分
      const fullText = this.streamingText
      
      // 使用更宽松的匹配模式，支持多种标题格式
      const nutritionMatch = fullText.match(/(?:##\s*)?针对性营养分析[：:\s]*([\s\S]*?)(?=(?:##\s*)?个性化食谱推荐|(?:##\s*)?配套运动方案|$)/i)
      const dietMatch = fullText.match(/(?:##\s*)?个性化食谱推荐[：:\s]*([\s\S]*?)(?=(?:##\s*)?配套运动方案|$)/i)
      const fitnessMatch = fullText.match(/(?:##\s*)?配套运动方案[：:\s]*([\s\S]*?)$/i)
      
      // 清空之前的内容，重新分配
      this.streamingSections.health_analysis = ''
      this.streamingSections.diet_recommendations = ''
      this.streamingSections.fitness_plan = ''
      
      // 更新各个部分的内容
      if (nutritionMatch) {
        this.streamingSections.health_analysis = nutritionMatch[1].trim()
      }
      
      if (dietMatch) {
        this.streamingSections.diet_recommendations = dietMatch[1].trim()
      }
      
      if (fitnessMatch) {
        this.streamingSections.fitness_plan = fitnessMatch[1].trim()
      }
      
      // 如果没有找到标准格式的分段，尝试其他分割方式
      if (!nutritionMatch && !dietMatch && !fitnessMatch) {
        // 尝试按照关键词进行分割
        let remainingText = fullText
        
        // 查找各个部分的起始位置
        const nutritionStart = remainingText.search(/针对性营养分析/i)
        const dietStart = remainingText.search(/个性化食谱推荐/i)
        const fitnessStart = remainingText.search(/配套运动方案/i)
        
        // 如果找到了分段标题，按位置分割内容
        if (nutritionStart !== -1 || dietStart !== -1 || fitnessStart !== -1) {
          const positions = [
            { type: 'nutrition', pos: nutritionStart, title: '针对性营养分析' },
            { type: 'diet', pos: dietStart, title: '个性化食谱推荐' },
            { type: 'fitness', pos: fitnessStart, title: '配套运动方案' }
          ].filter(item => item.pos !== -1).sort((a, b) => a.pos - b.pos)
          
          for (let i = 0; i < positions.length; i++) {
            const current = positions[i]
            const next = positions[i + 1]
            
            const startPos = current.pos + current.title.length
            const endPos = next ? next.pos : remainingText.length
            const content = remainingText.substring(startPos, endPos).trim()
            
            // 移除可能的标题符号
            const cleanContent = content.replace(/^[：:\s]+/, '').trim()
            
            if (current.type === 'nutrition') {
              this.streamingSections.health_analysis = cleanContent
            } else if (current.type === 'diet') {
              this.streamingSections.diet_recommendations = cleanContent
            } else if (current.type === 'fitness') {
              this.streamingSections.fitness_plan = cleanContent
            }
          }
        } else {
          // 如果完全没有找到分段标题，只有在内容很少的情况下才放入健康分析
          // 避免将大量内容错误分类
          if (fullText.length < 200) {
            this.streamingSections.health_analysis = fullText
          }
        }
      }
      
      // 强制更新视图
      this.$forceUpdate()
    },
    
    // 步骤四：结果处理
    formatReportText(text) {
      if (!text) return ''
      
      // 如果是数组，转换为列表格式
      if (Array.isArray(text)) {
        return '<ul>' + text.map(item => `<li>${item}</li>`).join('') + '</ul>'
      }
      
      // 如果不是字符串，转换为字符串
      if (typeof text !== 'string') {
        text = String(text)
      }
      
      // 高级文本格式化
      let formattedText = text
        // 处理粗体文本
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        
        // 处理数字编号列表 (1. 2. 3. 等)
        .replace(/^(\d+)\.\s*(.+)$/gm, '<div class="numbered-item"><span class="number">$1.</span><span class="content">$2</span></div>')
        
        // 处理中文编号 (①②③ 等)
        .replace(/^([①②③④⑤⑥⑦⑧⑨⑩])\s*(.+)$/gm, '<div class="chinese-numbered-item"><span class="chinese-number">$1</span><span class="content">$2</span></div>')
        
        // 处理破折号列表
        .replace(/^[-–—]\s*(.+)$/gm, '<div class="dash-item"><span class="dash">•</span><span class="content">$1</span></div>')
        
        // 处理营养数据格式 (如: P14 g｜F2 g｜C12 g)
        .replace(/([PFC])(\d+(?:\.\d+)?)\s*g/g, '<span class="nutrient-value"><span class="nutrient-type">$1</span><span class="nutrient-amount">$2g</span></span>')
        
        // 处理卡路里数据
        .replace(/(\d+(?:\.\d+)?)\s*kcal/g, '<span class="calorie-value">$1 kcal</span>')
        
        // 处理时间格式 (如: 7:30, 15:30)
        .replace(/(\d{1,2}:\d{2})/g, '<span class="time-value">$1</span>')
        
        // 处理重量单位 (如: 120g, 250ml)
        .replace(/(\d+(?:\.\d+)?)\s*(g|ml|kg)\b/g, '<span class="weight-value">$1$2</span>')
        
        // 处理百分比
        .replace(/(\d+(?:\.\d+)?)\s*%/g, '<span class="percentage-value">$1%</span>')
        
        // 处理段落分隔 - 将连续的句号后面跟着数字或中文的情况识别为新段落
        .replace(/([。！？])\s*(\d+[\.、]|[①②③④⑤⑥⑦⑧⑨⑩]|[一二三四五六七八九十]、)/g, '$1</p><p class="formatted-paragraph">$2')
        
        // 处理普通换行
        .replace(/\n\s*\n/g, '</p><p class="formatted-paragraph">')
        .replace(/\n/g, '<br>')
      
      // 包装在段落标签中
      if (!formattedText.includes('<p class="formatted-paragraph">')) {
        formattedText = `<p class="formatted-paragraph">${formattedText}</p>`
      } else {
        formattedText = `<p class="formatted-paragraph">${formattedText}</p>`
      }
      
      return formattedText
    },
    
    async saveToProfile() {
      if (!this.generatedPlan || !this.analysisId) {
        alert('请先生成健康方案')
        return
      }

      try {
        // 调用后端API保存健康方案
        const response = await planAPI.generatePlan({
          analysis_id: this.analysisId,
          health_goal: this.healthGoal,
          dietary_needs: this.dietaryNeeds,
          user_preferences: {}
        })

        if (response && response.data) {
          // 保存planId
          this.planId = response.data.plan_id
          
          // 保存到本地存储作为备份
          localStorage.setItem('lastHealthPlan', JSON.stringify({
            plan: this.generatedPlan,
            analysisId: this.analysisId,
            planId: this.planId,
            date: new Date().toISOString()
          }))
          
          alert('健康方案已保存到您的档案')
          
          // 触发其他页面的数据更新
          this.$nextTick(() => {
            eventBus.emit('profile-updated')
          })
        }
      } catch (error) {
        console.error('保存健康方案失败:', error)
        // 即使API调用失败，也保存到本地存储
        localStorage.setItem('lastHealthPlan', JSON.stringify({
          plan: this.generatedPlan,
          analysisId: this.analysisId,
          date: new Date().toISOString()
        }))
        alert('保存成功（已保存到本地）')
      }
    },

    async downloadPDF() {
      if (!this.planId) {
        alert('请先保存健康方案到档案')
        return
      }

      try {
        await planAPI.downloadPDF(this.planId)
        // 成功消息已在API方法中处理
      } catch (error) {
        console.error('下载PDF失败:', error)
        alert('下载PDF失败，请重试')
      }
    },
    
    completeAnalysis() {
      // 重置所有状态
      this.resetAnalysis()
      // 返回首页
      this.$router.push('/')
    },
    
    resetAnalysis() {
      this.currentStep = 1
      this.uploadedImage = null
      this.additionalDescription = ''
      this.recognizedFoods = []
      this.totalNutrition = { calories: 0, protein: 0, carbs: 0, fat: 0 }
      this.generatedPlan = null
      this.analysisId = null
      this.showAddFoodModal = false
      this.newFoodName = ''
      // 重置新增的状态变量
      this.isScanning = false
      this.showAdditionalInput = false
      this.isRecognizing = false
      this.isDragOver = false
      
      // 重新加载默认的健康目标和饮食偏好
      this.loadDefaultValues()
    },

    // 从 healthProfile 加载默认的健康目标和饮食偏好
    loadDefaultValues() {
      const healthProfileStr = localStorage.getItem('healthProfile')
      if (healthProfileStr) {
        try {
          const healthProfile = JSON.parse(healthProfileStr)
          // 加载默认健康目标
          if (healthProfile.healthGoal) {
            this.healthGoal = healthProfile.healthGoal
          }
          // 加载默认饮食偏好
          if (healthProfile.dietaryPreferences && Array.isArray(healthProfile.dietaryPreferences)) {
            this.dietaryNeeds = [...healthProfile.dietaryPreferences]
          }
        } catch (e) {
          console.warn('解析 healthProfile 失败:', e)
          // 使用默认值
          this.healthGoal = '健康减重'
          this.dietaryNeeds = []
        }
      } else {
        // 兼容性：从旧的存储方式加载
        const savedGoal = localStorage.getItem('health_goal')
        const savedPreferences = localStorage.getItem('dietary_preferences')
        
        if (savedGoal) this.healthGoal = savedGoal
        if (savedPreferences) {
          try {
            this.dietaryNeeds = JSON.parse(savedPreferences)
          } catch (e) {
            this.dietaryNeeds = []
          }
        }
      }
    }
  },
  
  mounted() {
    // 从 healthProfile 对象加载默认值
    this.loadDefaultValues()
  }
}
</script>

<style scoped>
.analysis-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
  min-height: calc(100vh - 140px);
}

/* 步骤指示器 */
.steps-indicator {
  display: flex;
  justify-content: center;
  margin-bottom: 30px;
  padding: 0 20px;
}

.step-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  position: relative;
}

.step-item:not(:last-child)::after {
  content: '';
  position: absolute;
  top: 15px;
  right: -50%;
  width: 100%;
  height: 2px;
  background: #e0e0e0;
  z-index: 1;
}

.step-item.completed:not(:last-child)::after {
  background: #4CAF50;
}

.step-number {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #e0e0e0;
  color: #666;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  margin-bottom: 8px;
  position: relative;
  z-index: 2;
}

.step-item.active .step-number {
  background: #4CAF50;
  color: white;
}

.step-item.completed .step-number {
  background: #4CAF50;
  color: white;
}

.step-label {
  font-size: 12px;
  color: #666;
  text-align: center;
}

.step-item.active .step-label {
  color: #4CAF50;
  font-weight: bold;
}

/* 步骤内容 */
.step-content {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.step-header {
  text-align: center;
  margin-bottom: 30px;
}

.step-header h2 {
  margin: 0 0 10px 0;
  color: #333;
  font-size: 24px;
}

.step-header p {
  margin: 0;
  color: #666;
  font-size: 16px;
}

/* 步骤一：上传区域 */
.upload-area {
  border: 2px dashed #ddd;
  border-radius: 12px;
  padding: 40px;
  text-align: center;
  margin-bottom: 20px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.upload-area:hover {
  border-color: #4CAF50;
  background: #f8fff8;
}

.upload-area.drag-over {
  border-color: #4CAF50;
  background: #e8f5e8;
  transform: scale(1.02);
}

.upload-area.has-image {
  border: 2px solid #4CAF50;
  background: #f8fff8;
}

.upload-placeholder {
  cursor: pointer;
}

.upload-icon {
  font-size: 48px;
  margin-bottom: 15px;
}

.upload-placeholder h3 {
  margin: 0 0 10px 0;
  color: #333;
}

.upload-placeholder p {
  margin: 0;
  color: #666;
}

.image-preview {
  position: relative;
}

.image-preview img {
  max-width: 100%;
  max-height: 300px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.change-image-btn {
  position: absolute;
  top: 10px;
  right: 10px;
  background: rgba(0,0,0,0.7);
  color: white;
  border: none;
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.3s ease;
  backdrop-filter: blur(4px);
}

.change-image-btn:hover {
  background: rgba(0,0,0,0.8);
  transform: scale(1.05);
}

.change-image-btn:active {
  transform: scale(0.95);
}

.additional-info {
  margin-bottom: 20px;
}

.description-input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  resize: vertical;
  min-height: 80px;
  font-family: inherit;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  background: #fafafa;
}

.description-input:focus {
  outline: none;
  border-color: #4CAF50;
  box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.1);
  background: #ffffff;
  transform: translateY(-1px);
}

/* 步骤二：识别结果 */
.recognition-result {
  margin-bottom: 30px;
}

.uploaded-image-display {
  text-align: center;
  margin-bottom: 20px;
}

.uploaded-image-display img {
  max-width: 200px;
  max-height: 150px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.food-tags h3 {
  margin: 0 0 15px 0;
  color: #333;
}

.tags-container {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 15px;
}

.food-tag {
  display: flex;
  align-items: center;
  background: #e8f5e8;
  border: 1px solid #4CAF50;
  border-radius: 20px;
  padding: 8px 12px;
  font-size: 14px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
}

.food-tag:hover {
  background: #d4edda;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
}

.food-tag span {
  margin-right: 8px;
}

.remove-tag {
  background: none;
  border: none;
  color: #f44336;
  cursor: pointer;
  font-size: 16px;
  font-weight: bold;
  padding: 0;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.remove-tag:hover {
  background: #f44336;
  color: white;
  transform: scale(1.1);
}

.remove-tag:active {
  transform: scale(0.9);
}

.add-food-btn {
  background: #f0f0f0;
  border: 1px dashed #999;
  border-radius: 20px;
  padding: 8px 16px;
  cursor: pointer;
  font-size: 14px;
  color: #666;
}

.add-food-btn:hover {
  background: #e0e0e0;
}

.nutrition-preview {
  margin-top: 30px;
}

.nutrition-preview h3 {
  margin: 0 0 15px 0;
  color: #333;
}

.nutrition-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 15px;
}

.nutrition-card {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 15px;
  text-align: center;
  border: 1px solid #e9ecef;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
}

.nutrition-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  background: #ffffff;
}

.nutrition-icon {
  font-size: 24px;
  margin-bottom: 8px;
}

.nutrition-value {
  display: block;
  font-size: 20px;
  font-weight: bold;
  color: #333;
}

.nutrition-unit {
  font-size: 12px;
  color: #666;
}

/* 步骤三：个性化表单 */
.personalization-form {
  margin-bottom: 30px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: bold;
  color: #333;
}

.form-select {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 16px;
  background: white;
}

.checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.checkbox-item input {
  margin-right: 8px;
}

/* 步骤四：报告 */
.report-header {
  text-align: center;
  margin-bottom: 40px;
  padding: 20px 0;
}

.report-header h2 {
  margin: 0 0 15px 0;
  color: #2c3e50;
  font-size: 28px;
  font-weight: 700;
  letter-spacing: -0.5px;
}

.report-header p {
  color: #666;
  font-size: 16px;
  margin: 0;
}

.report-content {
  margin-bottom: 40px;
  max-width: 1000px;
  margin-left: auto;
  margin-right: auto;
}

.report-section {
  background: linear-gradient(135deg, #ffffff, #f8f9fa);
  border-radius: 16px;
  padding: 32px;
  margin-bottom: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #e9ecef;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.report-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #4CAF50, #2196F3, #FF9800);
  border-radius: 16px 16px 0 0;
}

.report-section:hover {
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
  transform: translateY(-4px);
}

.report-section h3 {
  margin: 0 0 24px 0;
  color: #2c3e50;
  font-size: 22px;
  font-weight: 600;
  padding-bottom: 16px;
  border-bottom: 2px solid #e9ecef;
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
}

.report-section h3::before {
  content: '';
  width: 8px;
  height: 8px;
  background: linear-gradient(135deg, #4CAF50, #2196F3);
  border-radius: 50%;
  flex-shrink: 0;
}

.report-section h3::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 80px;
  height: 2px;
  background: linear-gradient(90deg, #4CAF50, #2196F3);
  border-radius: 1px;
}

.report-text {
  line-height: 1.8;
  color: #444;
  font-size: 16px;
  text-align: justify;
  text-justify: inter-ideograph;
}

.report-text p {
  margin: 0 0 16px 0;
  padding: 0;
}

.report-text ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.report-text li {
  background: #fff;
  margin: 12px 0;
  padding: 16px 20px;
  border-radius: 8px;
  border-left: 4px solid #4CAF50;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  position: relative;
}

.report-text li:hover {
  transform: translateX(8px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  border-left-color: #2196F3;
}

.report-text li::before {
  content: '•';
  position: absolute;
  left: -12px;
  top: 50%;
  transform: translateY(-50%);
  width: 8px;
  height: 8px;
  background: #4CAF50;
  border-radius: 50%;
  color: transparent;
}

/* 流式显示样式 */
.streaming-indicator {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 24px 0;
  padding: 20px 24px;
  background: linear-gradient(135deg, #f0f8ff, #e3f2fd);
  border-radius: 12px;
  border-left: 4px solid #2196F3;
  box-shadow: 0 2px 12px rgba(33, 150, 243, 0.1);
}

.streaming-indicator span {
  color: #1976D2;
  font-weight: 500;
  font-size: 16px;
}

.typing-indicator {
  display: flex;
  gap: 6px;
}

.typing-indicator span {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #2196F3;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) {
  animation-delay: -0.32s;
}

.typing-indicator span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes typing {
  0%, 80%, 100% {
    transform: scale(0.8);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

.streaming-text {
  position: relative;
  min-height: 24px;
  padding: 8px 0;
}

.cursor-blink {
  display: inline-block;
  animation: blink 1s infinite;
  color: #2196F3;
  font-weight: bold;
  margin-left: 4px;
  font-size: 18px;
}

@keyframes blink {
  0%, 50% {
    opacity: 1;
  }
  51%, 100% {
    opacity: 0;
  }
}

/* 格式化文本样式 */
.formatted-paragraph {
  margin-bottom: 20px;
  line-height: 1.8;
  color: #333;
  text-align: justify;
  text-justify: inter-ideograph;
  padding: 16px 0;
  border-radius: 8px;
  position: relative;
}

.formatted-paragraph:not(:last-child)::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 20px;
  right: 20px;
  height: 1px;
  background: linear-gradient(90deg, transparent, #e9ecef 20%, #e9ecef 80%, transparent);
}

.numbered-item {
  display: flex;
  align-items: flex-start;
  margin: 16px 0;
  padding: 12px 0;
  padding-left: 8px;
}

.numbered-item .number {
  color: #4CAF50;
  font-weight: bold;
  margin-right: 16px;
  min-width: 32px;
  font-size: 16px;
  background: rgba(76, 175, 80, 0.1);
  border-radius: 50%;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.numbered-item .content {
  flex: 1;
  line-height: 1.7;
  padding-top: 2px;
}

.chinese-numbered-item {
  display: flex;
  align-items: flex-start;
  margin: 16px 0;
  padding: 12px 0;
  padding-left: 8px;
}

.chinese-numbered-item .chinese-number {
  color: #2196F3;
  font-weight: bold;
  margin-right: 16px;
  min-width: 32px;
  font-size: 16px;
  background: rgba(33, 150, 243, 0.1);
  border-radius: 50%;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chinese-numbered-item .content {
  flex: 1;
  line-height: 1.7;
  padding-top: 2px;
}

.dash-item {
  display: flex;
  align-items: flex-start;
  margin: 12px 0;
  padding: 8px 0;
  padding-left: 8px;
}

.dash-item .dash {
  color: #FF9800;
  font-weight: bold;
  margin-right: 16px;
  min-width: 20px;
  font-size: 18px;
  flex-shrink: 0;
}

.dash-item .content {
  flex: 1;
  line-height: 1.7;
  padding-top: 2px;
}

.nutrient-value {
  display: inline-block;
  background: linear-gradient(135deg, #E8F5E8, #C8E6C9);
  border: 1px solid #4CAF50;
  border-radius: 16px;
  padding: 2px 8px;
  margin: 0 4px;
  font-size: 14px;
  font-weight: 500;
}

.nutrient-value .nutrient-type {
  color: #2E7D32;
  font-weight: bold;
  margin-right: 2px;
}

.nutrient-value .nutrient-amount {
  color: #1B5E20;
}

.calorie-value {
  background: linear-gradient(135deg, #FFF3E0, #FFE0B2);
  border: 1px solid #FF9800;
  border-radius: 12px;
  padding: 2px 6px;
  color: #E65100;
  font-weight: bold;
  font-size: 14px;
  margin: 0 2px;
}

.time-value {
  background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
  border: 1px solid #2196F3;
  border-radius: 12px;
  padding: 2px 6px;
  color: #0D47A1;
  font-weight: 500;
  font-size: 14px;
  margin: 0 2px;
}

.weight-value {
  background: linear-gradient(135deg, #F3E5F5, #E1BEE7);
  border: 1px solid #9C27B0;
  border-radius: 12px;
  padding: 2px 6px;
  color: #4A148C;
  font-weight: 500;
  font-size: 14px;
  margin: 0 2px;
}

.percentage-value {
  background: linear-gradient(135deg, #FFEBEE, #FFCDD2);
  border: 1px solid #F44336;
  border-radius: 12px;
  padding: 2px 6px;
  color: #B71C1C;
  font-weight: bold;
  font-size: 14px;
  margin: 0 2px;
}

/* 按钮样式 */
.step-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
  margin-top: 30px;
}

.primary-btn, .secondary-btn {
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  border: none;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.primary-btn {
  background: linear-gradient(135deg, #4CAF50, #45a049);
  color: white;
}

.primary-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #45a049, #3d8b40);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

.primary-btn:active:not(:disabled) {
  transform: translateY(0);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.primary-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.secondary-btn {
  background: #f8f9fa;
  color: #333;
  border: 1px solid #e9ecef;
}

.secondary-btn:hover {
  background: #e9ecef;
  transform: translateY(-1px);
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.15);
}

.secondary-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.pdf-btn {
  background: linear-gradient(135deg, #FF6B6B, #FF5252);
  color: white;
  border: none;
}

.pdf-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #FF5252, #E53935);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 107, 107, 0.3);
}

.pdf-btn:disabled {
  background: #ccc;
  color: #666;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.generate-btn {
  min-width: 200px;
}

/* 模态框 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  padding: 30px;
  max-width: 400px;
  width: 90%;
}

.modal-content h3 {
  margin: 0 0 20px 0;
  text-align: center;
}

.food-input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  margin-bottom: 20px;
  font-size: 16px;
}

.modal-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

/* 加载遮罩 */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.loading-content {
  background: white;
  padding: 40px;
  border-radius: 12px;
  text-align: center;
  max-width: 400px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #4CAF50;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-content h3 {
  color: #333;
  margin-bottom: 1rem;
}

.loading-content p {
  color: #666;
  line-height: 1.5;
}

.loading-steps {
  margin-top: 20px;
}

.loading-main-text {
  color: #333;
  font-size: 16px;
  margin-bottom: 15px;
  font-weight: 500;
}

.loading-tips {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 15px;
  margin-top: 15px;
}

.loading-tips p {
  color: #555;
  font-size: 14px;
  margin: 5px 0;
  text-align: left;
}

.error-message {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 2rem;
  text-align: center;
  border: 2px solid #dc3545;
  max-width: 500px;
}

.error-message h3 {
  color: #dc3545;
  margin-bottom: 1rem;
}

.error-message p {
  color: #666;
  margin-bottom: 1.5rem;
  line-height: 1.5;
}

.retry-btn {
  background: #dc3545;
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.retry-btn:hover {
  background: #c82333;
  transform: translateY(-2px);
}

.upload-section,
.result-section {
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
}

/* 玻璃拟态效果 */
 .glass-morphism {
   background: rgba(255, 255, 255, 0.25);
   backdrop-filter: blur(10px);
   border: 1px solid rgba(255, 255, 255, 0.18);
   box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
 }
 
 /* 声纳扫描动画 */
 .sonar-scan-overlay {
   position: absolute;
   top: 0;
   left: 0;
   right: 0;
   bottom: 0;
   border-radius: 8px;
   overflow: hidden;
   pointer-events: none;
 }
 
 .scan-line {
   position: absolute;
   top: 0;
   left: 0;
   right: 0;
   height: 3px;
   background: linear-gradient(90deg, transparent, #4CAF50, transparent);
   animation: scanLine 3s ease-in-out infinite;
   box-shadow: 0 0 10px #4CAF50;
 }
 
 .scan-pulse {
   position: absolute;
   top: 50%;
   left: 50%;
   width: 20px;
   height: 20px;
   border: 2px solid #4CAF50;
   border-radius: 50%;
   transform: translate(-50%, -50%);
   animation: scanPulse 2s ease-in-out infinite;
 }
 
 @keyframes scanLine {
   0% {
     top: 0;
     opacity: 0;
   }
   10% {
     opacity: 1;
   }
   90% {
     opacity: 1;
   }
   100% {
     top: 100%;
     opacity: 0;
   }
 }
 
 @keyframes scanPulse {
   0% {
     transform: translate(-50%, -50%) scale(1);
     opacity: 1;
   }
   50% {
     transform: translate(-50%, -50%) scale(2);
     opacity: 0.5;
   }
   100% {
     transform: translate(-50%, -50%) scale(3);
     opacity: 0;
   }
 }
 
 /* 补充说明区域滑入动画 */
 .additional-info-section {
   margin-top: 20px;
   padding: 20px;
   background: rgba(255, 255, 255, 0.9);
   backdrop-filter: blur(10px);
   border-radius: 12px;
   border: 1px solid rgba(76, 175, 80, 0.2);
   box-shadow: 0 4px 20px rgba(76, 175, 80, 0.1);
 }
 
 .slide-in-enter-active {
   transition: all 0.6s cubic-bezier(0.4, 0, 0.2, 1);
 }
 
 .slide-in-leave-active {
   transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
 }
 
 .slide-in-enter-from {
   transform: translateY(30px);
   opacity: 0;
 }
 
 .slide-in-leave-to {
   transform: translateY(-30px);
   opacity: 0;
 }
 
 /* 确认并识别按钮样式 */
 .confirm-recognize-btn {
   min-width: 180px;
   position: relative;
   overflow: hidden;
 }
 
 .confirm-recognize-btn:disabled {
   background: linear-gradient(135deg, #81C784, #66BB6A);
   cursor: not-allowed;
 }
 
 /* 加载点动画 */
 .loading-dots {
   display: inline-block;
   width: 20px;
   height: 4px;
   margin-right: 8px;
   position: relative;
 }
 
 .loading-dots::before {
   content: '';
   position: absolute;
   width: 4px;
   height: 4px;
   border-radius: 50%;
   background: currentColor;
   animation: loadingDots 1.4s infinite ease-in-out both;
 }
 
 .loading-dots::after {
   content: '';
   position: absolute;
   width: 4px;
   height: 4px;
   border-radius: 50%;
   background: currentColor;
   left: 8px;
   animation: loadingDots 1.4s infinite ease-in-out both;
   animation-delay: 0.16s;
 }
 
 @keyframes loadingDots {
   0%, 80%, 100% {
     transform: scale(0);
     opacity: 0.5;
   }
   40% {
     transform: scale(1);
     opacity: 1;
   }
 }
 
 /* 响应式设计 */
 @media (max-width: 768px) {
   .analysis-page {
     padding: 15px;
   }
   
   .step-content {
     padding: 20px;
   }
   
   .steps-indicator {
     padding: 0 10px;
   }
   
   .step-actions {
     flex-direction: column;
   }
   
   .nutrition-cards {
     grid-template-columns: repeat(2, 1fr);
   }
   
   .checkbox-group {
     flex-direction: column;
     gap: 10px;
   }
 }
 </style>