# 设计说明

> [← 文档中心](README.md)

| 文档编号 | FDS-SDD-001 |
|----------|-------------|
| 版本 | 1.0 |

## 1. 系统概述

货运调度系统面向 **订单分配 → 路线规划 → 运输跟踪 → 安全审计** 场景，支持管理员、调度员、司机三类角色，调度员按 **区域（Region）** 隔离数据与操作权限。

## 2. 架构

```mermaid
flowchart TB
  subgraph Client
    VUE[Vue3 + Vite :5179]
  end
  subgraph API
    DJ[Django + DRF :8001]
    JWT[JWT Auth]
    AUDIT[SecurityAuditMiddleware]
  end
  DB[(MySQL / SQLite)]
  MAP[高德地图 JS API]
  VUE -->|/api| DJ
  DJ --> JWT --> DB
  DJ --> AUDIT --> DB
  VUE --> MAP
```

## 3. 应用模块

| Django App | 职责 |
|------------|------|
| `accounts` | 用户、区域、调度员/司机档案、JWT 登录 |
| `orders` | 货运订单、状态流转 |
| `vehicles` | 车辆与司机关联 |
| `dispatch` | 订单分配、路线、调度记录 |
| `locations` | 司机位置上报、调度端最新位置 |
| `security` | 401/403 安全事件入库 |

## 4. 数据模型（摘要）

| 表/模型 | 说明 |
|---------|------|
| `Region` | 区域（EC/SC/NC/SW 等） |
| `User` | 扩展用户，`role`: admin / dispatcher / driver |
| `Dispatcher` | 调度员 ↔ 区域 |
| `Driver` | 司机 ↔ 区域 |
| `Vehicle` | 车辆、可用状态 |
| `Order` | 订单号、起止地、优先级、区域、状态 |
| `OrderAssignment` | 订单分配记录 |
| `Route` | 途经点、距离、预计时长 |
| `LocationLog` | 位置轨迹 |
| `DispatchRecord` | 调度操作审计 |
| `SecurityEvent` | 认证失败/越权事件 |

## 5. API 一览

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/token/` | 登录 |
| POST | `/api/auth/token/refresh/` | 刷新 Token |
| GET | `/api/auth/me/` | 当前用户 |
| GET/POST | `/api/orders/` | 订单 CRUD（调度端） |
| GET | `/api/orders/my/` | 司机我的订单 |
| POST | `/api/dispatch/assign/` | 分配订单（区域校验） |
| POST | `/api/dispatch/route/` | 路线规划 |
| GET | `/api/dispatch/routes/` | 路线列表 |
| POST | `/api/locations/report/` | 司机上报位置 |
| GET | `/api/locations/latest/` | 最新车辆位置 |
| GET | `/api/security/events/` | 安全事件列表 |

## 6. 安全设计

| 风险点 | 措施 |
|--------|------|
| 调度指令劫持 | `AssignOrderView` 校验调度员区域；车辆区域须与订单区域一致 |
| 位置数据篡改 | 上报接口校验 JWT 身份为司机本人 |
| 越权访问 | 列表/详情按角色与 `OrderRegionPermission` 过滤区域 |
| 审计可视化 | `SecurityAuditMiddleware` 记录 401/403 至 `SecurityEvent` |

验证步骤见 [BURP_渗透测试与验证操作手册.md](../BURP_渗透测试与验证操作手册.md)。

## 7. 前端路由

| 路径 | 角色 |
|------|------|
| `/dashboard` | 全部 |
| `/orders`、`/routes`、`/location`、`/dispatch-records`、`/security-events` | admin、dispatcher |
| `/driver` | driver |

路由守卫：`frontend/src/router/index.ts` + Pinia `auth` store。

## 8. 源码索引

| 路径 | 说明 |
|------|------|
| `backend/config/settings.py` | 全局配置 |
| `backend/accounts/permissions.py` | 区域权限 |
| `backend/dispatch/views.py` | 分配与路线 |
| `backend/locations/views.py` | 位置上报 |
| `backend/security/middleware.py` | 安全审计 |
| `frontend/src/api/` | Axios 封装 |
| `frontend/src/config/amap.ts` | 地图配置 |
