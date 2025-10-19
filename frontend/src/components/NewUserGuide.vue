<template>
  <div class="new-user-guide">
    <div class="guide-card">
      <div class="guide-header">
        <div class="guide-icon"></div>
        <h3>开启今天的健康之旅，从设定目标开始</h3>
        <p>设置您的健康档案，让我们为您提供个性化的营养建议</p>
      </div>
      
      <div class="guide-form">
        <div class="form-section">
          <label class="form-label">您的健康目标</label>
          <select v-model="formData.healthGoal" class="form-select">
            <option value="健康减重">健康减重</option>
            <option value="增肌塑形">增肌塑形</option>
            <option value="维持体重">维持体重</option>
            <option value="营养均衡">营养均衡</option>
            <option value="控制血糖">控制血糖</option>
            <option value="改善体质">改善体质</option>
          </select>
        </div>

        <div class="form-row">
          <div class="form-section">
            <label class="form-label">身高 (cm)</label>
            <input 
              v-model.number="formData.heightCm" 
              type="number" 
              class="form-input"
              placeholder="例如：170"
              min="100"
              max="250"
            />
          </div>
          <div class="form-section">
            <label class="form-label">体重 (kg)</label>
            <input 
              v-model.number="formData.weightKg" 
              type="number" 
              class="form-input"
              placeholder="例如：65"
              min="30"
              max="200"
            />
          </div>
        </div>

        <div class="form-row">
          <div class="form-section">
            <label class="form-label">年龄 (age)</label>
            <input 
              v-model.number="formData.age" 
              type="number" 
              class="form-input"
              placeholder="例如：25"
              min="10"
              max="120"
            />
          </div>
          <div class="form-section">
            <label class="form-label">性别 (gender)</label>
            <select v-model="formData.gender" class="form-select">
              <option value="">请选择性别</option>
              <option value="male">男</option>
              <option value="female">女</option>
            </select>
          </div>
        </div>

        <div class="form-section">
          <label class="form-label">您的日常活动水平</label>
          <select v-model.number="formData.activityLevel" class="form-select">
            <option :value="1.2">久坐 / 基本不运动 - 办公室工作，很少或没有体育锻炼</option>
            <option :value="1.375">轻度活跃 - 每周进行1-3天的轻度运动或体力工作</option>
            <option :value="1.55">中度活跃 (推荐) - 每周进行3-5天的中等强度运动</option>
            <option :value="1.725">非常活跃 - 每周进行6-7天的高强度运动</option>
            <option :value="1.9">极其活跃 - 从事高强度体力劳动或专业训练</option>
          </select>
        </div>

        <div class="form-section">
          <label class="form-label">您的饮食偏好</label>
          <div class="dietary-preferences">
            <div class="checkbox-group">
              <label class="checkbox-item">
                <input 
                  type="checkbox" 
                  value="vegetarian" 
                  v-model="formData.dietaryPreferences"
                  class="checkbox-input"
                />
                <span class="checkbox-label">素食 (Vegetarian)</span>
              </label>
              <label class="checkbox-item">
                <input 
                  type="checkbox" 
                  value="vegan" 
                  v-model="formData.dietaryPreferences"
                  class="checkbox-input"
                />
                <span class="checkbox-label">严格素食 (Vegan)</span>
              </label>
              <label class="checkbox-item">
                <input 
                  type="checkbox" 
                  value="gluten-free" 
                  v-model="formData.dietaryPreferences"
                  class="checkbox-input"
                />
                <span class="checkbox-label">无麸质 (Gluten-Free)</span>
              </label>
              <label class="checkbox-item">
                <input 
                  type="checkbox" 
                  value="low-carb" 
                  v-model="formData.dietaryPreferences"
                  class="checkbox-input"
                />
                <span class="checkbox-label">低碳水 (Low-Carb)</span>
              </label>
            </div>
            <div class="allergens-section">
              <label class="form-label-small">其他过敏源 (请注明):</label>
              <input 
                v-model="formData.allergens" 
                type="text" 
                class="form-input"
                placeholder="例如：坚果、海鲜、乳制品等"
              />
            </div>
          </div>
        </div>

        <div class="form-section">
          <label class="form-label">目标体重 (kg)</label>
          <input 
            v-model.number="formData.targetWeightKg" 
            type="number" 
            class="form-input"
            placeholder="例如：60"
            min="30"
            max="200"
          />
        </div>

        <!-- 营养目标设置 -->
        <div class="nutrition-goals-section">
          <div class="section-header">
            <h4>营养目标设置</h4>
            <p>选择您的每日营养目标设置方式</p>
          </div>
          
          <div class="nutrition-toggle">
            <label class="toggle-option" :class="{ active: !formData.useCustomNutrition }">
              <input 
                type="radio" 
                :value="false" 
                v-model="formData.useCustomNutrition"
                name="nutritionMode"
              />
              <span class="toggle-icon"></span>
              <div class="toggle-content">
                <strong>使用推荐营养目标</strong>
                <small>基于您的身体数据和健康目标自动计算</small>
              </div>
            </label>
            
            <label class="toggle-option" :class="{ active: formData.useCustomNutrition }">
              <input 
                type="radio" 
                :value="true" 
                v-model="formData.useCustomNutrition"
                name="nutritionMode"
              />
              <span class="toggle-icon"></span>
              <div class="toggle-content">
                <strong>自定义营养目标</strong>
                <small>根据个人需求手动设置营养目标</small>
              </div>
            </label>
          </div>

          <!-- 推荐值预览 -->
          <div v-if="!formData.useCustomNutrition && isFormValid" class="recommended-preview">
            <h5>为您推荐的营养目标：</h5>
            <div class="preview-goals">
              <div class="preview-item">
                <span class="goal-label">热量</span>
                <span class="goal-value">{{ calculateRecommendedCalories() }} kcal</span>
              </div>
              <div class="preview-item">
                <span class="goal-label">蛋白质</span>
                <span class="goal-value">{{ calculateRecommendedProtein() }} g</span>
              </div>
              <div class="preview-item">
                <span class="goal-label">脂肪</span>
                <span class="goal-value">{{ calculateRecommendedFat() }} g</span>
              </div>
            </div>
          </div>

          <!-- 自定义输入 -->
          <div v-if="formData.useCustomNutrition" class="custom-nutrition-inputs">
            <div class="nutrition-row">
              <div class="nutrition-input">
                <label class="form-label">每日热量目标 (kcal)</label>
                <input 
                  v-model.number="formData.customNutrition.calories" 
                  type="number" 
                  class="form-input"
                  placeholder="例如：1800"
                  min="800"
                  max="4000"
                />
              </div>
              <div class="nutrition-input">
                <label class="form-label">蛋白质目标 (g)</label>
                <input 
                  v-model.number="formData.customNutrition.protein" 
                  type="number" 
                  class="form-input"
                  placeholder="例如：80"
                  min="20"
                  max="300"
                />
              </div>
              <div class="nutrition-input">
                <label class="form-label">脂肪目标 (g)</label>
                <input 
                  v-model.number="formData.customNutrition.fat" 
                  type="number" 
                  class="form-input"
                  placeholder="例如：50"
                  min="10"
                  max="200"
                />
              </div>
            </div>
            <div class="nutrition-tips">
              <p><strong>设置建议：</strong></p>
              <ul>
                <li>热量：成年女性1200-2000 kcal，男性1500-2500 kcal</li>
                <li>蛋白质：体重(kg) × 0.8-2.0g，运动人群可适当增加</li>
                <li>脂肪：总热量的20-35%，约为热量÷9×0.25</li>
              </ul>
            </div>
          </div>
        </div>

        <div class="guide-actions">
          <button 
            @click="saveProfile" 
            class="save-btn"
            :disabled="!isFormValid"
          >
            <span class="btn-icon"></span>
            保存设定并开始记录
          </button>
          <button @click="skipSetup" class="skip-btn">
            暂时跳过，直接开始
          </button>
        </div>
      </div>

      <div class="guide-benefits">
        <div class="benefit-item">
          <span class="benefit-icon"></span>
          <span>精准的营养分析</span>
        </div>
        <div class="benefit-item">
          <span class="benefit-icon"></span>
          <span>个性化健康建议</span>
        </div>
        <div class="benefit-item">
          <span class="benefit-icon"></span>
          <span>专业健康建议</span>
        </div>
      </div>
    </div>

    <!-- Toast 提示组件 -->
    <div v-if="showToast" :class="['toast', `toast-${toastType}`, { 'toast-show': showToast }]">
      <div class="toast-content">
        <span class="toast-icon"></span>
        <span class="toast-message">{{ toastMessage }}</span>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'NewUserGuide',
  data() {
    return {
      formData: {
        healthGoal: '健康减重',
        heightCm: null,
        weightKg: null,
        targetWeightKg: null,
        age: null,
        gender: '',
        activityLevel: 1.55, // 默认中度活跃
        dietaryPreferences: [], // 饮食偏好数组
        allergens: '', // 过敏源
        useCustomNutrition: false,
        customNutrition: {
          calories: null,
          protein: null,
          fat: null
        }
      },
      // Toast 提示相关状态
      showToast: false,
      toastMessage: '',
      toastType: 'success'
    }
  },
  computed: {
    isFormValid() {
      const basicValid = this.formData.healthGoal && 
                        this.formData.heightCm && 
                        this.formData.weightKg &&
                        this.formData.age &&
                        this.formData.gender &&
                        this.formData.activityLevel &&
                        this.formData.heightCm >= 100 &&
                        this.formData.heightCm <= 250 &&
                        this.formData.weightKg >= 30 &&
                        this.formData.weightKg <= 200 &&
                        this.formData.age >= 10 &&
                        this.formData.age <= 120 &&
                        this.formData.activityLevel >= 1.2 &&
                        this.formData.activityLevel <= 1.9 &&
                        this.formData.allergens.length <= 200
      
      // 如果选择自定义营养目标，需要验证营养目标输入
      if (this.formData.useCustomNutrition) {
        return basicValid && 
               this.formData.customNutrition.calories &&
               this.formData.customNutrition.protein &&
               this.formData.customNutrition.fat &&
               this.formData.customNutrition.calories >= 800 &&
               this.formData.customNutrition.calories <= 4000 &&
               this.formData.customNutrition.protein >= 20 &&
               this.formData.customNutrition.protein <= 300 &&
               this.formData.customNutrition.fat >= 10 &&
               this.formData.customNutrition.fat <= 200
      }
      
      return basicValid
    }
  },
  methods: {
    // 显示Toast提示
    showToastMessage(message, type = 'success') {
      this.toastMessage = message
      this.toastType = type
      this.showToast = true
      
      // 3秒后自动隐藏
      setTimeout(() => {
        this.showToast = false
      }, 3000)
    },

    saveProfile() {
      if (!this.isFormValid) return
      
      try {
        // 根据用户选择计算营养目标
        let nutritionGoals
        if (this.formData.useCustomNutrition) {
          // 使用用户自定义的营养目标
          nutritionGoals = {
            calories: this.formData.customNutrition.calories,
            protein: this.formData.customNutrition.protein,
            fat: this.formData.customNutrition.fat
          }
        } else {
          // 使用推荐的营养目标
          nutritionGoals = {
            calories: this.calculateRecommendedCalories(),
            protein: this.calculateRecommendedProtein(),
            fat: this.calculateRecommendedFat()
          }
        }
        
        // 构建统一的 healthProfile 对象
        const healthProfile = {
          healthGoal: this.formData.healthGoal,
          heightCm: this.formData.heightCm,
          weightKg: this.formData.weightKg,
          targetWeightKg: this.formData.targetWeightKg,
          age: this.formData.age,
          gender: this.formData.gender,
          activityLevel: this.formData.activityLevel,
          dietaryPreferences: this.formData.dietaryPreferences,
          allergens: this.formData.allergens,
          nutritionGoals: nutritionGoals
        }
        
        // 保存到统一的 healthProfile 对象
        localStorage.setItem('healthProfile', JSON.stringify(healthProfile))
        
        // 保持兼容性：同时保存到旧的键名（可选，用于向后兼容）
        localStorage.setItem('health_goal', this.formData.healthGoal)
        localStorage.setItem('height_cm', String(this.formData.heightCm))
        localStorage.setItem('weight_kg', String(this.formData.weightKg))
        localStorage.setItem('age', String(this.formData.age))
        localStorage.setItem('gender', this.formData.gender)
        localStorage.setItem('activity_level', String(this.formData.activityLevel))
        localStorage.setItem('dietary_preferences', JSON.stringify(this.formData.dietaryPreferences))
        localStorage.setItem('allergens', this.formData.allergens)
        if (this.formData.targetWeightKg) {
          localStorage.setItem('target_weight_kg', String(this.formData.targetWeightKg))
        }
        localStorage.setItem('nutrition_goals', JSON.stringify(nutritionGoals))
        localStorage.setItem('nutritionGoals', JSON.stringify(nutritionGoals)) // 兼容性
        
        // 显示成功提示
        this.showToastMessage('设置已保存！', 'success')
        
        // 延迟触发父组件更新，让用户看到成功提示
        setTimeout(() => {
          this.$emit('profile-saved')
        }, 1500)
      } catch (error) {
        console.error('保存设置失败:', error)
        // 显示错误提示
        this.showToastMessage('保存失败，请重试', 'error')
      }
    },

    skipSetup() {
      this.$emit('skip-setup')
    },

    calculateRecommendedCalories() {
      if (!this.formData.heightCm || !this.formData.weightKg) return 2000
      
      // Harris-Benedict公式（假设女性，30岁）
      const bmr = 655 + (9.6 * this.formData.weightKg) + (1.8 * this.formData.heightCm) - (4.7 * 30)
      
      // 根据健康目标调整
      let goalFactor = 1
      switch (this.formData.healthGoal) {
        case '健康减重':
          goalFactor = 0.8
          break
        case '增肌塑形':
          goalFactor = 1.1
          break
        case '维持体重':
          goalFactor = 1
          break
        default:
          goalFactor = 1
      }
      
      return Math.round(bmr * 1.375 * goalFactor) // 轻度活动
    },

    calculateRecommendedProtein() {
      if (!this.formData.weightKg) return 60
      
      // 根据健康目标调整蛋白质需求
      let proteinFactor = 1.2 // 基础需求：每公斤体重1.2g
      switch (this.formData.healthGoal) {
        case '增肌塑形':
          proteinFactor = 1.6 // 增肌需要更多蛋白质
          break
        case '健康减重':
          proteinFactor = 1.4 // 减重时保持肌肉量
          break
        default:
          proteinFactor = 1.2
      }
      
      return Math.round(this.formData.weightKg * proteinFactor)
    },

    calculateRecommendedFat() {
      const calories = this.calculateRecommendedCalories()
      // 脂肪提供25%的热量，1g脂肪=9kcal
      return Math.round(calories * 0.25 / 9)
    }
  }
}
</script>

<style scoped>
.new-user-guide {
  width: 100%;
  margin-bottom: 30px;
}

.guide-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 25px;
  padding: 30px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.1),
    0 2px 8px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.2);
  position: relative;
  overflow: hidden;
}

.guide-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
  pointer-events: none;
}

.guide-header {
  text-align: center;
  margin-bottom: 30px;
  position: relative;
  z-index: 1;
}

.guide-icon {
  font-size: 3rem;
  margin-bottom: 15px;
  display: block;
}

.guide-header h3 {
  font-size: 1.4rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.guide-header p {
  font-size: 0.9rem;
  color: #666;
  opacity: 0.8;
}

.guide-form {
  position: relative;
  z-index: 1;
  margin-bottom: 25px;
}

.form-section {
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.form-label {
  display: block;
  font-size: 0.9rem;
  font-weight: 500;
  color: #333;
  margin-bottom: 8px;
}

.form-select,
.form-input {
  width: 100%;
  padding: 12px 15px;
  border: 2px solid #e9ecef;
  border-radius: 12px;
  font-size: 0.9rem;
  transition: all 0.3s ease;
  background: white;
}

.form-select:focus,
.form-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* 饮食偏好样式 */
.dietary-preferences {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.checkbox-group {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 8px;
  transition: all 0.3s ease;
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid rgba(0, 0, 0, 0.1);
}

.checkbox-item:hover {
  background: rgba(102, 126, 234, 0.05);
  border-color: rgba(102, 126, 234, 0.2);
}

.checkbox-input {
  width: 16px;
  height: 16px;
  accent-color: #667eea;
  cursor: pointer;
}

.checkbox-label {
  font-size: 0.9rem;
  color: #333;
  cursor: pointer;
  user-select: none;
}

.allergens-section {
  margin-top: 10px;
}

.form-label-small {
  display: block;
  font-size: 0.85rem;
  font-weight: 500;
  color: #555;
  margin-bottom: 6px;
}

.guide-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 25px;
}

.save-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 15px;
  padding: 15px 25px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.save-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.save-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.skip-btn {
  background: transparent;
  color: #666;
  border: 2px solid #e9ecef;
  border-radius: 15px;
  padding: 12px 25px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.skip-btn:hover {
  border-color: #667eea;
  color: #667eea;
}

.btn-icon {
  font-size: 1.1rem;
}

.guide-benefits {
  display: flex;
  justify-content: space-around;
  position: relative;
  z-index: 1;
}

.benefit-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  font-size: 0.85rem;
  color: #666;
}

.benefit-icon {
  font-size: 1.5rem;
}

/* 营养目标设置样式 */
.nutrition-goals-section {
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
}

.section-header h4 {
  margin: 0 0 5px 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: #333;
}

.section-header p {
  margin: 0 0 15px 0;
  font-size: 0.9rem;
  color: #666;
}

.nutrition-toggle {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 20px;
}

.toggle-option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px;
  background: rgba(255, 255, 255, 0.6);
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.toggle-option:hover {
  background: rgba(255, 255, 255, 0.8);
  border-color: rgba(102, 126, 234, 0.3);
}

.toggle-option.active {
  background: rgba(102, 126, 234, 0.1);
  border-color: rgba(102, 126, 234, 0.5);
}

.toggle-option input[type="radio"] {
  display: none;
}

.toggle-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.toggle-content {
  flex: 1;
}

.toggle-content strong {
  display: block;
  font-size: 0.95rem;
  color: #333;
  margin-bottom: 3px;
}

.toggle-content small {
  font-size: 0.8rem;
  color: #666;
  line-height: 1.3;
}

.recommended-preview {
  background: rgba(102, 126, 234, 0.05);
  border: 1px solid rgba(102, 126, 234, 0.2);
  border-radius: 12px;
  padding: 15px;
  margin-bottom: 20px;
}

.recommended-preview h5 {
  margin: 0 0 12px 0;
  font-size: 0.95rem;
  font-weight: 600;
  color: #333;
}

.preview-goals {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.preview-item {
  text-align: center;
  padding: 10px;
  background: rgba(255, 255, 255, 0.7);
  border-radius: 8px;
}

.goal-label {
  display: block;
  font-size: 0.8rem;
  color: #666;
  margin-bottom: 4px;
}

.goal-value {
  display: block;
  font-size: 1rem;
  font-weight: 600;
  color: #333;
}

.custom-nutrition-inputs {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
}

.nutrition-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
  margin-bottom: 15px;
}

.nutrition-input {
  display: flex;
  flex-direction: column;
}

.nutrition-tips {
  background: rgba(255, 255, 255, 0.6);
  border-radius: 8px;
  padding: 12px;
  font-size: 0.85rem;
}

.nutrition-tips p {
  margin: 0 0 8px 0;
  color: #333;
}

.nutrition-tips ul {
  margin: 0;
  padding-left: 16px;
  color: #666;
}

.nutrition-tips li {
  margin-bottom: 4px;
  line-height: 1.4;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .guide-card {
    padding: 20px;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .nutrition-toggle {
    grid-template-columns: 1fr;
  }
  
  .preview-goals {
    grid-template-columns: 1fr;
  }
  
  .nutrition-row {
    grid-template-columns: 1fr;
  }
  
  .guide-benefits {
    flex-direction: column;
    gap: 15px;
  }
  
  .benefit-item {
    flex-direction: row;
    justify-content: center;
  }
}

/* Toast 提示样式 */
.toast {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
  min-width: 300px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(20px);
  transform: translateX(100%);
  opacity: 0;
  transition: all 0.3s ease;
}

.toast-show {
  transform: translateX(0);
  opacity: 1;
  animation: slideInRight 0.3s ease;
}

.toast-success {
  border-left: 4px solid #28a745;
}

.toast-error {
  border-left: 4px solid #dc3545;
}

.toast-content {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  gap: 12px;
}

.toast-icon {
  font-size: 1.2rem;
  flex-shrink: 0;
}

.toast-message {
  font-size: 0.9rem;
  font-weight: 500;
  color: #333;
  flex: 1;
}

@keyframes slideInRight {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

@keyframes slideOutRight {
  from {
    transform: translateX(0);
    opacity: 1;
  }
  to {
    transform: translateX(100%);
    opacity: 0;
  }
}

@media (max-width: 768px) {
  .toast {
    top: 10px;
    right: 10px;
    left: 10px;
    min-width: auto;
    transform: translateY(-100%);
  }
  
  .toast-show {
    transform: translateY(0);
  }
  
  @keyframes slideInRight {
    from {
      transform: translateY(-100%);
      opacity: 0;
    }
    to {
      transform: translateY(0);
      opacity: 1;
    }
  }
}
</style>