# -*- coding: UTF-8 -*-
"""
自动更新管理器
支持检查更新、下载更新、安装更新
"""
import os
import sys
import requests
import json
import hashlib
from typing import Optional, Dict, Tuple
from PySide6.QtCore import QObject, Signal, QThread


class UpdateManager(QObject):
    """更新管理器"""
    
    update_available = Signal(dict)  # 有新版本可用，参数：更新信息
    update_progress = Signal(int, int)  # 下载进度，参数：已下载字节数、总字节数
    update_finished = Signal(bool, str)  # 更新完成，参数：是否成功、消息
    error_occurred = Signal(str)  # 错误发生，参数：错误消息
    
    def __init__(self, current_version: str = "1.0.0", update_url: str = ""):
        super().__init__()
        self.current_version = current_version
        self.update_url = update_url
        self.latest_info: Optional[Dict] = None
        self.download_thread: Optional["DownloadThread"] = None
    
    def check_update(self, auto: bool = False) -> bool:
        """检查更新
        
        Args:
            auto: 是否自动检查（不显示错误对话框）
            
        Returns:
            是否有新版本
        """
        try:
            if not self.update_url:
                self.error_occurred.emit("更新URL未配置")
                return False
            
            headers = {
                'User-Agent': 'WiFi-Crack-Tool/1.0'
            }
            
            response = requests.get(self.update_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            self.latest_info = response.json()
            
            # 比较版本号
            if self._version_compare(self.latest_info.get('version', '0.0.0'), self.current_version) > 0:
                self.update_available.emit(self.latest_info)
                return True
            else:
                if not auto:
                    self.update_finished.emit(True, "当前已是最新版本")
                return False
                
        except requests.exceptions.RequestException as e:
            self.error_occurred.emit(f"网络请求失败: {e}")
            return False
        except json.JSONDecodeError as e:
            self.error_occurred.emit(f"解析更新信息失败: {e}")
            return False
        except Exception as e:
            self.error_occurred.emit(f"检查更新失败: {e}")
            return False
    
    def download_update(self, download_url: str, save_path: str):
        """下载更新
        
        Args:
            download_url: 下载URL
            save_path: 保存路径
        """
        try:
            self.download_thread = DownloadThread(download_url, save_path)
            self.download_thread.progress.connect(self.update_progress)
            self.download_thread.finished.connect(self._on_download_finished)
            self.download_thread.error.connect(self.error_occurred)
            self.download_thread.start()
        except Exception as e:
            self.error_occurred.emit(f"启动下载失败: {e}")
    
    def _on_download_finished(self, success: bool, file_path: str, message: str):
        """下载完成回调"""
        if success:
            # 验证文件哈希
            if self.latest_info and 'hash' in self.latest_info:
                if self._verify_file_hash(file_path, self.latest_info['hash']):
                    self.update_finished.emit(True, f"下载完成: {file_path}")
                else:
                    self.update_finished.emit(False, "文件哈希验证失败")
            else:
                self.update_finished.emit(True, f"下载完成: {file_path}")
        else:
            self.update_finished.emit(False, message)
    
    def _verify_file_hash(self, file_path: str, expected_hash: str) -> bool:
        """验证文件哈希
        
        Args:
            file_path: 文件路径
            expected_hash: 期望的哈希值（SHA256）
            
        Returns:
            是否匹配
        """
        try:
            sha256_hash = hashlib.sha256()
            with open(file_path, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            file_hash = sha256_hash.hexdigest()
            return file_hash.lower() == expected_hash.lower()
        except Exception:
            return False
    
    def _version_compare(self, v1: str, v2: str) -> int:
        """比较版本号
        
        Args:
            v1: 版本号1
            v2: 版本号2
            
        Returns:
            1: v1 > v2, -1: v1 < v2, 0: v1 == v2
        """
        def normalize(v):
            parts = []
            for part in v.split('.'):
                try:
                    parts.append(int(part))
                except ValueError:
                    parts.append(part)
            return parts
        
        v1_parts = normalize(v1)
        v2_parts = normalize(v2)
        
        for i in range(max(len(v1_parts), len(v2_parts))):
            v1_part = v1_parts[i] if i < len(v1_parts) else 0
            v2_part = v2_parts[i] if i < len(v2_parts) else 0
            
            if isinstance(v1_part, int) and isinstance(v2_part, int):
                if v1_part > v2_part:
                    return 1
                elif v1_part < v2_part:
                    return -1
            elif isinstance(v1_part, int):
                return 1
            elif isinstance(v2_part, int):
                return -1
            elif v1_part > v2_part:
                return 1
            elif v1_part < v2_part:
                return -1
        
        return 0


class DownloadThread(QThread):
    """下载线程"""
    
    progress = Signal(int, int)  # 已下载、总大小
    finished = Signal(bool, str, str)  # 成功、文件路径、消息
    error = Signal(str)
    
    def __init__(self, url: str, save_path: str):
        super().__init__()
        self.url = url
        self.save_path = save_path
    
    def run(self):
        try:
            headers = {
                'User-Agent': 'WiFi-Crack-Tool/1.0'
            }
            
            response = requests.get(self.url, headers=headers, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            # 确保目录存在
            os.makedirs(os.path.dirname(self.save_path) or '.', exist_ok=True)
            
            with open(self.save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            self.progress.emit(downloaded, total_size)
            
            self.finished.emit(True, self.save_path, "下载完成")
            
        except requests.exceptions.RequestException as e:
            self.error.emit(f"下载失败: {e}")
            self.finished.emit(False, "", f"下载失败: {e}")
        except Exception as e:
            self.error.emit(f"下载出错: {e}")
            self.finished.emit(False, "", f"下载出错: {e}")
