# -*- coding: UTF-8 -*-
"""
事件系统 - 支持插件监听应用事件
"""
from typing import Dict, List, Callable, Any
from enum import Enum, auto


class EventType(Enum):
    """事件类型枚举"""
    # 扫描相关
    SCAN_STARTED = auto()
    SCAN_COMPLETED = auto()
    SCAN_FAILED = auto()
    
    # 破解相关
    CRACK_STARTED = auto()
    CRACK_COMPLETED = auto()
    CRACK_STOPPED = auto()
    CRACK_PAUSED = auto()
    CRACK_RESUMED = auto()
    
    # 密码尝试
    PASSWORD_TRY = auto()
    PASSWORD_SUCCESS = auto()
    PASSWORD_FAILED = auto()
    
    # WiFi连接
    WIFI_CONNECTING = auto()
    WIFI_CONNECTED = auto()
    WIFI_DISCONNECTED = auto()
    WIFI_CONNECTION_FAILED = auto()
    
    # 应用生命周期
    APP_STARTED = auto()
    APP_SHUTDOWN = auto()
    
    # 插件相关
    PLUGIN_LOADED = auto()
    PLUGIN_UNLOADED = auto()


class Event:
    """事件对象"""
    
    def __init__(self, event_type: EventType, data: Dict[str, Any] = None, source: Any = None):
        self.type = event_type
        self.data = data or {}
        self.source = source
        self.cancelled = False
    
    def cancel(self):
        """取消事件传播"""
        self.cancelled = True


class EventManager:
    """事件管理器 - 单例模式"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._listeners: Dict[EventType, List[Callable]] = {}
        self._global_listeners: List[Callable] = []
    
    def on(self, event_type: EventType, callback: Callable):
        """
        注册事件监听器
        :param event_type: 事件类型
        :param callback: 回调函数 (event: Event) -> None
        """
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        self._listeners[event_type].append(callback)
    
    def off(self, event_type: EventType, callback: Callable):
        """移除事件监听器"""
        if event_type in self._listeners:
            if callback in self._listeners[event_type]:
                self._listeners[event_type].remove(callback)
    
    def on_any(self, callback: Callable):
        """注册全局事件监听器（监听所有事件）"""
        self._global_listeners.append(callback)
    
    def off_any(self, callback: Callable):
        """移除全局事件监听器"""
        if callback in self._global_listeners:
            self._global_listeners.remove(callback)
    
    def emit(self, event_type: EventType, data: Dict[str, Any] = None, source: Any = None):
        """
        触发事件
        :param event_type: 事件类型
        :param data: 事件数据
        :param source: 事件源
        """
        event = Event(event_type, data, source)
        
        # 调用全局监听器
        for callback in self._global_listeners:
            try:
                callback(event)
                if event.cancelled:
                    return
            except Exception as e:
                print(f"[事件] 全局监听器错误: {e}")
        
        # 调用特定监听器
        if event_type in self._listeners:
            for callback in self._listeners[event_type]:
                try:
                    callback(event)
                    if event.cancelled:
                        return
                except Exception as e:
                    print(f"[事件] 监听器错误 ({event_type}): {e}")
    
    def once(self, event_type: EventType, callback: Callable):
        """注册一次性监听器"""
        def wrapper(event):
            callback(event)
            self.off(event_type, wrapper)
        
        self.on(event_type, wrapper)


# 便捷函数
def get_event_manager() -> EventManager:
    """获取事件管理器实例"""
    return EventManager()


def emit_event(event_type: EventType, data: Dict[str, Any] = None, source: Any = None):
    """触发事件的便捷函数"""
    get_event_manager().emit(event_type, data, source)


def on_event(event_type: EventType, callback: Callable):
    """注册监听器的便捷函数"""
    get_event_manager().on(event_type, callback)
