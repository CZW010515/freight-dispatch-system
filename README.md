# 货运调度系统

基于 Django + Vue 3 + MySQL 的货运调度系统，实现订单分配、路线规划、实时位置跟踪、调度记录查询等核心功能。

## 技术栈

- 后端：Django 4.x、Django REST Framework、JWT、django-filter
- 前端：Vue 3、Vite、Element Plus、Vue Router、Pinia、Axios
- 数据库：SQLite（开发）/ MySQL（生产）

## 功能概览

| 功能 | 说明 |
|------|------|
| 订单分配 | 调度员将订单分配给司机/车辆，支持区域权限隔离 |
| 路线规划 | 录入途经点、距离、预计时长 |
| 实时位置 | 司机上报位置，调度端查看车辆位置 |
| 调度记录 | 分配、操作审计记录查询 |
| 多角色 | 管理员、调度员、司机，权限与区域隔离 |

## 快速开始

### 1. 后端

Python 虚拟环境和依赖均放在 `backend/` 目录下，与前端 Node 环境分离。

```bash
cd freight-dispatch-system/backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py init_data
python manage.py runserver
```

### 2. 前端

```bash
cd freight-dispatch-system/frontend
pnpm install
pnpm dev
```

浏览器访问 http://localhost:5179

### 3. 测试账号（执行 `python manage.py init_data` 后）

| 用户名 | 密码 | 角色/说明 |
|--------|------|-----------|
| admin | admin123 | 管理员（全局、可进 Django 管理后台） |
| dispatcher1 | disp123 | 调度员（华东区 EC） |
| dispatcher2 | disp123 | 调度员（华南区 SC） |
| dispatcher3 | disp123 | 调度员（华北区 NC） |
| dispatcher4 | disp123 | 调度员（西南区 SW） |
| dispatcher5 | disp123 | 调度员（西北区 NW） |
| dispatcher_all | disp123 | 调度员（全区域，可查看全部区域数据） |
| ec_driver1 ~ ec_driver6 | driver123 | 司机账号（华东区，已关联车辆） |
| sc_driver1 ~ sc_driver6 | driver123 | 司机账号（华南区，已关联车辆） |
| nc_driver1 ~ nc_driver6 | driver123 | 司机账号（华北区，已关联车辆） |
| sw_driver1 ~ sw_driver6 | driver123 | 司机账号（西南区，已关联车辆） |
| nw_driver1 ~ nw_driver6 | driver123 | 司机账号（西北区，已关联车辆） |

## 使用 MySQL

1. 创建数据库：
   ```sql
   CREATE DATABASE freight_dispatch CHARACTER SET utf8mb4;
   ```

2. 设置环境变量并迁移（在 backend 目录下执行）：
   ```bash
   cd freight-dispatch-system/backend
   set USE_MYSQL=1
   set DB_NAME=freight_dispatch
   set DB_USER=root
   set DB_PASSWORD=你的密码
   python manage.py migrate
   python manage.py init_data
   ```

## 项目结构

```
freight-dispatch-system/
├── backend/                 # Django 项目
│   ├── venv/                # Python 虚拟环境（本地创建）
│   ├── requirements.txt    # Python 依赖
│   ├── config/             # 项目配置
│   ├── accounts/           # 用户、角色、权限
│   ├── orders/             # 订单管理
│   ├── vehicles/           # 车辆管理
│   ├── dispatch/           # 调度逻辑
│   └── locations/          # 位置跟踪
├── frontend/                # Vue 3 项目（node_modules 单独管理）
│   └── src/
│       ├── views/           # 页面
│       ├── api/             # API 封装
│       ├── stores/          # Pinia 状态
│       └── router/          # 路由
└── README.md
```

## API 概览

| 路径 | 说明 |
|------|------|
| POST /api/auth/token/ | 登录获取 JWT |
| POST /api/auth/token/refresh/ | 刷新 Token |
| GET /api/auth/me/ | 当前用户信息 |
| GET/POST /api/orders/ | 订单列表/创建 |
| GET /api/orders/my/ | 司机我的订单 |
| POST /api/dispatch/assign/ | 分配订单 |
| POST /api/locations/report/ | 司机上报位置 |
| GET /api/locations/latest/ | 最新位置（调度端） |

## 安全加固（漏洞检测与修复）

本系统针对任务书要求的三大问题进行设计预留：

1. **指令劫持**：订单分配接口校验调度员区域权限，防止跨区域分配高优先级订单
2. **位置篡改**：位置上报仅限司机本人，后端校验 JWT 身份
3. **访问缺陷**：查询接口按角色过滤可见区域，调度员仅能查看本区域订单

可使用 Burp Suite、Nmap 等进行漏洞检测与加固验证。

## 开发环境

- Python 3.10+
- Node.js 18+
- PyCharm / VS Code
- MySQL 8.0（可选）
