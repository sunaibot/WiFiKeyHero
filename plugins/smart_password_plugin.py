# -*- coding: UTF-8 -*-
"""
智能密码生成插件 - 根据WiFi名称生成可能的密码
"""
import os
from typing import List, Dict, Any
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QTextEdit, QMessageBox,
    QSpinBox, QGroupBox, QCheckBox, QFileDialog
)
from PySide6.QtCore import Qt

from core.plugin_manager import PluginInterface, MenuItem, ToolbarButton
from core.event_system import EventType
from utils.password_generator import SmartPasswordGenerator, generate_smart_passwords


class SmartPasswordDialog(QDialog):
    """智能密码生成对话框"""
    
    def __init__(self, parent=None, default_ssid: str = ""):
        super().__init__(parent)
        
        self.setWindowTitle("🧠 智能密码生成器")
        self.setMinimumSize(500, 600)
        
        self.generator = SmartPasswordGenerator()
        self.generated_passwords: List[str] = []
        
        self._init_ui()
        
        if default_ssid:
            self.input_ssid.setText(default_ssid)
            self._generate_passwords()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title = QLabel("🧠 智能密码生成器")
        title_font = title.font()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        desc = QLabel("根据WiFi名称智能生成可能的密码")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("color: gray;")
        layout.addWidget(desc)
        
        layout.addSpacing(10)
        
        # SSID输入
        ssid_group = QGroupBox("WiFi名称")
        ssid_layout = QVBoxLayout(ssid_group)
        
        self.input_ssid = QLineEdit()
        self.input_ssid.setPlaceholderText("输入WiFi名称，例如: TP-LINK_1234")
        ssid_layout.addWidget(self.input_ssid)
        
        layout.addWidget(ssid_group)
        
        # 选项
        options_group = QGroupBox("生成选项")
        options_layout = QVBoxLayout(options_group)
        
        # 最大长度
        len_layout = QHBoxLayout()
        len_layout.addWidget(QLabel("最大密码长度:"))
        self.spin_max_len = QSpinBox()
        self.spin_max_len.setRange(6, 32)
        self.spin_max_len.setValue(16)
        len_layout.addWidget(self.spin_max_len)
        len_layout.addStretch()
        options_layout.addLayout(len_layout)
        
        # 复选框
        self.chk_suffixes = QCheckBox("添加常见后缀 (123, 888等)")
        self.chk_suffixes.setChecked(True)
        options_layout.addWidget(self.chk_suffixes)
        
        self.chk_leet = QCheckBox("使用Leet speak变体 (a→@, o→0等)")
        self.chk_leet.setChecked(True)
        options_layout.addWidget(self.chk_leet)
        
        self.chk_reverse = QCheckBox("添加反转变体")
        self.chk_reverse.setChecked(True)
        options_layout.addWidget(self.chk_reverse)
        
        layout.addWidget(options_group)
        
        # 生成按钮
        self.btn_generate = QPushButton("🚀 生成密码")
        self.btn_generate.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.btn_generate.clicked.connect(self._generate_passwords)
        layout.addWidget(self.btn_generate)
        
        # 结果显示
        result_group = QGroupBox("生成的密码")
        result_layout = QVBoxLayout(result_group)
        
        self.text_result = QTextEdit()
        self.text_result.setReadOnly(True)
        self.text_result.setPlaceholderText("生成的密码将显示在这里...")
        result_layout.addWidget(self.text_result)
        
        # 统计信息
        self.label_stats = QLabel("共计: 0 个密码")
        self.label_stats.setAlignment(Qt.AlignmentFlag.AlignRight)
        result_layout.addWidget(self.label_stats)
        
        layout.addWidget(result_group)
        
        # 按钮行
        btn_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("💾 保存到文件")
        self.btn_save.clicked.connect(self._save_to_file)
        self.btn_save.setEnabled(False)
        btn_layout.addWidget(self.btn_save)
        
        btn_layout.addStretch()
        
        self.btn_use = QPushButton("✅ 使用此密码本")
        self.btn_use.clicked.connect(self._use_passwords)
        self.btn_use.setEnabled(False)
        btn_layout.addWidget(self.btn_use)
        
        self.btn_close = QPushButton("关闭")
        self.btn_close.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_close)
        
        layout.addLayout(btn_layout)
    
    def _generate_passwords(self):
        """生成密码"""
        ssid = self.input_ssid.text().strip()
        if not ssid:
            QMessageBox.warning(self, "警告", "请输入WiFi名称")
            return
        
        max_len = self.spin_max_len.value()
        
        # 生成密码
        self.generated_passwords = self.generator.generate_from_ssid(ssid, max_len)
        
        # 显示结果
        self.text_result.clear()
        for i, pwd in enumerate(self.generated_passwords, 1):
            self.text_result.append(f"{i}. {pwd}")
        
        # 更新统计
        self.label_stats.setText(f"共计: {len(self.generated_passwords)} 个密码")
        
        # 启用按钮
        self.btn_save.setEnabled(len(self.generated_passwords) > 0)
        self.btn_use.setEnabled(len(self.generated_passwords) > 0)
    
    def _save_to_file(self):
        """保存到文件"""
        if not self.generated_passwords:
            return
        
        ssid = self.input_ssid.text().strip()
        default_name = f"smart_passwords_{ssid}.txt"
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存密码文件", default_name, "文本文件 (*.txt)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"# 智能生成的密码 - {ssid}\n")
                    f.write(f"# 共 {len(self.generated_passwords)} 个\n\n")
                    for pwd in self.generated_passwords:
                        f.write(pwd + '\n')
                
                QMessageBox.information(
                    self, "成功", 
                    f"已保存 {len(self.generated_passwords)} 个密码到:\n{file_path}"
                )
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存失败: {str(e)}")
    
    def _use_passwords(self):
        """使用生成的密码"""
        self.accept()
    
    def get_passwords(self) -> List[str]:
        """获取生成的密码列表"""
        return self.generated_passwords.copy()


class SmartPasswordPlugin(PluginInterface):
    """智能密码生成插件"""
    
    @property
    def name(self) -> str:
        return "智能密码生成器"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    @property
    def author(self) -> str:
        return "笑哈哈"
    
    @property
    def description(self) -> str:
        return "根据WiFi名称智能生成可能的密码"
    
    def __init__(self):
        self.wifi_core = None
        self.crack_engine = None
    
    @property
    def menu_items(self) -> List[MenuItem]:
        """插件提供的菜单项"""
        return [
            MenuItem(
                id="smart_pwd_generate",
                label="🧠 智能生成密码",
                callback=self.show_generator_dialog,
                parent="工具",
                order=1
            ),
            MenuItem(
                id="smart_pwd_batch",
                label="📦 批量生成密码",
                callback=self.show_batch_dialog,
                parent="工具",
                order=2
            ),
        ]
    
    @property
    def toolbar_buttons(self) -> List[ToolbarButton]:
        """插件提供的工具栏按钮"""
        return [
            ToolbarButton(
                id="smart_pwd_toolbar",
                label="🧠",
                tooltip="智能生成密码",
                callback=self.show_generator_dialog
            ),
        ]
    
    def initialize(self, context: dict):
        """初始化插件"""
        self.wifi_core = context.get('wifi_core')
        self.crack_engine = context.get('crack_engine')
        
        # 注册事件监听
        self.register_event_listener(EventType.SCAN_COMPLETED, self.on_scan_completed)
    
    def on_scan_completed(self, event):
        """扫描完成事件处理"""
        # 可以在这里自动建议生成密码
        pass
    
    def show_generator_dialog(self):
        """显示密码生成对话框"""
        # 尝试获取当前选中的WiFi
        default_ssid = ""
        if self.wifi_core and hasattr(self.wifi_core, '_networks_dict'):
            networks = list(self.wifi_core._networks_dict.keys())
            if networks:
                default_ssid = networks[0]
        
        dialog = SmartPasswordDialog(None, default_ssid)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            passwords = dialog.get_passwords()
            if passwords and self.crack_engine:
                # 使用生成的密码作为临时密码本
                self.crack_engine.password_list = passwords
                self.crack_engine.password_file = "<智能生成>"
                
                QMessageBox.information(
                    None, "成功",
                    f"已加载 {len(passwords)} 个智能生成的密码"
                )
    
    def show_batch_dialog(self):
        """显示批量生成对话框"""
        QMessageBox.information(
            None, "批量生成",
            "批量生成功能开发中...\n\n"
            "将为所有扫描到的WiFi生成专用密码本"
        )
    
    def execute(self, **kwargs):
        """执行插件功能"""
        self.show_generator_dialog()
    
    def shutdown(self):
        """关闭插件"""
        pass


# 插件入口点
def create_plugin():
    """创建插件实例"""
    return SmartPasswordPlugin()
