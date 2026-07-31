# 彭豪桢 · 升学宴电子邀请函

国风 H5 六页滑动邀请函 + RSVP 轻量后端。前后端同域部署，一条链接即可在不同网络访问。

**当前分享链接见 [`分享链接.md`](./分享链接.md)**（邀请函 + 后台管理，含分享卡片图）。

## 结构

- `frontend/` — Vue3 + Swiper 移动端 H5
- `backend/` — FastAPI + SQLite；生产模式同时托管 `frontend/dist`

## 本地开发

```bash
# 终端 1
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8787 --reload

# 终端 2
cd frontend
npm install
npm run dev
```

开发预览：http://localhost:5174

## 对外分享（推荐）

同一台电脑保持开机联网时，用 **Cloudflare 临时隧道** 得到公网 HTTPS 链接：

```powershell
# 1) 构建并启动同域服务（0.0.0.0:8787）
cd frontend
npm run build
cd ../backend
python -m uvicorn main:app --host 0.0.0.0 --port 8787

# 2) 另开终端，开公网隧道
& "C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://127.0.0.1:8787
```

终端会打印类似：

`https://xxxx.trycloudflare.com`

把该链接发给亲友即可（手机 4G / 其他 Wi‑Fi 都能开）。

- 邀请函：`https://xxxx.trycloudflare.com/`
- 管理后台：`https://xxxx.trycloudflare.com/admin.html?token=peng2026`（可新增 / 删除回复）

> 注意：临时隧道依赖本机开机联网；关机后链接失效。长期「随时可开」请用下方 Docker / 云主机部署。

也可一键：`powershell -File scripts/start-public.ps1`（脚本内为 localtunnel；国内网络更建议手动用 cloudflared）。

### 同一 Wi‑Fi 局域网

服务绑定 `0.0.0.0` 后，同网段设备可访问：

`http://<你的局域网IP>:8787`

## 正式长期部署

临时隧道在本机关闭或重启后会失效。宴前建议放到有公网域名的服务器（任意云主机即可）：

1. `cd frontend && npm run build`
2. 服务器上运行：`uvicorn main:app --host 0.0.0.0 --port 8787`
3. Nginx / Caddy 反代到 8787，并配置 HTTPS
4. 微信内分享卡片（自定义标题图）需备案域名 + JSSDK（可选）

环境变量：`INVITE_ADMIN_TOKEN`（默认 `peng2026`）

## 管理统计

- 统计：`GET /api/rsvp/stats?token=peng2026`
- 列表：`GET /api/rsvp/list?token=peng2026`

## 页面结构

1. 封面 — 剧场节目单
2. 正文 — 邀请语
3. 成就 — 北舞全国第一
4. 家长 — 敬邀
5. 舞照 — 舞影流光
6. 赴宴 — 时间地点 + RSVP + 导航
