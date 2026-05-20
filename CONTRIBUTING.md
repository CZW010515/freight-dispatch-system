# 贡献指南

感谢关注 **Freight Dispatch System**。

## 开始之前

- 阅读 [README.md](README.md) 与 [docs/](docs/)
- 公开提交前阅读 [SECURITY.md](SECURITY.md)

## 本地开发

```powershell
# 后端（默认端口 8001）
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
$env:DB_PASSWORD = "your_password"   # 或 $env:USE_SQLITE = "1"
python manage.py migrate
python manage.py init_data
python manage.py runserver

# 前端（新终端，端口 5179）
cd frontend
pnpm install
# 复制 frontend/.env.example 为 .env 并填写高德 Key
pnpm dev
```

详见 [docs/development.md](docs/development.md)。

## 提交规范

- 一个 PR 只做一类改动
- 勿提交 `venv/`、`node_modules/`、`.env`、真实 API 密钥
- 文档变更请同步 `docs/` 或 README

## 许可证

贡献内容以 [MIT License](LICENSE) 发布。
