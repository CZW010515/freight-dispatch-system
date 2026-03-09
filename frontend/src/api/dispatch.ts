import request from './request'

export function assignOrder(orderId: number, vehicleId: number) {
  return request.post('/dispatch/assign/', { order_id: orderId, vehicle_id: vehicleId })
}

export function planRoute(orderId: number, waypoints: unknown[], distanceKm?: number, estimatedHours?: number) {
  return request.post('/dispatch/route/', {
    order_id: orderId,
    waypoints,
    distance_km: distanceKm,
    estimated_hours: estimatedHours,
  })
}

export function getDispatchRecords(params?: Record<string, unknown>) {
  return request.get('/dispatch/records/', { params })
}

export function getRoutes(params?: { page_size?: number }) {
  return request.get('/dispatch/routes/', { params: params ?? { page_size: 100 } })
}

export function getRouteDetail(id: number) {
  return request.get(`/dispatch/route/${id}/`)
}
