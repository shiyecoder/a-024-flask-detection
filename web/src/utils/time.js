/**
 * 全局时间格式化工具函数
 * 提供统一的日期时间格式化方法，避免各组件重复实现
 */

/**
 * 数字补零：将个位数补成两位
 * @param {number} n - 需要补零的数字
 * @returns {string} 补零后的字符串
 */
function padZero(n) {
  return String(n).padStart(2, '0')
}

/**
 * 格式化日期时间
 * @param {string|number|Date} value - 日期值（时间戳、ISO 字符串、Date 对象等）
 * @param {string} format - 格式模板，默认 'YYYY-MM-DD HH:mm:ss'
 *   支持的占位符：YYYY 年, MM 月, DD 日, HH 时, mm 分, ss 秒
 * @returns {string} 格式化后的日期字符串，无效输入返回 '--'
 *
 * @example
 *   formatTime('2026-03-02T10:30:00')       // '2026-03-02 10:30:00'
 *   formatTime(1740000000000, 'YYYY/MM/DD') // '2025/02/20'
 *   formatTime(null)                         // '--'
 */
export function formatTime(value, format = 'YYYY-MM-DD HH:mm:ss') {
  if (!value) return '--'

  const date = new Date(value)

  // 检查日期是否有效
  if (isNaN(date.getTime())) return '--'

  const map = {
    YYYY: date.getFullYear(),
    MM: padZero(date.getMonth() + 1),
    DD: padZero(date.getDate()),
    HH: padZero(date.getHours()),
    mm: padZero(date.getMinutes()),
    ss: padZero(date.getSeconds())
  }

  // 按占位符替换
  return format.replace(/YYYY|MM|DD|HH|mm|ss/g, (matched) => map[matched])
}

/**
 * 格式化为日期（不含时间）
 * @param {string|number|Date} value - 日期值
 * @returns {string} 格式化后的日期字符串 'YYYY-MM-DD'
 */
export function formatDate(value) {
  return formatTime(value, 'YYYY-MM-DD')
}

/**
 * 格式化为时间（不含日期）
 * @param {string|number|Date} value - 日期值
 * @returns {string} 格式化后的时间字符串 'HH:mm:ss'
 */
export function formatTimeOnly(value) {
  return formatTime(value, 'HH:mm:ss')
}

/**
 * 相对时间：返回"几分钟前"、"几小时前"等描述
 * @param {string|number|Date} value - 日期值
 * @returns {string} 相对时间描述
 */
export function timeAgo(value) {
  if (!value) return '--'

  const date = new Date(value)
  if (isNaN(date.getTime())) return '--'

  const now = Date.now()
  const diff = now - date.getTime()  // 毫秒差

  // 未来时间直接显示完整日期
  if (diff < 0) return formatTime(value)

  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)

  if (seconds < 60) return '刚刚'
  if (minutes < 60) return `${minutes} 分钟前`
  if (hours < 24) return `${hours} 小时前`
  if (days < 30) return `${days} 天前`

  // 超过 30 天显示完整日期
  return formatTime(value)
}
