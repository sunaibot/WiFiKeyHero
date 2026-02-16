# -*- coding: UTF-8 -*-
"""
WiFi选择对话框 - 现代化设计（增强版）
支持显示信号强度、安全方式等详细信息
"""
from typing import List, Dict, Optional
from dataclasses import dataclass
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QCheckBox, QScrollArea, QWidget,
    QFrame, QSpacerItem, QSizePolicy, QGroupBox
)
from PySide6.QtCore import Qt
from .styles import StyleSheet


@dataclass
class WiFiInfo:
    """WiFi信息"""
    ssid: str
    signal: int
    security: str = "WPA2-PSK"
    bssid: str = ""


class WiFiSelectionDialog(QDialog):
    """WiFi选择对话框 - 增强版"""
    
    def __init__(self, wifi_list: List[str], signal_dict: Dict[str, int], 
                 security_dict: Optional[Dict[str, str]] = None,
                 networks_info: Optional[Dict[str, WiFiInfo]] = None,
                 parent=None):
        super().__init__(parent)
        
        self.wifi_list = wifi_list
        self.signal_dict = signal_dict
        self.security_dict = security_dict or {}
        self.networks_info = networks_info or {}
        self.selected_wifi = []
        self.checkboxes = []
        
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
        
        # 标题
        title = QLabel(f"📶 扫描到 {len(self.wifi_list)} 个WiFi")
        title_font = title.font()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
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
        btn_layout.addWidget(self.btn_select_all)
        
        self.btn_deselect_all = QPushButton("⬜ 全不选")
        self.btn_deselect_all.clicked.connect(self._deselect_all)
        btn_layout.addWidget(self.btn_deselect_all)
        
        self.btn_invert = QPushButton("🔄 反选")
        self.btn_invert.clicked.connect(self._invert_selection)
        btn_layout.addWidget(self.btn_invert)
        
        # 智能选择
        self.btn_select_strong = QPushButton("💪 只选强信号")
        self.btn_select_strong.clicked.connect(self._select_strong_signal)
        btn_layout.addWidget(self.btn_select_strong)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll_layout.setSpacing(8)
        
        # 按信号强度排序
        sorted_wifi = sorted(
            self.wifi_list, 
            key=lambda x: self.signal_dict.get(x, -100), 
            reverse=True
        )
        
        for i, ssid in enumerate(sorted_wifi, 1):
            checkbox = self._create_wifi_checkbox(i, ssid)
            self.checkboxes.append(checkbox)
            scroll_layout.addWidget(checkbox)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)
        
        # 确定/取消按钮
        action_layout = QHBoxLayout()
        action_layout.addStretch()
        
        self.btn_ok = QPushButton("✅ 开始破解")
        self.btn_ok.setStyleSheet(StyleSheet.BUTTON_PRIMARY)
        self.btn_ok.setMinimumSize(120, 40)
        self.btn_ok.clicked.connect(self.accept)
        action_layout.addWidget(self.btn_ok)
        
        self.btn_cancel = QPushButton("❌ 取消")
        self.btn_cancel.setMinimumSize(100, 40)
        self.btn_cancel.clicked.connect(self.reject)
        action_layout.addWidget(self.btn_cancel)
        
        layout.addLayout(action_layout)
        
    def _create_wifi_checkbox(self, index: int, ssid: str) -> QCheckBox:
        """创建WiFi复选框 - 增强版"""
        signal = self.signal_dict.get(ssid, -70)
        security = self.security_dict.get(ssid, "WPA2-PSK")
        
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
        display_text = f"({index}) {ssid}"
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
        for cb in self.checkboxes:
            cb.setChecked(True)
            
    def _deselect_all(self):
        """全不选"""
        for cb in self.checkboxes:
            cb.setChecked(False)
            
    def _invert_selection(self):
        """反选"""
        for cb in self.checkboxes:
            cb.setChecked(not cb.isChecked())
    
    def _select_strong_signal(self):
        """只选择强信号的WiFi"""
        for cb in self.checkboxes:
            signal = cb.property("signal") or -100
            cb.setChecked(signal >= -60)  # -60dBm以上认为是强信号
            
    def get_selected(self) -> List[str]:
        """获取选中的WiFi列表"""
        return [
            cb.property("ssid") 
            for cb in self.checkboxes 
            if cb.isChecked()
        ]
    
    def get_selected_with_info(self) -> List[WiFiInfo]:
        """获取选中的WiFi详细信息"""
        selected = []
        for cb in self.checkboxes:
            if cb.isChecked():
                ssid = cb.property("ssid")
                signal = self.signal_dict.get(ssid, -70)
                security = self.security_dict.get(ssid, "WPA2-PSK")
                
                # 尝试获取更多信息
                info = self.networks_info.get(ssid)
                bssid = info.bssid if info else ""
                
                selected.append(WiFiInfo(
                    ssid=ssid,
                    signal=signal,
                    security=security,
                    bssid=bssid
                ))
        return selected
