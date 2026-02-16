# -*- coding: UTF-8 -*-
"""
智能密码生成器 - 现代化设计
支持多种密码生成模式
"""
import os
from typing import List, Set
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QCheckBox, QScrollArea, QWidget,
    QFrame, QSpacerItem, QSizePolicy, QGroupBox,
    QSpinBox, QLineEdit, QTabWidget, QTableWidget,
    QTableWidgetItem, QHeaderView, QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt
from .styles import StyleSheet


class SmartPasswordDialog(QDialog):
    """智能密码生成器对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.generated_passwords: Set[str] = set()
        self.current_password_list: List[str] = []

        self.setWindowTitle("🧠 智能密码生成器")
        self.setMinimumSize(700, 600)
        self.resize(800, 700)

        self.setStyleSheet(StyleSheet.DIALOG)

        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # 标题
        title = QLabel("🧠 智能密码生成器")
        title_font = title.font()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # TAB页
        self.tab_widget = QTabWidget()

        # TAB 1: 常用密码
        self._init_common_tab()

        # TAB 2: 数字密码
        self._init_number_tab()

        # TAB 3: 字母密码
        self._init_letter_tab()

        # TAB 4: 混合密码
        self._init_mixed_tab()

        # TAB 5: 自定义模式
        self._init_custom_tab()

        self.tab_widget.addTab(self.common_tab, "🔢 常用密码")
        self.tab_widget.addTab(self.number_tab, "🔒 数字密码")
        self.tab_widget.addTab(self.letter_tab, "📝 字母密码")
        self.tab_widget.addTab(self.mixed_tab, "🔐 混合密码")
        self.tab_widget.addTab(self.custom_tab, "⚙️ 自定义")

        layout.addWidget(self.tab_widget)

        # 预览区域
        preview_group = QGroupBox("📋 生成的密码预览")
        preview_layout = QVBoxLayout(preview_group)

        self.preview_table = QTableWidget()
        self.preview_table.setColumnCount(2)
        self.preview_table.setHorizontalHeaderLabels(["序号", "密码"])
        self.preview_table.horizontalHeader().setStretchLastSection(True)
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        preview_layout.addWidget(self.preview_table)

        # 统计信息
        self.label_password_count = QLabel("已生成: 0 个密码")
        self.label_password_count.setStyleSheet("color: #666; font-size: 12px;")
        preview_layout.addWidget(self.label_password_count)

        layout.addWidget(preview_group)

        # 操作按钮
        btn_layout = QHBoxLayout()

        self.btn_generate = QPushButton("🔄 生成密码")
        self.btn_generate.setMinimumSize(120, 40)
        self.btn_generate.clicked.connect(self._generate_passwords)
        btn_layout.addWidget(self.btn_generate)

        self.btn_clear = QPushButton("🗑️ 清空")
        self.btn_clear.setMinimumSize(100, 40)
        self.btn_clear.clicked.connect(self._clear_passwords)
        btn_layout.addWidget(self.btn_clear)

        btn_layout.addStretch()

        self.btn_save = QPushButton("💾 保存到文件")
        self.btn_save.setMinimumSize(120, 40)
        self.btn_save.clicked.connect(self._save_to_file)
        btn_layout.addWidget(self.btn_save)

        self.btn_cancel = QPushButton("❌ 取消")
        self.btn_cancel.setMinimumSize(100, 40)
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)

        self.btn_ok = QPushButton("✅ 确定")
        self.btn_ok.setStyleSheet(StyleSheet.BUTTON_PRIMARY)
        self.btn_ok.setMinimumSize(120, 40)
        self.btn_ok.clicked.connect(self.accept)
        btn_layout.addWidget(self.btn_ok)

        layout.addLayout(btn_layout)

    def _init_common_tab(self):
        """初始化常用密码TAB"""
        self.common_tab = QWidget()
        layout = QVBoxLayout(self.common_tab)

        # 常用密码组
        common_group = QGroupBox("常用密码类型")
        common_layout = QVBoxLayout(common_group)

        self.chk_birthday = QCheckBox("🎂 生日格式 (19900101)")
        self.chk_birthday.setChecked(True)
        common_layout.addWidget(self.chk_birthday)

        self.chk_phone = QCheckBox("📱 手机号 (13800138000)")
        self.chk_phone.setChecked(True)
        common_layout.addWidget(self.chk_phone)

        self.chk_simple = QCheckBox("🔤 简单密码 (123456, password)")
        self.chk_simple.setChecked(True)
        common_layout.addWidget(self.chk_simple)

        self.chk_keyboard = QCheckBox("⌨️ 键盘序列 (qwerty, 123456)")
        self.chk_keyboard.setChecked(True)
        common_layout.addWidget(self.chk_keyboard)

        self.chk_year = QCheckBox("📅 年份 (2020, 2021)")
        self.chk_year.setChecked(True)
        common_layout.addWidget(self.chk_year)

        layout.addWidget(common_group)
        layout.addStretch()

    def _init_number_tab(self):
        """初始化数字密码TAB"""
        self.number_tab = QWidget()
        layout = QVBoxLayout(self.number_tab)

        # 数字长度
        len_group = QGroupBox("数字长度")
        len_layout = QHBoxLayout(len_group)

        len_layout.addWidget(QLabel("最小长度:"))
        self.spin_num_min = QSpinBox()
        self.spin_num_min.setRange(4, 20)
        self.spin_num_min.setValue(6)
        len_layout.addWidget(self.spin_num_min)

        len_layout.addWidget(QLabel("最大长度:"))
        self.spin_num_max = QSpinBox()
        self.spin_num_max.setRange(4, 20)
        self.spin_num_max.setValue(8)
        len_layout.addWidget(self.spin_num_max)

        len_layout.addStretch()
        layout.addWidget(len_group)

        # 数字模式
        mode_group = QGroupBox("数字模式")
        mode_layout = QVBoxLayout(mode_group)

        self.chk_num_sequential = QCheckBox("顺序数字 (123456, 234567)")
        self.chk_num_sequential.setChecked(True)
        mode_layout.addWidget(self.chk_num_sequential)

        self.chk_num_repeat = QCheckBox("重复数字 (111111, 222222)")
        self.chk_num_repeat.setChecked(True)
        mode_layout.addWidget(self.chk_num_repeat)

        self.chk_num_random = QCheckBox("随机数字 (随机组合)")
        self.chk_num_random.setChecked(True)
        mode_layout.addWidget(self.chk_num_random)

        layout.addWidget(mode_group)
        layout.addStretch()

    def _init_letter_tab(self):
        """初始化字母密码TAB"""
        self.letter_tab = QWidget()
        layout = QVBoxLayout(self.letter_tab)

        # 字母长度
        len_group = QGroupBox("字母长度")
        len_layout = QHBoxLayout(len_group)

        len_layout.addWidget(QLabel("最小长度:"))
        self.spin_letter_min = QSpinBox()
        self.spin_letter_min.setRange(4, 20)
        self.spin_letter_min.setValue(6)
        len_layout.addWidget(self.spin_letter_min)

        len_layout.addWidget(QLabel("最大长度:"))
        self.spin_letter_max = QSpinBox()
        self.spin_letter_max.setRange(4, 20)
        self.spin_letter_max.setValue(8)
        len_layout.addWidget(self.spin_letter_max)

        len_layout.addStretch()
        layout.addWidget(len_group)

        # 字母模式
        mode_group = QGroupBox("字母模式")
        mode_layout = QVBoxLayout(mode_group)

        self.chk_letter_lower = QCheckBox("小写字母 (password, hello)")
        self.chk_letter_lower.setChecked(True)
        mode_layout.addWidget(self.chk_letter_lower)

        self.chk_letter_upper = QCheckBox("大写字母 (PASSWORD, HELLO)")
        self.chk_letter_upper.setChecked(False)
        mode_layout.addWidget(self.chk_letter_upper)

        self.chk_letter_mixed = QCheckBox("大小写混合 (Password, Hello)")
        self.chk_letter_mixed.setChecked(True)
        mode_layout.addWidget(self.chk_letter_mixed)

        self.chk_letter_common = QCheckBox("常见单词 (admin, root)")
        self.chk_letter_common.setChecked(True)
        mode_layout.addWidget(self.chk_letter_common)

        layout.addWidget(mode_group)
        layout.addStretch()

    def _init_mixed_tab(self):
        """初始化混合密码TAB"""
        self.mixed_tab = QWidget()
        layout = QVBoxLayout(self.mixed_tab)

        # 混合长度
        len_group = QGroupBox("密码长度")
        len_layout = QHBoxLayout(len_group)

        len_layout.addWidget(QLabel("最小长度:"))
        self.spin_mixed_min = QSpinBox()
        self.spin_mixed_min.setRange(6, 30)
        self.spin_mixed_min.setValue(8)
        len_layout.addWidget(self.spin_mixed_min)

        len_layout.addWidget(QLabel("最大长度:"))
        self.spin_mixed_max = QSpinBox()
        self.spin_mixed_max.setRange(6, 30)
        self.spin_mixed_max.setValue(12)
        len_layout.addWidget(self.spin_mixed_max)

        len_layout.addStretch()
        layout.addWidget(len_group)

        # 混合模式
        mode_group = QGroupBox("包含字符类型")
        mode_layout = QVBoxLayout(mode_group)

        self.chk_mixed_num = QCheckBox("数字 (0-9)")
        self.chk_mixed_num.setChecked(True)
        mode_layout.addWidget(self.chk_mixed_num)

        self.chk_mixed_lower = QCheckBox("小写字母 (a-z)")
        self.chk_mixed_lower.setChecked(True)
        mode_layout.addWidget(self.chk_mixed_lower)

        self.chk_mixed_upper = QCheckBox("大写字母 (A-Z)")
        self.chk_mixed_upper.setChecked(True)
        mode_layout.addWidget(self.chk_mixed_upper)

        self.chk_mixed_symbol = QCheckBox("特殊字符 (!@#$%^&*)")
        self.chk_mixed_symbol.setChecked(False)
        mode_layout.addWidget(self.chk_mixed_symbol)

        layout.addWidget(mode_group)
        layout.addStretch()

    def _init_custom_tab(self):
        """初始化自定义模式TAB"""
        self.custom_tab = QWidget()
        layout = QVBoxLayout(self.custom_tab)

        # 自定义前缀
        prefix_group = QGroupBox("前缀")
        prefix_layout = QVBoxLayout(prefix_group)

        self.line_prefix = QLineEdit()
        self.line_prefix.setPlaceholderText("例如: wifi, password, 123")
        prefix_layout.addWidget(self.line_prefix)

        layout.addWidget(prefix_group)

        # 自定义后缀
        suffix_group = QGroupBox("后缀")
        suffix_layout = QVBoxLayout(suffix_group)

        self.line_suffix = QLineEdit()
        self.line_suffix.setPlaceholderText("例如: 2024, !, 123")
        suffix_layout.addWidget(self.line_suffix)

        layout.addWidget(suffix_group)

        # 中间数字
        mid_group = QGroupBox("中间数字")
        mid_layout = QHBoxLayout(mid_group)

        mid_layout.addWidget(QLabel("起始:"))
        self.spin_mid_start = QSpinBox()
        self.spin_mid_start.setRange(0, 999999)
        self.spin_mid_start.setValue(0)
        mid_layout.addWidget(self.spin_mid_start)

        mid_layout.addWidget(QLabel("结束:"))
        self.spin_mid_end = QSpinBox()
        self.spin_mid_end.setRange(0, 999999)
        self.spin_mid_end.setValue(999)
        mid_layout.addWidget(self.spin_mid_end)

        mid_layout.addStretch()
        layout.addWidget(mid_group)

        layout.addStretch()

    def _generate_passwords(self):
        """生成密码"""
        self.generated_passwords.clear()
        self.current_password_list.clear()

        current_tab = self.tab_widget.currentIndex()

        if current_tab == 0:
            self._generate_common_passwords()
        elif current_tab == 1:
            self._generate_number_passwords()
        elif current_tab == 2:
            self._generate_letter_passwords()
        elif current_tab == 3:
            self._generate_mixed_passwords()
        elif current_tab == 4:
            self._generate_custom_passwords()

        self._update_preview()

    def _generate_common_passwords(self):
        """生成常用密码"""
        # 简单密码
        if self.chk_simple.isChecked():
            simple_passwords = [
                "123456", "password", "12345678", "qwerty",
                "123456789", "12345", "1234", "111111",
                "1234567", "dragon", "admin", "letmein",
                "welcome", "monkey", "master", "login",
                "princess", "sunshine", "qwerty123", "password1"
            ]
            self.generated_passwords.update(simple_passwords)

        # 键盘序列
        if self.chk_keyboard.isChecked():
            keyboard_patterns = [
                "qwerty", "asdfgh", "zxcvbn", "123456",
                "qwertz", "azerty", "qwertyuiop", "asdfghjkl"
            ]
            self.generated_passwords.update(keyboard_patterns)

        # 生日格式
        if self.chk_birthday.isChecked():
            for year in range(1970, 2010):
                for month in range(1, 13):
                    for day in range(1, 29):
                        self.generated_passwords.add(f"{year}{month:02d}{day:02d}")

        # 年份
        if self.chk_year.isChecked():
            for year in range(2000, 2026):
                self.generated_passwords.add(str(year))
                self.generated_passwords.add(f"{year}!")
                self.generated_passwords.add(f"{year}@")

        # 手机号
        if self.chk_phone.isChecked():
            for prefix in [130, 131, 132, 133, 134, 135, 136, 137, 138, 139,
                           150, 151, 152, 153, 155, 156, 157, 158, 159,
                           180, 181, 182, 183, 184, 185, 186, 187, 188, 189]:
                self.generated_passwords.add(f"{prefix}0000000")
                self.generated_passwords.add(f"{prefix}1234567")
                self.generated_passwords.add(f"{prefix}8888888")

        self.current_password_list = sorted(self.generated_passwords)

    def _generate_number_passwords(self):
        """生成数字密码"""
        import random

        min_len = self.spin_num_min.value()
        max_len = self.spin_num_max.value()

        for length in range(min_len, max_len + 1):
            # 顺序数字
            if self.chk_num_sequential.isChecked():
                for start in range(0, 10 - length + 1):
                    seq = ''.join(str(i) for i in range(start, start + length))
                    self.generated_passwords.add(seq)
                    self.generated_passwords.add(seq[::-1])

            # 重复数字
            if self.chk_num_repeat.isChecked():
                for digit in range(0, 10):
                    self.generated_passwords.add(str(digit) * length)

            # 随机数字
            if self.chk_num_random.isChecked():
                for _ in range(100):
                    num = ''.join(str(random.randint(0, 9)) for _ in range(length))
                    self.generated_passwords.add(num)

        self.current_password_list = sorted(self.generated_passwords)

    def _generate_letter_passwords(self):
        """生成字母密码"""
        import random
        import string

        min_len = self.spin_letter_min.value()
        max_len = self.spin_letter_max.value()

        # 常见单词
        if self.chk_letter_common.isChecked():
            common_words = [
                "admin", "root", "user", "guest", "test",
                "password", "hello", "world", "love", "happy",
                "secret", "private", "public", "secure", "wifi",
                "internet", "network", "router", "modem", "linksys",
                "netgear", "dlink", "cisco", "tp-link", "asus"
            ]
            self.generated_passwords.update(common_words)

        for length in range(min_len, max_len + 1):
            # 小写字母
            if self.chk_letter_lower.isChecked():
                for _ in range(50):
                    letters = ''.join(random.choice(string.ascii_lowercase) for _ in range(length))
                    self.generated_passwords.add(letters)

            # 大写字母
            if self.chk_letter_upper.isChecked():
                for _ in range(50):
                    letters = ''.join(random.choice(string.ascii_uppercase) for _ in range(length))
                    self.generated_passwords.add(letters)

            # 大小写混合
            if self.chk_letter_mixed.isChecked():
                for _ in range(50):
                    letters = []
                    for i in range(length):
                        if random.choice([True, False]):
                            letters.append(random.choice(string.ascii_uppercase))
                        else:
                            letters.append(random.choice(string.ascii_lowercase))
                    self.generated_passwords.add(''.join(letters))

        self.current_password_list = sorted(self.generated_passwords)

    def _generate_mixed_passwords(self):
        """生成混合密码"""
        import random
        import string

        min_len = self.spin_mixed_min.value()
        max_len = self.spin_mixed_max.value()

        chars = ''
        if self.chk_mixed_num.isChecked():
            chars += string.digits
        if self.chk_mixed_lower.isChecked():
            chars += string.ascii_lowercase
        if self.chk_mixed_upper.isChecked():
            chars += string.ascii_uppercase
        if self.chk_mixed_symbol.isChecked():
            chars += '!@#$%^&*()_+-=[]{}|;:,.<>?'

        if not chars:
            return

        for length in range(min_len, max_len + 1):
            for _ in range(200):
                password = ''.join(random.choice(chars) for _ in range(length))
                self.generated_passwords.add(password)

        self.current_password_list = sorted(self.generated_passwords)

    def _generate_custom_passwords(self):
        """生成自定义密码"""
        prefix = self.line_prefix.text().strip()
        suffix = self.line_suffix.text().strip()
        mid_start = self.spin_mid_start.value()
        mid_end = self.spin_mid_end.value()

        for mid in range(mid_start, mid_end + 1):
            password = f"{prefix}{mid}{suffix}"
            if password:
                self.generated_passwords.add(password)

        self.current_password_list = sorted(self.generated_passwords)

    def _update_preview(self):
        """更新预览表格"""
        self.preview_table.setRowCount(0)
        self.preview_table.setRowCount(len(self.current_password_list))

        for i, password in enumerate(self.current_password_list):
            self.preview_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.preview_table.setItem(i, 1, QTableWidgetItem(password))

        self.label_password_count.setText(f"已生成: {len(self.current_password_list)} 个密码")

    def _clear_passwords(self):
        """清空密码"""
        self.generated_passwords.clear()
        self.current_password_list.clear()
        self._update_preview()

    def _save_to_file(self):
        """保存到文件"""
        if not self.current_password_list:
            QMessageBox.warning(self, "提示", "没有生成的密码可保存")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存密码文件", "", "文本文件 (*.txt);;所有文件 (*.*)"
        )

        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    for password in self.current_password_list:
                        f.write(password + '\n')
                QMessageBox.information(self, "成功", f"已保存 {len(self.current_password_list)} 个密码到: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存失败: {e}")

    def get_passwords(self) -> List[str]:
        """获取生成的密码列表"""
        return self.current_password_list
