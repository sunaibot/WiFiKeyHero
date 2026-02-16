# -*- coding: UTF-8 -*-
"""
插件管理器 - 支持插件化开发
集成事件系统和菜单扩展机制
"""
import os
import sys
import importlib
import importlib.util
from typing import Dict, List, Type, Optional, Callable, Any
from abc import ABC, abstractmethod
from dataclasses import dataclass

from .event_system import EventManager, EventType, get_event_manager


@dataclass
class MenuItem:
    """菜单项定义"""
    id: str
    label: str
    callback: Callable
    icon: str = None
    shortcut: str = None
    parent: str = None  # 父菜单ID，None表示根菜单
    order: int = 0  # 排序权重


@dataclass
class ToolbarButton:
    """工具栏按钮定义"""
    id: str
    label: str
    callback: Callable
    icon: str = None
    tooltip: str = None
    order: int = 0


class PluginInterface(ABC):
    """插件接口基类 - 所有插件必须实现"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """插件名称"""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """插件版本"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """插件描述"""
        pass
    
    @property
    def author(self) -> str:
        """插件作者"""
        return "Unknown"
    
    @property
    def menu_items(self) -> List[MenuItem]:
        """
        插件提供的菜单项
        子类可以重写此方法添加菜单项
        """
        return []
    
    @property
    def toolbar_buttons(self) -> List[ToolbarButton]:
        """
        插件提供的工具栏按钮
        子类可以重写此方法添加工具栏按钮
        """
        return []
    
    @abstractmethod
    def initialize(self, context: dict):
        """
        初始化插件
        :param context: 应用上下文，包含核心组件
        """
        pass
    
    @abstractmethod
    def execute(self, **kwargs):
        """执行插件功能"""
        pass
    
    def shutdown(self):
        """关闭插件 - 可选实现"""
        pass
    
    def register_event_listener(self, event_type: EventType, callback: Callable):
        """
        注册事件监听器
        :param event_type: 事件类型
        :param callback: 回调函数
        """
        get_event_manager().on(event_type, callback)
    
    def unregister_event_listener(self, event_type: EventType, callback: Callable):
        """移除事件监听器"""
        get_event_manager().off(event_type, callback)


class PluginManager:
    """插件管理器 - 低耦合的插件系统"""
    
    def __init__(self, plugin_dir: str = 'plugins'):
        self.plugin_dir = plugin_dir
        self._plugins: Dict[str, PluginInterface] = {}
        self._hooks: Dict[str, List[callable]] = {}
        self._context = {}
        self._event_manager = get_event_manager()
        
        # 菜单和工具栏注册表
        self._menu_items: Dict[str, List[MenuItem]] = {}
        self._toolbar_buttons: Dict[str, List[ToolbarButton]] = {}
        
    def set_context(self, context: dict):
        """设置应用上下文"""
        self._context = context
    
    def load_plugins(self):
        """加载所有插件"""
        if not os.path.exists(self.plugin_dir):
            os.makedirs(self.plugin_dir)
            return
        
        for filename in os.listdir(self.plugin_dir):
            if filename.endswith('.py') and not filename.startswith('_'):
                plugin_name = filename[:-3]
                self._load_plugin(plugin_name)
        
        # 触发插件加载完成事件
        self._event_manager.emit(
            EventType.PLUGIN_LOADED,
            {'count': len(self._plugins), 'plugins': list(self._plugins.keys())}
        )
    
    def _load_plugin(self, plugin_name: str) -> bool:
        """加载单个插件"""
        try:
            plugin_path = os.path.join(self.plugin_dir, f'{plugin_name}.py')
            spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[plugin_name] = module
            spec.loader.exec_module(module)
            
            # 查找插件类
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, PluginInterface) and 
                    attr != PluginInterface):
                    
                    plugin_instance = attr()
                    plugin_instance.initialize(self._context)
                    self._plugins[plugin_name] = plugin_instance
                    
                    # 注册插件的菜单项
                    self._register_plugin_menus(plugin_name, plugin_instance)
                    
                    # 注册插件的工具栏按钮
                    self._register_plugin_toolbar(plugin_name, plugin_instance)
                    
                    print(f"[插件] 已加载: {plugin_instance.name} v{plugin_instance.version}")
                    return True
            
            return False
        except Exception as e:
            print(f"[插件] 加载失败 {plugin_name}: {e}")
            return False
    
    def _register_plugin_menus(self, plugin_name: str, plugin: PluginInterface):
        """注册插件的菜单项"""
        menu_items = plugin.menu_items
        if menu_items:
            self._menu_items[plugin_name] = menu_items
    
    def _register_plugin_toolbar(self, plugin_name: str, plugin: PluginInterface):
        """注册插件的工具栏按钮"""
        buttons = plugin.toolbar_buttons
        if buttons:
            self._toolbar_buttons[plugin_name] = buttons
    
    def get_menu_items(self) -> Dict[str, List[MenuItem]]:
        """获取所有插件注册的菜单项"""
        return self._menu_items.copy()
    
    def get_toolbar_buttons(self) -> Dict[str, List[ToolbarButton]]:
        """获取所有插件注册的工具栏按钮"""
        return self._toolbar_buttons.copy()
    
    def get_all_menu_items_flat(self) -> List[MenuItem]:
        """获取所有菜单项（扁平化列表）"""
        items = []
        for plugin_items in self._menu_items.values():
            items.extend(plugin_items)
        return sorted(items, key=lambda x: x.order)
    
    def get_all_toolbar_buttons_flat(self) -> List[ToolbarButton]:
        """获取所有工具栏按钮（扁平化列表）"""
        buttons = []
        for plugin_buttons in self._toolbar_buttons.values():
            buttons.extend(plugin_buttons)
        return sorted(buttons, key=lambda x: x.order)
    
    def get_plugin(self, name: str) -> Optional[PluginInterface]:
        """获取插件实例"""
        return self._plugins.get(name)
    
    def list_plugins(self) -> List[Dict]:
        """列出所有插件信息"""
        return [
            {
                'name': plugin.name,
                'version': plugin.version,
                'description': plugin.description,
                'author': plugin.author,
                'has_menu': plugin_name in self._menu_items,
                'has_toolbar': plugin_name in self._toolbar_buttons
            }
            for plugin_name, plugin in self._plugins.items()
        ]
    
    def execute_plugin(self, name: str, **kwargs):
        """执行指定插件"""
        plugin = self._plugins.get(name)
        if plugin:
            return plugin.execute(**kwargs)
        raise ValueError(f"插件不存在: {name}")
    
    def register_hook(self, event: str, callback: callable):
        """注册事件钩子"""
        if event not in self._hooks:
            self._hooks[event] = []
        self._hooks[event].append(callback)
    
    def trigger_hook(self, event: str, **kwargs):
        """触发事件钩子"""
        for callback in self._hooks.get(event, []):
            try:
                callback(**kwargs)
            except Exception as e:
                print(f"[钩子] 执行失败 {event}: {e}")
    
    def unload_plugin(self, name: str):
        """卸载插件"""
        plugin = self._plugins.pop(name, None)
        if plugin:
            # 移除菜单项
            self._menu_items.pop(name, None)
            # 移除工具栏按钮
            self._toolbar_buttons.pop(name, None)
            # 关闭插件
            plugin.shutdown()
            
            # 触发事件
            self._event_manager.emit(
                EventType.PLUGIN_UNLOADED,
                {'plugin_name': name}
            )
    
    def unload_all(self):
        """卸载所有插件"""
        for name in list(self._plugins.keys()):
            self.unload_plugin(name)
    
    def list_available_plugins(self) -> List[Dict]:
        """列出所有可用插件（包括未加载的）"""
        available = []
        
        if not os.path.exists(self.plugin_dir):
            return available
        
        for filename in os.listdir(self.plugin_dir):
            if filename.endswith('.py') and not filename.startswith('_'):
                plugin_name = filename[:-3]
                plugin_info = self._get_plugin_info_from_file(plugin_name)
                
                if plugin_info:
                    plugin_info['loaded'] = plugin_name in self._plugins
                    plugin_info['plugin_name'] = plugin_name
                    available.append(plugin_info)
        
        return available
    
    def _get_plugin_info_from_file(self, plugin_name: str) -> Optional[Dict]:
        """从插件文件中获取插件信息（不执行模块）"""
        try:
            plugin_path = os.path.join(self.plugin_dir, f'{plugin_name}.py')
            
            if not os.path.exists(plugin_path):
                return None
            
            with open(plugin_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            info = {
                'name': plugin_name,
                'version': '0.0.0',
                'description': '',
                'author': 'Unknown'
            }
            
            import ast
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    for base in node.bases:
                        if isinstance(base, ast.Name) and base.id == 'PluginInterface':
                            for item in node.body:
                                if isinstance(item, ast.FunctionDef):
                                    if item.name == 'name' and item.decorator_list:
                                        for dec in item.decorator_list:
                                            if isinstance(dec, ast.Name) and dec.id == 'property':
                                                for stmt in item.body:
                                                    if isinstance(stmt, ast.Return):
                                                        if isinstance(stmt.value, ast.Constant):
                                                            info['name'] = stmt.value.value
                                    elif item.name == 'version' and item.decorator_list:
                                        for dec in item.decorator_list:
                                            if isinstance(dec, ast.Name) and dec.id == 'property':
                                                for stmt in item.body:
                                                    if isinstance(stmt, ast.Return):
                                                        if isinstance(stmt.value, ast.Constant):
                                                            info['version'] = stmt.value.value
                                    elif item.name == 'description' and item.decorator_list:
                                        for dec in item.decorator_list:
                                            if isinstance(dec, ast.Name) and dec.id == 'property':
                                                for stmt in item.body:
                                                    if isinstance(stmt, ast.Return):
                                                        if isinstance(stmt.value, ast.Constant):
                                                            info['description'] = stmt.value.value
                                    elif item.name == 'author' and item.decorator_list:
                                        for dec in item.decorator_list:
                                            if isinstance(dec, ast.Name) and dec.id == 'property':
                                                for stmt in item.body:
                                                    if isinstance(stmt, ast.Return):
                                                        if isinstance(stmt.value, ast.Constant):
                                                            info['author'] = stmt.value.value
                            break
            
            return info
        except Exception as e:
            print(f"[插件] 解析插件信息失败 {plugin_name}: {e}")
            return {
                'name': plugin_name,
                'version': '0.0.0',
                'description': '无法解析插件信息',
                'author': 'Unknown'
            }
    
    def load_plugin_by_name(self, plugin_name: str) -> bool:
        """通过名称加载插件"""
        if plugin_name in self._plugins:
            return True
        return self._load_plugin(plugin_name)
