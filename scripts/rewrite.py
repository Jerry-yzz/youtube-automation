#!/usr/bin/env python3
"""
AI 翻译与脚本重写模块
功能：英文转中文 + 生成适合解说的脚本
免费方案：使用本地模型或简单规则
"""

import json
import re
from pathlib import Path
from typing import Dict, List


class ScriptRewriter:
    """简单的脚本重写器（免费方案 - 规则基础）"""
    
    # 常用科技词汇映射
    TECH_TERMS = {
        "AI": "人工智能",
        "machine learning": "机器学习",
        "deep learning": "深度学习",
        "neural network": "神经网络",
        "algorithm": "算法",
        "data": "数据",
        "cloud": "云端",
        "server": "服务器",
        "software": "软件",
        "hardware": "硬件",
        "internet": "互联网",
        "website": "网站",
        "app": "应用",
        "computer": "计算机",
        "phone": "手机",
        "video": "视频",
        "audio": "音频",
        "image": "图像",
        "code": "代码",
        "program": "程序",
        "bug": "漏洞",
        "feature": "功能",
        "update": "更新",
        "version": "版本",
        "user": "用户",
        "system": "系统",
        "network": "网络",
        "security": "安全",
        "privacy": "隐私",
        "password": "密码",
        "login": "登录",
        "download": "下载",
        "upload": "上传",
        "share": "分享",
        "subscribe": "订阅",
        "channel": "频道",
        "content": "内容",
        "creator": "创作者",
    }
    
    def __init__(self):
        pass
    
    def translate_simple(self, text: str) -> str:
        """
        简单的翻译处理（占位符，实际应调用 API）
        这里只做基本的术语替换和格式调整
        """
        # 术语替换
        result = text
        for en, zh in self.TECH_TERMS.items():
            # 全词匹配替换（忽略大小写）
            pattern = re.compile(r'\b' + re.escape(en) + r'\b', re.IGNORECASE)
            result = pattern.sub(zh, result)
        
        return result
    
    def rewrite_for_video(self, transcript: Dict, video_info: Dict) -> Dict:
        """
        将转录文本重写为适合视频的解说脚本
        """
        original_text = transcript["text"]
        segments = transcript["segments"]
        
        # 生成中文脚本（简化版）
        chinese_script = self._generate_script(original_text, video_info)
        
        # 提取关键片段（用于剪辑）
        key_moments = self._extract_key_moments(segments)
        
        return {
            "original_text": original_text,
            "chinese_script": chinese_script,
            "key_moments": key_moments,
            "word_count": len(chinese_script),
            "estimated_duration": len(chinese_script) / 250  # 约250字/分钟
        }
    
    def _generate_script(self, original_text: str, video_info: Dict) -> str:
        """生成解说脚本"""
        title = video_info.get("title", "")
        channel = video_info.get("channel_name", "")
        
        # 简单的重写模板
        script_parts = []
        
        # 开头钩子
        script_parts.append(f"大家好，今天我们来聊聊 {channel} 的一个有趣话题。")
        script_parts.append(f"原视频标题是《{title}》，我会用中文为大家解说核心内容。")
        script_parts.append("")
        
        # 正文（分段处理）
        paragraphs = original_text.split('. ')
        for i, para in enumerate(paragraphs[:10]):  # 限制段落数
            if len(para.strip()) > 20:
                translated = self.translate_simple(para.strip())
                script_parts.append(f"{translated}。")
        
        # 结尾
        script_parts.append("")
        script_parts.append("以上就是今天的内容，如果你觉得有帮助，欢迎点赞关注。")
        script_parts.append("我们下期再见！")
        
        return "\n".join(script_parts)
    
    def _extract_key_moments(self, segments: List[Dict]) -> List[Dict]:
        """提取关键片段时间点"""
        # 简单策略：每隔30秒取一个片段
        moments = []
        last_time = 0
        
        for seg in segments:
            if seg["start"] - last_time >= 30:
                moments.append({
                    "start": seg["start"],
                    "end": seg["end"],
                    "text": seg["text"][:100]  # 摘要
                })
                last_time = seg["start"]
        
        # 限制片段数量
        if len(moments) > 5:
            # 均匀采样5个片段
            step = len(moments) // 5
            moments = moments[::step][:5]
        
        return moments
    
    def save_script(self, script: Dict, output_path: Path):
        """保存脚本到文件"""
        output_path.mkdir(exist_ok=True, parents=True)
        
        # 保存完整 JSON
        json_file = output_path / "script.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(script, f, indent=2, ensure_ascii=False)
        
        # 保存纯文本（用于TTS）
        txt_file = output_path / "script_cn.txt"
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write(script["chinese_script"])
        
        print(f"✅ 脚本已保存: {json_file}")
        return json_file


class APITranslator:
    """
    API 翻译器（进阶方案）
    需要 API Key，翻译质量更高
    """
    
    def __init__(self, api_key: str = None, provider: str = "openai"):
        self.api_key = api_key
        self.provider = provider
    
    def translate_with_claude(self, text: str) -> str:
        """使用 Claude API 翻译"""
        # 占位符 - 实际实现需要调用 API
        print("⚠️ API 翻译需要配置 API Key")
        return text
    
    def rewrite_with_ai(self, transcript: Dict, video_info: Dict) -> Dict:
        """使用 AI 重写脚本"""
        # 占位符
        print("⚠️ AI 重写需要配置 API Key")
        return {
            "original_text": transcript["text"],
            "chinese_script": "[需要API Key才能生成高质量脚本]",
            "key_moments": [],
            "word_count": 0,
            "estimated_duration": 0
        }


def main():
    """测试脚本重写"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python rewrite.py <transcript.json路径>")
        sys.exit(1)
    
    transcript_path = sys.argv[1]
    
    with open(transcript_path, 'r', encoding='utf-8') as f:
        transcript = json.load(f)
    
    rewriter = ScriptRewriter()
    script = rewriter.rewrite_for_video(transcript, {"title": "测试视频", "channel_name": "Test"})
    
    print("\n📝 生成的脚本预览:")
    print(script["chinese_script"][:500] + "...")


if __name__ == "__main__":
    main()