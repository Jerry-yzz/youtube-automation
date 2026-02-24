#!/usr/bin/env python3
"""
Web 管理界面 - Flask 轻量版
功能：可视化监控队列、添加任务、查看进度
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime
from functools import wraps

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from flask import Flask, render_template, jsonify, request, Response
from flask_cors import CORS

from batch import BatchProcessor, VideoTask

app = Flask(__name__)
CORS(app)

# 全局处理器
processor = BatchProcessor()

# HTML 模板
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>YouTube 自动化二创 - 管理面板</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f5f5;
            color: #333;
            line-height: 1.6;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        header h1 {
            font-size: 2em;
            margin-bottom: 10px;
        }
        
        header p {
            opacity: 0.9;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
        }
        
        .stat-card h3 {
            font-size: 2em;
            color: #667eea;
            margin-bottom: 5px;
        }
        
        .stat-card p {
            color: #666;
            font-size: 0.9em;
        }
        
        .section {
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .section h2 {
            margin-bottom: 20px;
            color: #333;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        
        .btn {
            display: inline-block;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.3s;
            margin-right: 10px;
            margin-bottom: 10px;
        }
        
        .btn-primary {
            background: #667eea;
            color: white;
        }
        
        .btn-primary:hover {
            background: #5568d3;
        }
        
        .btn-success {
            background: #48bb78;
            color: white;
        }
        
        .btn-success:hover {
            background: #38a169;
        }
        
        .btn-warning {
            background: #ed8936;
            color: white;
        }
        
        .btn-warning:hover {
            background: #dd6b20;
        }
        
        .btn-danger {
            background: #f56565;
            color: white;
        }
        
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .task-list {
            max-height: 500px;
            overflow-y: auto;
        }
        
        .task-item {
            display: flex;
            align-items: center;
            padding: 15px;
            border-bottom: 1px solid #eee;
            transition: background 0.2s;
        }
        
        .task-item:hover {
            background: #f8f9fa;
        }
        
        .task-status {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 15px;
            flex-shrink: 0;
        }
        
        .status-pending { background: #cbd5e0; }
        .status-downloading { background: #4299e1; animation: pulse 1.5s infinite; }
        .status-transcribing { background: #9f7aea; animation: pulse 1.5s infinite; }
        .status-rewriting { background: #ed8936; animation: pulse 1.5s infinite; }
        .status-tts { background: #38b2ac; animation: pulse 1.5s infinite; }
        .status-editing { background: #e53e3e; animation: pulse 1.5s infinite; }
        .status-completed { background: #48bb78; }
        .status-failed { background: #f56565; }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .task-info {
            flex: 1;
            min-width: 0;
        }
        
        .task-title {
            font-weight: 600;
            margin-bottom: 5px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        
        .task-meta {
            font-size: 0.85em;
            color: #666;
        }
        
        .task-progress {
            width: 100px;
            margin-right: 15px;
        }
        
        .progress-bar {
            height: 8px;
            background: #e2e8f0;
            border-radius: 4px;
            overflow: hidden;
        }
        
        .progress-fill {
            height: 100%;
            background: #667eea;
            transition: width 0.3s;
        }
        
        .progress-text {
            font-size: 0.8em;
            color: #666;
            text-align: center;
            margin-top: 3px;
        }
        
        .logs {
            background: #1a202c;
            color: #e2e8f0;
            padding: 15px;
            border-radius: 5px;
            font-family: monospace;
            font-size: 0.85em;
            max-height: 300px;
            overflow-y: auto;
            white-space: pre-wrap;
        }
        
        .empty-state {
            text-align: center;
            padding: 40px;
            color: #a0aec0;
        }
        
        .empty-state svg {
            width: 64px;
            height: 64px;
            margin-bottom: 15px;
            opacity: 0.3;
        }
        
        .refresh-indicator {
            display: inline-block;
            margin-left: 10px;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }
        
        .notification {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            background: #48bb78;
            color: white;
            border-radius: 5px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            opacity: 0;
            transition: opacity 0.3s;
            z-index: 1000;
        }
        
        .notification.show {
            opacity: 1;
        }
        
        .notification.error {
            background: #f56565;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎬 YouTube 自动化二创</h1>
            <p>批量处理 · 队列管理 · 实时监控</p>
        </header>
        
        <div class="stats-grid" id="stats">
            <!-- 动态加载 -->
        </div>
        
        <div class="section">
            <h2>⚡ 快捷操作</h2>
            <button class="btn btn-primary" onclick="refreshStats()">🔄 刷新状态</button>
            <button class="btn btn-success" onclick="startBatch()">▶️ 开始处理</button>
            <button class="btn btn-warning" onclick="retryFailed()">🔄 重试失败</button>
            <button class="btn btn-danger" onclick="clearCompleted()">🧹 清理已完成</button>
        </div>
        
        <div class="section">
            <h2>📋 任务队列 <span id="refresh-icon"></span></h2>
            <div class="task-list" id="task-list">
                <!-- 动态加载 -->
            </div>
        </div>
        
        <div class="section">
            <h2>📝 实时日志</h2>
            <div class="logs" id="logs">等待启动...</div>
        </div>
    </div>
    
    <div class="notification" id="notification"></div>
    
    <script>
        let autoRefresh = null;
        
        // 状态映射
        const statusMap = {
            'pending': '待处理',
            'downloading': '下载中',
            'transcribing': '转录中',
            'rewriting': '重写中',
            'tts': '配音中',
            'editing': '剪辑中',
            'completed': '已完成',
            'failed': '失败'
        };
        
        // 加载统计数据
        async function refreshStats() {
            document.getElementById('refresh-icon').innerHTML = '<span class="refresh-indicator">⟳</span>';
            
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                
                const statsHtml = `
                    <div class="stat-card">
                        <h3>${data.total}</h3>
                        <p>总任务</p>
                    </div>
                    <div class="stat-card">
                        <h3 style="color: #48bb78;">${data.completed || 0}</h3>
                        <p>已完成</p>
                    </div>
                    <div class="stat-card">
                        <h3 style="color: #4299e1;">${data.pending || 0}</h3>
                        <p>待处理</p>
                    </div>
                    <div class="stat-card">
                        <h3 style="color: #f56565;">${data.failed || 0}</h3>
                        <p>失败</p>
                    </div>
                    <div class="stat-card">
                        <h3 style="color: ${data.running ? '#48bb78' : '#cbd5e0'};">
                            ${data.running ? '运行中' : '空闲'}
                        </h3>
                        <p>处理器状态</p>
                    </div>
                `;
                
                document.getElementById('stats').innerHTML = statsHtml;
                
                // 加载任务列表
                loadTasks(data.tasks);
                
            } catch (error) {
                showNotification('刷新失败: ' + error.message, true);
            } finally {
                document.getElementById('refresh-icon').innerHTML = '';
            }
        }
        
        // 加载任务列表
        function loadTasks(tasks) {
            const listEl = document.getElementById('task-list');
            
            if (!tasks || tasks.length === 0) {
                listEl.innerHTML = `
                    <div class="empty-state">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <rect x="3" y="3" width="18" height="18" rx="2"/>
                            <path d="M9 12l2 2 4-4"/>
                        </svg>
                        <p>暂无任务</p>
                    </div>
                `;
                return;
            }
            
            // 按状态排序
            const statusOrder = ['failed', 'editing', 'tts', 'rewriting', 'transcribing', 'downloading', 'pending', 'completed'];
            tasks.sort((a, b) => statusOrder.indexOf(b.status) - statusOrder.indexOf(a.status));
            
            const tasksHtml = tasks.map(task => `
                <div class="task-item">
                    <div class="task-status status-${task.status}"></div>
                    <div class="task-info">
                        <div class="task-title">${task.title || '未知标题'}</div>
                        <div class="task-meta">
                            ${task.channel_name || 'Unknown'} · ${statusMap[task.status] || task.status}
                            ${task.error_message ? ' · ❌ ' + task.error_message : ''}
                        </div>
                    </div>
                    <div class="task-progress">
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: ${task.progress || 0}%"></div>
                        </div>
                        <div class="progress-text">${task.progress || 0}%</div>
                    </div>
                </div>
            `).join('');
            
            listEl.innerHTML = tasksHtml;
        }
        
        // 开始批量处理
        async function startBatch() {
            showNotification('正在启动批量处理...');
            
            try {
                const response = await fetch('/api/start', { method: 'POST' });
                const data = await response.json();
                
                if (data.success) {
                    showNotification('批量处理已启动');
                    addLog('批量处理已启动...');
                    startAutoRefresh();
                } else {
                    showNotification(data.message || '启动失败', true);
                }
            } catch (error) {
                showNotification('启动失败: ' + error.message, true);
            }
        }
        
        // 重试失败
        async function retryFailed() {
            showNotification('正在重试失败任务...');
            
            try {
                const response = await fetch('/api/retry', { method: 'POST' });
                const data = await response.json();
                
                showNotification(`已重置 ${data.count} 个失败任务`);
                refreshStats();
            } catch (error) {
                showNotification('重试失败: ' + error.message, true);
            }
        }
        
        // 清理已完成
        async function clearCompleted() {
            if (!confirm('确定要清理所有已完成的任务吗？')) return;
            
            showNotification('正在清理...');
            
            try {
                const response = await fetch('/api/clear', { method: 'POST' });
                const data = await response.json();
                
                showNotification('清理完成');
                refreshStats();
            } catch (error) {
                showNotification('清理失败: ' + error.message, true);
            }
        }
        
        // 显示通知
        function showNotification(message, isError = false) {
            const notif = document.getElementById('notification');
            notif.textContent = message;
            notif.className = 'notification' + (isError ? ' error' : '') + ' show';
            
            setTimeout(() => {
                notif.classList.remove('show');
            }, 3000);
        }
        
        // 添加日志
        function addLog(message) {
            const logsEl = document.getElementById('logs');
            const time = new Date().toLocaleTimeString();
            logsEl.textContent += `[${time}] ${message}\n`;
            logsEl.scrollTop = logsEl.scrollHeight;
        }
        
        // 自动刷新
        function startAutoRefresh() {
            if (autoRefresh) return;
            
            autoRefresh = setInterval(() => {
                refreshStats();
            }, 3000);  // 每3秒刷新
        }
        
        function stopAutoRefresh() {
            if (autoRefresh) {
                clearInterval(autoRefresh);
                autoRefresh = null;
            }
        }
        
        // 初始加载
        refreshStats();
        
        // 每10秒自动刷新状态
        setInterval(refreshStats, 10000);
    </script>
</body>
</html>
'''


@app.route('/')
def index():
    """首页"""
    return HTML_TEMPLATE


@app.route('/api/status')
def api_status():
    """API: 获取队列状态"""
    try:
        status = processor.get_status()
        tasks_data = []
        
        for task in processor.queue:
            tasks_data.append({
                'video_id': task.video_id,
                'title': task.title,
                'channel_name': task.channel_name,
                'status': task.status,
                'progress': task.progress,
                'error_message': task.error_message,
                'output_file': task.output_file
            })
        
        return jsonify({
            **status,
            'tasks': tasks_data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/start', methods=['POST'])
def api_start():
    """API: 开始批量处理"""
    try:
        import threading
        
        if processor.running:
            return jsonify({'success': False, 'message': '处理器已在运行'})
        
        # 在后台线程启动处理
        thread = threading.Thread(target=processor.start)
        thread.daemon = True
        thread.start()
        
        return jsonify({'success': True, 'message': '批量处理已启动'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/retry', methods=['POST'])
def api_retry():
    """API: 重试失败任务"""
    try:
        processor.retry_failed()
        failed_count = len([t for t in processor.queue if t.status == 'pending'])
        return jsonify({'success': True, 'count': failed_count})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/clear', methods=['POST'])
def api_clear():
    """API: 清理已完成任务"""
    try:
        processor.clear_completed()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/add', methods=['POST'])
def api_add_task():
    """API: 添加新任务"""
    try:
        data = request.json
        video_info = {
            'id': data.get('video_id'),
            'title': data.get('title', 'Unknown'),
            'channel_name': data.get('channel_name', 'Unknown')
        }
        
        task = processor.add_task(video_info)
        return jsonify({
            'success': True,
            'task': {
                'video_id': task.video_id,
                'title': task.title,
                'status': task.status
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


def main():
    """启动 Web 服务器"""
    import argparse
    
    # 支持环境变量（Render.com 等云平台）
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '127.0.0.1')
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=port, help='端口号')
    parser.add_argument('--host', default=host, help='绑定地址')
    args = parser.parse_args()
    
    print(f"🌐 启动 Web 管理界面")
    print(f"   地址: http://{args.host}:{args.port}")
    print(f"   按 Ctrl+C 停止")
    print()
    
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == '__main__':
    main()