# -*- coding: UTF-8 -*-
"""
左侧面板 - 紧凑布局版本
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox, 
    QPushButton, QLabel, QDoubleSpinBox, QCheckBox,
    QGroupBox, QGridLayout, QProgressBar
)
from PySide6.QtCore import Qt, QMimeData
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from utils.theme_manager import get_theme_manager, Theme


class LeftPanel(QWidget):
    """左侧面板组件"""
    
    def __init__(self, main_window=None):
        super().__init__(main_window)
        self.main_window = main_window
        self.setAcceptDrops(True)
        self._init_ui()
        
        # 连接主题变化信号
        theme_manager = get_theme_manager()
        theme_manager.theme_changed.connect(self._on_theme_changed)
    
    def _on_theme_changed(self, theme):
        """主题变化时更新UI"""
        self._update_theme_button()
        # 更新组件样式（需要重新设置才能生效）
        self.combo_iface.setStyleSheet(self._combo_style())
        self.combo_wifi.setStyleSheet(self._combo_style())
        self.btn_refresh_iface.setStyleSheet(self._icon_btn_style("#95a5a6"))
        self.btn_resume.setStyleSheet(self._icon_btn_style("#27ae60"))
        self.btn_view_progress.setStyleSheet(self._icon_btn_style("#3498db"))
        self.btn_reset_progress.setStyleSheet(self._icon_btn_style("#e74c3c"))
        self.btn_scan.setStyleSheet(self._primary_btn_style())
        self.btn_select_pwd.setStyleSheet(self._secondary_btn_style())
        self.btn_gen_pwd.setStyleSheet(self._purple_btn_style())
        self.spin_scan_time.setStyleSheet(self._spinbox_style())
        self.spin_connect_time.setStyleSheet(self._spinbox_style())
        self.btn_theme.setStyleSheet(self._secondary_btn_style())
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # === 第1行：网络接口 + 断点续传 ===
        row1 = QHBoxLayout()
        row1.setSpacing(10)
        
        # 网络接口
        iface_group = self._create_group_box("🌐 网络接口")
        iface_layout = QHBoxLayout(iface_group)
        iface_layout.setSpacing(8)
        
        self.combo_iface = QComboBox()
        self.combo_iface.setMinimumWidth(180)
        self.combo_iface.setStyleSheet(self._combo_style())
        iface_layout.addWidget(self.combo_iface)
        
        self.btn_refresh_iface = QPushButton("🔄 刷新")
        self.btn_refresh_iface.setMinimumSize(90, 36)
        self.btn_refresh_iface.setStyleSheet(self._icon_btn_style("#95a5a6"))
        self.btn_refresh_iface.setToolTip("刷新网卡")
        if self.main_window:
            self.btn_refresh_iface.clicked.connect(self.main_window._refresh_interfaces)
        iface_layout.addWidget(self.btn_refresh_iface)
        
        row1.addWidget(iface_group, 3)
        
        # 断点续传
        resume_group = self._create_group_box("💾 续传")
        resume_layout = QHBoxLayout(resume_group)
        resume_layout.setSpacing(6)
        
        self.btn_resume = QPushButton("▶️ 续传")
        self.btn_resume.setMinimumSize(70, 36)
        self.btn_resume.setStyleSheet(self._icon_btn_style("#27ae60"))
        self.btn_resume.setToolTip("恢复进度")
        if self.main_window:
            self.btn_resume.clicked.connect(self.main_window._show_resume_dialog)
        resume_layout.addWidget(self.btn_resume)
        
        self.btn_view_progress = QPushButton("📊 查看")
        self.btn_view_progress.setMinimumSize(70, 36)
        self.btn_view_progress.setStyleSheet(self._icon_btn_style("#3498db"))
        self.btn_view_progress.setToolTip("查看进度")
        if self.main_window:
            self.btn_view_progress.clicked.connect(self.main_window._view_progress)
        resume_layout.addWidget(self.btn_view_progress)
        
        self.btn_reset_progress = QPushButton("🗑️ 重置")
        self.btn_reset_progress.setMinimumSize(70, 36)
        self.btn_reset_progress.setStyleSheet(self._icon_btn_style("#e74c3c"))
        self.btn_reset_progress.setToolTip("重置进度")
        if self.main_window:
            self.btn_reset_progress.clicked.connect(self.main_window._reset_progress)
        resume_layout.addWidget(self.btn_reset_progress)
        
        row1.addWidget(resume_group, 2)
        layout.addLayout(row1)
        
        # === 第2行：WiFi选择 ===
        wifi_group = self._create_group_box("📶 目标WiFi")
        wifi_layout = QVBoxLayout(wifi_group)
        wifi_layout.setSpacing(8)
        
        wifi_row = QHBoxLayout()
        wifi_row.setSpacing(8)
        
        self.combo_wifi = QComboBox()
        self.combo_wifi.setMinimumWidth(200)
        self.combo_wifi.addItem("—— 请先扫描WiFi ——")
        self.combo_wifi.setStyleSheet(self._combo_style())
        wifi_row.addWidget(self.combo_wifi)
        
        self.btn_scan = QPushButton("🔍 扫描")
        self.btn_scan.setMinimumSize(90, 36)
        self.btn_scan.setStyleSheet(self._primary_btn_style())
        if self.main_window:
            self.btn_scan.clicked.connect(self.main_window._scan_wifi)
        wifi_row.addWidget(self.btn_scan)
        
        wifi_layout.addLayout(wifi_row)
        
        self.label_selected_wifi = QLabel("📡 未选择WiFi")
        self.label_selected_wifi.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                font-size: 12px;
                font-weight: 500;
                padding: 6px 10px;
                background: #fdf2f2;
                border-radius: 4px;
                border: 1px solid #f5c6cb;
            }
        """)
        wifi_layout.addWidget(self.label_selected_wifi)
        
        layout.addWidget(wifi_group)
        
        # === 第3行：密码配置 ===
        pwd_group = self._create_group_box("🔑 密码配置")
        pwd_layout = QVBoxLayout(pwd_group)
        pwd_layout.setSpacing(8)
        
        pwd_row = QHBoxLayout()
        pwd_row.setSpacing(8)
        
        self.label_pwd_file = QLabel("📁 未选择")
        self.label_pwd_file.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 12px;
                padding: 6px 10px;
                background: #f8f9fa;
                border-radius: 4px;
                border: 1px solid #e9ecef;
            }
        """)
        pwd_row.addWidget(self.label_pwd_file)
        
        pwd_row.addStretch()
        
        self.btn_select_pwd = QPushButton("📂 选择")
        self.btn_select_pwd.setMinimumSize(90, 32)
        self.btn_select_pwd.setStyleSheet(self._secondary_btn_style())
        if self.main_window:
            self.btn_select_pwd.clicked.connect(self.main_window._select_password_file)
        pwd_row.addWidget(self.btn_select_pwd)
        
        self.btn_gen_pwd = QPushButton("🧠 生成")
        self.btn_gen_pwd.setMinimumSize(90, 32)
        self.btn_gen_pwd.setStyleSheet(self._purple_btn_style())
        if self.main_window:
            self.btn_gen_pwd.clicked.connect(self.main_window._show_smart_password_dialog)
        pwd_row.addWidget(self.btn_gen_pwd)
        
        pwd_layout.addLayout(pwd_row)
        
        self.label_pwd_count = QLabel("🔢 数量: 0")
        self.label_pwd_count.setStyleSheet("""
            QLabel {
                color: #27ae60;
                font-size: 11px;
                font-weight: 600;
                padding: 4px 8px;
                background: #eafaf1;
                border-radius: 4px;
                border: 1px solid #abebc6;
            }
        """)
        pwd_layout.addWidget(self.label_pwd_count)
        
        layout.addWidget(pwd_group)
        
        # === 第4行：破解设置 ===
        settings_group = self._create_group_box("⚙️ 破解设置")
        settings_layout = QHBoxLayout(settings_group)
        settings_layout.setSpacing(12)
        
        # 扫描时间
        time_layout = QHBoxLayout()
        time_layout.setSpacing(4)
        time_label = QLabel("⏱️扫描:")
        time_label.setStyleSheet("font-size: 12px; font-weight: 500;")
        time_layout.addWidget(time_label)
        
        self.spin_scan_time = QDoubleSpinBox()
        self.spin_scan_time.setRange(3, 30)
        self.spin_scan_time.setValue(8)
        self.spin_scan_time.setSuffix("s")
        self.spin_scan_time.setFixedWidth(65)
        self.spin_scan_time.setStyleSheet(self._spinbox_style())
        time_layout.addWidget(self.spin_scan_time)
        settings_layout.addLayout(time_layout)
        
        # 连接超时
        timeout_layout = QHBoxLayout()
        timeout_layout.setSpacing(4)
        timeout_label = QLabel("⏳超时:")
        timeout_label.setStyleSheet("font-size: 12px; font-weight: 500;")
        timeout_layout.addWidget(timeout_label)
        
        self.spin_connect_time = QDoubleSpinBox()
        self.spin_connect_time.setRange(3, 10)
        self.spin_connect_time.setValue(3)
        self.spin_connect_time.setSuffix("s")
        self.spin_connect_time.setFixedWidth(65)
        self.spin_connect_time.setStyleSheet(self._spinbox_style())
        timeout_layout.addWidget(self.spin_connect_time)
        settings_layout.addLayout(timeout_layout)
        
        # 防检测
        self.chk_anti_detect = QCheckBox("🛡️防检测")
        self.chk_anti_detect.setStyleSheet("font-size: 12px; font-weight: 500;")
        settings_layout.addWidget(self.chk_anti_detect)
        
        settings_layout.addStretch()
        layout.addWidget(settings_group)
        
        # === 第5行：总体进度 ===
        progress_group = self._create_group_box("📊 总体进度")
        progress_layout = QVBoxLayout(progress_group)
        progress_layout.setSpacing(8)
        
        self.overall_progress = QProgressBar()
        self.overall_progress.setRange(0, 100)
        self.overall_progress.setValue(0)
        self.overall_progress.setFormat("%p%")
        self.overall_progress.setStyleSheet("""
            QProgressBar {
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                text-align: center;
                height: 20px;
                background: #f8f9fa;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3498db, stop:1 #2980b9);
                border-radius: 4px;
            }
        """)
        progress_layout.addWidget(self.overall_progress)
        
        self.label_overall_status = QLabel("准备就绪")
        self.label_overall_status.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        progress_layout.addWidget(self.label_overall_status)
        
        layout.addWidget(progress_group)
        
        # === 第6行：主题切换 ===
        theme_layout = QHBoxLayout()
        theme_layout.addStretch()
        
        self.btn_theme = QPushButton("🌙 暗黑模式")
        self.btn_theme.setMinimumSize(120, 32)
        self.btn_theme.setStyleSheet(self._secondary_btn_style())
        self.btn_theme.clicked.connect(self._toggle_theme)
        theme_layout.addWidget(self.btn_theme)
        
        theme_layout.addStretch()
        layout.addLayout(theme_layout)
        
        layout.addStretch()
        
        # 初始化主题按钮文字
        self._update_theme_button()
    
    def _create_group_box(self, title):
        """创建分组框"""
        theme_manager = get_theme_manager()
        is_dark = theme_manager.get_current_theme() == Theme.DARK
        
        if is_dark:
            style = """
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
            """
        else:
            style = """
            QGroupBox {
                font-size: 12px;
                font-weight: 600;
                color: #2c3e50;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 8px;
                padding-top: 4px;
                background: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 4px;
                color: #3498db;
            }
            """
        group = QGroupBox(title)
        group.setStyleSheet(style)
        return group
    
    def _combo_style(self):
        theme_manager = get_theme_manager()
        is_dark = theme_manager.get_current_theme() == Theme.DARK
        
        if is_dark:
            return """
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
            """
        else:
            return """
            QComboBox {
                padding: 6px 10px;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                background: white;
                font-size: 12px;
                min-height: 18px;
            }
            QComboBox:hover {
                border-color: #3498db;
            }
            QComboBox::drop-down {
                border: none;
                width: 26px;
            }
            """
    
    def _icon_btn_style(self, color):
        theme_manager = get_theme_manager()
        is_dark = theme_manager.get_current_theme() == Theme.DARK
        
        if is_dark:
            return f"""
            QPushButton {{
                border: 2px solid {color};
                border-radius: 6px;
                background: #2d2d2d;
                color: {color};
                font-size: 12px;
                font-weight: 600;
                padding: 2px 8px;
            }}
            QPushButton:hover {{
                background: {color};
                color: white;
            }}
            """
        else:
            return f"""
            QPushButton {{
                border: 2px solid {color};
                border-radius: 6px;
                background: white;
                color: {color};
                font-size: 12px;
                font-weight: 600;
                padding: 2px 8px;
            }}
            QPushButton:hover {{
                background: {color};
                color: white;
            }}
            """
    
    def _primary_btn_style(self):
        theme_manager = get_theme_manager()
        is_dark = theme_manager.get_current_theme() == Theme.DARK
        
        if is_dark:
            return """
            QPushButton {
                border: 2px solid #64b5f6;
                border-radius: 6px;
                background: #64b5f6;
                color: white;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #42a5f5;
            }
            """
        else:
            return """
            QPushButton {
                border: 2px solid #3498db;
                border-radius: 6px;
                background: #3498db;
                color: white;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #2980b9;
            }
            """
    
    def _secondary_btn_style(self):
        theme_manager = get_theme_manager()
        is_dark = theme_manager.get_current_theme() == Theme.DARK
        
        if is_dark:
            return """
            QPushButton {
                border: 2px solid #78909c;
                border-radius: 6px;
                background: #2d2d2d;
                color: #b0bec5;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #3d3d3d;
            }
            """
        else:
            return """
            QPushButton {
                border: 2px solid #95a5a6;
                border-radius: 6px;
                background: white;
                color: #5d6d7e;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #ecf0f1;
            }
            """
    
    def _purple_btn_style(self):
        theme_manager = get_theme_manager()
        is_dark = theme_manager.get_current_theme() == Theme.DARK
        
        if is_dark:
            return """
            QPushButton {
                border: 2px solid #ba68c8;
                border-radius: 6px;
                background: #ba68c8;
                color: white;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #ab47bc;
            }
            """
        else:
            return """
            QPushButton {
                border: 2px solid #9b59b6;
                border-radius: 6px;
                background: #9b59b6;
                color: white;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #8e44ad;
            }
            """
    
    def _spinbox_style(self):
        theme_manager = get_theme_manager()
        is_dark = theme_manager.get_current_theme() == Theme.DARK
        
        if is_dark:
            return """
            QDoubleSpinBox {
                padding: 4px 6px;
                border: 2px solid #555;
                border-radius: 4px;
                background: #3d3d3d;
                color: #e0e0e0;
                font-size: 12px;
            }
            QDoubleSpinBox:focus {
                border-color: #64b5f6;
            }
            """
        else:
            return """
            QDoubleSpinBox {
                padding: 4px 6px;
                border: 2px solid #e0e0e0;
                border-radius: 4px;
                background: white;
                font-size: 12px;
            }
            QDoubleSpinBox:focus {
                border-color: #3498db;
            }
            """
    
    def _toggle_theme(self):
        """切换主题"""
        theme_manager = get_theme_manager()
        theme_manager.toggle_theme()
        self._update_theme_button()
    
    def _update_theme_button(self):
        """更新主题按钮文字"""
        theme_manager = get_theme_manager()
        if theme_manager.get_current_theme() == Theme.DARK:
            self.btn_theme.setText("☀️ 亮色模式")
        else:
            self.btn_theme.setText("🌙 暗黑模式")
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        """拖拽放下事件"""
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path and (file_path.lower().endswith('.txt') or 
                              file_path.lower().endswith('.csv') or 
                              file_path.lower().endswith('.json') or
                              file_path.lower().endswith('.zip')):
                if self.main_window:
                    # 调用主窗口的密码文件选择方法
                    self.main_window._load_password_file_async(file_path)
                    break
        event.acceptProposedAction()
