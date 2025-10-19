// 在浏览器控制台中运行此脚本来调试上传功能
console.log('=== 开始调试Analysis页面上传功能 ===');

// 1. 检查Vue实例
const vueApp = document.querySelector('#app').__vue__;
console.log('Vue应用实例:', vueApp);

// 2. 检查当前路由
console.log('当前路由:', window.location.pathname);

// 3. 检查DOM元素
const uploadArea = document.querySelector('.upload-area');
const uploadPlaceholder = document.querySelector('.upload-placeholder');
const fileInput = document.querySelector('input[type="file"]');

console.log('上传区域:', uploadArea);
console.log('上传占位符:', uploadPlaceholder);
console.log('文件输入:', fileInput);

// 4. 检查元素的事件监听器
if (uploadPlaceholder) {
    console.log('上传占位符的点击事件监听器数量:', getEventListeners(uploadPlaceholder));
}

// 5. 手动测试点击事件
if (uploadPlaceholder && fileInput) {
    console.log('手动触发点击事件...');
    uploadPlaceholder.click();
    
    // 检查文件输入是否被触发
    setTimeout(() => {
        console.log('文件输入是否获得焦点:', document.activeElement === fileInput);
    }, 100);
}

// 6. 检查CSS样式是否阻止点击
if (uploadPlaceholder) {
    const styles = window.getComputedStyle(uploadPlaceholder);
    console.log('pointer-events样式:', styles.pointerEvents);
    console.log('z-index样式:', styles.zIndex);
    console.log('position样式:', styles.position);
}

console.log('=== 调试完成 ===');