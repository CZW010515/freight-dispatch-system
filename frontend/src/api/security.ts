import request from './request'

export function getSecuritySummary() {
  return request.get('/security/summary/')
}

export function getSecurityEvents(limit = 50) {
  return request.get('/security/events/', { params: { limit } })
}

