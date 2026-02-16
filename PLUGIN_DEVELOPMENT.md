# WiFi钥匙侠 - 插件开发接口文档

## 目录
- [插件系统概述](#插件系统概述)
- [核心组件接口](#核心组件接口)
- [事件系统](#事件系统)
- [WiFi核心接口](#wifi核心接口)
- [破解引擎接口](#破解引擎接口)
- [配置管理接口](#配置管理接口)
- [AI功能接口](#ai功能接口)
- [完整示例](#完整示例)

---

## 插件系统概述

### 插件基类

所有插件必须继承自 `PluginInterface` 并实现以下方法：

```python
from core.plugin_manager import PluginInterface, MenuItem, ToolbarButton

class MyPlugin(PluginInterface):
    @property
    def name(self):
        """插件名称"""
        return "我的插件"
    
    @property
    def version(self):
        """插件版本"""
        return "1.0.0"
    
    @property
    def author(self):
        """插件作者"""
        return "作者名"
    
    @property
    def description(self):
        """插件描述"""
        return "插件功能描述"
    
    def initialize(self, context):
        """
        初始化插件
        :param context: 应用上下文字典
        """
        pass
    
    def execute(self, **kwargs):
        """执行插件功能"""
        pass
    
    def shutdown(self):
        """关闭插件（可选）"""
        pass
```

### 插件入口

每个插件文件末尾必须包含：

```python
def create_plugin():
    """创建插件实例"""
    return MyPlugin()
```

---

## 核心组件接口

### 1. 应用上下文 (context)

插件在 `initialize` 方法中接收的上下文字典包含：

```python
def initialize(self, context):
    # WiFi核心对象
    wifi_core = context.get('wifi_core')
    
    # 破解引擎对象
    crack_engine = context.get('crack_engine')
    
    # 主窗口对象
    main_window = context.get('main_window')
    
    # 应用对象
    app = context.get('app')
```

### 2. 菜单和工具栏

插件可以添加菜单项和工具栏按钮：

```python
@property
def menu_items(self):
    """返回菜单项列表"""
    return [
        MenuItem(
            id="my_menu_item",
            label="菜单项名称",
            callback=self.my_callback,
            parent="工具",  # 父菜单，可选值: 文件, 工具, 视图, 帮助
            order=1  # 排序权重
        )
    ]

@property
def toolbar_buttons(self):
    """返回工具栏按钮列表"""
    return [
        ToolbarButton(
            id="my_toolbar_btn",
            label="🔧",
            tooltip="按钮提示",
            callback=self.my_callback,
            order=1
        )
    ]

def my_callback(self):
    """回调函数"""
    QMessageBox.information(None, "提示", "按钮被点击了！")
```

---

## 事件系统

### 事件类型

所有可用的事件类型定义在 `core.event_system.EventType`：

```python
from core.event_system import EventType, get_event_manager

# 注册事件监听
self.register_event_listener(EventType.SCAN_STARTED, self.on_scan_started)
self.register_event_listener(EventType.SCAN_COMPLETED, self.on_scan_completed)
self.register_event_listener(EventType.WIFI_SELECTED, self.on_wifi_selected)
self.register_event_listener(EventType.CRACK_STARTED, self.on_crack_started)
self.register_event_listener(EventType.CRACK_PROGRESS, self.on_crack_progress)
self.register_event_listener(EventType.CRACK_FINISHED, self.on_crack_finished)
self.register_event_listener(EventType.CRACK_SUCCESS, self.on_crack_success)
self.register_event_listener(EventType.CRACK_FAILED, self.on_crack_failed)
self.register_event_listener(EventType.PLUGIN_LOADED, self.on_plugin_loaded)
```

### 事件回调示例

```python
def on_scan_completed(self, event):
    """
    扫描完成事件
    :param event: 事件数据字典
    """
    networks = event.get('networks', [])
    print(f"扫描完成，发现 {len(networks)} 个WiFi")

def on_wifi_selected(self, event):
    """
    WiFi选择事件
    :param event: {'ssid': 'WiFi名称', 'bssid': 'MAC地址'}
    """
    ssid = event.get('ssid')
    print(f"已选择WiFi: {ssid}")

def on_crack_progress(self, event):
    """
    破解进度事件
    :param event: {'ssid': 'WiFi名', 'current': 当前序号, 'password': '密码', 'total': 总数}
    """
    ssid = event.get('ssid')
    current = event.get('current')
    total = event.get('total')
    print(f"{ssid}: {current}/{total}")

def on_crack_success(self, event):
    """
    破解成功事件
    :param event: {'ssid': 'WiFi名', 'password': '密码'}
    """
    ssid = event.get('ssid')
    password = event.get('password')
    print(f"🎉 {ssid} 破解成功: {password}")

def on_crack_failed(self, event):
    """
    破解失败事件
    :param event: {'ssid': 'WiFi名', 'reason': '失败原因'}
    """
    ssid = event.get('ssid')
    reason = event.get('reason')
    print(f"❌ {ssid} 破解失败: {reason}")
```

### 发送事件

```python
from core.event_system import emit_event

# 发送自定义事件
emit_event('MY_CUSTOM_EVENT', {'data': '自定义数据'})
```

---

## WiFi核心接口

### WiFiCore 类

位置：`core.wifi_core.WiFiCore`

```python
class WiFiCore:
    # 扫描WiFi
    def scan_wifi(self):
        """
        扫描周围的WiFi网络
        :return: 网络列表
        """
        pass
    
    # 获取已扫描的网络
    def get_scanned_networks(self):
        """
        获取最近扫描到的WiFi网络
        :return: 网络字典 {ssid: Network}
        """
        pass
    
    # 选择WiFi
    def select_network(self, ssid):
        """
        选择指定的WiFi网络
        :param ssid: WiFi名称
        """
        pass
    
    # 获取选中的网络
    def get_selected_network(self):
        """
        获取当前选中的网络
        :return: Network对象或None
        """
        pass
    
    # 刷新网卡
    def refresh_interfaces(self):
        """
        刷新网卡列表
        :return: 网卡列表
        """
        pass
    
    # 设置日志回调
    def set_log_callback(self, callback):
        """
        设置日志回调函数
        :param callback: 回调函数，签名: callback(message, level)
        """
        pass
```

### Network 对象

```python
class Network:
    ssid: str        # WiFi名称
    bssid: str       # MAC地址
    signal: int      # 信号强度 (dBm)
    auth: str        # 认证类型
    cipher: str      # 加密类型
    akm: str         # 密钥管理类型
```

### 插件中使用示例

```python
def initialize(self, context):
    self.wifi_core = context.get('wifi_core')
    
    # 扫描WiFi
    networks = self.wifi_core.scan_wifi()
    
    # 获取选中的网络
    selected = self.wifi_core.get_selected_network()
    if selected:
        print(f"当前选中: {selected.ssid}, 信号: {selected.signal}")
```

---

## 破解引擎接口

### CrackEngine 类

位置：`core.crack_engine.CrackEngine`

```python
class CrackEngine:
    # 密码列表
    password_list: List[str]
    
    # 密码文件
    password_file: str
    
    # 加载密码文件
    def load_password_file(self, file_path):
        """
        加载密码字典文件
        :param file_path: 文件路径
        :return: 密码数量
        """
        pass
    
    # 开始破解
    def start_crack(self, ssid_list, password_list=None):
        """
        开始破解指定的WiFi列表
        :param ssid_list: WiFi名称列表
        :param password_list: 密码列表（可选，不提供则使用当前加载的）
        """
        pass
    
    # 暂停破解
    def pause_crack(self):
        """暂停破解"""
        pass
    
    # 继续破解
    def resume_crack(self):
        """继续破解"""
        pass
    
    # 停止破解
    def stop_crack(self):
        """停止破解"""
        pass
    
    # 获取破解状态
    def get_crack_status(self):
        """
        获取当前破解状态
        :return: 状态字典
        """
        pass
```

### 插件中使用示例

```python
def initialize(self, context):
    self.crack_engine = context.get('crack_engine')
    
    # 加载自定义密码本
    self.crack_engine.load_password_file("my_passwords.txt")
    
    # 或者直接设置密码列表
    self.crack_engine.password_list = ["password1", "password2", "password3"]
    self.crack_engine.password_file = "<自定义>"
    
    # 开始破解
    self.crack_engine.start_crack(["WiFi1", "WiFi2"])
```

---

## 配置管理接口

### ConfigManager 类

位置：`utils.config.ConfigManager`

```python
from utils.config import ConfigManager, get_config_manager

class ConfigManager:
    # 获取配置
    def get(self, key, default=None):
        """
        获取配置值
        :param key: 配置键
        :param default: 默认值
        :return: 配置值
        """
        pass
    
    # 设置配置
    def set(self, key, value):
        """
        设置配置值
        :param key: 配置键
        :param value: 配置值
        """
        pass
    
    # 保存配置
    def save(self):
        """保存配置到文件"""
        pass
    
    # 加载配置
    def load(self):
        """从文件加载配置"""
        pass
```

### 插件中使用示例

```python
def initialize(self, context):
    from utils.config import get_config_manager
    self.config_manager = get_config_manager()
    
    # 获取配置
    theme = self.config_manager.get('theme', 'light')
    
    # 设置配置
    self.config_manager.set('my_plugin_enabled', True)
    
    # 保存配置
    self.config_manager.save()
```

---

## AI功能接口

### AIClient 类

位置：`utils.ai_client.AIClient`

```python
from utils.ai_client import get_ai_client, AIConfig, AIServiceType

class AIClient:
    # 检查是否已配置
    def is_configured(self):
        """检查是否已配置AI服务"""
        pass
    
    # 设置配置
    def set_config(self, config: AIConfig):
        """设置AI配置"""
        pass
    
    # 聊天对话
    def chat(self, messages, callback=None, **kwargs):
        """
        发送聊天请求
        :param messages: 消息列表 [{"role": "user", "content": "..."}]
        :param callback: 异步回调函数
        :return: AIResponse对象
        """
        pass
```

### AIConfig 配置

```python
config = AIConfig(
    api_key="your-api-key",
    service_type=AIServiceType.DEEPSEEK,
    base_url="https://api.deepseek.com/v1",
    model="deepseek-chat",
    max_tokens=2048,
    temperature=0.7
)
```

### 支持的服务类型

- `AIServiceType.DEEPSEEK` - DeepSeek
- `AIServiceType.OPENAI` - OpenAI
- `AIServiceType.QWEN` - 通义千问

### AI密码推荐

位置：`utils.ai_password_recommender`

```python
from utils.ai_password_recommender import (
    get_password_recommender, WiFiInfo, PasswordRecommendation
)

class AIPasswordRecommender:
    # 推荐密码
    def recommend_passwords(self, wifi_info, count=20, callback=None):
        """
        推荐密码
        :param wifi_info: WiFiInfo对象
        :param count: 推荐数量
        :param callback: 异步回调
        :return: PasswordRecommendation列表
        """
        pass
    
    # 分析密码模式
    def analyze_password_patterns(self, success_passwords, callback=None):
        """
        分析成功密码的模式
        :param success_passwords: 成功密码列表
        :param callback: 异步回调
        :return: 分析结果字典
        """
        pass
    
    # 生成破解策略
    def generate_cracking_strategy(self, wifi_info, callback=None):
        """
        生成破解策略
        :param wifi_info: WiFiInfo对象
        :param callback: 异步回调
        :return: 策略字典
        """
        pass
```

### 使用示例

```python
def my_function(self):
    # 获取AI客户端
    ai_client = get_ai_client()
    
    # 检查是否已配置
    if not ai_client.is_configured():
        QMessageBox.warning(None, "提示", "请先配置AI服务！")
        return
    
    # 同步调用
    response = ai_client.chat([
        {"role": "user", "content": "你好"}
    ])
    
    if response.success:
        print(response.content)
    
    # 异步调用
    def on_response(response):
        if response.success:
            print(response.content)
    
    ai_client.chat([
        {"role": "user", "content": "你好"}
    ], callback=on_response)
    
    # AI密码推荐
    recommender = get_password_recommender()
    wifi_info = WiFiInfo(
        ssid="TP-LINK_1234",
        security_type="WPA2PSK"
    )
    
    recommendations = recommender.recommend_passwords(wifi_info, count=20)
    for rec in recommendations:
        print(f"{rec.password} - {rec.confidence:.0%} - {rec.reason}")
```

---

## 完整示例

### 示例1: 自定义密码生成插件

```python
# -*- coding: UTF-8 -*-
"""
自定义密码生成插件示例
"""
from typing import List
from PySide6.QtWidgets import QMessageBox, QDialog, QVBoxLayout, QPushButton

from core.plugin_manager import PluginInterface, MenuItem
from core.event_system import EventType


class MyPasswordGenerator(PluginInterface):
    """自定义密码生成器"""
    
    @property
    def name(self):
        return "自定义密码生成器"
    
    @property
    def version(self):
        return "1.0.0"
    
    @property
    def author(self):
        return "开发者"
    
    @property
    def description(self):
        return "生成自定义模式的密码"
    
    def __init__(self):
        self.wifi_core = None
        self.crack_engine = None
        self.main_window = None
    
    @property
    def menu_items(self):
        return [
            MenuItem(
                id="custom_pwd_gen",
                label="🎨 自定义密码生成",
                callback=self.show_generator,
                parent="工具",
                order=5
            )
        ]
    
    def initialize(self, context):
        self.wifi_core = context.get('wifi_core')
        self.crack_engine = context.get('crack_engine')
        self.main_window = context.get('main_window')
        
        # 监听破解成功事件
        self.register_event_listener(EventType.CRACK_SUCCESS, self.on_success)
    
    def on_success(self, event):
        """破解成功时记录"""
        ssid = event.get('ssid')
        password = event.get('password')
        print(f"记录成功密码: {ssid} - {password}")
    
    def show_generator(self):
        """显示生成器"""
        # 生成一些密码
        passwords = self._generate_passwords()
        
        # 使用这些密码
        if passwords and self.crack_engine:
            self.crack_engine.password_list = passwords
            self.crack_engine.password_file = "<自定义生成>"
            
            QMessageBox.information(
                self.main_window, "成功",
                f"已生成 {len(passwords)} 个自定义密码"
            )
    
    def _generate_passwords(self) -> List[str]:
        """生成自定义密码"""
        passwords = []
        # 这里实现你的密码生成逻辑
        for i in range(10):
            passwords.append(f"custom{i:04d}")
        return passwords
    
    def execute(self, **kwargs):
        self.show_generator()
    
    def shutdown(self):
        pass


def create_plugin():
    return MyPasswordGenerator()
```

### 示例2: AI增强插件

```python
# -*- coding: UTF-8 -*-
"""
AI增强插件示例
"""
from PySide6.QtWidgets import QMessageBox

from core.plugin_manager import PluginInterface, MenuItem
from utils.ai_client import get_ai_client
from utils.ai_password_recommender import get_password_recommender, WiFiInfo


class AIEnhancedPlugin(PluginInterface):
    """AI增强插件"""
    
    @property
    def name(self):
        return "AI增强"
    
    @property
    def version(self):
        return "1.0.0"
    
    @property
    def author(self):
        return "开发者"
    
    @property
    def description(self):
        return "使用AI增强破解功能"
    
    def __init__(self):
        self.wifi_core = None
        self.crack_engine = None
        self.main_window = None
    
    @property
    def menu_items(self):
        return [
            MenuItem(
                id="ai_analyze_history",
                label="📊 AI分析历史",
                callback=self.analyze_history,
                parent="工具",
                order=20
            )
        ]
    
    def initialize(self, context):
        self.wifi_core = context.get('wifi_core')
        self.crack_engine = context.get('crack_engine')
        self.main_window = context.get('main_window')
    
    def analyze_history(self):
        """分析历史记录"""
        ai_client = get_ai_client()
        
        if not ai_client.is_configured():
            QMessageBox.warning(self.main_window, "提示", "请先配置AI服务！")
            return
        
        # 获取历史成功密码（示例）
        success_passwords = ["password1", "password2", "password3"]
        
        # 分析密码模式
        recommender = get_password_recommender()
        analysis = recommender.analyze_password_patterns(success_passwords)
        
        QMessageBox.information(
            self.main_window, "分析结果",
            str(analysis)
        )
    
    def execute(self, **kwargs):
        self.analyze_history()
    
    def shutdown(self):
        pass


def create_plugin():
    return AIEnhancedPlugin()
```

---

## 更多资源

- 查看现有插件: `plugins/` 目录
- 插件基类: `core/plugin_manager.py`
- 事件系统: `core/event_system.py`
- AI客户端: `utils/ai_client.py`

祝你开发愉快！🚀
