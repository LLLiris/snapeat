<template>
  <div id="app">
    <!-- 顶部栏 -->
    <header class="top-bar">
      <div class="logo">膳知</div>
      <div class="settings-icon" style="position: relative;" @click="toggleSettingsMenu">
        <div v-if="showSettingsMenu" class="settings-menu">
          <button class="settings-item danger" @click.stop="handleClearSession">清除本次会话记录</button>
        </div>
      </div>
    </header>
    
    <!-- 主内容区域 -->
    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    
    <!-- 底部导航栏 -->
    <nav class="bottom-nav">
      <div 
        class="nav-item" 
        :class="{ active: currentRoute === 'Home' }"
        @click="navigateTo('Home')"
      >
        <div class="nav-icon"></div>
        <div class="nav-label">首页</div>
      </div>
      
      <div 
        class="nav-item analyze-btn" 
        :class="{ active: currentRoute === 'Analyze' }"
        @click="navigateTo('Analyze')"
      >
        <div class="nav-icon-large"></div>
        <div class="nav-label">开始分析</div>
      </div>
      
      <div 
        class="nav-item" 
        :class="{ active: currentRoute === 'Profile' }"
        @click="navigateTo('Profile')"
      >
        <div class="nav-icon"></div>
        <div class="nav-label">健康档案</div>
      </div>
    </nav>
  </div>
</template>

<script>
export default {
  name: 'App',
  data() {
    return {
      currentRoute: 'Home',
      showSettingsMenu: false
    }
  },
  watch: {
    '$route'(to) {
      this.currentRoute = to.name
    }
  },
  mounted() {
    this.currentRoute = this.$route.name || 'Home'
  },
  methods: {
    toggleSettingsMenu() {
      this.showSettingsMenu = !this.showSettingsMenu
    },
    async handleClearSession() {
      this.showSettingsMenu = false
      const confirmed = window.confirm('您确定要清除此设备上的所有分析记录吗？此操作不可恢复。')
      if (!confirmed) return

      try {
        const oldSessionId = localStorage.getItem('session_id')
        if (oldSessionId) {
          const { analysisAPI } = await import('./api/analysis.js')
          try { await analysisAPI.clearSession(oldSessionId) } catch (e) { /* 可忽略后端清除失败 */ }
        }
        const { resetSession } = await import('./utils/session.js')
        resetSession()
        alert('已清除本次会话并生成新的匿名会话。')
        window.location.reload()
      } catch (error) {
        console.error('清除会话失败:', error)
        alert('清除会话失败，请稍后重试。')
      }
    },
    navigateTo(routeName) {
      this.$router.push({ name: routeName }).catch(err => {
        console.error('导航失败:', err)
      })
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  background: #f8f9fa;
  min-height: 100vh;
  overflow-x: hidden;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  position: relative;
}

/* 顶部栏样式 */
.top-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: #1E3A8A;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  z-index: 1000;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.logo {
  font-size: 1.5rem;
  font-weight: 700;
  color: white;
  letter-spacing: 1px;
}

.settings-icon {
  font-size: 1.2rem;
  cursor: pointer;
  padding: 8px;
  border-radius: 50%;
  transition: background-color 0.3s ease;
}

.settings-icon:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.settings-menu {
  position: absolute;
  right: 0;
  top: 120%;
  background: #fff;
  border: 1px solid #e9ecef;
  box-shadow: 0 8px 20px rgba(0,0,0,0.12);
  border-radius: 10px;
  padding: 8px;
  min-width: 180px;
  z-index: 1100;
}

.settings-item {
  width: 100%;
  text-align: left;
  background: none;
  border: none;
  padding: 10px 12px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
}

.settings-item:hover {
  background-color: #f8f9fa;
}

.settings-item.danger {
  color: #dc3545;
}

/* 主内容区域 */
.main-content {
  flex: 1;
  margin-top: 60px;
  margin-bottom: 80px;
  padding: 20px;
  overflow-y: auto;
}

/* 底部导航栏 */
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 80px;
  background: white;
  display: flex;
  justify-content: space-around;
  align-items: center;
  box-shadow: 0 -2px 20px rgba(0, 0, 0, 0.1);
  z-index: 1000;
  border-top: 1px solid #e9ecef;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  padding: 8px 12px;
  border-radius: 12px;
  min-width: 60px;
  position: relative;
  overflow: hidden;
}

.nav-item:hover {
  background-color: #f8f9fa;
  transform: translateY(-1px);
}

.nav-item:active {
  transform: translateY(0) scale(0.95);
}

.nav-item.active {
  color: #1E3A8A;
}

.nav-item.active .nav-icon,
.nav-item.active .nav-icon-large {
  transform: scale(1.1);
}

.nav-icon {
  font-size: 1.5rem;
  margin-bottom: 4px;
  transition: transform 0.3s ease;
}

.nav-icon-large {
  font-size: 2rem;
  margin-bottom: 4px;
  transition: transform 0.3s ease;
  background: #1E3A8A;
  border-radius: 50%;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 15px rgba(30, 58, 138, 0.3);
}

.analyze-btn {
  position: relative;
  transform: translateY(-10px);
}

.analyze-btn .nav-icon-large {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
  box-shadow: 0 4px 15px rgba(255, 107, 107, 0.3);
}

.nav-label {
  font-size: 0.75rem;
  font-weight: 500;
  text-align: center;
  line-height: 1.2;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .main-content {
    padding: 15px;
  }
  
  .nav-label {
    font-size: 0.7rem;
  }
  
  .nav-icon {
    font-size: 1.3rem;
  }
  
  .nav-icon-large {
    width: 45px;
    height: 45px;
    font-size: 1.8rem;
  }
}

/* 平滑滚动 */
html {
  scroll-behavior: smooth;
}

/* 隐藏滚动条但保持功能 */
.main-content::-webkit-scrollbar {
  width: 0px;
  background: transparent;
}

/* 页面过渡动画 */
.page-enter-active, .page-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.page-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.page-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

.page-enter-to, .page-leave-from {
  opacity: 1;
  transform: translateX(0);
}
</style>