# -*- coding: UTF-8 -*-
"""
免责声明对话框
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QCheckBox, QTextEdit, QScrollArea,
    QFrame, QApplication
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QTextCursor


class DisclaimerDialog(QDialog):
    """免责声明对话框"""
    
    accepted_signal = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("免责声明")
        self.setFixedSize(700, 600)
        self.setWindowFlags(Qt.Window | Qt.WindowTitleHint | Qt.CustomizeWindowHint)
        
        self._read_time_remaining = 8  # 8秒倒计时
        self._scrolled_to_bottom = False
        
        self._init_ui()
        self._start_countdown()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("⚠️ 免责声明")
        title_label.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)
        
        # 免责声明内容
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        self.disclaimer_text = QTextEdit()
        self.disclaimer_text.setReadOnly(True)
        self.disclaimer_text.setFont(QFont("Microsoft YaHei", 10))
        self.disclaimer_text.setStyleSheet("""
            QTextEdit {
                background-color: #fff8e1;
                border: 1px solid #ffc107;
                border-radius: 8px;
                padding: 15px;
                color: #333;
            }
        """)
        self.disclaimer_text.setHtml(self._get_disclaimer_content())
        self.disclaimer_text.verticalScrollBar().valueChanged.connect(self._on_scroll_changed)
        
        scroll.setWidget(self.disclaimer_text)
        layout.addWidget(scroll, 1)
        
        # 倒计时提示
        self.countdown_label = QLabel(f"请认真阅读以上声明 ({self._read_time_remaining}秒后可关闭)")
        self.countdown_label.setFont(QFont("Microsoft YaHei", 10))
        self.countdown_label.setAlignment(Qt.AlignCenter)
        self.countdown_label.setStyleSheet("color: #d32f2f; font-weight: bold;")
        layout.addWidget(self.countdown_label)
        
        # 复选框
        self.agree_checkbox = QCheckBox("我已认真阅读并同意以上免责声明")
        self.agree_checkbox.setFont(QFont("Microsoft YaHei", 11))
        self.agree_checkbox.setEnabled(False)
        self.agree_checkbox.stateChanged.connect(self._on_agree_changed)
        layout.addWidget(self.agree_checkbox)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.exit_button = QPushButton("退出程序")
        self.exit_button.setMinimumWidth(120)
        self.exit_button.setMinimumHeight(40)
        self.exit_button.setFont(QFont("Microsoft YaHei", 10))
        self.exit_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #b71c1c;
            }
        """)
        self.exit_button.clicked.connect(self._on_exit)
        button_layout.addWidget(self.exit_button)
        
        self.agree_button = QPushButton("同意并继续")
        self.agree_button.setMinimumWidth(140)
        self.agree_button.setMinimumHeight(40)
        self.agree_button.setFont(QFont("Microsoft YaHei", 10))
        self.agree_button.setEnabled(False)
        self.agree_button.setStyleSheet("""
            QPushButton {
                background-color: #4caf50;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #43a047;
            }
            QPushButton:pressed {
                background-color: #388e3c;
            }
            QPushButton:disabled {
                background-color: #9e9e9e;
                color: #616161;
            }
        """)
        self.agree_button.clicked.connect(self._on_agree_and_continue)
        button_layout.addWidget(self.agree_button)
        
        layout.addLayout(button_layout)
    
    def _get_disclaimer_content(self):
        """获取免责声明内容"""
        return """
        <h2 style="color: #d32f2f; text-align: center;">重要提示</h2>
        <p style="line-height: 1.8;">
            欢迎使用WiFi钥匙侠！在使用本软件前，请您务必认真阅读并理解以下免责声明。
        </p>
        
        <h3 style="color: #c62828;">1. 合法使用声明</h3>
        <p style="line-height: 1.8;">
            本软件仅供学习和研究网络安全技术使用，以及用于测试和验证您拥有合法使用权的WiFi网络。
            <strong style="color: #d32f2f;">严禁将本软件用于任何非法目的</strong>，包括但不限于：
        </p>
        <ul style="line-height: 1.8; margin-left: 20px;">
            <li>未经授权访问他人的WiFi网络</li>
            <li>侵犯他人的网络隐私或财产安全</li>
            <li>从事任何违反国家法律法规的行为</li>
        </ul>
        
        <h3 style="color: #c62828;">2. 责任豁免</h3>
        <p style="line-height: 1.8;">
            本软件的开发者（以下简称"开发者"）已尽力确保软件的安全性和可靠性，但不对以下情况承担任何责任：
        </p>
        <ul style="line-height: 1.8; margin-left: 20px;">
            <li>因使用本软件而导致的任何直接或间接损失</li>
            <li>因非法使用本软件而产生的任何法律责任</li>
            <li>因软件本身的缺陷或错误而导致的任何后果</li>
            <li>因第三方使用本软件而造成的任何损害</li>
        </ul>
        
        <h3 style="color: #c62828;">3. 用户承诺</h3>
        <p style="line-height: 1.8;">
            使用本软件即表示您承诺：
        </p>
        <ul style="line-height: 1.8; margin-left: 20px;">
            <li>仅在您拥有合法使用权的网络环境中使用本软件</li>
            <li>遵守您所在国家/地区的相关法律法规</li>
            <li>不将本软件用于任何非法或恶意目的</li>
            <li>对您使用本软件的行为承担全部责任</li>
        </ul>
        
        <h3 style="color: #c62828;">4. 软件性质</h3>
        <p style="line-height: 1.8;">
            本软件是一款专业网络安全学习工具，仅供学习和研究使用。开发者保留随时更新、修改或停止发布本软件的权利。本软件不是开源软件，未经授权不得复制、修改或分发。
        </p>
        
        <h3 style="color: #c62828;">5. 知识产权</h3>
        <p style="line-height: 1.8;">
            本软件的所有知识产权归开发者所有。未经开发者书面许可，不得复制、修改、分发本软件或其任何部分，不得将其用于商业用途。
        </p>
        
        <hr style="border: 1px solid #ffc107;">
        
        <p style="line-height: 1.8; text-align: center; font-weight: bold; color: #d32f2f;">
            如您不同意以上任何条款，请立即停止使用本软件。
            <br>
            使用本软件即表示您已完全理解并接受本免责声明的全部内容。
        </p>
        """
    
    def _start_countdown(self):
        """开始倒计时"""
        self._countdown_timer = QTimer()
        self._countdown_timer.timeout.connect(self._update_countdown)
        self._countdown_timer.start(1000)
    
    def _update_countdown(self):
        """更新倒计时"""
        self._read_time_remaining -= 1
        if self._read_time_remaining > 0:
            self.countdown_label.setText(f"请认真阅读以上声明 ({self._read_time_remaining}秒后可关闭)")
        else:
            self._countdown_timer.stop()
            self.countdown_label.setText("✓ 您已可以继续操作")
            self.countdown_label.setStyleSheet("color: #388e3c; font-weight: bold;")
            self.agree_checkbox.setEnabled(True)
            self._check_can_enable_agree_button()
    
    def _on_scroll_changed(self, value):
        """滚动变化事件"""
        scrollbar = self.disclaimer_text.verticalScrollBar()
        if value >= scrollbar.maximum() - 10:
            self._scrolled_to_bottom = True
            self._check_can_enable_agree_button()
    
    def _on_agree_changed(self, state):
        """同意复选框变化"""
        self._check_can_enable_agree_button()
    
    def _check_can_enable_agree_button(self):
        """检查是否可以启用同意按钮"""
        if self._read_time_remaining <= 0 and self._scrolled_to_bottom and self.agree_checkbox.isChecked():
            self.agree_button.setEnabled(True)
        else:
            self.agree_button.setEnabled(False)
    
    def _on_exit(self):
        """退出程序"""
        QApplication.quit()
    
    def _on_agree_and_continue(self):
        """同意并继续"""
        self.accept()
        self.accepted_signal.emit()
