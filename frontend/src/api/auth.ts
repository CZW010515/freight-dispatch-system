import request from './request'

export interface LoginRes {
  access: string
  refresh: string
  user: { id: number; username: string; role: string; role_display: string; region_id: number | null }
}

export function login(username: string, password: string) {
  return request.post<LoginRes>('/auth/token/', { username, password })
}

export function refreshToken(refresh: string) {
  return request.post<{ access: string }>('/auth/token/refresh/', { refresh })
}

export function getMe() {
  return request.get('/auth/me/')
}
