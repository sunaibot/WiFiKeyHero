# -*- coding: UTF-8 -*-
"""
AI密码推荐对话框
"""
from typing import List, Dict
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QTextEdit, QMessageBox,
    QComboBox, QGroupBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QSpinBox, QProgressBar
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from utils.ai_password_recommender import (
    get_password_recommender, WiFiInfo, PasswordRecommendation
)


class PasswordRecommendThread(QThread):
    """密码推荐线程"""
    recommendations_ready = Signal(list)
    error_occurred = Signal(str)
    progress_updated = Signal(int, str)
    
    def __init__(self, wifi_info: WiFiInfo, count: int):
        super().__init__()
        self.wifi_info = wifi_info
        self.count = count
    
    def run(self):
        try:
            self.progress_updated.emit(30, "正在调用AI...")
            recommender = get_password_recommender()
            self.progress_updated.emit(50, "正在生成推荐...")
            recommendations = recommender.recommend_passwords(self.wifi_info, self.count)
            self.progress_updated.emit(100, "完成！")
            self.recommendations_ready.emit(recommendations)
        except Exception as e:
            self.error_occurred.emit(str(e))


class AIPasswordRecommendDialog(QDialog):
    """AI密码推荐对话框"""
    
    def __init__(self, parent=None, default_ssid: str = "", wifi_info: WiFiInfo = None, 
                 scanned_wifi_list: List[Dict] = None):
        super().__init__(parent)
        
        self.setWindowTitle("🧠 AI密码推荐")
        self.setMinimumSize(900, 650)
        
        self.recommendations: List[PasswordRecommendation] = []
        self.current_thread: PasswordRecommendThread = None
        self.scanned_wifi_list = scanned_wifi_list or []
        
        if wifi_info:
            self.wifi_info = wifi_info
        else:
            self.wifi_info = WiFiInfo(ssid=default_ssid)
        
        self._init_ui()
        
        if default_ssid:
            if hasattr(self, 'ssid_combo'):
                for i in range(self.ssid_combo.count()):
                    if self.ssid_combo.itemText(i) == default_ssid:
                        self.ssid_combo.setCurrentIndex(i)
                        break
            elif hasattr(self, 'ssid_input'):
                self.ssid_input.setText(default_ssid)
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # 标题
        title = QLabel("🧠 AI智能密码推荐")
        title_font = title.font()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # WiFi信息输入
        info_group = QGroupBox("📶 WiFi信息")
        info_layout = QVBoxLayout(info_group)
        
        # SSID
        ssid_layout = QHBoxLayout()
        ssid_layout.addWidget(QLabel("WiFi名称 (SSID):"))
        if self.scanned_wifi_list:
            self.ssid_combo = QComboBox()
            self.ssid_combo.setEditable(True)
            self.ssid_combo.addItem("—— 请选择或输入WiFi ——")
            for wifi in self.scanned_wifi_list:
                ssid = wifi.get('ssid', '')
                if ssid:
                    display_text = ssid
                    signal = wifi.get('signal', 0)
                    security = wifi.get('security', '')
                    if signal:
                        display_text += f" (信号: {signal}dBm)"
                    if security:
                        display_text += f" [{security}]"
                    self.ssid_combo.addItem(display_text, ssid)
            self.ssid_combo.currentIndexChanged.connect(self._on_wifi_selected)
            ssid_layout.addWidget(self.ssid_combo)
        else:
            self.ssid_input = QLineEdit()
            self.ssid_input.setPlaceholderText("请先扫描WiFi或手动输入")
            ssid_layout.addWidget(self.ssid_input)
        info_layout.addLayout(ssid_layout)
        
        # 厂商和安全类型
        extra_layout = QHBoxLayout()
        
        extra_layout.addWidget(QLabel("厂商:"))
        self.vendor_input = QLineEdit()
        self.vendor_input.setPlaceholderText("可选，如: TP-LINK")
        extra_layout.addWidget(self.vendor_input)
        
        extra_layout.addWidget(QLabel("安全类型:"))
        self.security_combo = QComboBox()
        self.security_combo.addItems(["WPA2PSK", "WPA3SAE", "WPAPSK", "WEP", "未知"])
        extra_layout.addWidget(self.security_combo)
        
        info_layout.addLayout(extra_layout)
        
        # 推荐数量
        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel("推荐数量:"))
        self.count_spin = QSpinBox()
        self.count_spin.setRange(5, 100)
        self.count_spin.setValue(20)
        count_layout.addWidget(self.count_spin)
        count_layout.addStretch()
        info_layout.addLayout(count_layout)
        
        layout.addWidget(info_group)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_label = QLabel("")
        self.progress_label.setVisible(False)
        
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(self.progress_label)
        progress_layout.addWidget(self.progress_bar)
        layout.addLayout(progress_layout)
        
        # 推荐按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.recommend_btn = QPushButton("🚀 开始推荐")
        self.recommend_btn.setMinimumWidth(150)
        self.recommend_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 30px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #9E9E9E;
            }
        """)
        self.recommend_btn.clicked.connect(self._start_recommendation)
        btn_layout.addWidget(self.recommend_btn)
        
        layout.addLayout(btn_layout)
        
        # 结果表格
        result_group = QGroupBox("📋 推荐结果")
        result_layout = QVBoxLayout(result_group)
        
        self.result_table = QTableWidget()
        self.result_table.setColumnCount(5)
        self.result_table.setHorizontalHeaderLabels([
            "序号", "密码", "置信度", "分类", "推荐理由"
        ])
        
        header = self.result_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        
        self.result_table.setAlternatingRowColors(True)
        self.result_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        result_layout.addWidget(self.result_table)
        
        # 统计信息
        self.stats_label = QLabel("共计: 0 个推荐")
        self.stats_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        result_layout.addWidget(self.stats_label)
        
        layout.addWidget(result_group)
        
        # 底部按钮
        bottom_layout = QHBoxLayout()
        
        self.copy_selected_btn = QPushButton("📋 复制选中的密码")
        self.copy_selected_btn.clicked.connect(self._copy_selected)
        self.copy_selected_btn.setEnabled(False)
        bottom_layout.addWidget(self.copy_selected_btn)
        
        self.copy_all_btn = QPushButton("📋 复制全部密码")
        self.copy_all_btn.clicked.connect(self._copy_all)
        self.copy_all_btn.setEnabled(False)
        bottom_layout.addWidget(self.copy_all_btn)
        
        bottom_layout.addStretch()
        
        self.use_btn = QPushButton("✅ 使用此密码本")
        self.use_btn.clicked.connect(self._use_passwords)
        self.use_btn.setEnabled(False)
        bottom_layout.addWidget(self.use_btn)
        
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.reject)
        bottom_layout.addWidget(self.close_btn)
        
        layout.addLayout(bottom_layout)
    
    def _on_wifi_selected(self, index):
        """WiFi选择变化"""
        if index <= 0:
            return
        
        ssid = self.ssid_combo.itemData(index)
        if ssid:
            # 查找对应的WiFi信息
            for wifi in self.scanned_wifi_list:
                if wifi.get('ssid') == ssid:
                    security = wifi.get('security', '')
                    if security:
                        # 设置安全类型
                        for i in range(self.security_combo.count()):
                            if self.security_combo.itemText(i) in security or security in self.security_combo.itemText(i):
                                self.security_combo.setCurrentIndex(i)
                                break
                    break
    
    def _start_recommendation(self):
        """开始推荐"""
        if hasattr(self, 'ssid_combo'):
            index = self.ssid_combo.currentIndex()
            if index > 0:
                ssid = self.ssid_combo.itemData(index)
            else:
                ssid = self.ssid_combo.currentText().strip()
        else:
            ssid = self.ssid_input.text().strip()
        
        if not ssid:
            QMessageBox.warning(self, "警告", "请选择或输入WiFi名称！")
            return
        
        from utils.ai_client import get_ai_client
        if not get_ai_client().is_configured():
            QMessageBox.warning(self, "警告", "请先在AI助手中配置API密钥！")
            return
        
        # 更新WiFi信息
        self.wifi_info.ssid = ssid
        self.wifi_info.vendor = self.vendor_input.text().strip()
        self.wifi_info.security_type = self.security_combo.currentText()
        
        # 显示进度
        self.progress_bar.setVisible(True)
        self.progress_label.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_label.setText("准备中...")
        
        self.recommend_btn.setEnabled(False)
        
        # 启动线程
        thread = PasswordRecommendThread(self.wifi_info, self.count_spin.value())
        thread.recommendations_ready.connect(self._on_recommendations_ready)
        thread.error_occurred.connect(self._on_error)
        thread.progress_updated.connect(self._on_progress)
        thread.start()
        
        self.current_thread = thread
    
    def _on_progress(self, value: int, text: str):
        """进度更新"""
        self.progress_bar.setValue(value)
        self.progress_label.setText(text)
    
    def _on_recommendations_ready(self, recommendations: List[PasswordRecommendation]):
        """推荐完成"""
        self.recommendations = recommendations
        self._display_recommendations()
        
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)
        self.recommend_btn.setEnabled(True)
        
        if not recommendations:
            QMessageBox.information(self, "提示", "未能生成推荐密码，请尝试修改WiFi信息后重试。")
    
    def _on_error(self, error: str):
        """错误"""
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)
        self.recommend_btn.setEnabled(True)
        QMessageBox.critical(self, "错误", f"推荐失败: {error}")
    
    def _display_recommendations(self):
        """显示推荐结果"""
        self.result_table.setRowCount(len(self.recommendations))
        
        for row, rec in enumerate(self.recommendations):
            # 序号
            self.result_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            
            # 密码
            pwd_item = QTableWidgetItem(rec.password)
            pwd_item.setFont(QFont("Consolas", 10))
            self.result_table.setItem(row, 1, pwd_item)
            
            # 置信度
            conf_item = QTableWidgetItem(f"{rec.confidence:.0%}")
            if rec.confidence > 0.7:
                conf_item.setForeground(Qt.GlobalColor.blue)
            else:
                conf_item.setForeground(Qt.GlobalColor.darkYellow)
            self.result_table.setItem(row, 2, conf_item)
            
            # 分类
            self.result_table.setItem(row, 3, QTableWidgetItem(rec.category))
            
            # 理由
            self.result_table.setItem(row, 4, QTableWidgetItem(rec.reason))
        
        self.stats_label.setText(f"共计: {len(self.recommendations)} 个推荐")
        
        self.copy_selected_btn.setEnabled(len(self.recommendations) > 0)
        self.copy_all_btn.setEnabled(len(self.recommendations) > 0)
        self.use_btn.setEnabled(len(self.recommendations) > 0)
    
    def _copy_selected(self):
        """复制选中的密码"""
        selected_rows = set()
        for index in self.result_table.selectedIndexes():
            selected_rows.add(index.row())
        
        if not selected_rows:
            QMessageBox.warning(self, "警告", "请先选择要复制的密码！")
            return
        
        passwords = [self.recommendations[row].password for row in sorted(selected_rows)]
        
        import pyperclip
        pyperclip.copy('\n'.join(passwords))
        
        QMessageBox.information(self, "成功", f"已复制 {len(passwords)} 个密码到剪贴板！")
    
    def _copy_all(self):
        """复制全部密码"""
        passwords = [rec.password for rec in self.recommendations]
        
        import pyperclip
        pyperclip.copy('\n'.join(passwords))
        
        QMessageBox.information(self, "成功", f"已复制 {len(passwords)} 个密码到剪贴板！")
    
    def _use_passwords(self):
        """使用密码"""
        self.accept()
    
    def get_passwords(self) -> List[str]:
        """获取推荐的密码列表"""
        return [rec.password for rec in self.recommendations]
