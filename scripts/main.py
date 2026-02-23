#!/usr/bin/env python3
"""
YouTube 自动化二创 - 主控制器
免费方案 MVP 版
"""

import json
import sys
from pathlib import Path

# 导入各模块
from monitor import YouTubeMonitor
from transcribe import Transcriber
from rewrite import ScriptRewriter
from tts import TTSGenerator
from edit import VideoEditor


class YouTubeAutomation:
    """YouTube 自动化主控制器"""
    
    def __init__(self):
        self.monitor = YouTubeMonitor()
        self.transcriber = None  # 延迟加载（模型较大）
        self.rewriter = ScriptRewriter()
        self.tts = TTSGenerator()
        self.editor = VideoEditor()
        
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    def process_single_video(self, video_info: dict) -> Path:
        """
        处理单个视频的完整流程
        """
        video_id = video_info["id"]
        channel_name = video_info["channel_name"]
        
        print(f"\n{'='*60}")
        print(f"🎬 开始处理: {video_info['title'][:50]}")
        print(f"{'='*60}")
        
        # Step 1: 转录 (如果还没有)
        download_path = Path(video_info["download_path"])
        transcript_file = download_path / f"{video_id}_transcript.json"
        
        if not transcript_file.exists():
            print("\n[1/5] 语音转录...")
            if not self.transcriber:
                self.transcriber = Transcriber(model_size="base")
            
            video_info = self.transcriber.transcribe_video(video_info)
        else:
            print("\n[1/5] 加载已有转录...")
            with open(transcript_file, 'r', encoding='utf-8') as f:
                video_info["transcript"] = json.load(f)
        
        # Step 2: 重写脚本
        print("\n[2/5] AI重写脚本...")
        script = self.rewriter.rewrite_for_video(
            video_info["transcript"],
            video_info
        )
        
        script_dir = download_path / "script"
        self.rewriter.save_script(script, script_dir)
        
        # Step 3: 生成配音
        print("\n[3/5] TTS配音...")
        audio_info = self.tts.generate_from_script(script, download_path)
        
        # Step 4: 视频剪辑
        print("\n[4/5] 视频剪辑...")
        video_file = download_path / video_info["video_file"]
        
        final_output = self.output_dir / f"{channel_name}_{video_id}_final.mp4"
        
        self.editor.create_video(
            video_file,
            audio_info,
            video_info,
            final_output
        )
        
        # Step 5: 生成短视频版（可选）
        print("\n[5/5] 生成短视频版...")
        short_output = self.output_dir / f"{channel_name}_{video_id}_short.mp4"
        
        try:
            self.editor.create_short_version(
                video_file,
                script["key_moments"],
                short_output,
                max_duration=60
            )
        except Exception as e:
            print(f"   短视频生成失败: {e}")
            short_output = None
        
        # 保存处理信息
        result = {
            "video_id": video_id,
            "title": video_info["title"],
            "channel": channel_name,
            "final_video": str(final_output),
            "short_video": str(short_output) if short_output else None,
            "script_file": str(script_dir / "script_cn.txt"),
            "duration": audio_info["duration"],
            "word_count": script["word_count"]
        }
        
        result_file = self.output_dir / f"{video_id}_result.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n{'='*60}")
        print(f"✅ 处理完成!")
        print(f"   完整版: {final_output}")
        if short_output:
            print(f"   短视频: {short_output}")
        print(f"{'='*60}")
        
        return final_output
    
    def run(self):
        """
        运行完整流程
        """
        print("🚀 YouTube 自动化二创系统启动 (免费版 MVP)")
        print("="*60)
        
        # Step 1: 监控下载
        print("\n📥 Step 1: 监控并下载新视频...")
        new_videos = self.monitor.check_and_download()
        
        if not new_videos:
            print("\n⚠️ 没有发现新视频")
            return
        
        print(f"\n发现 {len(new_videos)} 个新视频")
        
        # Step 2-5: 处理每个视频
        results = []
        for video_info in new_videos:
            try:
                output = self.process_single_video(video_info)
                results.append(output)
            except Exception as e:
                print(f"\n❌ 处理视频失败: {e}")
                import traceback
                traceback.print_exc()
        
        # 总结
        print(f"\n{'='*60}")
        print(f"📊 本次处理完成: {len(results)}/{len(new_videos)} 个视频")
        print(f"{'='*60}")
        
        for r in results:
            print(f"  ✅ {r}")
        
        return results


def main():
    """主入口"""
    automation = YouTubeAutomation()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--process":
        # 处理已下载的视频
        if len(sys.argv) < 3:
            print("用法: python main.py --process <视频信息JSON路径>")
            sys.exit(1)
        
        with open(sys.argv[2], 'r', encoding='utf-8') as f:
            video_info = json.load(f)
        
        automation.process_single_video(video_info)
    else:
        # 完整流程
        automation.run()


if __name__ == "__main__":
    main()