/**
 * 高德地图加载与路径规划工具
 */
import { AMAP_KEY, AMAP_SECURITY_CODE } from '../config/amap'

declare global {
  interface Window {
    AMap: any
    _AMapLoaded?: () => void
    _AMapSecurityConfig?: { securityJsCode: string }
  }
}

export interface DrivingResult {
  distance: number
  duration: number
  waypoints: Array<{ lat: number; lng: number }>
}

export function loadAmapScript(): Promise<typeof window.AMap> {
  if (typeof window !== 'undefined' && window.AMap) {
    return Promise.resolve(window.AMap)
  }
  if (typeof window !== 'undefined' && AMAP_SECURITY_CODE) {
    window._AMapSecurityConfig = { securityJsCode: AMAP_SECURITY_CODE }
  }
  return new Promise((resolve, reject) => {
    const script = document.createElement('script')
    script.type = 'text/javascript'
    script.src = `https://webapi.amap.com/maps?v=2.0&key=${AMAP_KEY}&plugin=AMap.Driving,AMap.Geocoder`
    script.onload = () => {
      if (window.AMap) {
        resolve(window.AMap)
      } else {
        reject(new Error('高德地图加载失败'))
      }
    }
    script.onerror = () => reject(new Error('高德地图脚本加载失败，请检查 Key 是否正确'))
    document.head.appendChild(script)
  })
}

/** 地理编码：地址 → 经纬度 */
export async function geocode(address: string): Promise<[number, number] | null> {
  const AMap = await loadAmapScript()
  return new Promise((resolve) => {
    const timeout = setTimeout(() => resolve(null), 8000)
    AMap.plugin('AMap.Geocoder', function () {
      const geocoder = new AMap.Geocoder()
      geocoder.getLocation(address, (status: string, result: any) => {
        clearTimeout(timeout)
        if (status === 'complete' && result?.geocodes?.length) {
          const loc = result.geocodes[0].location
          resolve(loc ? [loc.lng, loc.lat] : null)
        } else {
          resolve(null)
        }
      })
    })
  })
}

/**
 * 驾车路径规划：根据起点、终点计算路线（支持地址或 [lng, lat]）
 */
export async function planDrivingRoute(
  origin: string | [number, number],
  destination: string | [number, number]
): Promise<DrivingResult> {
  const AMap = await loadAmapScript()
  return new Promise((resolve, reject) => {
    const timeout = setTimeout(() => {
      reject(new Error('路径规划超时，请检查网络或稍后重试'))
    }, 15000)

    AMap.plugin('AMap.Driving', function () {
      const driving = new AMap.Driving({
        policy: (AMap as any).DrivingPolicy?.LEAST_TIME ?? 0,
      })
      driving.search(origin, destination, (status: string, result: any) => {
        clearTimeout(timeout)
        if (status === 'complete' && result?.routes?.length) {
          const route = result.routes[0]
          const distM = route.distance ?? 0
          let timeS = route.time ?? 0
          if (timeS > 8640000) timeS = timeS / 1000
          const distance = distM / 1000
          const duration = timeS / 3600
          const waypoints: Array<{ lat: number; lng: number }> = []
          if (route.steps?.length) {
            for (const step of route.steps) {
              const path = step.path || []
              for (let i = 0; i < path.length; i += Math.max(1, Math.floor(path.length / 5))) {
                const p = path[i]
                if (p && (p.lat != null || p.getLat != null)) {
                  const lat = p.lat ?? p.getLat?.()
                  const lng = p.lng ?? p.getLng?.()
                  if (lat != null && lng != null) waypoints.push({ lat, lng })
                }
              }
            }
          }
          resolve({ distance, duration, waypoints })
        } else {
          const msg = result?.info || (status === 'no_data' ? '未找到可行路线，请检查起终点' : '路径规划失败')
          reject(new Error(msg))
        }
      })
    })
  })
}
