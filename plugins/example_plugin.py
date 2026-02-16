# -*- coding: UTF-8 -*-
"""
示例插件 - 展示插件开发规范
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.plugin_manager import PluginInterface


class ExamplePlugin(PluginInterface):
    """示例插件"""
    
    @property
    def name(self) -> str:
        return "示例插件"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    @property
    def description(self) -> str:
        return "这是一个示例插件，展示插件开发规范"
    
    def initialize(self, context: dict):
        """初始化插件"""
        self.wifi_core = context.get('wifi_core')
        self.crack_engine = context.get('crack_engine')
        print(f"[插件] {self.name} v{self.version} 已初始化")
        
    def execute(self, **kwargs):
        """执行插件功能"""
        print(f"[插件] {self.name} 正在执行...")
        return {"status": "success", "message": "插件执行完成"}
    
    def shutdown(self):
        """关闭插件"""
        print(f"[插件] {self.name} 已关闭")


# 插件入口点
plugin_class = ExamplePlugin
