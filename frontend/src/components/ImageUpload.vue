<template>
  <div class="image-upload">
    <div class="upload-area" @click="triggerFileInput" @dragover.prevent @drop.prevent="handleDrop">
      <input
        ref="fileInput"
        type="file"
        accept="image/*"
        @change="handleFileSelect"
        style="display: none"
      />
      
      <div v-if="!selectedImage" class="upload-placeholder">
        <div class="upload-icon"></div>
        <p>点击或拖拽上传食物图片</p>
        <p class="upload-hint">支持 JPG、PNG、GIF 格式，最大 10MB</p>
      </div>
      
      <div v-else class="image-preview">
        <img :src="imagePreview" alt="预览图片" />
        <div class="image-overlay">
          <button @click.stop="removeImage" class="remove-btn">✕</button>
        </div>
      </div>
    </div>
    
    <div v-if="selectedImage" class="upload-actions">
      <div class="user-input">
        <label for="userText">补充描述（可选）：</label>
        <input
          id="userText"
          v-model="userText"
          type="text"
          placeholder="例如：这是一个苹果"
          class="text-input"
        />
      </div>
      
      <button
        @click="startAnalysis"
        :disabled="isAnalyzing"
        class="analyze-btn"
      >
        {{ isAnalyzing ? '分析中...' : '开始分析' }}
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ImageUpload',
  props: {
    isAnalyzing: {
      type: Boolean,
      default: false
    }
  },
  emits: ['upload'],
  data() {
    return {
      selectedImage: null,
      imagePreview: null,
      userText: ''
    }
  },
  methods: {
    triggerFileInput() {
      this.$refs.fileInput.click()
    },
    
    handleFileSelect(event) {
      const file = event.target.files[0]
      if (file) {
        this.processFile(file)
      }
    },
    
    handleDrop(event) {
      const file = event.dataTransfer.files[0]
      if (file && file.type.startsWith('image/')) {
        this.processFile(file)
      }
    },
    
    processFile(file) {
      // 检查文件大小（10MB限制）
      if (file.size > 10 * 1024 * 1024) {
        alert('文件大小不能超过 10MB')
        return
      }
      
      this.selectedImage = file
      
      // 创建预览
      const reader = new FileReader()
      reader.onload = (e) => {
        this.imagePreview = e.target.result
      }
      reader.readAsDataURL(file)
    },
    
    removeImage() {
      this.selectedImage = null
      this.imagePreview = null
      this.userText = ''
      this.$refs.fileInput.value = ''
    },
    
    startAnalysis() {
      if (!this.selectedImage) return
      
      const formData = new FormData()
      formData.append('image', this.selectedImage)
      if (this.userText.trim()) {
        formData.append('user_text', this.userText.trim())
      }
      
      this.$emit('upload', formData)
    }
  }
}
</script>

<style scoped>
.image-upload {
  width: 100%;
  max-width: 500px;
}

.upload-area {
  border: 2px dashed #ddd;
  border-radius: 12px;
  padding: 2rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  min-height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.upload-area:hover {
  border-color: #667eea;
  background: rgba(255, 255, 255, 0.95);
}

.upload-placeholder {
  color: #666;
}

.upload-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.upload-placeholder p {
  margin: 0.5rem 0;
}

.upload-hint {
  font-size: 0.9rem;
  color: #999;
}

.image-preview {
  position: relative;
  width: 100%;
  height: 100%;
}

.image-preview img {
  max-width: 100%;
  max-height: 250px;
  border-radius: 8px;
  object-fit: contain;
}

.image-overlay {
  position: absolute;
  top: 10px;
  right: 10px;
}

.remove-btn {
  background: rgba(255, 0, 0, 0.8);
  color: white;
  border: none;
  border-radius: 50%;
  width: 30px;
  height: 30px;
  cursor: pointer;
  font-size: 1rem;
  display: flex;
  align-items: center;
  justify-content: center;
}

.remove-btn:hover {
  background: rgba(255, 0, 0, 1);
}

.upload-actions {
  margin-top: 1.5rem;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  padding: 1.5rem;
  border-radius: 12px;
}

.user-input {
  margin-bottom: 1rem;
}

.user-input label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #333;
}

.text-input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.text-input:focus {
  outline: none;
  border-color: #667eea;
}

.analyze-btn {
  width: 100%;
  padding: 1rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.analyze-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.analyze-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}
</style>