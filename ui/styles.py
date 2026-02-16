# -*- coding: UTF-8 -*-
"""
样式表 - 现代化UI样式
"""


class StyleSheet:
    """样式表管理类"""
    
    # 主窗口样式
    MAIN_WINDOW = """
        QMainWindow {
            background-color: #f5f5f5;
        }
    """
    
    # 按钮样式
    BUTTON_PRIMARY = """
        QPushButton {
            background-color: #4CAF50;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
            font-size: 12px;
        }
        QPushButton:hover {
            background-color: #45a049;
        }
        QPushButton:pressed {
            background-color: #3d8b40;
        }
        QPushButton:disabled {
            background-color: #cccccc;
            color: #666666;
        }
    """
    
    BUTTON_SECONDARY = """
        QPushButton {
            background-color: #2196F3;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
            font-size: 12px;
        }
        QPushButton:hover {
            background-color: #0b7dda;
        }
        QPushButton:pressed {
            background-color: #095a9e;
        }
    """
    
    BUTTON_DANGER = """
        QPushButton {
            background-color: #f44336;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
            font-size: 12px;
        }
        QPushButton:hover {
            background-color: #da190b;
        }
        QPushButton:pressed {
            background-color: #b71c1c;
        }
    """
    
    # 输入框样式
    INPUT = """
        QLineEdit, QComboBox, QDoubleSpinBox {
            border: 2px solid #ddd;
            border-radius: 4px;
            padding: 6px;
            background-color: white;
            font-size: 12px;
        }
        QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
            border-color: #4CAF50;
        }
        QComboBox::drop-down {
            border: none;
            width: 30px;
        }
        QComboBox::down-arrow {
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 5px solid #666;
        }
    """
    
    # 文本区域样式
    TEXT_AREA = """
        QTextEdit {
            border: 2px solid #ddd;
            border-radius: 4px;
            padding: 8px;
            background-color: #fafafa;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 11px;
            line-height: 1.4;
        }
    """
    
    # 标签样式
    LABEL = """
        QLabel {
            font-size: 12px;
            color: #333;
        }
        QLabel#title {
            font-size: 16px;
            font-weight: bold;
            color: #2196F3;
        }
        QLabel#subtitle {
            font-size: 13px;
            color: #666;
        }
    """
    
    # 复选框样式
    CHECKBOX = """
        QCheckBox {
            font-size: 12px;
            spacing: 8px;
        }
        QCheckBox::indicator {
            width: 18px;
            height: 18px;
            border-radius: 3px;
            border: 2px solid #ddd;
        }
        QCheckBox::indicator:checked {
            background-color: #4CAF50;
            border-color: #4CAF50;
        }
        QCheckBox::indicator:checked::after {
            content: "✓";
            color: white;
            font-size: 12px;
        }
    """
    
    # 分组框样式
    GROUP_BOX = """
        QGroupBox {
            font-weight: bold;
            border: 2px solid #ddd;
            border-radius: 6px;
            margin-top: 12px;
            padding-top: 10px;
            font-size: 13px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
            color: #2196F3;
        }
    """
    
    # 滚动条样式
    SCROLLBAR = """
        QScrollBar:vertical {
            background-color: #f5f5f5;
            width: 12px;
            border-radius: 6px;
        }
        QScrollBar::handle:vertical {
            background-color: #c1c1c1;
            border-radius: 6px;
            min-height: 30px;
        }
        QScrollBar::handle:vertical:hover {
            background-color: #a8a8a8;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
    """
    
    # 对话框样式
    DIALOG = """
        QDialog {
            background-color: #ffffff;
        }
    """
    
    # 卡片样式（用于WiFi列表项）
    CARD = """
        QFrame#card {
            background-color: white;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 12px;
            margin: 4px;
        }
        QFrame#card:hover {
            border-color: #4CAF50;
            background-color: #f8fff8;
        }
    """
    
    @classmethod
    def get_all_styles(cls) -> str:
        """获取所有样式"""
        return (
            cls.MAIN_WINDOW +
            cls.INPUT +
            cls.TEXT_AREA +
            cls.LABEL +
            cls.CHECKBOX +
            cls.GROUP_BOX +
            cls.SCROLLBAR +
            cls.DIALOG +
            cls.CARD
        )
