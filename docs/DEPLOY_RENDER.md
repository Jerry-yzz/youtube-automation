# 部署到 Render.com

## 一键部署

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/yourusername/youtube-automation)

## 手动部署步骤

### 1. 注册 Render 账号

访问 https://render.com 用 GitHub 账号登录

### 2. 创建 Blueprint

1. 点击 "New +" → "Blueprint"
2. 连接你的 GitHub 仓库
3. 选择 `youtube-automation` 项目
4. 点击 "Apply"

Render 会自动读取 `render.yaml` 配置并部署

### 3. 等待部署完成

大约需要 3-5 分钟：
- 安装 FFmpeg
- 安装 Python 依赖
- 启动服务

### 4. 访问你的应用

部署完成后，你会得到一个永久 URL：
```
https://youtube-automation-xxxx.onrender.com
```

### 5. 配置环境变量（可选）

在 Render Dashboard → Environment 中添加：

| 变量名 | 说明 |
|--------|------|
| `PYTHON_VERSION` | 3.11.0 |
| `FLASK_ENV` | production |

## 注意事项

### 免费版限制
- 15 分钟无请求会休眠
- 首次访问可能需要等待唤醒（30秒左右）
- 每月 100 GB 带宽

### 文件存储
- Render 的磁盘是临时的
- 下载的视频和成品需要及时下载到本地
- 或使用外部存储（如 AWS S3）

### 持久化队列
- 队列状态保存在 `config/queue.json`
- 服务重启后会丢失
- 生产环境建议使用 Redis + PostgreSQL

## 自定义域名

1. 在 Render Dashboard 选择你的服务
2. 点击 "Settings" → "Custom Domains"
3. 添加你的域名
4. 按提示配置 DNS

## 监控日志

```bash
# 查看实时日志
render logs --tail
```

## 更新部署

每次推送到 GitHub 会自动触发重新部署：

```bash
git add .
git commit -m "Update features"
git push origin main
```

Render 会自动重新构建和部署。