# Changelog

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [Unreleased]

### Added

- 开源文档：README（徽章、架构图）、`docs/`、`SECURITY.md`、`LICENSE`（MIT）
- `backend/.env.example`、`frontend/.env.example`

### Changed

- 数据库与 `SECRET_KEY` 改为环境变量配置，移除硬编码密码
- `frontend/.env` 纳入 `.gitignore`

### Security

- 公开仓库前请轮换曾泄露的 MySQL / 高德密钥（见 SECURITY.md）

## [1.0.0] - 2026-05-20

### Added

- 货运调度系统：Django REST + Vue3，订单分配、路线规划、位置跟踪、安全审计
- 多角色（管理员 / 调度员 / 司机）与区域权限隔离
- Burp 渗透测试验证手册
