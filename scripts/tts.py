#!/usr/bin/env python3
"""
TTS 配音模块 - 使用 Edge-TTS (免费)
功能：将中文脚本转为语音
"""

import asyncio
import json
from pathlib import Path
from typing import Dict

import edge_tts
try:
    from pydub import AudioSegment
    HAS_PYDUB = True
except ImportError:
    HAS_PYDUB = False
    print("⚠️  pydub 不可用，音频合并功能受限")


class TTSGenerator:
    """Edge-TTS 语音生成器"""
    
    # 可用语音列表：https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/voices/list?trustedclienttoken=6A5AA1D4EAFF4E9FB37E23D68491D6F4
    VOICES = {
        "zh-CN-XiaoxiaoNeural": "晓晓 (女声，标准)",
        "zh-CN-YunjianNeural": "云健 (男声，标准)",
        "zh-CN-YunxiNeural": "云希 (男声，年轻)",
        "zh-CN-XiaoyiNeural": "晓伊 (女声，温柔)",
        "zh-CN-YunxiaNeural": "云夏 (男声，活泼)",
        "zh-TW-HsiaoChenNeural": "晓臻 (台湾女声)",
        "zh-HK-HiuMaanNeural": "晓曼 (香港女声)",
    }
    
    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural", rate: str = "+10%"):
        """
        voice: 语音名称
        rate: 语速调整 (+10% = 快10%, -10% = 慢10%)
        """
        self.voice = voice
        self.rate = rate
        print(f"🎙️ TTS 配置: {self.VOICES.get(voice, voice)} @ {rate}")
    
    async def generate_audio(self, text: str, output_path: Path) -> Path:
        """
        生成语音文件
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(exist_ok=True, parents=True)
        
        communicate = edge_tts.Communicate(text, self.voice, rate=self.rate)
        await communicate.save(str(output_path))
        
        return output_path
    
    def generate_sync(self, text: str, output_path: Path) -> Path:
        """同步接口（包装异步方法）"""
        return asyncio.run(self.generate_audio(text, output_path))
    
    def generate_from_script(self, script_data: Dict, output_dir: Path) -> Path:
        """
        从脚本生成完整配音
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True, parents=True)
        
        chinese_script = script_data.get("chinese_script", "")
        
        if not chinese_script:
            raise ValueError("脚本中没有中文内容")
        
        print(f"🎵 开始生成配音...")
        print(f"   字数: {len(chinese_script)} 字")
        print(f"   预计时长: {len(chinese_script) / 250:.1f} 分钟")
        
        # 分段处理（Edge-TTS 有长度限制，约5000字符）
        max_len = 4000
        segments = []
        
        for i in range(0, len(chinese_script), max_len):
            segment = chinese_script[i:i + max_len]
            segment_file = output_dir / f"audio_part_{i//max_len:03d}.mp3"
            
            print(f"   生成片段 {len(segments)+1}...")
            self.generate_sync(segment, segment_file)
            segments.append(segment_file)
        
        # 合并音频
        if len(segments) == 1:
            final_audio = output_dir / "final_audio.mp3"
            segments[0].rename(final_audio)
        else:
            final_audio = self._merge_audio(segments, output_dir / "final_audio.mp3")
        
        print(f"✅ 配音生成完成: {final_audio}")
        
        # 获取音频信息
        if HAS_PYDUB:
            audio = AudioSegment.from_mp3(final_audio)
            duration_sec = len(audio) / 1000
        else:
            # 备用方案：使用 ffprobe
            import subprocess
            result = subprocess.run(
                ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                 '-of', 'default=noprint_wrappers=1:nokey=1', str(final_audio)],
                capture_output=True, text=True
            )
            duration_sec = float(result.stdout.strip())
        
        return {
            "audio_file": str(final_audio),
            "duration": duration_sec,
            "segments": [str(s) for s in segments]
        }
    
    def _merge_audio(self, audio_files: list, output_path: Path) -> Path:
        """合并多个音频文件"""
        if HAS_PYDUB:
            combined = AudioSegment.empty()
            for audio_file in audio_files:
                segment = AudioSegment.from_mp3(audio_file)
                combined += segment
                audio_file.unlink()
            combined.export(output_path, format="mp3")
        else:
            # 使用 FFmpeg 合并
            import subprocess
            # 创建临时文件列表
            list_file = output_path.parent / "audio_list.txt"
            with open(list_file, 'w') as f:
                for af in audio_files:
                    f.write(f"file '{af}'\n")
            
            subprocess.run([
                'ffmpeg', '-y', '-f', 'concat', '-safe', '0',
                '-i', str(list_file), '-c', 'copy', str(output_path)
            ], check=True, capture_output=True)
            
            # 清理
            list_file.unlink()
            for af in audio_files:
                af.unlink()
        
        return output_path
    
    @classmethod
    def list_voices(cls):
        """列出可用语音"""
        print("\n🎙️ 可用语音列表:")
        for voice, desc in cls.VOICES.items():
            print(f"  {voice}: {desc}")


def main():
    """测试 TTS"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--list-voices":
        TTSGenerator.list_voices()
        return
    
    # 测试文本
    test_text = """
    大家好，欢迎来到科技新知。今天我们要聊的是人工智能的最新进展。
    最近，大型语言模型的发展速度令人惊叹。从GPT到Claude，AI的能力正在快速提升。
    这不仅改变了我们获取信息的方式，也在重塑整个内容创作行业。
    谢谢大家收看，我们下期再见！
    """
    
    generator = TTSGenerator(voice="zh-CN-XiaoxiaoNeural", rate="+10%")
    result = generator.generate_sync(test_text, Path("output/test_audio.mp3"))
    
    print(f"\n✅ 测试音频已生成: {result}")


if __name__ == "__main__":
    main()