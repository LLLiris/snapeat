<template>
  <div class="circular-slider" :style="{ width: size + 'px', height: size + 'px' }">
    <svg 
      :width="size" 
      :height="size" 
      @mousedown="startDrag"
      @touchstart="startDrag"
      class="slider-svg"
    >
      <!-- 背景圆环 -->
      <circle
        :cx="center"
        :cy="center"
        :r="radius"
        fill="none"
        stroke="#e9ecef"
        :stroke-width="strokeWidth"
        class="background-circle"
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
        stroke-linecap="round"
        class="progress-circle"
        transform="rotate(-90)"
        :transform-origin="`${center} ${center}`"
      />
      
      <!-- 拖拽手柄 -->
      <circle
        :cx="handleX"
        :cy="handleY"
        :r="handleRadius"
        :fill="color"
        class="drag-handle"
        :class="{ dragging: isDragging }"
      />
    </svg>
    
    <!-- 中心内容 -->
    <div class="center-content">
      <div class="value">{{ currentValue }}</div>
      <div class="unit">{{ unit }}</div>
      <div class="label">{{ label }}</div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CircularSlider',
  props: {
    value: {
      type: Number,
      default: 0
    },
    min: {
      type: Number,
      default: 0
    },
    max: {
      type: Number,
      default: 100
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
    unit: {
      type: String,
      default: ''
    },
    label: {
      type: String,
      default: ''
    }
  },
  data() {
    return {
      currentValue: this.value,
      isDragging: false
    }
  },
  computed: {
    center() {
      return this.size / 2
    },
    radius() {
      return (this.size - this.strokeWidth) / 2 - 10
    },
    circumference() {
      return 2 * Math.PI * this.radius
    },
    progress() {
      return (this.currentValue - this.min) / (this.max - this.min)
    },
    strokeDashoffset() {
      return this.circumference * (1 - this.progress)
    },
    angle() {
      return this.progress * 2 * Math.PI - Math.PI / 2
    },
    handleX() {
      return this.center + this.radius * Math.cos(this.angle)
    },
    handleY() {
      return this.center + this.radius * Math.sin(this.angle)
    },
    handleRadius() {
      return this.isDragging ? 8 : 6
    }
  },
  watch: {
    value(newVal) {
      this.currentValue = newVal
    },
    currentValue(newVal) {
      this.$emit('input', newVal)
      this.$emit('change', newVal)
    }
  },
  methods: {
    startDrag(event) {
      this.isDragging = true
      this.updateValue(event)
      
      const moveHandler = (e) => this.updateValue(e)
      const endHandler = () => {
        this.isDragging = false
        document.removeEventListener('mousemove', moveHandler)
        document.removeEventListener('mouseup', endHandler)
        document.removeEventListener('touchmove', moveHandler)
        document.removeEventListener('touchend', endHandler)
      }
      
      document.addEventListener('mousemove', moveHandler)
      document.addEventListener('mouseup', endHandler)
      document.addEventListener('touchmove', moveHandler)
      document.addEventListener('touchend', endHandler)
      
      event.preventDefault()
    },
    
    updateValue(event) {
      const rect = this.$el.getBoundingClientRect()
      const centerX = rect.left + this.center
      const centerY = rect.top + this.center
      
      let clientX, clientY
      if (event.type.includes('touch')) {
        clientX = event.touches[0].clientX
        clientY = event.touches[0].clientY
      } else {
        clientX = event.clientX
        clientY = event.clientY
      }
      
      const deltaX = clientX - centerX
      const deltaY = clientY - centerY
      
      let angle = Math.atan2(deltaY, deltaX)
      if (angle < -Math.PI / 2) {
        angle += 2 * Math.PI
      }
      
      const normalizedAngle = (angle + Math.PI / 2) / (2 * Math.PI)
      const clampedAngle = Math.max(0, Math.min(1, normalizedAngle))
      
      const newValue = Math.round(this.min + clampedAngle * (this.max - this.min))
      this.currentValue = newValue
    }
  }
}
</script>

<style scoped>
.circular-slider {
  position: relative;
  display: inline-block;
  cursor: pointer;
  user-select: none;
}

.slider-svg {
  display: block;
}

.background-circle {
  opacity: 0.3;
}

.progress-circle {
  transition: stroke-dashoffset 0.3s ease;
}

.drag-handle {
  cursor: grab;
  transition: all 0.2s ease;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.2));
}

.drag-handle.dragging {
  cursor: grabbing;
  filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.3));
}

.center-content {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  pointer-events: none;
}

.value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #333;
  line-height: 1;
}

.unit {
  font-size: 0.8rem;
  color: #666;
  margin-top: 2px;
}

.label {
  font-size: 0.7rem;
  color: #888;
  margin-top: 4px;
  font-weight: 500;
}

@media (max-width: 768px) {
  .value {
    font-size: 1.2rem;
  }
  
  .unit {
    font-size: 0.7rem;
  }
  
  .label {
    font-size: 0.6rem;
  }
}
</style>