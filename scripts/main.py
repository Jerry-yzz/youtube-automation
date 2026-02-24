#!/usr/bin/env python3
"""
YouTube 自动化二创 - 主控制器 (支持批量处理)
"""

import json
import sys
from pathlib import Path
from typing import List, Dict

# 导入各模块
from monitor import YouTubeMonitor
from batch import BatchProcessor


def process_single_video(video_info: dict) -> Path:
    """
    处理单个视频的完整流程（兼容旧版）
    """
    from transcribe import Transcriber
    from rewrite import ScriptRewriter
    from tts import TTSGenerator
    from edit import VideoEditor
    
    video_id = video_info["id"]
    channel_name = video_info["channel_name"]
    
    print(f"\n{'='*60}")
    print(f"🎬 开始处理: {video_info['title'][:50]}")
    print(f"{'='*60}")
    
    # Step 1: 转录
    print("\n[1/4] 语音转录...")
    transcriber = Transcriber(model_size='base')
    video_info = transcriber.transcribe_video(video_info)
    print(f"   转录完成: {len(video_info['transcript']['segments'])} 段文字")
    
    # 保存
    with open(Path(video_info['download_path']) / 'video_info.json', 'w') as f:
        json.dump(video_info, f, indent=2)
    
    # Step 2: 重写脚本
    print("\n[2/4] AI重写脚本...")
    rewriter = ScriptRewriter()
    script = rewriter.rewrite_for_video(video_info['transcript'], video_info)
    script_dir = Path(video_info['download_path']) / 'script'
    rewriter.save_script(script, script_dir)
    print(f"   脚本字数: {script['word_count']} 字")
    
    # Step 3: TTS配音
    print("\n[3/4] TTS配音...")
    tts = TTSGenerator()
    audio_info = tts.generate_from_script(script, Path(video_info['download_path']))
    print(f"   配音时长: {audio_info['duration']:.1f} 秒")
    
    # Step 4: 视频剪辑
    print("\n[4/4] 视频剪辑...")
    editor = VideoEditor()
    video_file = Path(video_info['download_path']) / video_info['video_file']
    output_path = Path(f"output/{channel_name}_{video_id}_final.mp4")
    output_path.parent.mkdir(exist_ok=True)
    
    final_video = editor.create_video(video_file, audio_info, video_info, output_path)
    
    print()
    print('='*60)
    print('✅ 处理完成!')
    print(f'成品: {final_video}')
    print('='*60)
    
    return final_video


def batch_download_and_process(channel_name: str = None, max_videos: int = 3):
    """
    批量下载并处理视频
    """
    monitor = YouTubeMonitor()
    processor = BatchProcessor()
    
    print(f"🚀 批量处理模式")
    print(f"   最大视频数: {max_videos}")
    print()
    
    # 获取所有频道的视频
    all_new_videos = []
    
    for channel in monitor.channels:
        if channel_name and channel['name'] != channel_name:
            continue
        
        print(f"🔍 检查频道: {channel['name']}")
        videos = monitor.get_channel_videos(channel['id'])
        
        for video in videos[:5]:  # 每个频道最多取前5个
            # 检查是否已处理过
            if not any(t.video_id == video['id'] for t in processor.queue):
                video_info = {
                    **video,
                    'channel_name': channel['name'],
                    'channel_category': channel['category']
                }
                all_new_videos.append(video_info)
    
    if not all_new_videos:
        print("\n⚠️ 没有发现新视频")
        return
    
    # 限制数量
    all_new_videos = all_new_videos[:max_videos]
    
    print(f"\n📥 发现 {len(all_new_videos)} 个新视频")
    print()
    
    # 先下载所有视频
    print("="*60)
    print("📥 阶段 1: 下载视频")
    print("="*60)
    
    downloaded_videos = []
    for video_info in all_new_videos:
        print(f"\n下载: {video_info['title'][:50]}...")
        download_path = monitor.download_video(video_info['id'], video_info['channel_name'])
        
        if download_path:
            video_info['download_path'] = str(download_path)
            video_info['video_file'] = f"{video_info['id']}.mp4"
            
            # 保存视频信息
            with open(download_path / 'video_info.json', 'w') as f:
                json.dump(video_info, f, indent=2)
            
            downloaded_videos.append(video_info)
            print(f"✅ 下载成功")
        else:
            print(f"❌ 下载失败")
    
    print(f"\n📊 下载完成: {len(downloaded_videos)}/{len(all_new_videos)}")
    
    # 添加到批量处理队列
    print("\n" + "="*60)
    print("🔄 阶段 2: 添加到处理队列")
    print("="*60)
    
    for video_info in downloaded_videos:
        processor.add_task(video_info)
    
    # 启动批量处理
    print("\n" + "="*60)
    print("🎬 阶段 3: 批量处理")
    print("="*60)
    
    processor.start()
    
    return processor.get_status()


def main():
    """主入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='YouTube 自动化二创')
    parser.add_argument('--process', metavar='PATH', help='处理单个视频')
    parser.add_argument('--batch', action='store_true', help='批量模式')
    parser.add_argument('--channel', help='指定频道（批量模式）')
    parser.add_argument('--max', type=int, default=3, help='最大视频数（默认3）')
    parser.add_argument('--status', action='store_true', help='查看队列状态')
    
    args = parser.parse_args()
    
    if args.status:
        processor = BatchProcessor()
        status = processor.get_status()
        print("\n📊 队列状态")
        print(f"  总计: {status['total']}")
        for key, val in status.items():
            if key not in ['total', 'running'] and val > 0:
                print(f"  {key}: {val}")
    
    elif args.batch:
        # 批量模式
        batch_download_and_process(args.channel, args.max)
    
    elif args.process:
        # 单视频模式
        with open(args.process, 'r', encoding='utf-8') as f:
            video_info = json.load(f)
        process_single_video(video_info)
    
    else:
        # 默认：监控并处理单个（兼容旧版）
        print("🚀 YouTube 自动化二创系统")
        print("="*60)
        print()
        print("用法:")
        print("  python main.py                    # 单视频模式")
        print("  python main.py --batch            # 批量模式")
        print("  python main.py --batch --max 5    # 批量处理5个视频")
        print("  python main.py --status           # 查看队列状态")
        print()
        
        # 运行单视频模式
        monitor = YouTubeMonitor()
        new_videos = monitor.check_and_download()
        
        if new_videos:
            for video_info in new_videos:
                try:
                    process_single_video(video_info)
                except Exception as e:
                    print(f"\n❌ 处理失败: {e}")
                    import traceback
                    traceback.print_exc()


if __name__ == "__main__":
    main()