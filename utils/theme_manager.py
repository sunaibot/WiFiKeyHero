# -*- coding: UTF-8 -*-
"""
主题管理器 - 支持暗黑/亮色主题切换
"""
from enum import Enum
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QPalette, QColor


class Theme(Enum):
    """主题枚举"""
    LIGHT = "light"
    DARK = "dark"


class ThemeManager(QObject):
    """主题管理器"""
    
    theme_changed = Signal(Theme)
    
    def __init__(self):
        super().__init__()
        self._current_theme = Theme.LIGHT
        self._load_theme()
    
    def _load_theme(self):
        """从配置加载主题"""
        try:
            from utils.config import ConfigManager
            config = ConfigManager()
            theme_str = config.get("theme", "light")
            self._current_theme = Theme(theme_str)
        except:
            self._current_theme = Theme.LIGHT
    
    def _save_theme(self):
        """保存主题到配置"""
        try:
            from utils.config import ConfigManager
            config = ConfigManager()
            config.set("theme", self._current_theme.value)
        except:
            pass
    
    def get_current_theme(self) -> Theme:
        """获取当前主题"""
        return self._current_theme
    
    def set_theme(self, theme: Theme):
        """设置主题"""
        if theme != self._current_theme:
            self._current_theme = theme
            self._save_theme()
            self._apply_theme()
            self.theme_changed.emit(theme)
    
    def toggle_theme(self):
        """切换主题"""
        if self._current_theme == Theme.LIGHT:
            self.set_theme(Theme.DARK)
        else:
            self.set_theme(Theme.LIGHT)
    
    def _apply_theme(self):
        """应用主题到应用程序"""
        app = QApplication.instance()
        if not app:
            return
        
        if self._current_theme == Theme.DARK:
            self._apply_dark_theme(app)
        else:
            self._apply_light_theme(app)
    
    def _apply_dark_theme(self, app):
        """应用暗黑主题"""
        palette = QPalette()
        
        # 基础颜色
        window_color = QColor(53, 53, 53)
        window_text_color = QColor(255, 255, 255)
        base_color = QColor(25, 25, 25)
        alternate_base_color = QColor(66, 66, 66)
        tool_tip_base_color = QColor(53, 53, 53)
        tool_tip_text_color = QColor(255, 255, 255)
        text_color = QColor(255, 255, 255)
        button_color = QColor(53, 53, 53)
        button_text_color = QColor(255, 255, 255)
        bright_text_color = QColor(255, 0, 0)
        link_color = QColor(42, 130, 218)
        highlight_color = QColor(42, 130, 218)
        highlighted_text_color = QColor(0, 0, 0)
        
        palette.setColor(QPalette.ColorRole.Window, window_color)
        palette.setColor(QPalette.ColorRole.WindowText, window_text_color)
        palette.setColor(QPalette.ColorRole.Base, base_color)
        palette.setColor(QPalette.ColorRole.AlternateBase, alternate_base_color)
        palette.setColor(QPalette.ColorRole.ToolTipBase, tool_tip_base_color)
        palette.setColor(QPalette.ColorRole.ToolTipText, tool_tip_text_color)
        palette.setColor(QPalette.ColorRole.Text, text_color)
        palette.setColor(QPalette.ColorRole.Button, button_color)
        palette.setColor(QPalette.ColorRole.ButtonText, button_text_color)
        palette.setColor(QPalette.ColorRole.BrightText, bright_text_color)
        palette.setColor(QPalette.ColorRole.Link, link_color)
        palette.setColor(QPalette.ColorRole.Highlight, highlight_color)
        palette.setColor(QPalette.ColorRole.HighlightedText, highlighted_text_color)
        
        # 禁用状态
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor(127, 127, 127))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor(127, 127, 127))
        
        app.setPalette(palette)
    
    def _apply_light_theme(self, app):
        """应用亮色主题"""
        app.setPalette(app.style().standardPalette())
    
    def get_stylesheet(self) -> str:
        """获取主题样式表"""
        if self._current_theme == Theme.DARK:
            return self._get_dark_stylesheet()
        else:
            return self._get_light_stylesheet()
    
    def _get_dark_stylesheet(self) -> str:
        """获取暗黑主题样式表"""
        return """
        QGroupBox {
            font-size: 12px;
            font-weight: 600;
            color: #e0e0e0;
            border: 2px solid #555;
            border-radius: 8px;
            margin-top: 8px;
            padding-top: 4px;
            background: #2d2d2d;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 8px;
            padding: 0 4px;
            color: #64b5f6;
        }
        
        QComboBox {
            padding: 6px 10px;
            border: 2px solid #555;
            border-radius: 6px;
            background: #3d3d3d;
            color: #e0e0e0;
            font-size: 12px;
            min-height: 18px;
        }
        QComboBox:hover {
            border-color: #64b5f6;
        }
        QComboBox::drop-down {
            border: none;
            width: 26px;
        }
        QComboBox QAbstractItemView {
            background: #3d3d3d;
            color: #e0e0e0;
            selection-background-color: #64b5f6;
            selection-color: white;
        }
        
        QTextEdit {
            background-color: #2d2d2d;
            border: 1px solid #555;
            border-radius: 5px;
            padding: 10px;
            color: #e0e0e0;
        }
        
        QProgressBar {
            border: 2px solid #555;
            border-radius: 6px;
            text-align: center;
            height: 20px;
            background: #3d3d3d;
            color: #e0e0e0;
        }
        QProgressBar::chunk {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #64b5f6, stop:1 #42a5f5);
            border-radius: 4px;
        }
        
        QTableWidget {
            background-color: #2d2d2d;
            alternate-background-color: #3d3d3d;
            gridline-color: #555;
            color: #e0e0e0;
        }
        QTableWidget::item:selected {
            background-color: #64b5f6;
            color: white;
        }
        QHeaderView::section {
            background-color: #3d3d3d;
            color: #e0e0e0;
            padding: 6px;
            border: 1px solid #555;
            font-weight: bold;
        }
        """
    
    def _get_light_stylesheet(self) -> str:
        """获取亮色主题样式表"""
        return ""


# 单例实例
_theme_manager_instance = None

def get_theme_manager() -> ThemeManager:
    """获取主题管理器单例"""
    global _theme_manager_instance
    if _theme_manager_instance is None:
        _theme_manager_instance = ThemeManager()
    return _theme_manager_instance
