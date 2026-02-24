#!/usr/bin/env python3
"""
批量处理模块 - 支持队列和后台处理
功能：管理多个视频的处理队列，支持并发和状态追踪
"""

import json
import time
import threading
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from concurrent.futures import ThreadPoolExecutor, as_completed


@dataclass
class VideoTask:
    """视频任务数据结构"""
    video_id: str
    title: str
    channel_name: str
    status: str  # pending, downloading, transcribing, rewriting, tts, editing, completed, failed
    download_path: Optional[str] = None
    progress: int = 0  # 0-100
    error_message: Optional[str] = None
    created_at: str = ""
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    output_file: Optional[str] = None
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


class BatchProcessor:
    """批量处理器"""
    
    def __init__(self, max_workers: int = 2, queue_file: str = "config/queue.json"):
        self.max_workers = max_workers
        self.queue_file = Path(queue_file)
        self.queue_file.parent.mkdir(exist_ok=True, parents=True)
        
        self.queue: List[VideoTask] = []
        self.running = False
        self.executor: Optional[ThreadPoolExecutor] = None
        self._lock = threading.Lock()
        
        self._load_queue()
    
    def _load_queue(self):
        """从文件加载队列"""
        if self.queue_file.exists():
            with open(self.queue_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.queue = [VideoTask(**item) for item in data]
            print(f"📋 加载队列: {len(self.queue)} 个任务")
    
    def _save_queue(self):
        """保存队列到文件"""
        with self._lock:
            data = [asdict(task) for task in self.queue]
            with open(self.queue_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
    
    def add_task(self, video_info: Dict) -> VideoTask:
        """添加任务到队列"""
        task = VideoTask(
            video_id=video_info['id'],
            title=video_info['title'],
            channel_name=video_info.get('channel_name', 'unknown'),
            status='pending',
            download_path=video_info.get('download_path')
        )
        
        with self._lock:
            self.queue.append(task)
        
        self._save_queue()
        print(f"➕ 添加任务: {task.title[:40]}...")
        return task
    
    def add_tasks(self, video_list: List[Dict]) -> List[VideoTask]:
        """批量添加任务"""
        tasks = []
        for video_info in video_list:
            task = self.add_task(video_info)
            tasks.append(task)
        return tasks
    
    def get_status(self) -> Dict:
        """获取队列状态"""
        status_count = {
            'pending': 0,
            'downloading': 0,
            'transcribing': 0,
            'rewriting': 0,
            'tts': 0,
            'editing': 0,
            'completed': 0,
            'failed': 0
        }
        
        for task in self.queue:
            status_count[task.status] = status_count.get(task.status, 0) + 1
        
        return {
            'total': len(self.queue),
            **status_count,
            'running': self.running
        }
    
    def _update_task_status(self, video_id: str, status: str, **kwargs):
        """更新任务状态"""
        with self._lock:
            for task in self.queue:
                if task.video_id == video_id:
                    task.status = status
                    if status == 'processing':
                        task.started_at = datetime.now().isoformat()
                    elif status in ['completed', 'failed']:
                        task.completed_at = datetime.now().isoformat()
                    
                    # 更新其他字段
                    for key, value in kwargs.items():
                        if hasattr(task, key):
                            setattr(task, key, value)
                    break
        
        self._save_queue()
    
    def _process_single_video(self, task: VideoTask) -> bool:
        """处理单个视频"""
        import sys
        sys.path.insert(0, 'scripts')
        
        from monitor import YouTubeMonitor
        from transcribe import Transcriber
        from rewrite import ScriptRewriter
        from tts import TTSGenerator
        from edit import VideoEditor
        
        try:
            print(f"\n{'='*60}")
            print(f"🎬 开始处理: {task.title[:50]}")
            print(f"{'='*60}")
            
            # Step 1: 下载（如果还没有）
            if not task.download_path:
                self._update_task_status(task.video_id, 'downloading')
                monitor = YouTubeMonitor()
                download_path = monitor.download_video(task.video_id, task.channel_name)
                
                if not download_path:
                    raise Exception("下载失败")
                
                task.download_path = str(download_path)
                
                # 保存视频信息
                video_info = {
                    'id': task.video_id,
                    'title': task.title,
                    'channel_name': task.channel_name,
                    'download_path': str(download_path),
                    'video_file': f"{task.video_id}.mp4"
                }
                
                import json
                with open(Path(download_path) / 'video_info.json', 'w') as f:
                    json.dump(video_info, f, indent=2)
            
            download_path = Path(task.download_path)
            
            # Step 2: 加载视频信息
            with open(download_path / 'video_info.json', 'r') as f:
                import json
                video_info = json.load(f)
            
            # Step 3: 转录
            self._update_task_status(task.video_id, 'transcribing', progress=20)
            transcriber = Transcriber(model_size='base')
            video_info = transcriber.transcribe_video(video_info)
            
            with open(download_path / 'video_info.json', 'w') as f:
                import json
                json.dump(video_info, f, indent=2)
            
            # Step 4: 重写脚本
            self._update_task_status(task.video_id, 'rewriting', progress=40)
            rewriter = ScriptRewriter()
            script = rewriter.rewrite_for_video(video_info['transcript'], video_info)
            script_dir = Path(download_path) / 'script'
            rewriter.save_script(script, script_dir)
            
            # Step 5: TTS配音
            self._update_task_status(task.video_id, 'tts', progress=60)
            tts = TTSGenerator()
            audio_info = tts.generate_from_script(script, download_path)
            
            # Step 6: 视频剪辑
            self._update_task_status(task.video_id, 'editing', progress=80)
            editor = VideoEditor()
            video_file = download_path / video_info['video_file']
            
            from pathlib import Path
            output_path = Path(f"output/{task.channel_name}_{task.video_id}_final.mp4")
            output_path.parent.mkdir(exist_ok=True)
            
            final_video = editor.create_video(video_file, audio_info, video_info, output_path)
            
            # 完成
            self._update_task_status(
                task.video_id, 
                'completed', 
                progress=100,
                output_file=str(final_video)
            )
            
            print(f"✅ 完成: {task.title[:50]}")
            return True
            
        except Exception as e:
            self._update_task_status(
                task.video_id, 
                'failed', 
                error_message=str(e)
            )
            print(f"❌ 失败: {task.title[:50]} - {e}")
            return False
    
    def start(self):
        """启动批量处理"""
        if self.running:
            print("⚠️ 处理器已在运行")
            return
        
        self.running = True
        print(f"\n🚀 启动批量处理 (最大并发: {self.max_workers})")
        print(f"   队列中有 {len([t for t in self.queue if t.status == 'pending'])} 个待处理任务\n")
        
        # 获取待处理任务
        pending_tasks = [t for t in self.queue if t.status == 'pending']
        
        if not pending_tasks:
            print("📭 没有待处理任务")
            self.running = False
            return
        
        # 使用线程池并发处理
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(self._process_single_video, task): task 
                for task in pending_tasks
            }
            
            for future in as_completed(futures):
                task = futures[future]
                try:
                    success = future.result()
                except Exception as e:
                    print(f"❌ 任务异常: {e}")
        
        self.running = False
        
        # 打印统计
        status = self.get_status()
        print(f"\n{'='*60}")
        print("📊 处理完成统计")
        print(f"{'='*60}")
        print(f"  总计: {status['total']}")
        print(f"  ✅ 成功: {status.get('completed', 0)}")
        print(f"  ❌ 失败: {status.get('failed', 0)}")
        print(f"  ⏳ 待处理: {status.get('pending', 0)}")
    
    def stop(self):
        """停止处理"""
        self.running = False
        if self.executor:
            self.executor.shutdown(wait=False)
        print("🛑 处理器已停止")
    
    def retry_failed(self):
        """重试失败的任务"""
        failed_tasks = [t for t in self.queue if t.status == 'failed']
        
        for task in failed_tasks:
            task.status = 'pending'
            task.error_message = None
            task.progress = 0
        
        self._save_queue()
        print(f"🔄 已重置 {len(failed_tasks)} 个失败任务")
    
    def clear_completed(self):
        """清理已完成的任务"""
        with self._lock:
            self.queue = [t for t in self.queue if t.status != 'completed']
        self._save_queue()
        print("🧹 已清理完成的任务")


def main():
    """命令行入口"""
    import sys
    
    processor = BatchProcessor()
    
    if len(sys.argv) < 2:
        print("用法:")
        print("  python batch.py status       # 查看队列状态")
        print("  python batch.py start        # 开始处理")
        print("  python batch.py retry        # 重试失败任务")
        print("  python batch.py clear        # 清理已完成")
        print("  python batch.py demo         # 演示：添加测试任务")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == 'status':
        status = processor.get_status()
        print("\n📊 队列状态")
        print(f"  总计: {status['total']}")
        for key, val in status.items():
            if key not in ['total', 'running'] and val > 0:
                print(f"  {key}: {val}")
        print(f"  运行中: {status['running']}")
    
    elif cmd == 'start':
        processor.start()
    
    elif cmd == 'retry':
        processor.retry_failed()
    
    elif cmd == 'clear':
        processor.clear_completed()
    
    elif cmd == 'demo':
        # 添加测试任务
        test_videos = [
            {
                'id': 'test_001',
                'title': '测试视频 1 - Technology Trends',
                'channel_name': 'TestChannel'
            },
            {
                'id': 'test_002', 
                'title': '测试视频 2 - Science Facts',
                'channel_name': 'TestChannel'
            }
        ]
        processor.add_tasks(test_videos)
        print("✅ 已添加 2 个测试任务")
    
    else:
        print(f"未知命令: {cmd}")


if __name__ == '__main__':
    main()