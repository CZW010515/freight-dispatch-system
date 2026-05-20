# 安全说明

## 公开仓库前必读

推送 **GitHub** 等公开平台前，请完成下列检查。

### 1. 密钥与配置文件

| 类型 | 处理 |
|------|------|
| MySQL 密码 | 仅通过 `DB_PASSWORD` 环境变量或 `backend/.env`（已忽略），**勿**写回 `settings.py` |
| Django `SECRET_KEY` | 设置 `DJANGO_SECRET_KEY`，生产禁用默认 dev 值 |
| 高德地图 | `frontend/.env` 中的 `VITE_AMAP_*` **勿提交**；仅提交 `frontend/.env.example` |

若曾在 Gitee 提交过明文密码或高德 Key，请在控制台**轮换/作废**后重新配置。

### 2. 不要提交

- `backend/venv/`、`frontend/node_modules/`、`backend/db.sqlite3`
- `backend/.env`、`frontend/.env`
- 渗透测试抓包中的真实 Token（截图需打码）

### 3. 默认账号

`python manage.py init_data` 会创建 `admin/admin123` 等弱口令测试账号，**生产环境必须修改**。

### 4. 安全功能说明

本系统含区域权限、分配校验、位置上报身份校验与安全事件审计，详见 [docs/design.md](docs/design.md) 与 [BURP_渗透测试与验证操作手册.md](BURP_渗透测试与验证操作手册.md)。

## 报告漏洞

请通过 GitHub Issues 说明，勿在 Issue 中粘贴数据库密码、JWT 或地图 API 密钥。
