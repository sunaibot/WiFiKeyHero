# -*- coding: UTF-8 -*-
"""
WiFi钥匙侠 - 模块化重构版本
Author: 笑哈哈
Version: 1.0
"""
import sys
import os
import ctypes

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from ui.main_window import MainWindow
from ui.disclaimer_dialog import DisclaimerDialog
from core import WiFiCore, CrackEngine, PluginManager
from utils.audit_logger import get_audit_logger, AuditAction


def is_admin() -> bool:
    """检查是否以管理员权限运行（Windows）"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def main():
    """应用程序入口"""
    # 启用高DPI支持
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("WiFi钥匙侠")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("xiaohaha")
    
    # 设置应用图标
    icon_path = os.path.join(os.path.dirname(__file__), "resources", "icons", "app_icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    # 检查管理员权限
    if not is_admin():
        reply = QMessageBox.question(
            None,
            "权限提示",
            "⚠️ 检测到您没有以管理员权限运行！\n\n"
            "WiFi破解功能需要管理员权限才能正常工作。\n\n"
            "是否继续运行？（部分功能可能受限）",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.No:
            sys.exit(0)
    
    # 显示免责声明
    disclaimer = DisclaimerDialog()
    if disclaimer.exec() != QDialog.Accepted:
        sys.exit(0)
    
    # 初始化核心组件
    wifi_core = WiFiCore()
    crack_engine = CrackEngine(wifi_core)
    plugin_manager = PluginManager()
    
    # 记录应用启动
    get_audit_logger().log(AuditAction.APP_START)
    
    # 创建主窗口
    window = MainWindow(wifi_core, crack_engine, plugin_manager)
    
    # 设置插件上下文（包含主窗口）
    plugin_manager.set_context({
        'wifi_core': wifi_core,
        'crack_engine': crack_engine,
        'app': app,
        'main_window': window
    })
    
    # 加载插件
    plugin_manager.load_plugins()
    
    # 显示主窗口
    window.show()
    
    # 运行应用
    exit_code = app.exec()
    
    # 记录应用退出
    get_audit_logger().log(AuditAction.APP_EXIT)
    
    # 清理
    plugin_manager.unload_all()
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
