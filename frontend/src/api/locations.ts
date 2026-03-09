import request from './request'

export function reportLocation(lat: number, lng: number, speed?: number, isArrived?: boolean) {
  return request.post('/locations/report/', { lat, lng, speed, is_arrived: isArrived })
}

export function getLatestLocations() {
  return request.get('/locations/latest/')
}

export function getRecentLocations(limit = 500) {
  return request.get('/locations/recent/', { params: { limit } })
}
