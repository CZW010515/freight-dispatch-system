# Burp Suite 渗透测试与验证操作手册（货运调度系统）

本手册用于完成任务书中的“漏洞检测、加固方案验证”，面向**零基础**同学，按步骤操作即可得到论文/报告所需截图证据。

---

## 0. 目标与覆盖范围

本手册覆盖 3 个核心验证点（对应任务书三大问题）：

1. **调度指令劫持（订单分配篡改）**：篡改 `/api/dispatch/assign/` 的 `vehicle_id`
2. **位置数据篡改（伪造已到达骗运费）**：篡改 `/api/locations/report/` 的 `is_arrived/lat/lng`
3. **越权访问（跨区域查看数据）**：调度员跨区域访问 `/api/locations/latest/`

你最终需要整理的“证据截图清单”在文末第 8 节。

---

## 1. 环境准备

### 1.1 启动项目（建议固定端口，避免混淆）

#### 前端（Vite）

项目已在 `frontend/vite.config.ts` 固定：

- `host: 127.0.0.1`
- `port: 5179`
- `strictPort: true`

启动命令（以后只需要这一条）：

```bash
cd d:\桌面\freight-dispatch-system\frontend
npm run dev
```

访问地址：

- `http://127.0.0.1:5179/`

> 说明：你电脑上可能同时跑了其它前端项目（常见 5173）。请始终以本项目 `5179` 为准。

#### 后端（Django）

确保后端 API 正常（示例端口以你的实际为准；本项目前端代理目标通常为 `8001`）。

---

## 2. Burp Suite 基础设置（一次配置，后续复用）

### 2.1 创建项目

启动 Burp 后选择：

- **Temporary project in memory**（临时项目，适合演示）
- 或 **New project on disk**（保存项目，适合论文长期记录）

### 2.2 配置代理监听（推荐保持默认 8080）

进入：

- **Proxy → Proxy settings/Options → Proxy listeners**

确认存在并启用：

- `127.0.0.1:8080`

> 不建议改成翻墙端口（如 7897）。7897 通常已被代理软件占用，会导致 Burp 绑定失败。

### 2.3 使用 Burp Browser（推荐）

为避免影响系统代理/翻墙：

- **Proxy → Open browser（Burp browser）**

在 Burp browser 中访问：

- `http://127.0.0.1:5179/`

### 2.4 Intercept 建议先关闭

在 **Proxy → Intercept**：

- 建议先保持 **Intercept is OFF**

> 抓历史记录主要看 **HTTP history**；需要“中途拦截修改”时再开 Intercept。

---

## 3. 确认“已抓到请求”

进入：

- **Proxy → HTTP history**

在 Burp browser 中刷新/登录/点击页面后，你应能看到大量请求，尤其是：

- `GET/POST http://127.0.0.1:5179/api/...`

如果 HTTP history 没有请求，见第 9 节排查。

---

## 4. 实验 1：调度指令劫持（篡改订单分配）

### 4.1 目的

证明：攻击者用 Burp 篡改 `vehicle_id` 试图把订单分配给指定车辆/司机时，**加固版会拒绝**（典型返回 400/403）。

### 4.2 操作步骤

1. 用 **调度员账号（dispatcher）** 登录系统
2. 进入 **订单管理**
3. 找一个 **待分配（pending）** 订单，正常选择车辆点击分配（用于生成样本请求）
4. Burp → **Proxy → HTTP history** 中找到：
   - `POST /api/dispatch/assign/`
5. 右键该请求 → **Send to Repeater**（或快捷键 `Ctrl + R`）
6. 进入 **Repeater**，找到 JSON body，形如：

   ```json
   {"order_id": 123, "vehicle_id": 5}
   ```

7. **篡改 `vehicle_id`**（改成另一个车辆 id，最好是不同区域的车）
8. 点击 **Send**

### 4.3 预期结果（加固版）

- HTTP 状态码通常为 `400` 或 `403`
- 响应 `detail` 类似：
  - `车辆区域与订单区域不一致`

> 这是“修复后篡改失败”的关键证据。

---

## 5. 实验 2：位置数据篡改（伪造已到达）

### 5.1 目的

证明：攻击者篡改 `is_arrived=true` 并伪造坐标，系统仍允许“上报位置”成功（200），但**服务端不会承认到达**（到达无效/被降级）。

### 5.2 操作步骤

1. 用 **司机账号（driver）** 登录系统，进入 **我的任务/司机任务中心**
2. 在“上报位置”区域 **选择订单**（如果有下拉就选一个）
3. 正常点一次“上报”（用于生成样本请求）
4. Burp → **Proxy → HTTP history** 中找到：
   - `POST /api/locations/report/`
5. 右键该请求 → **Send to Repeater**
6. 在 **Repeater** 中修改 JSON body：
   - `is_arrived` 改为 `true`
   - `lat/lng` 改成**明显远离终点**的坐标（如：`39.90923, 116.397428`）
   - `order_id` 保持为当前任务订单（若存在）
7. 点击 **Send**

### 5.3 预期结果（加固版）

常见结果之一（推荐写法）：

- 返回 **200**（位置记录允许写入）
- 返回体中 `is_arrived` 为 `false`（或明确表明未到达）
- 订单不会因这次篡改直接变 `delivered`

解释要点（写进报告）：

- **200 ≠ 承认到达**，200 只代表“位置点上报成功”
- **到达判定由服务端复核**，客户端把 `is_arrived=true` 当作“申请”，服务端会按规则降级/否决

---

## 6. 实验 3：越权访问（调度员跨区域）

### 6.1 目的

证明：区域调度员只能查看**本区域**车辆位置，不能看到其它区域（访问缺陷已修复）。

### 6.2 操作步骤（必须做对照）

#### 账号准备

使用初始化账号（示例）：

- `dispatcher1`：EC（华东）
- `dispatcher2`：SC（华南）
- `dispatcher3`：NC（华北）
- `dispatcher4`：SW（西南）
- `dispatcher5`：NW（西北）
- `dispatcher_all`：全区域（**不要用来做越权验证**）
- `admin`：管理员（**不要用来做越权验证**）

#### 对照步骤

1. **登录 dispatcher2（SC）**
2. Burp Repeater 请求：
   - `GET /api/locations/latest/`
3. 观察响应中的 `vehicle.plate_no` 前缀，应主要为：
   - `粤B...`（SC）
4. **退出登录**，再登录 **dispatcher3（NC）**
5. 再请求：
   - `GET /api/locations/latest/`
6. 响应中的 `plate_no` 前缀应主要为：
   - `京C...`（NC）

> 两张截图能直接证明：不同区域调度员只能看到自己区域的数据。

---

## 7. Burp 常用功能位置速查

- 抓流量：**Proxy → HTTP history**
- 拦截改包：**Proxy → Intercept**
- 重放/篡改请求：**Repeater**
- “发送到 Repeater”：右键请求 → **Send to Repeater** 或 `Ctrl + R`

---

## 8. 报告/论文需要的截图清单（建议最小集）

### 8.1 指令劫持（订单分配）

1. **Repeater 请求截图**：能看到你把 `vehicle_id` 改掉
2. **Response 截图**：`400/403` + `detail`（如“车辆区域与订单区域不一致”）

### 8.2 位置篡改（伪造到达）

3. **Repeater 请求截图**：`is_arrived=true` + 伪造 `lat/lng` +（如有）`order_id`
4. **Response 截图**：`200` + 返回 `is_arrived=false`（或到达无效的证据字段）

### 8.3 越权访问（跨区域）

5. `dispatcher2(SC)` 调用 `/api/locations/latest/` 的 Response（只出现 `粤B...`）
6. `dispatcher3(NC)` 调用 `/api/locations/latest/` 的 Response（只出现 `京C...`）

> 这 6 张图是最小闭环。若老师要求更严，可再加系统页面截图（订单状态/调度记录/实时位置列表）。

---

## 9. 常见问题排查（很重要）

### 9.1 Burp browser 访问 5179 失败（Failed to connect）

优先确认：

- 你访问的是 `http://127.0.0.1:5179/`
- 前端确实在跑（终端有 Vite 输出）

本项目已通过 `vite.config.ts` 固定 `host: 127.0.0.1`，避免只监听 IPv6（`::1`）导致 Burp 访问 `127.0.0.1` 连不上。

### 9.2 想用 7897（翻墙端口）当 Burp 端口失败

- 7897 往往被代理软件占用
- Burp 会提示 listener 无法绑定（端口被占用）

建议：

- Burp 保持 `127.0.0.1:8080`
- 或使用 **Burp browser**，不影响系统代理与翻墙设置

### 9.3 Send to Repeater “没反应”

Burp 不一定弹提示。请直接：

- 顶部切到 **Repeater** 看是否新增条目
- 或在请求上按 `Ctrl + R`

---

## 10. 写报告的结论模板（可直接复制）

### 10.1 指令劫持修复验证

> 通过 Burp Suite 在 `/api/dispatch/assign/` 中篡改 `vehicle_id`，尝试将订单分配给非本区域车辆。加固后服务端返回 `400/403` 并提示“车辆区域与订单区域不一致”，篡改分配失败，证明指令劫持漏洞修复有效。

### 10.2 位置篡改修复验证

> 通过 Burp Suite 篡改 `/api/locations/report/` 请求，将 `is_arrived` 置为 `true` 并伪造远离终点的坐标。系统仍返回 `200` 以保证位置上报可用性，但服务端复核后将到达标记降级为无效（返回 `is_arrived=false` 或不触发到达），订单状态不被非法修改，证明位置篡改风险已得到控制。

### 10.3 越权访问修复验证

> 使用不同区域调度员账户分别调用 `/api/locations/latest/`，响应仅返回本区域车辆位置数据（例如 SC 仅出现 `粤B`，NC 仅出现 `京C`），未出现跨区域数据，证明区域访问隔离生效，越权访问缺陷修复有效。

