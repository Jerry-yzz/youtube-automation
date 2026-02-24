# YouTube 自动化二创系统

基于 AI 的 YouTube 视频搬运 + 二次创作自动化流水线。

## 🎯 功能特性

- ✅ **自动监控**: 检测目标频道新视频
- ✅ **智能下载**: 自动下载视频和字幕
- ✅ **语音转录**: Whisper 本地语音识别
- ✅ **AI 翻译**: 英文转中文（规则基础版）
- ✅ **脚本重写**: 生成适合解说的中文脚本
- ✅ **AI 配音**: Edge-TTS 免费语音合成
- ✅ **自动剪辑**: FFmpeg + MoviePy 视频合成
- ✅ **多版本输出**: 完整版 + 短视频版
- ✅ **批量处理**: 队列管理 + 并发处理
- ✅ **Web 管理**: 可视化监控面板

## 🚀 快速开始

### 方式 1: Web 管理界面（推荐）

```bash
cd youtube-automation
source venv/bin/activate

# 启动 Web 界面
./start-web.sh
# 或: python scripts/web.py

# 打开浏览器访问
open http://127.0.0.1:5000
```

Web 界面功能：
- 📊 实时统计面板
- 📋 可视化任务队列
- ⚡ 一键开始/重试/清理
- 📝 实时日志查看

### 方式 2: 命令行模式

### 1. 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或: venv\Scripts\activate  # Windows

# 安装 Python 依赖
pip install -r requirements.txt

# 安装 FFmpeg（系统依赖）
# macOS: brew install ffmpeg
# Ubuntu: sudo apt install ffmpeg
# Windows: 下载并添加到 PATH
```

### 2. 配置监控频道

编辑 `config/channels.json`:

```json
{
  "channels": [
    {
      "id": "UCxxxxxxx",
      "name": "频道名称",
      "category": "tech",
      "language": "en",
      "style": "解说类",
      "priority": "high"
    }
  ]
}
```

获取频道 ID:
1. 打开 YouTube 频道页面
2. 查看页面源代码，搜索 `"channelId"`
3. 或访问: https://www.youtube.com/频道名称，查看 URL 重定向

### 3. 运行

```bash
cd scripts

# 完整流程（监控→下载→处理）
python main.py

# 只监控和下载
python monitor.py

# 处理已下载的视频
python main.py --process ../downloads/频道名/video_info.json
```

## 📁 项目结构

```
youtube-automation/
├── config/
│   ├── channels.json          # 监控频道配置
│   ├── queue.json            # 任务队列
│   └── state.json            # 运行状态
├── downloads/                 # 下载的视频
├── output/                    # 成品视频
├── scripts/                   # 核心脚本
│   ├── monitor.py            # 监控下载
│   ├── batch.py              # 批量处理
│   ├── web.py                # Web管理界面
│   └── ...
├── docs/                      # 文档
│   ├── BATCH_GUIDE.md        # 批量处理指南
│   └── WEB_GUIDE.md          # Web界面指南
├── start-web.sh              # 启动Web界面
└── requirements.txt
```

## ⚙️ 配置说明

### 下载设置

在 `config/channels.json` 中:

```json
{
  "settings": {
    "check_interval_minutes": 60,      // 检查间隔
    "max_video_duration_minutes": 15,  // 最大视频时长
    "download_quality": "1080p",       // 下载画质
    "max_daily_videos": 3              // 每日最大下载数
  }
}
```

### TTS 配音设置

```python
# scripts/tts.py
TTSGenerator(
    voice="zh-CN-XiaoxiaoNeural",  // 语音选择
    rate="+10%"                     // 语速 (+10% = 快10%)
)
```

可用语音列表:
- `zh-CN-XiaoxiaoNeural` - 晓晓 (女声，标准)
- `zh-CN-YunjianNeural` - 云健 (男声，标准)
- `zh-CN-YunxiNeural` - 云希 (男声，年轻)

## 🎬 输出格式

### 完整版
- 分辨率: 1080x1920 (竖屏)
- 帧率: 30fps
- 包含: 原视频 + AI配音 + 片头片尾字幕
- 时长: 与配音长度一致

### 短视频版
- 分辨率: 1080x1920 (竖屏)
- 时长: ≤60秒
- 内容: 从关键片段剪辑的精华版

## ⚠️ 重要提示

### 版权合规

1. **仅用于学习研究**
2. **优先选择 CC 授权视频**
3. **进行实质性二创**:
   - 重写解说词 (>60% 原创内容)
   - 添加个人观点和分析
   - 使用 <40% 原视频画面
4. **注明来源**:
   - 片头标注"基于 XX 创作"
   - 保留原视频信息

### 技术限制

- **翻译质量**: 免费版使用简单规则翻译，建议升级 API 方案获得更好效果
- **处理速度**: 依赖本地硬件，GPU 可加速
- **稳定性**: MVP 版，可能存在 edge cases

## 🔧 进阶配置

### 升级 AI 翻译

修改 `scripts/rewrite.py`，接入 Claude API:

```python
import anthropic

class APITranslator:
    def __init__(self, api_key):
        self.client = anthropic.Anthropic(api_key=api_key)
    
    def translate(self, text):
        # 调用 Claude API
        ...
```

### 添加新平台

修改 `scripts/edit.py`，支持横屏输出:

```python
editor = VideoEditor(output_resolution=(1920, 1080))  # B站横屏
```

## 📊 性能参考

**测试环境**: MacBook Pro M1, 16GB RAM

| 步骤 | 10分钟视频 | 资源占用 |
|------|-----------|----------|
| 下载 | 30-60s | 网络带宽 |
| 转录 (Whisper base) | 2-3min | CPU 80% |
| 翻译 + 重写 | 5s | CPU 10% |
| TTS 配音 | 30s | CPU 20% |
| 视频剪辑 | 3-5min | CPU 100% |
| **总计** | **6-10min** | - |

## 🛠️ 故障排除

### 下载失败

```bash
# 更新 yt-dlp
pip install -U yt-dlp

# 检查网络
yt-dlp --list-extractors
```

### Whisper 模型下载慢

```bash
# 手动下载模型到缓存目录
# ~/.cache/whisper/
```

### FFmpeg 未找到

```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt update && sudo apt install ffmpeg

# 验证
ffmpeg -version
```

## 📝 开发计划

**已完成:**
- [x] 单视频处理流程
- [x] 批量处理 + 队列管理
- [x] Web 管理界面 (可视化监控)

**待完成:**
- [ ] 自动发布到 B站/抖音
- [ ] AI 高质量翻译 (Claude API)
- [ ] GPU 加速 (CUDA/MPS)
- [ ] 智能关键片段提取

## 📄 许可证

MIT License - 仅供学习研究使用

**免责声明**: 本项目仅供技术学习，请勿用于侵犯版权。使用者需自行承担法律责任。