# 本地开发指南

> [← 文档中心](README.md)

## 前置要求

| 工具 | 版本建议 |
|------|----------|
| Python | 3.10+ |
| Node.js | 18+ |
| pnpm | 9+ |
| MySQL | 8.x（或使用 `USE_SQLITE=1` 开发） |

## 端口约定

| 服务 | 地址 |
|------|------|
| 后端 API | `http://127.0.0.1:8001`（`manage.py` 默认追加端口 8001） |
| 前端 | `http://127.0.0.1:5179` |
| 代理 | Vite 将 `/api` 转发到 `8001` |

## 1. 后端

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 方式 A：SQLite（最快体验）

```powershell
$env:USE_SQLITE = "1"
python manage.py migrate
python manage.py init_data
python manage.py runserver
```

### 方式 B：MySQL

```sql
CREATE DATABASE freight_dispatch CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

```powershell
$env:DB_PASSWORD = "your_password"
# 可选: DB_NAME, DB_USER, DB_HOST, DB_PORT
python manage.py migrate
python manage.py init_data
python manage.py runserver
```

或复制 `backend/.env.example` → `backend/.env` 后自行加载环境变量。

## 2. 前端

```powershell
cd frontend
Copy-Item .env.example .env    # 填写高德 Key
pnpm install
pnpm dev
```

浏览器打开：**http://127.0.0.1:5179**

## 3. 测试账号

执行 `init_data` 后可用（详见根 README「默认账号」）：

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | 管理员 |
| dispatcher1 | disp123 | 调度员（华东 EC） |
| ec_driver1 | driver123 | 司机（华东） |

## 4. Django 管理后台

- 地址：`http://127.0.0.1:8001/admin/`
- 使用 `admin` / `admin123` 登录

## 5. 生产构建

```bash
cd frontend && pnpm build
# 静态文件由 Nginx 托管，/api 反代至 Gunicorn/uWSGI + Django
```

后端生产请设置 `DEBUG=False`、`DJANGO_SECRET_KEY`、限制 `ALLOWED_HOSTS` 与 `CORS_ALLOWED_ORIGINS`。
