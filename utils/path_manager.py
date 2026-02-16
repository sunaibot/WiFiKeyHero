# -*- coding: UTF-8 -*-
"""
路径管理器 - 统一管理所有文件路径，支持便携模式
"""
import os
import sys


class PathManager:
    """路径管理器"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True
        
        # 获取程序根目录
        if getattr(sys, 'frozen', False):
            # 打包后的exe
            self._base_dir = os.path.dirname(sys.executable)
        else:
            # 开发环境
            self._base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # 确保所有必要目录存在
        self._ensure_directories()
    
    def _ensure_directories(self):
        """确保所有必要目录存在"""
        dirs = [
            self.get_config_dir(),
            self.get_data_dir(),
            self.get_log_dir(),
            self.get_dict_dir(),
            self.get_temp_dir()
        ]
        for d in dirs:
            os.makedirs(d, exist_ok=True)
    
    def get_base_dir(self) -> str:
        """获取程序根目录"""
        return self._base_dir
    
    def get_config_dir(self) -> str:
        """获取配置目录"""
        return os.path.join(self._base_dir, 'config')
    
    def get_config_file(self) -> str:
        """获取配置文件路径"""
        return os.path.join(self.get_config_dir(), 'settings.json')
    
    def get_data_dir(self) -> str:
        """获取数据目录"""
        return os.path.join(self._base_dir, 'data')
    
    def get_sessions_file(self) -> str:
        """获取会话文件路径"""
        return os.path.join(self.get_data_dir(), 'crack_sessions.json')
    
    def get_log_dir(self) -> str:
        """获取日志目录"""
        return os.path.join(self._base_dir, 'log')
    
    def get_results_file(self) -> str:
        """获取结果文件路径"""
        return os.path.join(self.get_log_dir(), 'crack_results.txt')
    
    def get_dict_dir(self) -> str:
        """获取密码字典目录"""
        return os.path.join(self._base_dir, 'dict')
    
    def get_temp_dir(self) -> str:
        """获取临时文件目录"""
        return os.path.join(self._base_dir, 'temp')
    
    def get_resources_dir(self) -> str:
        """获取资源目录"""
        return os.path.join(self._base_dir, 'resources')
    
    def get_plugins_dir(self) -> str:
        """获取插件目录"""
        return os.path.join(self._base_dir, 'plugins')
    
    def to_relative_path(self, absolute_path: str) -> str:
        """将绝对路径转换为相对于程序根目录的路径"""
        try:
            return os.path.relpath(absolute_path, self._base_dir)
        except:
            return absolute_path
    
    def to_absolute_path(self, relative_path: str) -> str:
        """将相对路径转换为绝对路径"""
        return os.path.join(self._base_dir, relative_path)


def get_path_manager() -> PathManager:
    """获取路径管理器单例"""
    return PathManager()
