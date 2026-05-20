# Freight Dispatch System

**货运调度系统** — Django REST + Vue3 全栈（订单分配 · 路线规划 · 实时位置 · 安全审计）

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2-092E20?logo=django&logoColor=white)
![Vue](https://img.shields.io/badge/Vue-3-4FC08D?logo=vuedotjs&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)

调度员在 Web 端完成 **货运订单分配、路线规划、车辆位置监控**；司机端上报运输位置；系统按 **区域权限** 隔离数据，并记录 **401/403 安全事件**，支持 Burp Suite 渗透验证（见专项手册）。

> 后端默认 `http://127.0.0.1:8001`，前端 `http://127.0.0.1:5179`，Vite 代理 `/api` 至 Django。

---

## 目录

- [亮点](#亮点)
- [系统架构](#系统架构)
- [功能说明](#功能说明)
- [技术栈](#技术栈)
- [前置要求](#前置要求)
- [快速开始](#快速开始)
- [配置说明](#配置说明)
- [项目结构](#项目结构)
- [API 参考](#api-参考)
- [文档](#文档)
- [安全与渗透测试](#安全与渗透测试)
- [生产部署检查清单](#生产部署检查清单)
- [常见问题](#常见问题)
- [参与贡献](#参与贡献)
- [更新日志](#更新日志)
- [许可证](#许可证)
- [作者](#作者)

---

## 亮点

- **多角色协同**：管理员、调度员（按区域）、司机，JWT 登录 + 路由级权限
- **调度闭环**：待分配订单 → 指派车辆/司机 → 路线途经点 → 运输中位置跟踪
- **区域隔离**：调度员仅能操作本区域订单，防止跨区域「指令劫持」类篡改
- **安全审计**：`SecurityAuditMiddleware` 将 401/403 写入数据库，仪表盘可视化
- **地图集成**：高德地图展示车辆与路线（Key 通过 `frontend/.env` 配置）
- **开箱演示**：`python manage.py init_data` 一键生成区域、账号、订单与位置样例
- **开发友好**：支持 `USE_SQLITE=1` 无 MySQL 快速体验；密钥环境变量化

---

## 系统架构

```mermaid
flowchart TB
  subgraph Browser
    WEB[Vue3 Admin :5179<br/>Element Plus · ECharts]
  end
  subgraph Backend
    API[Django REST :8001]
    JWT[JWT SimpleJWT]
    MID[Security Audit]
  end
  DB[(MySQL / SQLite)]
  AMAP[高德地图 API]
  WEB -->|/api + Bearer| API
  API --> JWT --> DB
  API --> MID --> DB
  WEB --> AMAP
```

**订单分配流程**

```mermaid
sequenceDiagram
  participant D as 调度员
  participant API as POST /api/dispatch/assign/
  participant DB as Database
  D->>API: order_id + vehicle_id + JWT
  API->>DB: 校验区域与订单状态
  alt 区域不一致或越权
    API-->>D: 403 + SecurityEvent
  else 通过
    API->>DB: OrderAssignment + 更新订单状态
    API-->>D: 200
  end
```

---

## 功能说明

| 模块 | 路径 | 角色 | 说明 |
|------|------|------|------|
| 工作台 | `/dashboard` | 全部 | 统计与概览 |
| 订单管理 | `/orders` | admin、dispatcher | 列表、详情、筛选 |
| 路线规划 | `/routes` | admin、dispatcher | 途经点、距离、预计时长 |
| 位置监控 | `/location` | admin、dispatcher | 车辆最新位置（地图） |
| 调度记录 | `/dispatch-records` | admin、dispatcher | 分配与操作审计 |
| 安全事件 | `/security-events` | admin、dispatcher | 401/403 事件列表 |
| 司机工作台 | `/driver` | driver | 我的订单、位置上报 |

### 角色与区域

| 角色 | 说明 |
|------|------|
| **admin** | 全局数据、Django Admin |
| **dispatcher** | 绑定单一区域（或全区域账号 `dispatcher_all`） |
| **driver** | 本区域车辆运输、位置上报 |

初始化区域（`init_data`）：华东 EC、华南 SC、华北 NC、西南 SW。

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3 · Django 4.2 · Django REST Framework · SimpleJWT · django-filter · PyMySQL |
| 前端 | Vue 3 · TypeScript · Vite 7 · Element Plus · Pinia · Vue Router · Axios · ECharts |
| 数据库 | MySQL 8（推荐）/ SQLite（`USE_SQLITE=1`） |
| 地图 | 高德地图 Web JS API |

---

## 前置要求

| 场景 | 要求 |
|------|------|
| 后端 | Python 3.10+ |
| 前端 | Node.js 18+、pnpm |
| 数据库 | MySQL 8 或 SQLite 开发模式 |
| 地图 | 高德开放平台 Key（路线/位置页） |

---

## 快速开始

### 1. 克隆

```bash
git clone https://github.com/CZW010515/freight-dispatch-system.git
cd freight-dispatch-system
```

### 2. 后端

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# 快速体验（SQLite）
$env:USE_SQLITE = "1"
python manage.py migrate
python manage.py init_data
python manage.py runserver
```

使用 **MySQL** 时：

```sql
CREATE DATABASE freight_dispatch CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

```powershell
$env:DB_PASSWORD = "your_password"
python manage.py migrate
python manage.py init_data
python manage.py runserver
```

| 项 | 值 |
|----|-----|
| API | `http://127.0.0.1:8001/api/` |
| Admin | `http://127.0.0.1:8001/admin/` |

### 3. 前端

```powershell
cd frontend
Copy-Item .env.example .env   # 填写 VITE_AMAP_KEY 等
pnpm install
pnpm dev
```

访问：**http://127.0.0.1:5179**

### 4. 默认账号（`init_data` 后）

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | 管理员 |
| dispatcher1 | disp123 | 调度员（华东 EC） |
| dispatcher_all | disp123 | 调度员（全区域） |
| ec_driver1 | driver123 | 司机（华东，已绑车辆） |

更多账号见 [docs/development.md](docs/development.md)。

---

## 配置说明

| 文件 | 说明 |
|------|------|
| [backend/.env.example](backend/.env.example) | `DB_*`、`DJANGO_SECRET_KEY`、`USE_SQLITE` |
| [frontend/.env.example](frontend/.env.example) | `VITE_AMAP_KEY`、`VITE_AMAP_SECURITY_CODE` |

完整说明：[docs/configuration.md](docs/configuration.md)。  
公开仓库前请阅读 **[SECURITY.md](SECURITY.md)**。

---

## 项目结构

```text
freight-dispatch-system/
├── backend/
│   ├── config/              # settings、urls、分页
│   ├── accounts/            # 用户、区域、init_data
│   ├── orders/              # 订单
│   ├── vehicles/            # 车辆
│   ├── dispatch/            # 分配、路线、调度记录
│   ├── locations/           # 位置
│   ├── security/            # 安全事件、中间件
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── views/           # 各业务页面
│       ├── api/             # REST 封装
│       └── stores/auth.ts   # JWT 状态
├── docs/                    # 开发 / 设计 / 配置文档
├── BURP_渗透测试与验证操作手册.md
├── SECURITY.md
├── LICENSE
└── README.md
```

---

## API 参考

认证头（除登录外）：

```http
Authorization: Bearer <access_token>
```

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/token/` | 登录 |
| POST | `/api/auth/token/refresh/` | 刷新 Token |
| GET | `/api/auth/me/` | 当前用户 |
| GET/POST | `/api/orders/` | 订单 |
| GET | `/api/orders/my/` | 司机订单 |
| GET/POST | `/api/vehicles/` | 车辆 |
| POST | `/api/dispatch/assign/` | 分配订单 |
| POST | `/api/dispatch/route/` | 路线规划 |
| GET | `/api/dispatch/routes/` | 路线列表 |
| GET | `/api/dispatch/records/` | 调度记录 |
| POST | `/api/locations/report/` | 位置上报 |
| GET | `/api/locations/latest/` | 最新位置 |
| GET | `/api/security/events/` | 安全事件 |

详见 [docs/design.md](docs/design.md)。

---

## 文档

| 文档 | 说明 |
|------|------|
| [docs/README.md](docs/README.md) | 文档索引 |
| [docs/development.md](docs/development.md) | 本地启动 |
| [docs/design.md](docs/design.md) | 架构与 API |
| [docs/configuration.md](docs/configuration.md) | 环境变量 |
| [BURP_渗透测试与验证操作手册.md](BURP_渗透测试与验证操作手册.md) | 渗透测试步骤 |

---

## 安全与渗透测试

系统设计针对以下场景做了防护与验证预留：

1. **调度指令劫持** — 分配接口校验调度员区域与车辆区域
2. **位置数据篡改** — 仅司机身份可上报本人关联运输位置
3. **越权访问** — 查询接口按角色/区域过滤

使用 Burp Suite 复现与验证的步骤见 **[BURP_渗透测试与验证操作手册.md](BURP_渗透测试与验证操作手册.md)**。

---

## 生产部署检查清单

- [ ] 修改所有 `init_data` 默认弱口令
- [ ] 设置强 `DJANGO_SECRET_KEY`，`DEBUG=False`
- [ ] `DB_PASSWORD` 与高德 Key 仅通过环境变量 / 未提交的 `.env` 注入
- [ ] 限制 `ALLOWED_HOSTS` 与 `CORS_ALLOWED_ORIGINS`
- [ ] 确认 `backend/.env`、`frontend/.env` 未进入 Git
- [ ] 使用 Gunicorn/uWSGI + Nginx 托管前后端

---

## 常见问题

<details>
<summary><b>前端 502 / 无法访问 API</b></summary>

确认后端已启动在 <code>8001</code>，且 <code>vite.config.ts</code> 代理目标为 <code>http://127.0.0.1:8001</code>。
</details>

<details>
<summary><b>地图报 INVALID_USER_SCODE (10008)</b></summary>

在 <code>frontend/.env</code> 填写与 Key 同一应用下的 <code>VITE_AMAP_SECURITY_CODE</code>。
</details>

<details>
<summary><b>MySQL 连接失败</b></summary>

检查库 <code>freight_dispatch</code> 是否已创建、<code>DB_PASSWORD</code> 是否正确；或临时使用 <code>USE_SQLITE=1</code>。
</details>

<details>
<summary><b>调度员看不到订单</b></summary>

订单带 <code>region</code> 字段，调度员仅能见本区域数据；可用 <code>dispatcher_all</code> 测试全区域。
</details>

---

## 参与贡献

欢迎 [Issue](https://github.com/CZW010515/freight-dispatch-system/issues) 与 Pull Request，请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 更新日志

见 [CHANGELOG.md](CHANGELOG.md)。

---

## 许可证

[MIT License](LICENSE) © 2026 Chang Zhiwei

---

## 作者

**Chang Zhiwei**

GitHub: [CZW010515](https://github.com/CZW010515)

---

## 相关仓库

- GitHub：<https://github.com/CZW010515/freight-dispatch-system>
- Gitee（历史）：<https://gitee.com/CZW010515/freight-dispatch-system>
