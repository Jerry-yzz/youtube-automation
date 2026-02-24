# 批量处理使用指南

## 🚀 快速开始

### 1. 查看队列状态

```bash
cd ~/.openclaw/workspace/youtube-automation
source venv/bin/activate

python scripts/batch.py status
```

### 2. 批量下载并处理

```bash
# 批量模式（默认处理3个视频）
python scripts/main.py --batch

# 处理5个视频
python scripts/main.py --batch --max 5

# 只处理指定频道
python scripts/main.py --batch --channel "Tom Scott" --max 2
```

### 3. 管理队列

```bash
# 重试失败的任务
python scripts/batch.py retry

# 清理已完成的任务
python scripts/batch.py clear

# 添加测试任务（演示用）
python scripts/batch.py demo
```

## 📊 工作流程

```
1. 监控所有频道 → 发现新视频
2. 批量下载视频 → 存入 downloads/
3. 添加到队列 → 保存到 config/queue.json
4. 并发处理 → 最多2个同时处理
5. 输出成品 → 保存到 output/
```

## ⚙️ 配置并发数

编辑 `scripts/batch.py`:

```python
processor = BatchProcessor(max_workers=3)  # 改为3个并发
```

**注意**: 
- 并发太多会占用大量 CPU/内存
- Whisper 转录很耗资源，建议 max_workers=2

## 📁 队列文件

队列状态保存在 `config/queue.json`:

```json
[
  {
    "video_id": "xxxxx",
    "title": "视频标题",
    "channel_name": "频道名",
    "status": "completed",  // pending/completed/failed
    "progress": 100,
    "output_file": "output/xxxxx_final.mp4"
  }
]
```

## 🎯 使用场景

### 场景1: 每天自动处理新视频

```bash
# 添加到 crontab，每天运行一次
0 9 * * * cd ~/youtube-automation && source venv/bin/activate && python scripts/main.py --batch --max 3
```

### 场景2: 手动批量处理

```bash
# 周末集中处理一周的视频
python scripts/main.py --batch --max 10
```

### 场景3: 只处理特定频道

```bash
# 只处理科技类频道
python scripts/main.py --batch --channel "Linus Tech Tips" --max 2
```

## 🔍 查看处理进度

处理过程中会实时显示:

```
🚀 启动批量处理 (最大并发: 2)
   队列中有 3 个待处理任务

============================================================
🎬 开始处理: Why the government drops flies...
============================================================
[1/4] 语音转录...
   转录完成: 69 段文字

[2/4] AI重写脚本...
   脚本字数: 1057 字

[3/4] TTS配音...
   配音时长: 82.3 秒

[4/4] 视频剪辑...
   文件大小: 9.9 MB
✅ 完成: Why the government drops flies...

============================================================
📊 处理完成统计
============================================================
  总计: 3
  ✅ 成功: 3
  ❌ 失败: 0
  ⏳ 待处理: 0
```