#!/usr/bin/env python3
"""
语音识别模块 - 使用 OpenAI Whisper (本地免费版)
功能：将视频/音频转为带时间戳的文字
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional

import whisper
from whisper.utils import get_writer


class Transcriber:
    def __init__(self, model_size: str = "base"):
        """
        model_size: tiny, base, small, medium, large
        base 适合英文，medium/large 适合多语言
        """
        print(f"🔄 加载 Whisper 模型: {model_size}")
        self.model = whisper.load_model(model_size)
        print("✅ 模型加载完成")
    
    def transcribe(self, audio_path: str, output_dir: str) -> Dict:
        """
        转录音频/视频文件
        返回：包含 segments (带时间戳的段落) 和 text (完整文本) 的字典
        """
        audio_path = Path(audio_path)
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True, parents=True)
        
        print(f"🎯 开始转录: {audio_path.name}")
        
        # 执行转录
        result = self.model.transcribe(
            str(audio_path),
            language="en",  # 假设英文视频，可自动检测
            task="transcribe",
            verbose=False
        )
        
        # 格式化结果
        segments = []
        for seg in result["segments"]:
            segments.append({
                "id": seg["id"],
                "start": round(seg["start"], 2),
                "end": round(seg["end"], 2),
                "text": seg["text"].strip(),
                "confidence": round(seg.get("avg_logprob", 0), 3)
            })
        
        output = {
            "text": result["text"],
            "segments": segments,
            "language": result.get("language", "en"),
            "duration": round(result["segments"][-1]["end"], 2) if segments else 0
        }
        
        # 保存为 JSON
        output_file = output_dir / f"{audio_path.stem}_transcript.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        # 保存为 SRT 字幕
        srt_writer = get_writer("srt", str(output_dir))
        srt_writer(result, str(audio_path))
        
        print(f"✅ 转录完成: {len(segments)} 段文字")
        print(f"   输出: {output_file}")
        
        return output
    
    def transcribe_video(self, video_info: Dict) -> Dict:
        """
        处理视频信息字典，自动找到视频文件并转录
        """
        download_path = Path(video_info["download_path"])
        video_file = download_path / video_info["video_file"]
        
        if not video_file.exists():
            raise FileNotFoundError(f"视频文件不存在: {video_file}")
        
        # 转录
        transcript = self.transcribe(str(video_file), str(download_path))
        
        # 合并信息
        return {
            **video_info,
            "transcript": transcript,
            "transcript_file": f"{video_file.stem}_transcript.json"
        }


def main():
    """测试：转录下载目录中的视频"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python transcribe.py <视频文件路径>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    transcriber = Transcriber(model_size="base")
    result = transcriber.transcribe(video_path, "output")
    
    print(f"\n📝 转录结果预览:")
    print(result["text"][:500] + "...")


if __name__ == "__main__":
    main()