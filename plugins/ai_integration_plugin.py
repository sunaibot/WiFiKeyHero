# -*- coding: UTF-8 -*-
"""
AI集成插件 - 集成大模型AI功能
"""
from typing import List, Dict, Any
from PySide6.QtWidgets import QMessageBox, QDialog

from core.plugin_manager import PluginInterface, MenuItem, ToolbarButton
from core.event_system import EventType
from ui.ai_assistant_dialog import AIAssistantDialog
from ui.ai_password_recommend_dialog import AIPasswordRecommendDialog
from utils.ai_password_recommender import WiFiInfo


class AIIntegrationPlugin(PluginInterface):
    """AI集成插件"""

    @property
    def name(self):
        return "AI集成"

    @property
    def version(self):
        return "1.0.0"

    @property
    def author(self):
        return "笑哈哈"

    @property
    def description(self):
        return "集成大模型AI功能，支持智能密码推荐、AI助手、密码分析等"

    def __init__(self):
        self.wifi_core = None
        self.crack_engine = None
        self.main_window = None

    @property
    def menu_items(self):
        """插件提供的菜单项"""
        return [
            MenuItem(
                id="ai_assistant",
                label="🤖 AI助手",
                callback=self.show_ai_assistant,
                parent="工具",
                order=10
            ),
            MenuItem(
                id="ai_password_recommend",
                label="🧠 AI密码推荐",
                callback=self.show_password_recommend,
                parent="工具",
                order=11
            ),
        ]

    @property
    def toolbar_buttons(self):
        """插件提供的工具栏按钮"""
        return [
            ToolbarButton(
                id="ai_toolbar",
                label="🤖",
                tooltip="AI助手",
                callback=self.show_ai_assistant,
                order=10
            ),
        ]

    def initialize(self, context):
        """初始化插件"""
        self.wifi_core = context.get('wifi_core')
        self.crack_engine = context.get('crack_engine')
        self.main_window = context.get('main_window')

        # 注册事件监听
        self.register_event_listener(EventType.SCAN_COMPLETED, self.on_scan_completed)

        print("[AI插件] 已初始化")

    def on_scan_completed(self, event):
        """扫描完成事件处理"""
        pass

    def show_ai_assistant(self):
        """显示AI助手"""
        dialog = AIAssistantDialog(self.main_window)
        dialog.exec()

    def show_password_recommend(self):
        """显示密码推荐"""
        # 尝试获取当前选中的WiFi
        default_ssid = ""
        wifi_info = None
        scanned_wifi_list = []

        # 从主窗口获取扫描到的WiFi列表
        if self.main_window:
            if hasattr(self.main_window, '_last_scanned_networks'):
                networks = self.main_window._last_scanned_networks
                securities = getattr(self.main_window, '_last_scanned_securities', {})
                for ssid, network in networks.items():
                    wifi_dict = {
                        'ssid': ssid,
                        'signal': getattr(network, 'signal', 0),
                        'security': securities.get(ssid, '')
                    }
                    scanned_wifi_list.append(wifi_dict)

        # 尝试获取当前选中的WiFi
        if self.wifi_core and hasattr(self.wifi_core, '_selected_network'):
            selected = self.wifi_core._selected_network
            if selected:
                default_ssid = selected.ssid
                wifi_info = WiFiInfo(
                    ssid=selected.ssid,
                    bssid=selected.bssid if hasattr(selected, 'bssid') else "",
                    signal_strength=selected.signal if hasattr(selected, 'signal') else 0,
                    security_type=selected.auth if hasattr(selected, 'auth') else ""
                )

        dialog = AIPasswordRecommendDialog(self.main_window, default_ssid, wifi_info, scanned_wifi_list)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            passwords = dialog.get_passwords()
            if passwords and self.crack_engine:
                # 使用推荐的密码作为临时密码本
                self.crack_engine.password_list = passwords
                self.crack_engine.password_file = "<AI推荐>"

                QMessageBox.information(
                    self.main_window, "成功",
                    f"已加载 {len(passwords)} 个AI推荐的密码"
                )

    def execute(self, **kwargs):
        """执行插件功能"""
        action = kwargs.get('action', 'assistant')
        if action == 'recommend':
            self.show_password_recommend()
        else:
            self.show_ai_assistant()

    def shutdown(self):
        """关闭插件"""
        print("[AI插件] 已关闭")


# 插件入口点
def create_plugin():
    """创建插件实例"""
    return AIIntegrationPlugin()
