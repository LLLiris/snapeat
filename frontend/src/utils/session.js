export function getSessionId() {
  let sid = localStorage.getItem('session_id')
  if (!sid) {
    sid = generateUUID()
    localStorage.setItem('session_id', sid)
  }
  return sid
}

export function resetSession() {
  try {
    localStorage.removeItem('session_id')
    // 清除健康设定相关键
    const keys = [
      'health_goal', 'healthGoal',
      'height_cm', 'height',
      'weight_kg', 'weight',
      'target_weight_kg', 'targetWeight',
      'calorieGoal', 'proteinGoal', 'fatGoal',
      'lastAnalysis'
    ]
    keys.forEach(k => localStorage.removeItem(k))
  } catch (e) {
    // 忽略错误，继续生成新的会话ID
  }
  const newSid = generateUUID()
  localStorage.setItem('session_id', newSid)
  return newSid
}

function generateUUID() {
  if (crypto && crypto.randomUUID) {
    return crypto.randomUUID()
  }
  // 简易UUID回退
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
    const r = Math.random() * 16 | 0
    const v = c === 'x' ? r : (r & 0x3 | 0x8)
    return v.toString(16)
  })
}