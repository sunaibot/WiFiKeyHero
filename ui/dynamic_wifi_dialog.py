# -*- coding: UTF-8 -*-
"""
动态WiFi选择对话框 - 支持实时添加WiFi
先弹出对话框，然后逐个添加WiFi并按信号强度排序
"""
from typing import List, Dict, Optional
from dataclasses import dataclass
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QCheckBox, QScrollArea, QWidget,
    QFrame, QSpacerItem, QSizePolicy, QGroupBox
)
from PySide6.QtCore import Qt, Signal, QTimer
from .styles import StyleSheet


@dataclass
class WiFiInfo:
    """WiFi信息"""
    ssid: str
    signal: int
    security: str = "WPA2-PSK"
    bssid: str = ""


class DynamicWiFiSelectionDialog(QDialog):
    """动态WiFi选择对话框 - 支持实时添加"""
    
    wifi_added = Signal(str, int, str)  # ssid, signal, security
    scan_finished = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.wifi_dict: Dict[str, WiFiInfo] = {}
        self.checkboxes: Dict[str, QCheckBox] = {}
        self.selected_wifi: List[str] = []
        self.is_scanning = True
        
        self.setWindowTitle("选择要破解的WiFi")
        self.setMinimumSize(550, 650)
        self.resize(600, 700)
        
        self.setStyleSheet(StyleSheet.DIALOG)
        
        self._init_ui()
        
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题和扫描状态
        title_layout = QHBoxLayout()
        
        self.title_label = QLabel("📶 正在扫描WiFi...")
        title_font = self.title_label.font()
        title_font.setPointSize(14)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        title_layout.addWidget(self.title_label)
        
        title_layout.addStretch()
        
        self.scan_status_label = QLabel("🔄 扫描中...")
        self.scan_status_label.setStyleSheet("color: #f39c12; font-size: 12px;")
        title_layout.addWidget(self.scan_status_label)
        
        layout.addLayout(title_layout)
        
        # 图例说明
        legend = QGroupBox("图例说明")
        legend_layout = QHBoxLayout(legend)
        
        legend_items = [
            ("📶", "信号强 (-50dBm以上)", "#4CAF50"),
            ("📶", "信号中 (-50至-70dBm)", "#FF9800"),
            ("📶", "信号弱 (-70dBm以下)", "#F44336"),
            ("🔓", "开放网络", "#666"),
            ("🔒", "WPA/WPA2加密", "#666"),
            ("🔐", "WPA3加密", "#666"),
        ]
        
        for icon, text, color in legend_items:
            item_label = QLabel(f"{icon} {text}")
            item_label.setStyleSheet(f"color: {color}; font-size: 10px;")
            legend_layout.addWidget(item_label)
        
        legend_layout.addStretch()
        layout.addWidget(legend)
        
        # 提示
        hint = QLabel("💡 提示：信号越强破解成功率越高，建议优先选择信号强的WiFi")
        hint.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(hint)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        
        self.btn_select_all = QPushButton("☑️ 全选")
        self.btn_select_all.clicked.connect(self._select_all)
        self.btn_select_all.setEnabled(False)
        btn_layout.addWidget(self.btn_select_all)
        
        self.btn_deselect_all = QPushButton("⬜ 全不选")
        self.btn_deselect_all.clicked.connect(self._deselect_all)
        self.btn_deselect_all.setEnabled(False)
        btn_layout.addWidget(self.btn_deselect_all)
        
        self.btn_invert = QPushButton("🔄 反选")
        self.btn_invert.clicked.connect(self._invert_selection)
        self.btn_invert.setEnabled(False)
        btn_layout.addWidget(self.btn_invert)
        
        # 智能选择
        self.btn_select_strong = QPushButton("💪 只选强信号")
        self.btn_select_strong.clicked.connect(self._select_strong_signal)
        self.btn_select_strong.setEnabled(False)
        btn_layout.addWidget(self.btn_select_strong)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        self.scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll_layout.setSpacing(8)
        self.scroll_layout.addStretch()
        
        scroll.setWidget(self.scroll_widget)
        layout.addWidget(scroll)
        
        # 确定/取消按钮
        action_layout = QHBoxLayout()
        action_layout.addStretch()
        
        self.btn_ok = QPushButton("✅ 开始破解")
        self.btn_ok.setStyleSheet(StyleSheet.BUTTON_PRIMARY)
        self.btn_ok.setMinimumSize(120, 40)
        self.btn_ok.clicked.connect(self.accept)
        self.btn_ok.setEnabled(False)
        action_layout.addWidget(self.btn_ok)
        
        self.btn_cancel = QPushButton("❌ 取消")
        self.btn_cancel.setMinimumSize(100, 40)
        self.btn_cancel.clicked.connect(self.reject)
        action_layout.addWidget(self.btn_cancel)
        
        layout.addLayout(action_layout)
        
        # 连接信号
        self.wifi_added.connect(self._on_wifi_added)
        self.scan_finished.connect(self._on_scan_finished)
    
    def add_wifi(self, ssid: str, signal: int, security: str = "WPA2-PSK", bssid: str = ""):
        """添加一个WiFi（线程安全）"""
        if ssid not in self.wifi_dict:
            self.wifi_dict[ssid] = WiFiInfo(
                ssid=ssid,
                signal=signal,
                security=security,
                bssid=bssid
            )
            self.wifi_added.emit(ssid, signal, security)
    
    def finish_scan(self):
        """扫描完成"""
        self.is_scanning = False
        self.scan_finished.emit()
    
    def _on_wifi_added(self, ssid: str, signal: int, security: str):
        """WiFi添加时的处理"""
        # 更新标题
        count = len(self.wifi_dict)
        self.title_label.setText(f"📶 已发现 {count} 个WiFi")
        
        # 创建复选框
        checkbox = self._create_wifi_checkbox(ssid)
        self.checkboxes[ssid] = checkbox
        
        # 按信号强度插入到正确位置
        self._insert_checkbox_sorted(checkbox, signal)
    
    def _insert_checkbox_sorted(self, checkbox: QCheckBox, signal: int):
        """按信号强度插入复选框"""
        # 找到插入位置
        insert_index = 0
        for i in range(self.scroll_layout.count() - 1):  # -1 是因为最后有个stretch
            item = self.scroll_layout.itemAt(i)
            if item and item.widget():
                existing_signal = item.widget().property("signal")
                if signal > existing_signal:
                    break
                insert_index = i + 1
        
        # 插入到正确位置
        self.scroll_layout.insertWidget(insert_index, checkbox)
    
    def _on_scan_finished(self):
        """扫描完成时的处理"""
        self.scan_status_label.setText("✅ 扫描完成")
        self.scan_status_label.setStyleSheet("color: #2ecc71; font-size: 12px;")
        
        # 启用按钮
        self.btn_select_all.setEnabled(True)
        self.btn_deselect_all.setEnabled(True)
        self.btn_invert.setEnabled(True)
        self.btn_select_strong.setEnabled(True)
        self.btn_ok.setEnabled(True)
    
    def _create_wifi_checkbox(self, ssid: str) -> QCheckBox:
        """创建WiFi复选框"""
        info = self.wifi_dict[ssid]
        signal = info.signal
        security = info.security
        
        # 信号强度图标和颜色
        if signal >= -50:
            signal_icon = "📶"
            signal_text = "强"
            signal_color = "#4CAF50"  # 绿色
        elif signal >= -70:
            signal_icon = "📶"
            signal_text = "中"
            signal_color = "#FF9800"  # 橙色
        else:
            signal_icon = "📶"
            signal_text = "弱"
            signal_color = "#F44336"  # 红色
        
        # 安全方式图标
        if security == "OPEN":
            security_icon = "🔓"
            security_color = "#4CAF50"
        elif "WPA3" in security:
            security_icon = "🔐"
            security_color = "#2196F3"
        else:
            security_icon = "🔒"
            security_color = "#FF9800"
        
        # 构建显示文本
        display_text = f"{ssid}"
        display_text += f"  [{signal_icon} {signal_text}] {signal}dBm"
        display_text += f"  {security_icon} {security}"
        
        checkbox = QCheckBox(display_text)
        checkbox.setProperty("ssid", ssid)
        checkbox.setProperty("signal", signal)
        
        # 根据信号强度设置背景色
        if signal >= -50:
            bg_color = "#e8f5e9"  # 浅绿
        elif signal >= -70:
            bg_color = "#fff3e0"  # 浅橙
        else:
            bg_color = "#ffebee"  # 浅红
        
        checkbox.setStyleSheet(f"""
            QCheckBox {{
                font-size: 12px;
                padding: 10px;
                border-radius: 6px;
                background-color: {bg_color};
                border: 1px solid #ddd;
            }}
            QCheckBox:hover {{
                background-color: #e3f2fd;
                border: 1px solid #2196F3;
            }}
            QCheckBox::indicator {{
                width: 22px;
                height: 22px;
            }}
        """)
        
        return checkbox
        
    def _select_all(self):
        """全选"""
        for cb in self.checkboxes.values():
            cb.setChecked(True)
            
    def _deselect_all(self):
        """全不选"""
        for cb in self.checkboxes.values():
            cb.setChecked(False)
            
    def _invert_selection(self):
        """反选"""
        for cb in self.checkboxes.values():
            cb.setChecked(not cb.isChecked())
    
    def _select_strong_signal(self):
        """只选择强信号的WiFi"""
        for cb in self.checkboxes.values():
            signal = cb.property("signal") or -100
            cb.setChecked(signal >= -60)  # -60dBm以上认为是强信号
            
    def get_selected(self) -> List[str]:
        """获取选中的WiFi列表"""
        return [
            cb.property("ssid") 
            for cb in self.checkboxes.values() 
            if cb.isChecked()
        ]
    
    def get_selected_with_info(self) -> List[WiFiInfo]:
        """获取选中的WiFi详细信息"""
        selected = []
        for cb in self.checkboxes.values():
            if cb.isChecked():
                ssid = cb.property("ssid")
                if ssid in self.wifi_dict:
                    selected.append(self.wifi_dict[ssid])
        return selected
