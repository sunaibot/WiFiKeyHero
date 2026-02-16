# -*- coding: UTF-8 -*-
"""
导出插件 - 支持多种格式导出破解结果
展示如何使用事件系统和菜单扩展
"""
import sys
import os
import csv
import json
from datetime import datetime
from typing import Dict, List

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.plugin_manager import PluginInterface, MenuItem
from core.event_system import EventType, get_event_manager


class ExportPlugin(PluginInterface):
    """
    导出插件 - 支持CSV、JSON、HTML格式导出
    演示功能：
    1. 监听破解事件
    2. 注册菜单项
    3. 导出数据到文件
    """
    
    def __init__(self):
        self.wifi_core = None
        self.crack_engine = None
        self.crack_results: List[Dict] = []
        self.event_manager = get_event_manager()
        
    @property
    def name(self) -> str:
        return "结果导出插件"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    @property
    def description(self) -> str:
        return "支持将破解结果导出为CSV、JSON、HTML格式"
    
    @property
    def author(self) -> str:
        return "笑哈哈"
    
    @property
    def menu_items(self) -> List[MenuItem]:
        """注册导出菜单项"""
        return [
            MenuItem(
                id="export_csv",
                label="导出为CSV",
                callback=self.export_csv,
                parent="导出",
                order=1
            ),
            MenuItem(
                id="export_json",
                label="导出为JSON",
                callback=self.export_json,
                parent="导出",
                order=2
            ),
            MenuItem(
                id="export_html",
                label="导出为HTML报告",
                callback=self.export_html,
                parent="导出",
                order=3
            ),
            MenuItem(
                id="view_results",
                label="查看破解结果",
                callback=self.view_results,
                parent="工具",
                order=1
            )
        ]
    
    def initialize(self, context: dict):
        """初始化插件 - 注册事件监听"""
        self.wifi_core = context.get('wifi_core')
        self.crack_engine = context.get('crack_engine')
        
        # 注册事件监听器
        self.register_event_listener(EventType.CRACK_STARTED, self.on_crack_started)
        self.register_event_listener(EventType.PASSWORD_SUCCESS, self.on_password_success)
        self.register_event_listener(EventType.CRACK_COMPLETED, self.on_crack_completed)
        self.register_event_listener(EventType.PASSWORD_TRY, self.on_password_try)
        
        # 加载历史结果
        self._load_results()
        
        print(f"[插件] {self.name} 已初始化，监听着破解事件")
    
    def execute(self, **kwargs):
        """执行插件功能 - 显示统计信息"""
        total = len(self.crack_results)
        success = sum(1 for r in self.crack_results if r.get('success'))
        
        return {
            "status": "success",
            "message": f"共破解 {total} 个WiFi，成功 {success} 个",
            "data": {
                "total": total,
                "success": success,
                "failed": total - success
            }
        }
    
    def shutdown(self):
        """关闭插件 - 保存结果"""
        self._save_results()
        print(f"[插件] {self.name} 已关闭，结果已保存")
    
    # ========== 事件处理 ==========
    
    def on_crack_started(self, event):
        """破解开始事件"""
        ssid = event.data.get('ssid')
        print(f"[导出插件] 开始破解: {ssid}")
    
    def on_password_try(self, event):
        """密码尝试事件"""
        # 可以在这里记录尝试历史
        pass
    
    def on_password_success(self, event):
        """破解成功事件"""
        data = event.data
        result = {
            'ssid': data.get('ssid'),
            'password': data.get('password'),
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'attempts': data.get('attempts', 0)
        }
        self.crack_results.append(result)
        self._save_results()
        print(f"[导出插件] 记录成功结果: {result['ssid']}")
    
    def on_crack_completed(self, event):
        """破解完成事件"""
        data = event.data
        if not data.get('success'):
            result = {
                'ssid': data.get('ssid'),
                'password': None,
                'success': False,
                'timestamp': datetime.now().isoformat(),
                'attempts': data.get('attempts', 0)
            }
            self.crack_results.append(result)
            self._save_results()
    
    # ========== 导出功能 ==========
    
    def export_csv(self):
        """导出为CSV格式"""
        if not self.crack_results:
            print("[导出插件] 没有可导出的结果")
            return
        
        filename = f"export/crack_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['WiFi名称', '密码', '状态', '尝试次数', '时间'])
            
            for result in self.crack_results:
                writer.writerow([
                    result['ssid'],
                    result.get('password', ''),
                    '成功' if result['success'] else '失败',
                    result.get('attempts', 0),
                    result.get('timestamp', '')
                ])
        
        print(f"[导出插件] 已导出CSV: {filename}")
        return filename
    
    def export_json(self):
        """导出为JSON格式"""
        if not self.crack_results:
            print("[导出插件] 没有可导出的结果")
            return
        
        filename = f"export/crack_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        data = {
            'export_time': datetime.now().isoformat(),
            'total_results': len(self.crack_results),
            'successful': sum(1 for r in self.crack_results if r['success']),
            'results': self.crack_results
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"[导出插件] 已导出JSON: {filename}")
        return filename
    
    def export_html(self):
        """导出为HTML报告"""
        if not self.crack_results:
            print("[导出插件] 没有可导出的结果")
            return
        
        filename = f"export/crack_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        success_count = sum(1 for r in self.crack_results if r['success'])
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>WiFi破解报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        .summary {{ background: #f0f0f0; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #4CAF50; color: white; }}
        .success {{ color: green; }}
        .failed {{ color: red; }}
    </style>
</head>
<body>
    <h1>🔓 WiFi破解报告</h1>
    <div class="summary">
        <p><strong>生成时间:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p><strong>总计:</strong> {len(self.crack_results)} 个WiFi</p>
        <p><strong>成功:</strong> <span class="success">{success_count}</span> 个</p>
        <p><strong>失败:</strong> <span class="failed">{len(self.crack_results) - success_count}</span> 个</p>
    </div>
    <table>
        <tr>
            <th>WiFi名称</th>
            <th>密码</th>
            <th>状态</th>
            <th>尝试次数</th>
            <th>时间</th>
        </tr>
"""
        
        for result in self.crack_results:
            status_class = 'success' if result['success'] else 'failed'
            status_text = '✓ 成功' if result['success'] else '✗ 失败'
            html += f"""
        <tr>
            <td>{result['ssid']}</td>
            <td>{result.get('password', '-')}</td>
            <td class="{status_class}">{status_text}</td>
            <td>{result.get('attempts', 0)}</td>
            <td>{result.get('timestamp', '')}</td>
        </tr>
"""
        
        html += """
    </table>
</body>
</html>
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"[导出插件] 已导出HTML: {filename}")
        return filename
    
    def view_results(self):
        """查看破解结果统计"""
        return self.execute()
    
    # ========== 数据持久化 ==========
    
    def _save_results(self):
        """保存结果到文件"""
        try:
            os.makedirs('data', exist_ok=True)
            with open('data/crack_results.json', 'w', encoding='utf-8') as f:
                json.dump(self.crack_results, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[导出插件] 保存结果失败: {e}")
    
    def _load_results(self):
        """从文件加载结果"""
        try:
            if os.path.exists('data/crack_results.json'):
                with open('data/crack_results.json', 'r', encoding='utf-8') as f:
                    self.crack_results = json.load(f)
                print(f"[导出插件] 已加载 {len(self.crack_results)} 条历史记录")
        except Exception as e:
            print(f"[导出插件] 加载结果失败: {e}")
            self.crack_results = []


# 插件入口点
plugin_class = ExportPlugin
