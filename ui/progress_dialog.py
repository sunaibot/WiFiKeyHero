# -*- coding: UTF-8 -*-
"""
进度对话框
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QProgressBar, QPushButton, QTextEdit
)
from PySide6.QtCore import Qt


class ProgressDialog(QDialog):
    """进度对话框"""
    
    def __init__(self, title: str = "破解进度", parent=None):
        super().__init__(parent)
        
        self.setWindowTitle(title)
        self.setMinimumSize(500, 400)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)
        
        self._init_ui()
        
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 当前WiFi
        self.label_wifi = QLabel("当前破解: 未开始")
        self.label_wifi.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(self.label_wifi)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #ddd;
                border-radius: 5px;
                text-align: center;
                height: 30px;
                font-size: 12px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # 统计信息
        stats_layout = QHBoxLayout()
        
        self.label_attempted = QLabel("已尝试: 0")
        stats_layout.addWidget(self.label_attempted)
        
        self.label_total = QLabel("总密码: 0")
        stats_layout.addWidget(self.label_total)
        
        self.label_speed = QLabel("速度: 0/秒")
        stats_layout.addWidget(self.label_speed)
        
        stats_layout.addStretch()
        layout.addLayout(stats_layout)
        
        # 当前密码
        self.label_current = QLabel("当前密码: -")
        self.label_current.setStyleSheet("color: #666; font-family: monospace;")
        layout.addWidget(self.label_current)
        
        # 日志区域
        self.text_log = QTextEdit()
        self.text_log.setReadOnly(True)
        self.text_log.setMaximumHeight(150)
        layout.addWidget(self.text_log)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_pause = QPushButton("⏸️ 暂停")
        btn_layout.addWidget(self.btn_pause)
        
        self.btn_stop = QPushButton("⏹️ 停止")
        btn_layout.addWidget(self.btn_stop)
        
        layout.addLayout(btn_layout)
        
    def set_wifi_name(self, name: str):
        """设置当前WiFi名称"""
        self.label_wifi.setText(f"当前破解: {name}")
        
    def set_progress(self, current: int, total: int):
        """设置进度"""
        if total > 0:
            percent = int((current / total) * 100)
            self.progress_bar.setValue(percent)
            self.progress_bar.setFormat(f"{current}/{total} ({percent}%)")
            
        self.label_attempted.setText(f"已尝试: {current}")
        self.label_total.setText(f"总密码: {total}")
        
    def set_current_password(self, password: str):
        """设置当前尝试的密码"""
        self.label_current.setText(f"当前密码: {password}")
        
    def add_log(self, message: str, color: str = "black"):
        """添加日志"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        html = f"<span style='color:{color};'>[{timestamp}] {message}</span><br>"
        self.text_log.append(html)
