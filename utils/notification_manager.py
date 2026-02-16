# -*- coding: UTF-8 -*-
"""
通知管理器 - 系统通知提醒
"""
import platform
from typing import Optional


class NotificationManager:
    """通知管理器"""
    
    def __init__(self):
        self._system = platform.system()
    
    def show_notification(self, title: str, message: str, icon: Optional[str] = None):
        """显示系统通知"""
        try:
            if self._system == "Windows":
                self._show_windows_notification(title, message, icon)
            elif self._system == "Darwin":
                self._show_macos_notification(title, message, icon)
            else:
                self._show_linux_notification(title, message, icon)
        except Exception as e:
            print(f"[通知] 显示通知失败: {e}")
    
    def _show_windows_notification(self, title: str, message: str, icon: Optional[str] = None):
        """Windows系统通知"""
        try:
            from win10toast import ToastNotifier
            toaster = ToastNotifier()
            toaster.show_toast(
                title,
                message,
                icon_path=icon,
                duration=5,
                threaded=True
            )
        except ImportError:
            try:
                import ctypes
                from ctypes import wintypes
                
                class FLASHWINFO(ctypes.Structure):
                    _fields_ = [
                        ("cbSize", wintypes.UINT),
                        ("hwnd", wintypes.HWND),
                        ("dwFlags", wintypes.DWORD),
                        ("uCount", wintypes.UINT),
                        ("dwTimeout", wintypes.DWORD)
                    ]
                
                FlashWindowEx = ctypes.windll.user32.FlashWindowEx
                FlashWindowEx.argtypes = [ctypes.POINTER(FLASHWINFO)]
                FlashWindowEx.restype = ctypes.BOOL
                
                MessageBox = ctypes.windll.user32.MessageBoxW
                MessageBox.argtypes = [wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT]
                MessageBox.restype = ctypes.c_int
                
                print(f"[通知] {title}: {message}")
            except:
                print(f"[通知] {title}: {message}")
    
    def _show_macos_notification(self, title: str, message: str, icon: Optional[str] = None):
        """macOS系统通知"""
        try:
            import subprocess
            cmd = [
                'osascript', '-e',
                f'display notification "{message}" with title "{title}"'
            ]
            subprocess.run(cmd, check=False)
        except:
            print(f"[通知] {title}: {message}")
    
    def _show_linux_notification(self, title: str, message: str, icon: Optional[str] = None):
        """Linux系统通知"""
        try:
            import subprocess
            cmd = ['notify-send', title, message]
            if icon:
                cmd.extend(['-i', icon])
            subprocess.run(cmd, check=False)
        except:
            print(f"[通知] {title}: {message}")


# 单例实例
_notification_manager_instance = None

def get_notification_manager() -> NotificationManager:
    """获取通知管理器单例"""
    global _notification_manager_instance
    if _notification_manager_instance is None:
        _notification_manager_instance = NotificationManager()
    return _notification_manager_instance
