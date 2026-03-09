/**
 * 高德地图配置
 * 申请地址: https://console.amap.com/dev/key/app
 * Key 与安全密钥需在控制台同一应用中查看，安全密钥用于消除 INVALID_USER_SCODE(10008) 错误
 */
export const AMAP_KEY = import.meta.env.VITE_AMAP_KEY || 'YOUR_AMAP_KEY'
/** 安全密钥（jscode），与控制台「安全密钥」一致，必填否则会报 10008 */
export const AMAP_SECURITY_CODE = import.meta.env.VITE_AMAP_SECURITY_CODE || ''
