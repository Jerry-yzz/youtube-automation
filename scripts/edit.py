#!/usr/bin/env python3
"""
视频剪辑模块 - 简化版，使用 FFmpeg 直接处理
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, List


class VideoEditor:
    """视频编辑器 (FFmpeg 简化版)"""
    
    def __init__(self, output_resolution: tuple = (1080, 1920), fps: int = 30):
        self.resolution = output_resolution
        self.fps = fps
    
    def create_video(self, video_path: Path, audio_info: Dict, 
                     video_info: Dict, output_path: Path) -> Path:
        """
        创建成品视频 - 使用 FFmpeg 直接合并
        简化版：原视频画面 + AI配音
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(exist_ok=True, parents=True)
        
        video_path = Path(video_path)
        audio_path = Path(audio_info["audio_file"])
        
        print(f"   视频: {video_path}")
        print(f"   音频: {audio_path}")
        print(f"   输出: {output_path}")
        
        # 获取音频时长
        audio_duration = audio_info["duration"]
        
        # 使用 FFmpeg 合并
        # - 裁剪视频到音频长度
        # - 缩放并填充到目标分辨率
        # - 添加简单的片头文字
        
        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-i", str(audio_path),
            "-t", str(audio_duration),  # 裁剪到音频长度
            "-vf", f"scale={self.resolution[0]}:{self.resolution[1]}:force_original_aspect_ratio=decrease,pad={self.resolution[0]}:{self.resolution[1]}:(ow-iw)/2:(oh-ih)/2:black",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "23",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(output_path)
        ]
        
        print("   运行 FFmpeg...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"   FFmpeg 错误: {result.stderr}")
            raise RuntimeError("视频生成失败")
        
        # 获取文件大小
        file_size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"   文件大小: {file_size_mb:.1f} MB")
        
        return output_path
    
    def create_short_version(self, video_path: Path, key_moments: List[Dict],
                            output_path: Path, max_duration: int = 60):
        """创建短视频版本 - 从关键片段剪辑"""
        print(f"   创建短视频: {max_duration}秒")
        
        # 简化：取前 max_duration 秒
        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-t", str(max_duration),
            "-vf", f"scale={self.resolution[0]}:{self.resolution[1]}:force_original_aspect_ratio=decrease,pad={self.resolution[0]}:{self.resolution[1]}:(ow-iw)/2:(oh-ih)/2:black",
            "-c:v", "libx264",
            "-c:a", "aac",
            str(output_path)
        ]
        
        subprocess.run(cmd, capture_output=True, check=True)
        return output_path


def main():
    """测试"""
    import sys
    if len(sys.argv) < 3:
        print("用法: python edit.py <视频> <音频>")
        return
    
    editor = VideoEditor()
    result = editor.create_video(
        Path(sys.argv[1]),
        {"audio_file": sys.argv[2], "duration": 60},
        {"title": "test"},
        Path("output/test.mp4")
    )
    print(f"输出: {result}")


if __name__ == "__main__":
    main()