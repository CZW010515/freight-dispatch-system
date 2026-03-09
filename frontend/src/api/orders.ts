import request from './request'

export function getOrders(params?: Record<string, unknown>) {
  return request.get('/orders/', { params })
}

export function getOrder(id: number) {
  return request.get(`/orders/${id}/`)
}

export function createOrder(data: Record<string, unknown>) {
  return request.post('/orders/', data)
}

export function updateOrder(id: number, data: Record<string, unknown>) {
  return request.patch(`/orders/${id}/`, data)
}

export function getMyOrders() {
  return request.get('/orders/my/')
}

export function getMyOrdersPaged(params?: Record<string, unknown>) {
  return request.get('/orders/my/', { params })
}
