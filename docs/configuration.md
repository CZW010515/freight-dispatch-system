# 配置说明

> [← 文档中心](README.md)

## 后端环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `USE_SQLITE` | 未设置 | `1` 时使用 `backend/db.sqlite3` |
| `DB_HOST` | `127.0.0.1` | MySQL 主机 |
| `DB_PORT` | `3306` | 端口 |
| `DB_NAME` | `freight_dispatch` | 库名 |
| `DB_USER` | `root` | 用户名 |
| `DB_PASSWORD` | 空 | **必填**（MySQL 模式） |
| `DJANGO_SECRET_KEY` | dev 占位 | 生产必须改为长随机串 |
| `DEBUG` | `True` | 生产设为 `False` |

模板文件：[backend/.env.example](../backend/.env.example)

PowerShell 示例：

```powershell
$env:DB_PASSWORD = "your_password"
$env:DJANGO_SECRET_KEY = "long-random-secret"
cd backend
.\venv\Scripts\activate
python manage.py runserver
```

## 前端环境变量（高德地图）

| 变量 | 说明 |
|------|------|
| `VITE_AMAP_KEY` | 高德 Web 端 JS API Key |
| `VITE_AMAP_SECURITY_CODE` | 安全密钥（jscode），避免 10008 错误 |

模板：[frontend/.env.example](../frontend/.env.example)

申请：<https://console.amap.com/dev/key/app>

## CORS

开发模式 `DEBUG=True` 时 `CORS_ALLOW_ALL_ORIGINS=True`。  
生产请在 `backend/config/settings.py` 中配置 `CORS_ALLOWED_ORIGINS` 为前端域名。

## JWT

- Access Token 有效期：2 小时
- Refresh Token：7 天
- 登录：`POST /api/auth/token/`
