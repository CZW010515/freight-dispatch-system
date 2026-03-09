import request from './request'

export function getVehicles() {
  return request.get('/vehicles/')
}

export function getVehicle(id: number) {
  return request.get(`/vehicles/${id}/`)
}

export function getMyVehicles() {
  return request.get('/vehicles/my/')
}
