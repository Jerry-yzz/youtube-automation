# Web 管理界面使用指南

基于 Flask 的轻量级 Web 面板，用于可视化监控和管理 YouTube 自动化任务。

## 🚀 快速启动

```bash
cd youtube-automation
source venv/bin/activate

# 方式 1: 使用启动脚本
./start-web.sh

# 方式 2: 直接启动（可指定端口）
python scripts/web.py --port 5000

# 方式 3: 局域网访问（其他设备可访问）
python scripts/web.py --host 0.0.0.0 --port 5000
```

打开浏览器访问: http://127.0.0.1:5000

## 📊 功能介绍

### 1. 统计面板

首页顶部显示实时统计：
- **总任务数**: 队列中的全部任务
- **已完成**: 成功处理的视频
- **待处理**: 等待处理的任务
- **失败**: 处理失败的任务
- **处理器状态**: 运行中 / 空闲

### 2. 快捷操作

| 按钮 | 功能 |
|------|------|
| 🔄 刷新状态 | 手动刷新统计数据 |
| ▶️ 开始处理 | 启动批量处理队列 |
| 🔄 重试失败 | 重置失败任务为待处理 |
| 🧹 清理已完成 | 删除已完成的任务记录 |

### 3. 任务队列

可视化展示所有任务：
- **状态指示**: 不同颜色圆点表示不同状态
  - ⚪ 灰色: 待处理
  - 🔵 蓝色: 下载中
  - 🟣 紫色: 转录中
  - 🟠 橙色: 重写中
  - 🟢 青色: 配音中
  - 🔴 红色: 剪辑中
  - 🟢 绿色: 已完成
  - 🔴 深红: 失败

- **进度条**: 显示当前处理进度
- **实时更新**: 自动每3秒刷新

### 4. 实时日志

显示处理过程的实时输出：
- 任务开始/完成时间
- 处理步骤信息
- 错误提示

## 🔄 工作流程

1. **添加任务**: 通过命令行 `batch.py` 或监控自动添加
2. **查看队列**: 在 Web 界面查看待处理任务
3. **开始处理**: 点击"开始处理"按钮
4. **监控进度**: 实时查看处理状态和进度
5. **下载成品**: 处理完成后在 `output/` 目录查看

## 🛠️ API 接口

Web 界面提供以下 REST API：

### 获取状态
```bash
GET /api/status

# 返回示例
{
  "total": 5,
  "completed": 2,
  "pending": 1,
  "failed": 0,
  "running": true,
  "tasks": [...]
}
```

### 开始处理
```bash
POST /api/start

# 返回示例
{
  "success": true,
  "message": "批量处理已启动"
}
```

### 重试失败任务
```bash
POST /api/retry

# 返回示例
{
  "success": true,
  "count": 2
}
```

### 清理已完成
```bash
POST /api/clear

# 返回示例
{
  "success": true
}
```

### 添加任务
```bash
POST /api/add
Content-Type: application/json

{
  "video_id": "xxxxx",
  "title": "视频标题",
  "channel_name": "频道名"
}
```

## 📱 移动端支持

Web 界面采用响应式设计，支持手机浏览器访问：

```bash
# 启动时绑定所有网络接口
python scripts/web.py --host 0.0.0.0

# 然后手机浏览器访问
# http://你的电脑IP:5000
```

## 🔒 安全提示

- 默认只监听本地 (127.0.0.1)，外网无法访问
- 如需外网访问，建议：
  1. 使用 Nginx 反向代理
  2. 添加身份验证
  3. 使用 HTTPS

## 🐛 故障排除

### 端口被占用

```bash
# 使用其他端口
python scripts/web.py --port 8080
```

### 无法访问

```bash
# 检查防火墙
# 确保端口开放
sudo ufw allow 5000
```

### 样式加载异常

刷新页面或清除浏览器缓存

## 🎨 自定义主题

编辑 `scripts/web.py` 中的 `HTML_TEMPLATE` 变量：

```python
# 修改颜色方案
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

# 修改刷新频率
setInterval(refreshStats, 10000);  // 默认10秒
```

## 🔮 未来功能

- [ ] 文件管理器 (在线预览/下载视频)
- [ ] 配置编辑器 (在线修改频道配置)
- [ ] 历史记录 (查看已完成任务详情)
- [ ] 通知推送 (邮件/Webhook)
- [ ] 用户认证 (多用户支持)