# -*- coding: UTF-8 -*-
"""
日志工具 - 统一的日志管理
"""
import os
import datetime
from typing import Optional


class Logger:
    """日志管理器"""
    
    def __init__(self, log_dir: str = 'log'):
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
    def log(self, message: str, level: str = 'INFO'):
        """记录日志"""
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        
        # 写入文件
        date_str = datetime.datetime.now().strftime('%Y%m%d')
        log_file = os.path.join(self.log_dir, f'app_{date_str}.log')
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)
        
        # 同时输出到控制台
        print(log_entry.strip())
        
    def info(self, message: str):
        """信息日志"""
        self.log(message, 'INFO')
        
    def warning(self, message: str):
        """警告日志"""
        self.log(message, 'WARNING')
        
    def error(self, message: str):
        """错误日志"""
        self.log(message, 'ERROR')
        
    def debug(self, message: str):
        """调试日志"""
        self.log(message, 'DEBUG')
