#!/usr/bin/env python3
"""
YouTube 视频监控与下载模块
功能：检测新视频、下载视频和字幕
"""

import json
import os
import re
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

import requests


class YouTubeMonitor:
    def __init__(self, config_path: str = "config/channels.json"):
        self.config = self._load_config(config_path)
        self.channels = self.config["channels"]
        self.settings = self.config["settings"]
        self.download_dir = Path("downloads")
        self.download_dir.mkdir(exist_ok=True)
        
        # 状态文件
        self.state_file = Path("config/state.json")
        self.state = self._load_state()
    
    def _load_config(self, path: str) -> dict:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _load_state(self) -> dict:
        if self.state_file.exists():
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"last_check": {}, "processed_videos": []}
    
    def _save_state(self):
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)
    
    def get_channel_videos(self, channel_id: str) -> List[Dict]:
        """获取频道最新视频列表 (使用 yt-dlp)"""
        try:
            cmd = [
                "yt-dlp",
                "--flat-playlist",
                "--dump-json",
                "--playlist-end", "10",
                f"https://www.youtube.com/channel/{channel_id}/videos"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            videos = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    data = json.loads(line)
                    videos.append({
                        "id": data["id"],
                        "title": data["title"],
                        "duration": data.get("duration", 0),
                        "upload_date": data.get("upload_date", ""),
                        "url": f"https://youtube.com/watch?v={data['id']}"
                    })
            return videos
        except Exception as e:
            print(f"获取频道视频失败: {e}")
            return []
    
    def should_download(self, video: Dict) -> bool:
        """判断是否应该下载该视频"""
        # 检查是否已处理过
        if video["id"] in self.state["processed_videos"]:
            return False
        
        # 检查时长
        duration_min = video["duration"] / 60
        if duration_min > self.settings["max_video_duration_minutes"]:
            print(f"视频过长 ({duration_min:.1f}min)，跳过: {video['title'][:50]}")
            return False
        
        # 检查上传时间 (只下载最近7天的)
        if video["upload_date"]:
            upload = datetime.strptime(video["upload_date"], "%Y%m%d")
            if datetime.now() - upload > timedelta(days=7):
                return False
        
        return True
    
    def download_video(self, video_id: str, channel_name: str) -> Optional[Path]:
        """下载视频和字幕"""
        url = f"https://youtube.com/watch?v={video_id}"
        channel_dir = self.download_dir / self._sanitize_filename(channel_name)
        channel_dir.mkdir(exist_ok=True)
        
        output_template = str(channel_dir / "%(id)s.%(ext)s")
        
        try:
            # 下载视频 (1080p)
            cmd = [
                "yt-dlp",
                "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]",
                "--merge-output-format", "mp4",
                "--write-subs",
                "--write-auto-subs",
                "--sub-langs", "en",
                "--convert-subs", "srt",
                "--output", output_template,
                url
            ]
            
            print(f"正在下载: {video_id}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                video_path = channel_dir / f"{video_id}.mp4"
                subtitle_path = channel_dir / f"{video_id}.en.srt"
                
                if video_path.exists():
                    print(f"✅ 下载成功: {video_path}")
                    return channel_dir
            else:
                print(f"❌ 下载失败: {result.stderr}")
                
        except Exception as e:
            print(f"下载出错: {e}")
        
        return None
    
    def _sanitize_filename(self, name: str) -> str:
        """清理文件名"""
        return re.sub(r'[\\/*?:"()<>|]', "_", name)
    
    def check_and_download(self) -> List[Dict]:
        """检查所有频道并下载新视频"""
        new_videos = []
        
        for channel in self.channels:
            print(f"\n🔍 检查频道: {channel['name']}")
            
            videos = self.get_channel_videos(channel["id"])
            
            for video in videos:
                if self.should_download(video):
                    print(f"⬇️ 发现新视频: {video['title'][:60]}")
                    
                    download_path = self.download_video(video["id"], channel["name"])
                    
                    if download_path:
                        video_info = {
                            **video,
                            "channel_name": channel["name"],
                            "channel_category": channel["category"],
                            "download_path": str(download_path),
                            "video_file": f"{video['id']}.mp4",
                            "subtitle_file": f"{video['id']}.en.srt" if (download_path / f"{video['id']}.en.srt").exists() else None
                        }
                        new_videos.append(video_info)
                        
                        # 标记为已处理
                        self.state["processed_videos"].append(video["id"])
                        self._save_state()
                        
                        # 限制每天下载数量
                        if len(new_videos) >= self.settings["max_daily_videos"]:
                            print(f"\n⚠️ 达到每日下载上限 ({self.settings['max_daily_videos']})")
                            return new_videos
        
        return new_videos


if __name__ == "__main__":
    monitor = YouTubeMonitor()
    videos = monitor.check_and_download()
    
    print(f"\n📊 本次共下载 {len(videos)} 个视频")
    for v in videos:
        print(f"  - {v['title'][:50]} ({v['channel_name']})")