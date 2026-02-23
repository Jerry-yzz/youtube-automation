#!/usr/bin/env python3
"""
视频剪辑模块 - 使用 FFmpeg + MoviePy
功能：合成原视频片段 + AI配音 + 字幕
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, List

from moviepy.editor import (
    VideoFileClip, AudioFileClip, CompositeVideoClip,
    TextClip, concatenate_videoclips
)
from pydub import AudioSegment


class VideoEditor:
    """视频编辑器"""
    
    def __init__(self, output_resolution: tuple = (1080, 1920), fps: int = 30):
        """
        output_resolution: (宽, 高) - 默认竖屏 1080x1920
        fps: 帧率
        """
        self.resolution = output_resolution
        self.fps = fps
        print(f"🎬 视频编辑器初始化: {output_resolution[0]}x{output_resolution[1]}@{fps}fps")
    
    def create_video(self, 
                     video_path: Path,
                     audio_info: Dict,
                     script_data: Dict,
                     output_path: Path) -> Path:
        """
        创建成品视频
        简化版：使用原视频画面 + AI配音 + 字幕
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(exist_ok=True, parents=True)
        
        print(f"\n🎬 开始剪辑视频...")
        
        # 加载素材
        print("   加载视频...")
        video = VideoFileClip(str(video_path))
        
        print("   加载音频...")
        audio = AudioFileClip(audio_info["audio_file"])
        
        # 调整视频长度匹配音频
        video_duration = video.duration
        audio_duration = audio_info["duration"]
        
        print(f"   原视频时长: {video_duration:.1f}s")
        print(f"   配音时长: {audio_duration:.1f}s")
        
        # 如果视频太长，裁剪或加速
        if video_duration > audio_duration:
            # 简单方案：取前 audio_duration 秒
            video = video.subclip(0, audio_duration)
            print(f"   裁剪视频至 {audio_duration:.1f}s")
        elif video_duration < audio_duration:
            # 视频太短：循环或延长最后一帧
            # 简化：直接取最短时长
            target_duration = video_duration
            audio = audio.subclip(0, target_duration)
            print(f"   音频过长，裁剪至 {target_duration:.1f}s")
        
        # 设置音频
        video = video.set_audio(audio)
        
        # 调整分辨率（保持比例，填充黑边或裁剪）
        video = self._resize_video(video)
        
        # 添加字幕（简化版：片头片尾字幕）
        video = self._add_simple_subtitles(video, script_data)
        
        # 导出
        print(f"   导出视频...")
        video.write_videofile(
            str(output_path),
            fps=self.fps,
            codec='libx264',
            audio_codec='aac',
            threads=4,
            preset='medium',
            logger=None  # 减少输出
        )
        
        video.close()
        audio.close()
        
        print(f"✅ 视频导出完成: {output_path}")
        
        # 获取文件大小
        file_size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"   文件大小: {file_size_mb:.1f} MB")
        
        return output_path
    
    def _resize_video(self, video):
        """调整视频分辨率"""
        target_w, target_h = self.resolution
        
        # 计算缩放比例
        video_w, video_h = video.size
        
        # 保持比例缩放
        scale_w = target_w / video_w
        scale_h = target_h / video_h
        scale = min(scale_w, scale_h)
        
        new_w = int(video_w * scale)
        new_h = int(video_h * scale)
        
        # 缩放视频
        video = video.resize((new_w, new_h))
        
        # 如果需要，添加黑边（居中）
        if new_w < target_w or new_h < target_h:
            x_center = (target_w - new_w) // 2
            y_center = (target_h - new_h) // 2
            video = video.margin(
                left=x_center,
                right=target_w - new_w - x_center,
                top=y_center,
                bottom=target_h - new_h - y_center,
                color=(0, 0, 0)
            )
        
        return video
    
    def _add_simple_subtitles(self, video, script_data):
        """添加简单字幕（片头片尾）"""
        duration = video.duration
        
        # 片头字幕（前3秒）
        title = script_data.get("title", "AI解说")
        intro_text = f"AI解说版\n原标题: {title[:30]}"
        
        intro_clip = TextClip(
            intro_text,
            fontsize=40,
            color='white',
            font='Arial-Bold',
            size=self.resolution,
            method='caption',
            align='center',
            bg_color='rgba(0,0,0,0.7)'
        ).set_duration(3).set_start(0)
        
        # 片尾字幕（最后3秒）
        outro_text = "字幕由AI生成\n仅供学习参考"
        
        outro_clip = TextClip(
            outro_text,
            fontsize=30,
            color='white',
            font='Arial',
            size=self.resolution,
            method='caption',
            align='center',
            bg_color='rgba(0,0,0,0.7)'
        ).set_duration(3).set_start(duration - 3)
        
        # 合成
        final = CompositeVideoClip([video, intro_clip, outro_clip])
        
        return final
    
    def create_short_version(self, video_path: Path, key_moments: List[Dict], 
                            output_path: Path, max_duration: int = 60):
        """
        创建短视频版本（抖音/B站竖屏）
        从关键片段中剪辑精华
        """
        print(f"\n🎬 创建短视频版本...")
        
        video = VideoFileClip(str(video_path))
        clips = []
        current_duration = 0
        
        for moment in key_moments:
            if current_duration >= max_duration:
                break
            
            start = moment["start"]
            end = min(moment["end"], start + 15)  # 每个片段最多15秒
            
            clip = video.subclip(start, end)
            clips.append(clip)
            
            current_duration += (end - start)
        
        if clips:
            final = concatenate_videoclips(clips)
            final = self._resize_video(final)
            
            final.write_videofile(
                str(output_path),
                fps=self.fps,
                codec='libx264',
                audio_codec='aac',
                threads=4
            )
            
            final.close()
            print(f"✅ 短视频已生成: {output_path} ({current_duration:.1f}s)")
        
        video.close()
        return output_path


def simple_edit_ffmpeg(video_path: str, audio_path: str, output_path: str):
    """
    使用 FFmpeg 直接合并（更快，无需 MoviePy）
    """
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_path
    ]
    
    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def main():
    """测试视频剪辑"""
    import sys
    
    if len(sys.argv) < 3:
        print("用法: python edit.py <视频路径> <音频路径>")
        sys.exit(1)
    
    video_path = Path(sys.argv[1])
    audio_path = Path(sys.argv[2])
    
    editor = VideoEditor(output_resolution=(1080, 1920))
    
    audio_info = {
        "audio_file": str(audio_path),
        "duration": 60  # 假设60秒
    }
    
    script_data = {
        "title": "测试视频",
        "chinese_script": "测试脚本内容"
    }
    
    output = editor.create_video(
        video_path,
        audio_info,
        script_data,
        Path("output/test_video.mp4")
    )
    
    print(f"\n✅ 测试视频已生成: {output}")


if __name__ == "__main__":
    main()