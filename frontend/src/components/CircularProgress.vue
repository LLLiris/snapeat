<template>
  <div class="circular-progress" :style="{ width: size + 'px', height: size + 'px' }">
    <svg :width="size" :height="size" class="progress-svg">
      <!-- 背景圆环 -->
      <circle
        :cx="center"
        :cy="center"
        :r="radius"
        fill="none"
        :stroke="backgroundColor"
        :stroke-width="strokeWidth"
        class="progress-bg"
      />
      
      <!-- 进度圆环 -->
      <circle
        :cx="center"
        :cy="center"
        :r="radius"
        fill="none"
        :stroke="color"
        :stroke-width="strokeWidth"
        :stroke-dasharray="circumference"
        :stroke-dashoffset="strokeDashoffset"
        class="progress-bar"
        :class="{ 'animate': animated }"
      />
    </svg>
    
    <!-- 中心内容 -->
    <div class="progress-content">
      <div class="progress-value">
        <span class="current">{{ Math.round(current) }}</span>
        <span class="separator">/</span>
        <span class="target">{{ Math.round(target) }}</span>
      </div>
      <div class="progress-unit">{{ unit }}</div>
      <div class="progress-label">{{ label }}</div>
      <div class="progress-percentage">{{ Math.round(percentage) }}%</div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CircularProgress',
  props: {
    percentage: {
      type: Number,
      default: 0,
      validator: value => value >= 0 && value <= 100
    },
    size: {
      type: Number,
      default: 120
    },
    strokeWidth: {
      type: Number,
      default: 8
    },
    color: {
      type: String,
      default: '#667eea'
    },
    backgroundColor: {
      type: String,
      default: '#e9ecef'
    },
    current: {
      type: Number,
      default: 0
    },
    target: {
      type: Number,
      default: 100
    },
    unit: {
      type: String,
      default: ''
    },
    label: {
      type: String,
      default: ''
    },
    animated: {
      type: Boolean,
      default: true
    }
  },
  computed: {
    center() {
      return this.size / 2
    },
    radius() {
      return (this.size - this.strokeWidth) / 2
    },
    circumference() {
      return 2 * Math.PI * this.radius
    },
    strokeDashoffset() {
      const progress = Math.min(Math.max(this.percentage, 0), 100)
      return this.circumference - (progress / 100) * this.circumference
    }
  }
}
</script>

<style scoped>
.circular-progress {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.progress-svg {
  transform: rotate(-90deg);
  overflow: visible;
}

.progress-bg {
  opacity: 0.3;
}

.progress-bar {
  transition: stroke-dashoffset 0.6s ease-in-out;
  stroke-linecap: round;
}

.progress-bar.animate {
  animation: progressAnimation 1.5s ease-in-out;
}

@keyframes progressAnimation {
  0% {
    stroke-dashoffset: var(--circumference, 377);
  }
}

.progress-content {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  pointer-events: none;
}

.progress-value {
  font-size: 0.9rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 2px;
  line-height: 1;
}

.current {
  color: #333;
}

.separator {
  color: #999;
  margin: 0 2px;
}

.target {
  color: #666;
  font-size: 0.85em;
}

.progress-unit {
  font-size: 0.7rem;
  color: #666;
  margin-bottom: 4px;
  line-height: 1;
}

.progress-label {
  font-size: 0.75rem;
  color: #888;
  font-weight: 500;
  margin-bottom: 2px;
  line-height: 1;
}

.progress-percentage {
  font-size: 0.65rem;
  color: #999;
  font-weight: 500;
  line-height: 1;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .progress-value {
    font-size: 0.8rem;
  }
  
  .progress-unit {
    font-size: 0.65rem;
  }
  
  .progress-label {
    font-size: 0.7rem;
  }
  
  .progress-percentage {
    font-size: 0.6rem;
  }
}

/* 不同尺寸的适配 */
.circular-progress[style*="width: 140px"] .progress-value {
  font-size: 1rem;
}

.circular-progress[style*="width: 140px"] .progress-unit {
  font-size: 0.75rem;
}

.circular-progress[style*="width: 140px"] .progress-label {
  font-size: 0.8rem;
}

.circular-progress[style*="width: 140px"] .progress-percentage {
  font-size: 0.7rem;
}
</style>