# -*- coding: UTF-8 -*-
"""
主窗口 - 全新现代化UI设计
采用卡片式布局、实时数据可视化、流畅动画效果
"""
import os
import sys
import datetime
from typing import Optional, List, Dict

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QTextEdit,
    QGroupBox, QDoubleSpinBox, QFileDialog, QMessageBox,
    QCheckBox, QProgressBar, QMenuBar, QMenu, QToolBar,
    QTabWidget, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QSplitter, QFrame, QSpinBox, QGridLayout,
    QScrollArea, QSizePolicy, QSpacerItem, QStackedWidget,
    QGraphicsDropShadowEffect, QApplication, QDialog
)
from PySide6.QtCore import Qt, Signal, QSize, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon, QFont, QAction, QColor, QPalette, QLinearGradient, QBrush, QKeySequence, QShortcut

from .styles import StyleSheet
from .wifi_dialog import WiFiSelectionDialog
from .resume_dialog import ResumeDialog, ResumeSelectionDialog
from .log_widget import LogWidget
from .charts_dialog import ChartsDialog
from .share_result_dialog import ShareResultDialog, DecryptResultDialog
from .audit_log_dialog import AuditLogDialog
from core.worker_thread import (
    ScanWiFiThread, CrackMultipleThread, ResumableCrackThread,
    RefreshInterfaceThread, LoadPasswordFileThread
)
from core.event_system import EventType, emit_event
from core.resume_manager import ResumeManager


class CardWidget(QFrame):
    """卡片式组件 - 带阴影效果"""
    def __init__(self, title: str = "", icon: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        
        # 添加阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(15)
        self.layout.setContentsMargins(20, 20, 20, 20)
        
        if title:
            title_layout = QHBoxLayout()
            if icon:
                icon_label = QLabel(icon)
                icon_label.setStyleSheet("font-size: 20px;")
                title_layout.addWidget(icon_label)
            
            title_label = QLabel(title)
            title_label.setStyleSheet("""
                font-size: 14px;
                font-weight: bold;
                color: #2c3e50;
            """)
            title_layout.addWidget(title_label)
            title_layout.addStretch()
            self.layout.addLayout(title_layout)
            
            # 分隔线
            line = QFrame()
            line.setFrameShape(QFrame.Shape.HLine)
            line.setStyleSheet("background-color: #e0e0e0; max-height: 1px;")
            self.layout.addWidget(line)


class StatCard(QFrame):
    """统计卡片 - 显示实时数据"""
    def __init__(self, title: str, value: str = "0", icon: str = "", color: str = "#3498db", parent=None):
        super().__init__(parent)
        self.setObjectName("statCard")
        self.setFixedSize(180, 100)
        
        # 阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 25))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 图标和标题
        header = QHBoxLayout()
        if icon:
            icon_label = QLabel(icon)
            icon_label.setStyleSheet(f"font-size: 24px; color: {color};")
            header.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        header.addWidget(title_label)
        header.addStretch()
        layout.addLayout(header)
        
        # 数值
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {color};
        """)
        layout.addWidget(self.value_label)
        
        layout.addStretch()
    
    def set_value(self, value: str):
        """更新数值"""
        self.value_label.setText(value)


class RealTimeLogWidget(QFrame):
    """实时日志显示组件"""
    log_signal = Signal(str, str)  # 消息, 级别
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("realTimeLog")
        self.setMinimumHeight(250)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 标题栏
        header = QHBoxLayout()
        title = QLabel("📋 实时日志")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50;")
        header.addWidget(title)
        
        # 日志级别指示器
        self.level_indicators = {}
        for level, (text, color) in [
            ("info", ("信息", "#3498db")),
            ("success", ("成功", "#2ecc71")),
            ("warning", ("警告", "#f39c12")),
            ("error", ("错误", "#e74c3c"))
        ]:
            indicator = QLabel(f"● {text}: 0")
            indicator.setStyleSheet(f"color: {color}; font-size: 11px;")
            self.level_indicators[level] = indicator
            header.addWidget(indicator)
        
        header.addStretch()
        
        # 控制按钮
        self.btn_clear = QPushButton("🗑️ 清空")
        self.btn_clear.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        header.addWidget(self.btn_clear)
        
        layout.addLayout(header)
        
        # 日志显示区域
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #e0e0e0;
                border-radius: 5px;
                padding: 10px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 12px;
            }
        """)
        layout.addWidget(self.log_display)
        
        # 统计
        self.stats = {"info": 0, "success": 0, "warning": 0, "error": 0}
        
        # 连接信号
        self.log_signal.connect(self._add_log)
        self.btn_clear.clicked.connect(self.clear_logs)
    
    def log(self, message: str, level: str = "info"):
        """添加日志"""
        self.log_signal.emit(message, level)
    
    def _add_log(self, message: str, level: str):
        """内部添加日志"""
        colors = {
            "info": "#3498db",
            "success": "#2ecc71", 
            "warning": "#f39c12",
            "error": "#e74c3c"
        }
        
        level_icons = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }
        
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        color = colors.get(level, "#333")
        icon = level_icons.get(level, "")
        
        # 优化握手日志的显示
        is_handshake = "[握手]" in message
        if is_handshake:
            html = f'<div style="background-color: #f0f8ff; padding: 8px; border-left: 4px solid {color}; border-radius: 4px; margin: 4px 0;">'
            html += f'<span style="color: #95a5a6; font-size: 11px;">[{timestamp}]</span> '
            html += f'<span style="color: {color}; font-weight: bold;">{icon} {message}</span>'
            html += '</div>'
        else:
            html = f'<div style="padding: 4px 0;">'
            html += f'<span style="color: #95a5a6; font-size: 11px;">[{timestamp}]</span> '
            html += f'<span style="color: {color}; font-weight: bold;">{icon} [{level.upper()}]</span> '
            html += f'<span style="color: #2c3e50;">{message}</span>'
            html += '</div>'
        
        self.log_display.append(html)
        
        # 更新统计
        if level in self.stats:
            self.stats[level] += 1
            self.level_indicators[level].setText(f"● {level.upper()}: {self.stats[level]}")
        
        # 自动滚动
        scrollbar = self.log_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def clear_logs(self):
        """清空日志"""
        self.log_display.clear()
        for level in self.stats:
            self.stats[level] = 0
            self.level_indicators[level].setText(f"● {level.upper()}: 0")


class WiFiProgressWidget(QFrame):
    """WiFi破解进度组件"""
    def __init__(self, ssid: str, signal: int = 0, total_passwords: int = 0, parent=None):
        super().__init__(parent)
        self.ssid = ssid
        self.signal = signal
        self.total_passwords = total_passwords
        self.current_progress = 0
        
        # 速度计算相关
        self.start_time = None
        self.last_update_time = None
        self.last_progress = 0
        
        self.setObjectName("wifiProgress")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("""
            #wifiProgress {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9ff);
                border: 1px solid #e2e8f0;
                border-radius: 16px;
            }
            #wifiProgress:hover {
                border: 2px solid #667eea;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f0f4ff, stop:1 #e8eefc);
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 头部信息
        header = QHBoxLayout()
        
        # WiFi图标
        self.icon_label = QLabel("📶" if signal > -70 else "📡" if signal > -80 else "⚠️")
        self.icon_label.setStyleSheet("font-size: 28px;")
        header.addWidget(self.icon_label)
        
        header.addSpacing(12)
        
        # WiFi名称和信号
        wifi_info = QVBoxLayout()
        wifi_info.setSpacing(4)
        
        self.name_label = QLabel(ssid)
        self.name_label.setStyleSheet("font-size: 16px; font-weight: 800; color: #1e293b;")
        wifi_info.addWidget(self.name_label)
        
        signal_layout = QHBoxLayout()
        signal_layout.setSpacing(8)
        
        self.signal_label = QLabel(f"📶 {signal}dBm")
        signal_color = "#10b981" if signal > -70 else "#f59e0b" if signal > -80 else "#ef4444"
        self.signal_label.setStyleSheet(f"color: {signal_color}; font-size: 12px; font-weight: 600;")
        signal_layout.addWidget(self.signal_label)
        
        self.total_label = QLabel(f"📦 {total_passwords:,} 密码")
        self.total_label.setStyleSheet("color: #64748b; font-size: 12px; font-weight: 500;")
        signal_layout.addWidget(self.total_label)
        
        signal_layout.addStretch()
        wifi_info.addLayout(signal_layout)
        
        header.addLayout(wifi_info, 1)
        
        # 状态标签
        self.status_label = QLabel("⏳ 等待中")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #64748b;
                font-size: 12px;
                font-weight: 600;
                padding: 6px 12px;
                background-color: #f1f5f9;
                border-radius: 10px;
            }
        """)
        header.addWidget(self.status_label)
        
        layout.addLayout(header)
        
        # 进度条容器
        progress_container = QWidget()
        progress_container.setStyleSheet("""
            QWidget {
                background-color: #f1f5f9;
                border-radius: 12px;
            }
        """)
        progress_layout = QVBoxLayout(progress_container)
        progress_layout.setSpacing(8)
        progress_layout.setContentsMargins(16, 12, 16, 12)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, total_passwords if total_passwords > 0 else 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 8px;
                background-color: #e2e8f0;
                height: 12px;
            }
            QProgressBar::chunk {
                border-radius: 8px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
            }
        """)
        progress_layout.addWidget(self.progress_bar)
        
        # 进度百分比
        self.percent_label = QLabel("0%")
        self.percent_label.setStyleSheet("color: #667eea; font-size: 13px; font-weight: 700;")
        self.percent_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        progress_layout.addWidget(self.percent_label)
        
        layout.addWidget(progress_container)
        
        # 底部信息
        footer = QHBoxLayout()
        
        # 当前密码
        pwd_container = QWidget()
        pwd_layout = QVBoxLayout(pwd_container)
        pwd_layout.setSpacing(4)
        pwd_layout.setContentsMargins(0, 0, 0, 0)
        
        pwd_title = QLabel("当前密码")
        pwd_title.setStyleSheet("color: #94a3b8; font-size: 11px; font-weight: 600;")
        pwd_layout.addWidget(pwd_title)
        
        self.current_pwd_label = QLabel("-")
        self.current_pwd_label.setStyleSheet("color: #1e293b; font-size: 12px; font-weight: 600; font-family: Consolas, Monaco, monospace;")
        pwd_layout.addWidget(self.current_pwd_label)
        
        footer.addWidget(pwd_container)
        
        footer.addStretch()
        
        # 速度
        speed_container = QWidget()
        speed_layout = QVBoxLayout(speed_container)
        speed_layout.setSpacing(4)
        speed_layout.setContentsMargins(0, 0, 0, 0)
        
        speed_title = QLabel("速度")
        speed_title.setStyleSheet("color: #94a3b8; font-size: 11px; font-weight: 600;")
        speed_layout.addWidget(speed_title)
        
        self.speed_label = QLabel("0 pwd/s")
        self.speed_label.setStyleSheet("color: #10b981; font-size: 12px; font-weight: 700;")
        speed_layout.addWidget(self.speed_label)
        
        footer.addWidget(speed_container)
        
        footer.addSpacing(20)
        
        # 预计剩余
        eta_container = QWidget()
        eta_layout = QVBoxLayout(eta_container)
        eta_layout.setSpacing(4)
        eta_layout.setContentsMargins(0, 0, 0, 0)
        
        eta_title = QLabel("预计剩余")
        eta_title.setStyleSheet("color: #94a3b8; font-size: 11px; font-weight: 600;")
        eta_layout.addWidget(eta_title)
        
        self.eta_label = QLabel("--")
        self.eta_label.setStyleSheet("color: #6366f1; font-size: 12px; font-weight: 700;")
        eta_layout.addWidget(self.eta_label)
        
        footer.addWidget(eta_container)
        
        layout.addLayout(footer)
        
        # 阴影效果
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 15))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
    
    def update_progress(self, current: int, password: str = "", speed: float = 0):
        """更新进度"""
        import time
        
        current_time = time.time()
        self.current_progress = current
        self.progress_bar.setValue(current)
        
        # 更新百分比
        percentage = (current / self.total_passwords * 100) if self.total_passwords > 0 else 0
        self.percent_label.setText(f"{percentage:.1f}%")
        
        if password:
            self.current_pwd_label.setText(password)
        
        # 记录开始时间
        if self.start_time is None:
            self.start_time = current_time
            self.last_update_time = current_time
            self.last_progress = current
        
        # 计算速度（如果没有传入speed）
        calculated_speed = speed
        if calculated_speed <= 0:
            time_diff = current_time - self.last_update_time
            progress_diff = current - self.last_progress
            
            if time_diff > 0 and progress_diff > 0:
                # 使用最近一段时间的速度
                calculated_speed = progress_diff / time_diff
                # 更新最后一次记录
                self.last_update_time = current_time
                self.last_progress = current
        
        if calculated_speed > 0:
            self.speed_label.setText(f"{calculated_speed:.1f} pwd/s")
        
        # 计算预计剩余时间
        if calculated_speed > 0 and self.total_passwords > 0:
            remaining = (self.total_passwords - current) / calculated_speed
            if remaining < 60:
                eta = f"{int(remaining)}秒"
            elif remaining < 3600:
                eta = f"{int(remaining/60)}分钟"
            else:
                eta = f"{remaining/3600:.1f}小时"
            self.eta_label.setText(eta)
        
        # 更新状态
        self.status_label.setText(f"🔄 破解中")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #3b82f6;
                font-size: 12px;
                font-weight: 600;
                padding: 6px 12px;
                background-color: #dbeafe;
                border-radius: 10px;
            }
        """)
    
    def set_status(self, status: str, success: bool = False):
        """设置状态"""
        if success:
            self.status_label.setText(f"✅ {status}")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #10b981;
                    font-size: 12px;
                    font-weight: 600;
                    padding: 6px 12px;
                    background-color: #d1fae5;
                    border-radius: 10px;
                }
            """)
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    border: none;
                    border-radius: 8px;
                    background-color: #e2e8f0;
                    height: 12px;
                }
                QProgressBar::chunk {
                    border-radius: 8px;
                    background-color: #10b981;
                }
            """)
            self.percent_label.setStyleSheet("color: #10b981; font-size: 13px; font-weight: 700;")
        elif "失败" in status or "错误" in status:
            self.status_label.setText(f"❌ {status}")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #ef4444;
                    font-size: 12px;
                    font-weight: 600;
                    padding: 6px 12px;
                    background-color: #fee2e2;
                    border-radius: 10px;
                }
            """)
        else:
            self.status_label.setText(f"⏳ {status}")


class MainWindow(QMainWindow):
    """主窗口类 - 全新现代化设计"""
    
    # 信号定义
    log_message = Signal(str, str)
    progress_updated = Signal(int, int)
    crack_finished = Signal(bool, str)
    wifi_progress_updated = Signal(str, int, str, float)  # ssid, current, password, speed

    def __init__(self, wifi_core, crack_engine, plugin_manager, parent=None):
        super().__init__(parent)

        self.wifi_core = wifi_core
        self.crack_engine = crack_engine
        self.plugin_manager = plugin_manager
        
        # 断点续传管理器
        self.resume_manager = ResumeManager()
        
        # 当前运行的线程
        self.current_thread = None
        
        # 当前恢复的会话
        self._resuming_sessions = []
        
        # 扫描结果缓存
        self._last_scanned_networks = {}
        self._last_scanned_securities = {}
        
        # WiFi进度组件字典
        self.wifi_progress_widgets: Dict[str, WiFiProgressWidget] = {}
        
        # 当前选中的WiFi
        self.selected_wifi: List[str] = []
        
        # 统计
        self.stats = {
            "total_wifi": 0,
            "cracking": 0,
            "success": 0,
            "failed": 0,
            "total_attempts": 0
        }
        
        # WiFi进度跟踪（用于计算总体进度）
        self.wifi_progress_tracking: Dict[str, Dict] = {}
        
        # 配置管理器
        from utils.config import ConfigManager
        self.config_manager = ConfigManager()
        
        # 自动保存定时器
        self.auto_save_timer = QTimer()
        self.auto_save_timer.timeout.connect(self._auto_save_progress)
        self.auto_save_interval = 10000  # 10秒自动保存一次
        
        # 主题管理器
        from utils.theme_manager import get_theme_manager
        self.theme_manager = get_theme_manager()

        self.setWindowTitle("WiFi钥匙侠 v1.0 - 笑哈哈")
        self.setMinimumSize(1280, 900)
        self.resize(1400, 950)

        # 初始化UI
        self._init_ui()
        self._init_connections()
        self._init_animations()

        # 加载配置
        self._load_config()
        
        # 设置WiFiCore的日志回调
        self.wifi_core.set_log_callback(self._on_wifi_core_log)
        
        # 初始化插件UI
        self._init_plugin_tabs()
        
        # 应用主题和样式
        self._apply_theme()
        self._apply_modern_style()

    def _apply_theme(self):
        """应用主题"""
        self.theme_manager._apply_theme()
        theme_stylesheet = self.theme_manager.get_stylesheet()
        # 清除原有样式，重新应用
        self.setStyleSheet("")
        if theme_stylesheet:
            self.setStyleSheet(theme_stylesheet)

    def _apply_modern_style(self):
        """应用现代化样式"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f7fa;
            }
            
            /* 卡片样式 */
            #card, #statCard {
                background-color: white;
                border-radius: 10px;
                border: none;
            }
            
            /* 按钮样式 */
            QPushButton {
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: 500;
            }
            
            QPushButton#primary {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                color: white;
            }
            QPushButton#primary:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #5a6fd6, stop:1 #6a4190);
            }
            
            QPushButton#secondary {
                background-color: #e0e0e0;
                color: #333;
            }
            QPushButton#secondary:hover {
                background-color: #d0d0d0;
            }
            
            QPushButton#danger {
                background-color: #e74c3c;
                color: white;
            }
            QPushButton#danger:hover {
                background-color: #c0392b;
            }
            
            QPushButton#success {
                background-color: #2ecc71;
                color: white;
            }
            QPushButton#success:hover {
                background-color: #27ae60;
            }
            
            /* 输入框样式 */
            QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox {
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                padding: 8px 12px;
                background-color: white;
                font-size: 13px;
            }
            QComboBox:focus, QLineEdit:focus {
                border-color: #667eea;
            }
            
            /* 分组框样式 */
            QGroupBox {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
                margin-top: 15px;
                padding-top: 15px;
                font-weight: bold;
                font-size: 13px;
                color: #2c3e50;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
            }
            
            /* TAB样式 */
            QTabWidget::pane {
                border: none;
                background-color: transparent;
            }
            QTabBar::tab {
                background-color: transparent;
                border: none;
                padding: 12px 25px;
                margin-right: 5px;
                font-size: 13px;
                color: #7f8c8d;
                border-bottom: 3px solid transparent;
            }
            QTabBar::tab:selected {
                color: #667eea;
                border-bottom: 3px solid #667eea;
                font-weight: bold;
            }
            QTabBar::tab:hover {
                color: #5a6fd6;
            }
            
            /* 进度条样式 */
            QProgressBar {
                border: none;
                border-radius: 5px;
                background-color: #ecf0f1;
                height: 25px;
                text-align: center;
                font-weight: bold;
            }
            QProgressBar::chunk {
                border-radius: 5px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
            }
            
            /* 表格样式 */
            QTableWidget {
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                background-color: white;
                gridline-color: #f0f0f0;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #e0e0e0;
                font-weight: bold;
                color: #2c3e50;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
            QTableWidget::item:selected {
                background-color: #e8eaf6;
                color: #2c3e50;
            }
            
            /* 菜单样式 */
            QMenuBar {
                background-color: white;
                border-bottom: 1px solid #e0e0e0;
            }
            QMenuBar::item {
                padding: 8px 15px;
                background-color: transparent;
            }
            QMenuBar::item:selected {
                background-color: #e8eaf6;
                color: #667eea;
            }
            QMenu {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 25px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #e8eaf6;
                color: #667eea;
            }
            
            /* 工具栏样式 */
            QToolBar {
                background-color: white;
                border: none;
                padding: 5px;
                spacing: 10px;
            }
            QToolButton {
                border: none;
                border-radius: 6px;
                padding: 8px 15px;
                background-color: transparent;
            }
            QToolButton:hover {
                background-color: #e8eaf6;
            }
            
            /* 状态栏样式 */
            QStatusBar {
                background-color: white;
                border-top: 1px solid #e0e0e0;
                padding: 5px;
            }
            QStatusBar::item {
                border-right: 1px solid #e0e0e0;
                padding: 0 15px;
            }
            
            /* 复选框样式 */
            QCheckBox {
                spacing: 8px;
                font-size: 13px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 4px;
                border: 2px solid #e0e0e0;
            }
            QCheckBox::indicator:checked {
                background-color: #667eea;
                border-color: #667eea;
            }
            
            /* 滚动条样式 */
            QScrollBar:vertical {
                background-color: #f0f0f0;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: #c0c0c0;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #a0a0a0;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

    def _init_ui(self):
        """初始化UI组件 - 全新设计"""
        # 创建工具栏
        self._init_tool_bar()
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(15, 10, 15, 15)

        # === 顶部状态栏 ===
        self._init_top_status_bar()

        # === 顶部统计栏 ===
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        
        self.stat_wifi = StatCard("扫描WiFi", "0", "📶", "#3498db")
        self.stat_cracking = StatCard("正在破解", "0", "🔄", "#f39c12")
        self.stat_success = StatCard("破解成功", "0", "✅", "#2ecc71")
        self.stat_failed = StatCard("破解失败", "0", "❌", "#e74c3c")
        self.stat_attempts = StatCard("总尝试次数", "0", "🔢", "#9b59b6")
        
        stats_layout.addWidget(self.stat_wifi)
        stats_layout.addWidget(self.stat_cracking)
        stats_layout.addWidget(self.stat_success)
        stats_layout.addWidget(self.stat_failed)
        stats_layout.addWidget(self.stat_attempts)
        stats_layout.addStretch()
        
        main_layout.addLayout(stats_layout)

        # === 主内容区 - 分割器 ===
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧：控制面板
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)
        
        # 右侧：实时显示区
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([450, 950])
        splitter.setHandleWidth(2)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #e0e0e0;
            }
            QSplitter::handle:hover {
                background-color: #667eea;
            }
        """)
        
        main_layout.addWidget(splitter, 1)
        
        # 初始化快捷键
        self._init_shortcuts()

    def _create_left_panel(self):
        """创建左侧面板 - 紧凑布局，无滚动条"""
        from .left_panel import LeftPanel
        self.left_panel = LeftPanel(self)
        return self.left_panel
    
    # 属性访问器，用于访问左侧面板中的控件
    @property
    def combo_iface(self):
        return self.left_panel.combo_iface
    
    @property
    def btn_refresh_iface(self):
        return self.left_panel.btn_refresh_iface
    
    @property
    def btn_resume(self):
        return self.left_panel.btn_resume
    
    @property
    def btn_view_progress(self):
        return self.left_panel.btn_view_progress
    
    @property
    def btn_reset_progress(self):
        return self.left_panel.btn_reset_progress
    
    @property
    def combo_wifi(self):
        return self.left_panel.combo_wifi
    
    @property
    def btn_scan(self):
        return self.left_panel.btn_scan
    
    @property
    def label_selected_wifi(self):
        return self.left_panel.label_selected_wifi
    
    @property
    def label_pwd_file(self):
        return self.left_panel.label_pwd_file
    
    @property
    def btn_select_pwd(self):
        return self.left_panel.btn_select_pwd
    
    @property
    def btn_gen_pwd(self):
        return self.left_panel.btn_gen_pwd
    
    @property
    def label_pwd_count(self):
        return self.left_panel.label_pwd_count
    
    @property
    def spin_scan_time(self):
        return self.left_panel.spin_scan_time
    
    @property
    def spin_connect_time(self):
        return self.left_panel.spin_connect_time
    
    @property
    def chk_anti_detect(self):
        return self.left_panel.chk_anti_detect
    
    @property
    def overall_progress(self):
        return self.left_panel.overall_progress
    
    @property
    def label_overall_status(self):
        return self.left_panel.label_overall_status

    def _create_right_panel(self):
        """创建右侧面板 - 实时显示区"""
        # 使用TAB切换不同的实时视图
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)
        
        # TAB 1: 实时进度
        self._init_progress_tab()
        
        # TAB 2: 详细日志
        self._init_log_tab()
        
        # TAB 3: 破解历史
        self._init_history_tab()
        
        # TAB 4: 插件功能
        self._init_plugins_tab()
        
        return self.tab_widget

    def _init_progress_tab(self):
        """初始化实时进度TAB"""
        progress_tab = QWidget()
        layout = QVBoxLayout(progress_tab)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # WiFi进度列表区域
        wifi_list_card = CardWidget("WiFi破解进度", "📶")
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background-color: transparent; border: none;")
        
        self.wifi_progress_container = QWidget()
        self.wifi_progress_layout = QVBoxLayout(self.wifi_progress_container)
        self.wifi_progress_layout.setSpacing(10)
        self.wifi_progress_layout.setContentsMargins(0, 0, 0, 0)
        self.wifi_progress_layout.addStretch()
        
        scroll.setWidget(self.wifi_progress_container)
        wifi_list_card.layout.addWidget(scroll)
        
        layout.addWidget(wifi_list_card, 2)
        
        # 实时日志
        self.realtime_log = RealTimeLogWidget()
        self.realtime_log.setMinimumHeight(300)
        layout.addWidget(self.realtime_log, 3)
        
        self.tab_widget.addTab(progress_tab, "📊 实时进度")

    def _init_log_tab(self):
        """初始化日志TAB"""
        log_tab = QWidget()
        layout = QVBoxLayout(log_tab)
        layout.setContentsMargins(10, 10, 10, 10)
        
        self.log_widget = LogWidget()
        layout.addWidget(self.log_widget)
        
        self.tab_widget.addTab(log_tab, "📝 详细日志")

    def _init_history_tab(self):
        """初始化历史记录TAB"""
        history_tab = QWidget()
        layout = QVBoxLayout(history_tab)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 历史记录表格卡片
        table_card = CardWidget("破解历史", "📜")
        
        self.table_history = QTableWidget()
        self.table_history.setColumnCount(7)
        self.table_history.setHorizontalHeaderLabels([
            "", "时间", "WiFi名称", "密码", "尝试次数", "状态", "操作"
        ])
        self.table_history.horizontalHeader().setStretchLastSection(True)
        self.table_history.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_history.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table_history.setAlternatingRowColors(True)
        # 设置复选框列宽度
        self.table_history.setColumnWidth(0, 40)
        
        table_card.layout.addWidget(self.table_history)
        
        # 历史记录按钮
        btn_layout = QHBoxLayout()
        
        # 全选/取消全选
        select_all_btn = QPushButton("☑️ 全选")
        select_all_btn.setObjectName("secondary")
        select_all_btn.clicked.connect(self._select_all_history)
        btn_layout.addWidget(select_all_btn)
        
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setObjectName("secondary")
        refresh_btn.clicked.connect(self._load_history)
        btn_layout.addWidget(refresh_btn)
        
        btn_layout.addStretch()
        
        # 批量操作
        batch_delete_btn = QPushButton("🗑️ 批量删除")
        batch_delete_btn.setObjectName("secondary")
        batch_delete_btn.clicked.connect(self._batch_delete_history)
        btn_layout.addWidget(batch_delete_btn)
        
        batch_export_btn = QPushButton("💾 批量导出")
        batch_export_btn.setObjectName("secondary")
        batch_export_btn.clicked.connect(self._batch_export_history)
        btn_layout.addWidget(batch_export_btn)
        
        btn_layout.addSpacing(20)
        
        clear_btn = QPushButton("🗑️ 清空历史")
        clear_btn.setObjectName("secondary")
        clear_btn.clicked.connect(self._clear_history)
        btn_layout.addWidget(clear_btn)
        
        export_btn = QPushButton("💾 导出全部")
        export_btn.setObjectName("secondary")
        export_btn.clicked.connect(self._export_history)
        btn_layout.addWidget(export_btn)
        
        btn_layout.addStretch()
        table_card.layout.addLayout(btn_layout)
        
        layout.addWidget(table_card)
        
        self.tab_widget.addTab(history_tab, "📜 历史记录")

    def _init_plugins_tab(self):
        """初始化插件TAB"""
        plugins_tab = QWidget()
        layout = QVBoxLayout(plugins_tab)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 顶部搜索和操作区
        top_bar = QHBoxLayout()
        
        # 搜索框
        search_label = QLabel("🔍 搜索插件:")
        search_label.setStyleSheet("font-size: 13px; color: #7f8c8d;")
        top_bar.addWidget(search_label)
        
        self.plugin_search = QLineEdit()
        self.plugin_search.setPlaceholderText("输入插件名称或描述...")
        self.plugin_search.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #667eea;
            }
        """)
        self.plugin_search.textChanged.connect(self._filter_plugins)
        top_bar.addWidget(self.plugin_search)
        
        top_bar.addStretch()
        
        # 统计标签
        self.plugin_count_label = QLabel("总计 0 个插件 | 已加载 0 个")
        self.plugin_count_label.setStyleSheet("font-size: 13px; color: #7f8c8d;")
        top_bar.addWidget(self.plugin_count_label)
        
        top_bar.addSpacing(10)
        
        # 刷新按钮
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setObjectName("secondary")
        refresh_btn.clicked.connect(self._refresh_plugins_list)
        top_bar.addWidget(refresh_btn)
        
        layout.addLayout(top_bar)
        
        # 插件列表容器（使用网格布局实现卡片式）
        self.plugins_container = QWidget()
        self.plugins_layout = QGridLayout(self.plugins_container)
        self.plugins_layout.setSpacing(12)
        self.plugins_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.plugins_container)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: #f8f9fa;
                border: none;
                border-radius: 8px;
            }
        """)
        
        layout.addWidget(scroll, 1)
        
        self.tab_widget.addTab(plugins_tab, "🔌 插件中心")
    
    def _filter_plugins(self):
        """过滤插件"""
        self._refresh_plugins_list()
    
    def _refresh_plugins_list(self):
        """刷新插件列表"""
        # 清空现有插件
        while self.plugins_layout.count():
            item = self.plugins_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # 加载所有可用插件（包括未加载的）
        plugins = self.plugin_manager.list_available_plugins()
        
        # 过滤插件
        search_text = self.plugin_search.text().lower().strip() if hasattr(self, 'plugin_search') else ''
        if search_text:
            plugins = [
                p for p in plugins
                if search_text in p.get('name', '').lower()
                or search_text in p.get('description', '').lower()
                or search_text in p.get('author', '').lower()
            ]
        
        # 更新统计
        loaded_count = sum(1 for p in plugins if p.get('loaded', False))
        self.plugin_count_label.setText(f"总计 {len(plugins)} 个插件 | 已加载 {loaded_count} 个")
        
        if not plugins:
            no_plugin_widget = QWidget()
            no_plugin_layout = QVBoxLayout(no_plugin_widget)
            no_plugin_layout.setSpacing(20)
            no_plugin_layout.setContentsMargins(40, 60, 40, 60)
            
            icon_label = QLabel("🔌")
            icon_label.setStyleSheet("font-size: 48px;")
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_plugin_layout.addWidget(icon_label)
            
            text_label = QLabel("暂无匹配的插件" if search_text else "暂无可用插件")
            text_label.setStyleSheet("font-size: 16px; color: #95a5a6;")
            text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_plugin_layout.addWidget(text_label)
            
            no_plugin_layout.addStretch()
            self.plugins_layout.addWidget(no_plugin_widget, 0, 0, 1, 2)
            return
        
        # 添加每个插件卡片（一行2个）
        for i, plugin_info in enumerate(plugins):
            plugin_card = self._create_plugin_card(plugin_info)
            row = i // 2
            col = i % 2
            self.plugins_layout.addWidget(plugin_card, row, col)
    
    def _create_plugin_card(self, plugin_info):
        """创建插件卡片"""
        is_loaded = plugin_info.get('loaded', False)
        plugin_name = plugin_info.get('plugin_name', '')
        
        card = QFrame()
        card.setMaximumWidth(480)
        card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #fafbff);
                border: 1px solid #e5e7eb;
                border-radius: 20px;
            }
            QFrame:hover {
                border: 2px solid #667eea;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f0f4ff, stop:1 #e8eefc);
            }
        """)
        
        # 添加阴影效果
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 15))
        shadow.setOffset(0, 8)
        card.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(18)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # 插件标题行
        title_layout = QHBoxLayout()
        
        # 插件图标/标识
        plugin_name_str = plugin_info.get('name', '')
        if plugin_name_str.startswith('AI'):
            icon_text = "🤖"
        elif is_loaded:
            icon_text = "✅"
        else:
            icon_text = "🔌"
        icon_widget = QLabel(icon_text)
        
        if is_loaded:
            gradient_start = "#667eea"
            gradient_end = "#764ba2"
        else:
            gradient_start = "#94a3b8"
            gradient_end = "#64748b"
        
        icon_widget.setStyleSheet(f"""
            QLabel {{
                font-size: 32px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {gradient_start}, stop:1 {gradient_end});
                padding: 14px;
                border-radius: 16px;
            }}
        """)
        icon_widget.setFixedSize(64, 64)
        icon_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_layout.addWidget(icon_widget)
        
        title_layout.addSpacing(18)
        
        # 名称和版本
        name_version_layout = QVBoxLayout()
        name_version_layout.setSpacing(8)
        
        name_label = QLabel(plugin_info.get('name', '未知插件'))
        name_label.setStyleSheet("font-size: 20px; font-weight: 800; color: #1e293b;")
        name_version_layout.addWidget(name_label)
        
        info_layout = QHBoxLayout()
        info_layout.setSpacing(12)
        
        version_label = QLabel(f"v{plugin_info.get('version', '0.0.0')}")
        version_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: white;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                padding: 5px 14px;
                border-radius: 12px;
                font-weight: 700;
            }
        """)
        info_layout.addWidget(version_label)
        
        status_label = QLabel("✓ 已启用" if is_loaded else "○ 未启用")
        status_label.setStyleSheet(f"""
            QLabel {{
                font-size: 12px;
                color: {"#059669" if is_loaded else "#64748b"};
                background-color: {"#d1fae5" if is_loaded else "#f1f5f9"};
                padding: 5px 14px;
                border-radius: 12px;
                font-weight: 600;
            }}
        """)
        info_layout.addWidget(status_label)
        
        author_label = QLabel(f"👤 {plugin_info.get('author', '未知')}")
        author_label.setStyleSheet("font-size: 12px; color: #64748b; font-weight: 500;")
        info_layout.addWidget(author_label)
        
        info_layout.addStretch()
        name_version_layout.addLayout(info_layout)
        
        name_version_layout.addStretch()
        title_layout.addLayout(name_version_layout, 1)
        
        layout.addLayout(title_layout)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #e2e8f0; max-height: 1px;")
        layout.addWidget(line)
        
        # 描述
        desc_label = QLabel(plugin_info.get('description', '暂无描述'))
        desc_label.setStyleSheet("font-size: 14px; color: #475569; line-height: 1.8;")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        # 插件操作按钮
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        # 安装/卸载按钮
        if is_loaded:
            unload_btn = QPushButton("📦 卸载")
            unload_btn.setObjectName("secondary")
            unload_btn.setMinimumHeight(44)
            unload_btn.setMinimumWidth(100)
            unload_btn.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ef4444, stop:1 #dc2626);
                    color: white;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #dc2626, stop:1 #b91c1c);
                }
                QPushButton:pressed {
                    background: #991b1b;
                }
            """)
            unload_btn.clicked.connect(lambda checked=False, pn=plugin_name: self._unload_plugin(pn))
            btn_layout.addWidget(unload_btn)
        else:
            load_btn = QPushButton("📦 安装")
            load_btn.setObjectName("primary")
            load_btn.setMinimumHeight(44)
            load_btn.setMinimumWidth(100)
            load_btn.setStyleSheet("""
                QPushButton {
                    font-weight: 600;
                }
            """)
            load_btn.clicked.connect(lambda checked=False, pn=plugin_name: self._load_plugin(pn))
            btn_layout.addWidget(load_btn)
        
        # 说明按钮
        info_btn = QPushButton("ℹ️ 说明")
        info_btn.setObjectName("secondary")
        info_btn.setMinimumHeight(44)
        info_btn.setMinimumWidth(100)
        info_btn.setStyleSheet("""
            QPushButton {
                font-weight: 600;
            }
        """)
        info_btn.clicked.connect(lambda checked=False, pi=plugin_info: self._show_plugin_info(pi))
        btn_layout.addWidget(info_btn)
        
        # 使用按钮（仅已加载的插件可用）
        use_btn = QPushButton("🚀 使用")
        use_btn.setObjectName("success" if is_loaded else "secondary")
        use_btn.setMinimumHeight(44)
        use_btn.setMinimumWidth(100)
        use_btn.setEnabled(is_loaded)
        use_btn.setStyleSheet("""
            QPushButton {
                font-weight: 600;
            }
            QPushButton:disabled {
                background-color: #cbd5e1;
                color: #94a3b8;
            }
        """)
        
        # 保存插件信息到按钮的属性中
        use_btn.setProperty('plugin_info', plugin_info)
        
        if is_loaded:
            use_btn.clicked.connect(self._on_use_plugin_clicked)
        
        btn_layout.addWidget(use_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        return card
    
    def _load_plugin(self, plugin_name: str):
        """加载插件"""
        try:
            success = self.plugin_manager.load_plugin_by_name(plugin_name)
            if success:
                self._on_log_message(f"插件加载成功: {plugin_name}", "success")
                self._refresh_plugins_list()
            else:
                QMessageBox.warning(self, "警告", f"插件加载失败: {plugin_name}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载插件时出错: {str(e)}")
    
    def _unload_plugin(self, plugin_name: str):
        """卸载插件"""
        reply = QMessageBox.question(
            self,
            "确认卸载",
            f"确定要卸载插件 [{plugin_name}] 吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.plugin_manager.unload_plugin(plugin_name)
                self._on_log_message(f"插件已卸载: {plugin_name}", "info")
                self._refresh_plugins_list()
            except Exception as e:
                QMessageBox.critical(self, "错误", f"卸载插件时出错: {str(e)}")
    
    def _show_plugin_info(self, plugin_info: dict):
        """显示插件说明"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"📋 {plugin_info.get('name', '插件说明')}")
        dialog.setMinimumWidth(500)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # 插件名称
        name_label = QLabel(plugin_info.get('name', '未知插件'))
        name_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(name_label)
        
        # 版本和作者
        info_layout = QHBoxLayout()
        version_label = QLabel(f"版本: v{plugin_info.get('version', '0.0.0')}")
        version_label.setStyleSheet("font-size: 13px; color: #7f8c8d;")
        info_layout.addWidget(version_label)
        
        author_label = QLabel(f"作者: {plugin_info.get('author', '未知')}")
        author_label.setStyleSheet("font-size: 13px; color: #7f8c8d;")
        info_layout.addWidget(author_label)
        
        status_label = QLabel("状态: " + ("已加载" if plugin_info.get('loaded', False) else "未加载"))
        status_label.setStyleSheet("font-size: 13px; color: #7f8c8d;")
        info_layout.addWidget(status_label)
        
        info_layout.addStretch()
        layout.addLayout(info_layout)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #e0e0e0; max-height: 1px; margin: 10px 0;")
        layout.addWidget(line)
        
        # 描述
        desc_title = QLabel("📝 功能描述")
        desc_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #34495e; margin-top: 5px;")
        layout.addWidget(desc_title)
        
        desc_label = QLabel(plugin_info.get('description', '暂无描述'))
        desc_label.setStyleSheet("font-size: 14px; color: #5a6c7d; line-height: 1.8;")
        desc_label.setWordWrap(True)
        desc_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.addWidget(desc_label)
        
        # 关闭按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.setObjectName("primary")
        close_btn.setMinimumWidth(120)
        close_btn.setMinimumHeight(40)
        close_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)
        
        dialog.exec()
    
    def _show_plugin_menu(self, plugin):
        """显示插件菜单"""
        from PySide6.QtWidgets import QMenu
        
        if not hasattr(plugin, 'menu_items') or not plugin.menu_items:
            return
        
        menu = QMenu(self)
        
        for menu_item in plugin.menu_items:
            action = menu.addAction(menu_item.label)
            if menu_item.icon:
                action.setIcon(QIcon(menu_item.icon))
            if menu_item.shortcut:
                action.setShortcut(QKeySequence(menu_item.shortcut))
            action.triggered.connect(menu_item.callback)
        
        # 获取使用按钮的位置
        sender = self.sender()
        if sender:
            menu.exec(sender.mapToGlobal(sender.rect().bottomLeft()))
    
    def _on_use_plugin_clicked(self):
        """处理使用按钮点击"""
        sender = self.sender()
        if not sender:
            return
        
        plugin_info = sender.property('plugin_info')
        if not plugin_info:
            return
        
        # 找到对应的插件实例
        found_plugin = None
        plugin_key = None
        for p_name, p_instance in self.plugin_manager._plugins.items():
            if p_instance.name == plugin_info.get('name'):
                found_plugin = p_instance
                plugin_key = p_name
                break
        
        if not found_plugin:
            return
        
        # 检查插件是否有菜单项
        if hasattr(found_plugin, 'menu_items') and found_plugin.menu_items:
            self._show_plugin_menu(found_plugin)
        elif plugin_key:
            self._execute_plugin(plugin_key)
    
    def _execute_plugin(self, plugin_name: str):
        """执行插件"""
        try:
            plugin = self.plugin_manager.get_plugin(plugin_name)
            if plugin:
                plugin.execute()
                self._on_log_message(f"执行插件: {plugin_name}", "info")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"执行插件时出错: {str(e)}")
            self._on_log_message(f"执行插件失败: {str(e)}", "error")

    def _init_tool_bar(self):
        """初始化工具栏"""
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # 扫描按钮
        scan_btn = QPushButton("🔍 扫描")
        scan_btn.setObjectName("secondary")
        scan_btn.clicked.connect(self._scan_wifi)
        toolbar.addWidget(scan_btn)
        
        toolbar.addSeparator()
        
        # 控制按钮
        self.toolbar_start = QPushButton("▶️ 开始")
        self.toolbar_start.setObjectName("primary")
        self.toolbar_start.setEnabled(False)  # 初始禁用，需要选择WiFi后才能开始
        self.toolbar_start.setToolTip("请先扫描并选择WiFi")
        self.toolbar_start.clicked.connect(self._start_crack)
        toolbar.addWidget(self.toolbar_start)
        
        self.toolbar_pause = QPushButton("⏸️ 暂停")
        self.toolbar_pause.setEnabled(False)
        self.toolbar_pause.clicked.connect(self._pause_crack)
        toolbar.addWidget(self.toolbar_pause)
        
        self.toolbar_stop = QPushButton("⏹️ 停止")
        self.toolbar_stop.setEnabled(False)
        self.toolbar_stop.clicked.connect(self._stop_crack)
        toolbar.addWidget(self.toolbar_stop)
        
        toolbar.addSeparator()
        
        # 快速操作
        resume_btn = QPushButton("🔄 续传")
        resume_btn.setObjectName("secondary")
        resume_btn.clicked.connect(self._show_resume_dialog)
        toolbar.addWidget(resume_btn)

    def _init_shortcuts(self):
        """初始化快捷键"""
        # F5 - 刷新网卡
        refresh_shortcut = QShortcut(QKeySequence.StandardKey.Refresh, self)
        refresh_shortcut.activated.connect(self._refresh_interfaces)
        
        # Ctrl+F5 - 扫描WiFi
        scan_shortcut = QShortcut(QKeySequence("Ctrl+F5"), self)
        scan_shortcut.activated.connect(self._scan_wifi)
        
        # Space - 暂停/继续
        pause_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Space), self)
        pause_shortcut.activated.connect(self._toggle_pause)
        
        # Escape - 停止
        stop_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        stop_shortcut.activated.connect(self._stop_crack)
        
        # Ctrl+O - 选择密码文件
        open_pwd_shortcut = QShortcut(QKeySequence.StandardKey.Open, self)
        open_pwd_shortcut.activated.connect(self._select_password_file)
        
        # Ctrl+G - 智能密码生成
        gen_pwd_shortcut = QShortcut(QKeySequence("Ctrl+G"), self)
        gen_pwd_shortcut.activated.connect(self._show_smart_password_dialog)
        
        # Ctrl+T - 切换主题
        theme_shortcut = QShortcut(QKeySequence("Ctrl+T"), self)
        theme_shortcut.activated.connect(self._toggle_theme_shortcut)
    
    def _toggle_pause(self):
        """切换暂停/继续"""
        if hasattr(self, 'current_thread') and self.current_thread and self.current_thread.isRunning():
            if self.current_thread.is_paused:
                self._resume_crack()
            else:
                self._pause_crack()
    
    def _toggle_theme_shortcut(self):
        """快捷键切换主题"""
        if hasattr(self.left_panel, '_toggle_theme'):
            self.left_panel._toggle_theme()

    def _init_top_status_bar(self):
        """初始化顶部状态栏"""
        # 创建顶部状态栏容器
        status_widget = QWidget()
        status_widget.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
                border-radius: 8px;
                padding: 8px 15px;
            }
        """)
        
        status_layout = QHBoxLayout(status_widget)
        status_layout.setSpacing(20)
        status_layout.setContentsMargins(10, 8, 10, 8)
        
        # 状态消息
        self.top_status_message = QLabel("🎯 就绪")
        self.top_status_message.setStyleSheet("color: #ecf0f1; font-size: 13px; font-weight: 500;")
        status_layout.addWidget(self.top_status_message)
        
        status_layout.addStretch()
        
        # WiFi状态
        self.status_wifi = QLabel("📶 WiFi: 未扫描")
        self.status_wifi.setStyleSheet("color: #bdc3c7; font-size: 12px;")
        status_layout.addWidget(self.status_wifi)
        
        # 密码状态
        self.status_password = QLabel("🔑 密码: 0")
        self.status_password.setStyleSheet("color: #bdc3c7; font-size: 12px;")
        status_layout.addWidget(self.status_password)
        
        # 进度状态
        self.status_progress = QLabel("📊 进度: 0%")
        self.status_progress.setStyleSheet("color: #bdc3c7; font-size: 12px;")
        status_layout.addWidget(self.status_progress)
        
        # 速度状态
        self.status_speed = QLabel("⚡ 速度: 0 pwd/s")
        self.status_speed.setStyleSheet("color: #bdc3c7; font-size: 12px;")
        status_layout.addWidget(self.status_speed)
        
        # 添加到主布局
        self.main_layout().addWidget(status_widget)
    
    def main_layout(self):
        """获取主布局"""
        return self.centralWidget().layout()
    
    def set_top_status_message(self, message, color="#ecf0f1"):
        """设置顶部状态栏消息"""
        self.top_status_message.setText(message)
        self.top_status_message.setStyleSheet(f"color: {color}; font-size: 13px; font-weight: 500;")

    def _init_connections(self):
        """初始化信号连接"""
        # 日志信号
        self.log_message.connect(self._on_log_message)
        
        # WiFi进度信号
        self.wifi_progress_updated.connect(self._on_wifi_progress_updated)
        
        # 主题变化信号
        self.theme_manager.theme_changed.connect(self._on_theme_changed)
        
        # 网卡选择变化监听
        self.combo_iface.currentIndexChanged.connect(self._on_interface_changed)
        
        # WiFi下拉框选择变化监听
        self.combo_wifi.currentIndexChanged.connect(self._on_wifi_combo_changed)
        
        # TAB切换监听
        self.tab_widget.currentChanged.connect(self._on_tab_changed)
        
        # 配置变化自动保存
        self.spin_scan_time.valueChanged.connect(self._save_config)
        self.spin_connect_time.valueChanged.connect(self._save_config)
        self.chk_anti_detect.stateChanged.connect(self._save_config)

    def _init_animations(self):
        """初始化动画效果"""
        # 统计卡片动画
        self.stat_animations = []
    
    def _on_tab_changed(self, index):
        """TAB切换时触发"""
        # 索引2是历史记录TAB
        if index == 2:
            self._load_history()

    def _init_plugin_tabs(self):
        """初始化插件自定义TAB页"""
        for plugin_name, plugin in self.plugin_manager._plugins.items():
            if hasattr(plugin, 'create_tab'):
                try:
                    tab_widget = plugin.create_tab()
                    if tab_widget:
                        self.tab_widget.addTab(tab_widget, f"🔌 {plugin.name}")
                except Exception as e:
                    print(f"[插件] {plugin_name} 创建TAB页失败: {e}")

    def _load_plugin_table(self):
        """加载插件列表"""
        plugins = self.plugin_manager.list_plugins()
        self.table_plugins.setRowCount(len(plugins))
        
        for i, info in enumerate(plugins):
            self.table_plugins.setItem(i, 0, QTableWidgetItem(info.get('name', 'N/A')))
            self.table_plugins.setItem(i, 1, QTableWidgetItem(info.get('version', 'N/A')))
            self.table_plugins.setItem(i, 2, QTableWidgetItem(info.get('author', 'Unknown')))
            self.table_plugins.setItem(i, 3, QTableWidgetItem(info.get('description', '')))
        
        self.table_plugins.resizeColumnsToContents()

    # === 事件处理方法 ===
    
    def _on_log_message(self, message: str, level: str = "info"):
        """处理日志消息"""
        self.realtime_log.log(message, level)
        self.log_widget.append_log(message, level)
    
    def _on_wifi_progress_updated(self, ssid: str, current: int, password: str, speed: float):
        """处理WiFi进度更新"""
        if ssid in self.wifi_progress_widgets:
            widget = self.wifi_progress_widgets[ssid]
            widget.update_progress(current, password, speed)
        
        # 更新顶部状态栏的速度（如果有速度的话）
        if speed > 0:
            self.status_speed.setText(f"⚡ 速度: {speed:.1f} pwd/s")
    
    def _on_theme_changed(self, theme):
        """处理主题变化"""
        # 清除所有样式
        self.setStyleSheet("")
        # 应用主题
        self.theme_manager._apply_theme()
        theme_stylesheet = self.theme_manager.get_stylesheet()
        if theme_stylesheet:
            self.setStyleSheet(theme_stylesheet)
        # 应用现代样式
        self._apply_modern_style()
    
    def _on_wifi_core_log(self, message: str, level: str = "info"):
        """处理WiFiCore的日志消息（包括握手过程）"""
        self._on_log_message(message, level)
    
    def _refresh_interfaces(self):
        """刷新网卡列表"""
        self._on_log_message("正在刷新网卡列表...", "info")
        self.btn_refresh_iface.setEnabled(False)
        self.set_top_status_message("🔄 正在刷新网卡列表...", "#f39c12")
        
        # 停止当前线程
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait(1000)
        
        self.current_thread = RefreshInterfaceThread(self.wifi_core)
        self.current_thread.finished.connect(self._on_refresh_finished)
        self.current_thread.error.connect(self._on_refresh_error)
        self.current_thread.log.connect(lambda msg: self._on_log_message(msg, "info"))
        self.current_thread.start()
    
    def _on_refresh_finished(self, result):
        """刷新网卡完成"""
        interfaces = result.get('interfaces', [])
        self.combo_iface.clear()
        
        if not interfaces:
            self.combo_iface.addItem("—— 未找到无线网卡 ——")
            self._on_log_message("未找到无线网卡，请确保电脑有无线网卡", "warning")
        else:
            for iface in interfaces:
                display_text = f"{iface['name']} ({iface['status']})"
                self.combo_iface.addItem(display_text, iface['index'])
            
            # 自动选择第一个网卡
            if self.combo_iface.count() > 0:
                self.combo_iface.setCurrentIndex(0)
                # 选中后立即设置到wifi_core
                index = self.combo_iface.currentData()
                if index is not None:
                    self.wifi_core.select_interface(index)
                    self._on_log_message(f"已自动选择网卡: {self.combo_iface.currentText()}", "info")
            
            self._on_log_message(f"已刷新网卡列表，发现 {len(interfaces)} 个网卡", "success")
            # 更新统计
            self.stats["total_wifi"] = len(interfaces)
            self.stat_wifi.set_value(str(len(interfaces)))
        
        self.set_top_status_message("🎯 就绪")
        self.btn_refresh_iface.setEnabled(True)
    
    def _on_interface_changed(self, index):
        """网卡选择变化时触发"""
        if index >= 0:
            data = self.combo_iface.itemData(index)
            if data is not None:
                self.wifi_core.select_interface(data)
                self._on_log_message(f"已选择网卡: {self.combo_iface.currentText()}", "info")
    
    def _on_wifi_combo_changed(self, index):
        """WiFi下拉框选择变化时触发"""
        if index > 0:  # 索引0是提示文字
            ssid = self.combo_wifi.itemData(index)
            if ssid:
                self.selected_wifi = [ssid]
                self.label_selected_wifi.setText(f"✅ 已选择: {ssid}")
                self.label_selected_wifi.setStyleSheet("""
                    QLabel {
                        color: #27ae60;
                        font-size: 13px;
                        font-weight: 600;
                        padding: 8px 12px;
                        background: #eafaf1;
                        border-radius: 6px;
                        border: 1px solid #abebc6;
                    }
                """)
                self._on_log_message(f"已选择WiFi: {ssid}", "success")
                
                # 启用开始按钮
                self.toolbar_start.setEnabled(True)
                self.toolbar_start.setToolTip(f"开始破解选中的WiFi: {ssid}")
        else:
            # 选择了提示文字，禁用开始按钮
            self.toolbar_start.setEnabled(False)
            self.toolbar_start.setToolTip("请先扫描并选择WiFi")
    
    def _on_refresh_error(self, error_msg):
        """刷新网卡错误"""
        self._on_log_message(f"刷新网卡失败: {error_msg}", "error")
        QMessageBox.critical(self, "错误", f"刷新网卡失败: {error_msg}")
        self.set_top_status_message("❌ 刷新失败", "#e74c3c")
        self.btn_refresh_iface.setEnabled(True)
    
    def _scan_wifi(self):
        """扫描WiFi - 动态添加版本"""
        # 检查是否选择了网卡
        if self.wifi_core.current_iface is None:
            # 尝试获取当前选择的网卡
            index = self.combo_iface.currentData()
            if index is not None:
                self.wifi_core.select_interface(index)
                self._on_log_message(f"已自动选择网卡: {self.combo_iface.currentText()}", "info")
            else:
                QMessageBox.warning(self, "警告", "请先刷新并选择一个网卡！")
                return
        
        self._on_log_message("开始扫描WiFi...", "info")
        self.btn_scan.setEnabled(False)
        self.set_top_status_message("🔍 正在扫描WiFi...", "#3498db")
        self.status_progress.setText("📊 进度: 扫描中...")
        
        # 先弹出动态WiFi选择对话框
        from .dynamic_wifi_dialog import DynamicWiFiSelectionDialog
        self._dynamic_wifi_dialog = DynamicWiFiSelectionDialog(parent=self)
        
        # 停止当前线程
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait(1000)
        
        scan_time = self.spin_scan_time.value()
        self.current_thread = ScanWiFiThread(self.wifi_core, scan_time)
        
        # 连接信号
        self.current_thread.wifi_found.connect(self._dynamic_wifi_dialog.add_wifi)
        self.current_thread.finished.connect(self._on_dynamic_scan_finished)
        self.current_thread.error.connect(self._on_dynamic_scan_error)
        self.current_thread.log.connect(lambda msg: self._on_log_message(msg, "info"))
        
        # 显示对话框（非模态）
        self._dynamic_wifi_dialog.show()
        
        # 开始扫描
        self.current_thread.start()
    
    def _on_dynamic_scan_finished(self, result):
        """动态扫描完成"""
        networks = result.get('networks', [])
        securities = result.get('securities', {})
        
        # 保存扫描结果
        self._last_scanned_networks = {n.ssid: n for n in networks}
        self._last_scanned_securities = securities
        
        # 更新下拉框
        self.combo_wifi.clear()
        self.combo_wifi.addItem("—— 点击选择WiFi ——")
        
        # 按信号强度排序
        sorted_networks = sorted(networks, key=lambda x: x.signal, reverse=True)
        
        for network in sorted_networks:
            ssid = network.ssid
            signal = network.signal
            security = securities.get(ssid, "WPA2-PSK")
            
            # 信号强度图标和颜色
            if signal >= -50:
                signal_icon = "📶"
                signal_text = "强"
            elif signal >= -70:
                signal_icon = "📶"
                signal_text = "中"
            else:
                signal_icon = "📡"
                signal_text = "弱"
            
            # 安全方式图标
            if security == "OPEN":
                sec_icon = "🔓"
            elif "WPA3" in security:
                sec_icon = "🔐"
            else:
                sec_icon = "🔒"
            
            display_text = f"{signal_icon} {ssid} ({signal}dBm) {sec_icon}"
            self.combo_wifi.addItem(display_text, ssid)
        
        # 更新状态栏WiFi数量
        self.status_wifi.setText(f"📶 WiFi: {len(networks)}个")
        self.status_progress.setText("📊 进度: 0%")
        
        if not networks:
            self._on_log_message("未扫描到任何WiFi网络", "warning")
            QMessageBox.information(self, "扫描结果", "未扫描到任何WiFi网络，请确保:\n1. 无线网卡已启用\n2. 附近有WiFi信号")
            if hasattr(self, '_dynamic_wifi_dialog'):
                self._dynamic_wifi_dialog.close()
        else:
            self._on_log_message(f"扫描完成，发现 {len(networks)} 个WiFi网络", "success")
            # 通知对话框扫描完成
            if hasattr(self, '_dynamic_wifi_dialog'):
                self._dynamic_wifi_dialog.finish_scan()
        
        self.set_top_status_message("🎯 就绪")
        self.btn_scan.setEnabled(True)
        
        # 更新统计
        self.stats["total_wifi"] = len(networks)
        self.stat_wifi.set_value(str(len(networks)))
        
        # 处理对话框结果
        if hasattr(self, '_dynamic_wifi_dialog'):
            if self._dynamic_wifi_dialog.result() == QDialog.DialogCode.Accepted:
                selected = self._dynamic_wifi_dialog.get_selected()
                if selected:
                    self._on_dynamic_wifi_selected(selected)
    
    def _on_dynamic_wifi_selected(self, selected: List[str]):
        """处理动态WiFi选择"""
        self.selected_wifi = selected
        self.label_selected_wifi.setText(f"✅ 已选择: {', '.join(selected)}")
        self.label_selected_wifi.setStyleSheet("""
            QLabel {
                color: #27ae60;
                font-size: 13px;
                font-weight: 600;
                padding: 8px 12px;
                background: #eafaf1;
                border-radius: 6px;
                border: 1px solid #abebc6;
            }
        """)
        
        # 同步更新左边面板的下拉框，选择第一个WiFi
        if selected:
            first_ssid = selected[0]
            # 在下拉框中查找对应的索引
            for i in range(self.combo_wifi.count()):
                data = self.combo_wifi.itemData(i)
                if data == first_ssid:
                    self.combo_wifi.setCurrentIndex(i)
                    break
        
        self._on_log_message(f"已选择WiFi: {', '.join(selected)}", "success")
        
        # 启用开始按钮
        self.toolbar_start.setEnabled(True)
        self.toolbar_start.setToolTip(f"开始破解选中的WiFi: {', '.join(selected)}")
    
    def _on_dynamic_scan_error(self, error_msg):
        """动态扫描错误"""
        self._on_log_message(f"扫描失败: {error_msg}", "error")
        QMessageBox.critical(self, "错误", f"扫描失败: {error_msg}")
        self.set_top_status_message("❌ 扫描失败", "#e74c3c")
        self.btn_scan.setEnabled(True)
        if hasattr(self, '_dynamic_wifi_dialog'):
            self._dynamic_wifi_dialog.close()
    
    def _on_scan_finished(self, result):
        """扫描完成（保留旧方法以防有其他调用）"""
        self._on_dynamic_scan_finished(result)
    
    def _on_scan_error(self, error_msg):
        """扫描错误"""
        self._on_log_message(f"扫描失败: {error_msg}", "error")
        QMessageBox.critical(self, "错误", f"扫描失败: {error_msg}")
        self.set_top_status_message("❌ 扫描失败", "#e74c3c")
        self.btn_scan.setEnabled(True)
    
    def _show_wifi_selection_dialog(self):
        """显示WiFi选择对话框"""
        from .wifi_dialog import WiFiSelectionDialog
        
        # 准备数据
        wifi_list = list(self._last_scanned_networks.keys())
        signal_dict = {ssid: net.signal for ssid, net in self._last_scanned_networks.items()}
        securities = self._last_scanned_securities
        
        dialog = WiFiSelectionDialog(wifi_list, signal_dict, securities, parent=self)
        if dialog.exec():
            selected = dialog.get_selected()
            if selected:
                self.selected_wifi = selected
                self.label_selected_wifi.setText(f"✅ 已选择: {', '.join(selected)}")
                self.label_selected_wifi.setStyleSheet("""
                    QLabel {
                        color: #27ae60;
                        font-size: 13px;
                        font-weight: 600;
                        padding: 8px 12px;
                        background: #eafaf1;
                        border-radius: 6px;
                        border: 1px solid #abebc6;
                    }
                """)
                
                # 同步更新左边面板的下拉框，选择第一个WiFi
                if selected:
                    first_ssid = selected[0]
                    # 在下拉框中查找对应的索引
                    for i in range(self.combo_wifi.count()):
                        data = self.combo_wifi.itemData(i)
                        if data == first_ssid:
                            self.combo_wifi.setCurrentIndex(i)
                            break
                
                self._on_log_message(f"已选择WiFi: {', '.join(selected)}", "success")
                
                # 启用开始按钮
                self.toolbar_start.setEnabled(True)
                self.toolbar_start.setToolTip(f"开始破解选中的WiFi: {', '.join(selected)}")
            else:
                # 没有选择WiFi，禁用开始按钮
                self.toolbar_start.setEnabled(False)
                self.toolbar_start.setToolTip("请先扫描并选择WiFi")
        else:
            # 用户取消了对话框，禁用开始按钮
            self.toolbar_start.setEnabled(False)
            self.toolbar_start.setToolTip("请先扫描并选择WiFi")
    
    def _select_password_file(self):
        """选择密码本文件（支持压缩格式）"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择密码本", "", 
            "支持的文件 (*.txt *.zip);;文本文件 (*.txt);;ZIP压缩包 (*.zip);;所有文件 (*.*)"
        )
        if file_path:
            self._load_password_file_async(file_path)
    
    def _load_password_file_async(self, file_path: str):
        """异步加载密码文件"""
        self._on_log_message(f"正在加载密码本: {file_path}...", "info")
        
        # 停止当前线程
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait(1000)
        
        self.current_thread = LoadPasswordFileThread(self.crack_engine, file_path)
        self.current_thread.finished.connect(self._on_password_load_finished)
        self.current_thread.error.connect(self._on_password_load_error)
        self.current_thread.log.connect(lambda msg: self._on_log_message(msg, "info"))
        self.current_thread.start()
    
    def _on_password_load_finished(self, result):
        """密码加载完成"""
        count = result.get('count', 0)
        file_path = result.get('file_path', '')
        
        self.label_pwd_file.setText(os.path.basename(file_path))
        self.label_pwd_count.setText(f"密码数量: {count}")
        
        self._on_log_message(f"密码本加载完成，共 {count} 个密码", "success")
        self.status_password.setText(f"🔑 密码: {count}")
        
        # 保存密码文件路径
        self._save_password_file_config(file_path)
    
    def _on_password_load_error(self, error_msg):
        """密码加载错误"""
        self._on_log_message(f"加载密码本失败: {error_msg}", "error")
        QMessageBox.critical(self, "错误", f"加载密码本失败: {error_msg}")
    
    def _show_smart_password_dialog(self):
        """显示智能密码生成对话框"""
        self._on_log_message("打开智能密码生成器...", "info")
        
        from .smart_password_dialog import SmartPasswordDialog
        dialog = SmartPasswordDialog(self)
        
        if dialog.exec():
            passwords = dialog.get_passwords()
            if passwords:
                # 将生成的密码添加到密码引擎
                self.crack_engine.password_list.extend(passwords)
                # 去重
                self.crack_engine.password_list = list(set(self.crack_engine.password_list))
                
                self._on_log_message(f"已添加 {len(passwords)} 个智能生成的密码", "success")
                self.label_pwd_count.setText(f"密码数量: {len(self.crack_engine.password_list)}")
                self.status_password.setText(f"🔑 密码: {len(self.crack_engine.password_list)}")
    
    def _start_crack(self):
        """开始破解"""
        if not self.crack_engine.password_list:
            QMessageBox.warning(self, "警告", "请先选择密码本")
            return

        if not self.selected_wifi:
            QMessageBox.warning(self, "警告", "请先选择要破解的WiFi")
            return

        # 检查是否有可续传的会话
        resume_infos = []
        for ssid in self.selected_wifi:
            if self.resume_manager.can_resume(ssid):
                resume_info = self.resume_manager.get_resume_info(ssid)
                resume_infos.append(resume_info)
        
        # 如果有可续传的会话，询问用户
        if resume_infos:
            resume_list = "\n".join([
                f"• {info['ssid']} - 进度 {info['progress']}% (已尝试 {info['last_index']}/{info['total']} 个密码)"
                for info in resume_infos
            ])
            
            reply = QMessageBox.question(
                self,
                "断点续传",
                f"发现以下WiFi有未完成的破解进度：\n\n{resume_list}\n\n是否从上次停止的位置继续破解？\n\n点击【是】续传，点击【否】从头开始",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self._start_resume_crack(resume_infos)
                return
        
        # 正常开始破解
        self._start_normal_crack()
    
    def _start_normal_crack(self):
        """正常开始破解（从头开始）"""
        self._on_log_message(f"开始破解 {len(self.selected_wifi)} 个WiFi...", "info")
        self.toolbar_start.setEnabled(False)
        self.toolbar_pause.setEnabled(True)
        self.toolbar_stop.setEnabled(True)
        
        # 更新正在破解统计
        self.stats["cracking"] = len(self.selected_wifi)
        self.stat_cracking.set_value(str(self.stats["cracking"]))
        
        # 保存总密码数
        self._total_passwords = len(self.crack_engine.password_list)
        
        # 重置总体进度
        self.overall_progress.setRange(0, self._total_passwords)
        self.overall_progress.setValue(0)
        self.overall_progress.setFormat(f"%p% - %v/{self._total_passwords} WiFi")
        
        # 初始化进度跟踪
        self.wifi_progress_tracking.clear()
        
        # 为每个WiFi创建进度组件和会话
        for ssid in self.selected_wifi:
            network = self._last_scanned_networks.get(ssid)
            signal = network.signal if network else -70
            
            # 创建或重置会话
            password_file = getattr(self.crack_engine, 'current_password_file', '')
            self.resume_manager.create_session(ssid, password_file, self._total_passwords)
            
            # 创建进度组件
            progress_widget = WiFiProgressWidget(ssid, signal, self._total_passwords)
            self.wifi_progress_widgets[ssid] = progress_widget
            
            # 初始化进度跟踪
            self.wifi_progress_tracking[ssid] = {
                'current': 0,
                'total': self._total_passwords,
                'start_time': None,
                'last_attempt': 0
            }
            
            # 添加到进度区域
            self.wifi_progress_layout.insertWidget(
                self.wifi_progress_layout.count() - 1,
                progress_widget
            )
        
        # 重置总体进度
        total_all = len(self.selected_wifi) * self._total_passwords
        self.overall_progress.setRange(0, total_all)
        self.overall_progress.setValue(0)
        self.overall_progress.setFormat(f"%p% - %v/{total_all} 密码")
        
        # 停止当前线程
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait(1000)
        
        anti_detect = self.chk_anti_detect.isChecked()
        anti_delay = (3, 8) if anti_detect else (0, 0)
        
        # 创建破解线程
        self.current_thread = CrackMultipleThread(
            self.wifi_core, self.crack_engine, self.selected_wifi,
            anti_detect=anti_detect, anti_detect_delay=anti_delay
        )
        self.current_thread.finished.connect(self._on_crack_finished)
        self.current_thread.error.connect(self._on_crack_error)
        self.current_thread.log.connect(lambda msg: self._on_log_message(msg, "info"))
        self.current_thread.password_try.connect(self._on_password_try_with_save)
        self.current_thread.password_success.connect(self._on_password_success)
        self.current_thread.crack_completed.connect(self._on_wifi_crack_completed)
        self.current_thread.start()
        
        # 启动自动保存定时器
        self.auto_save_timer.start(self.auto_save_interval)
    
    def _start_resume_crack(self, resume_infos):
        """从断点续传开始破解"""
        self._on_log_message(f"从断点续传破解 {len(resume_infos)} 个WiFi...", "info")
        self.toolbar_start.setEnabled(False)
        self.toolbar_pause.setEnabled(True)
        self.toolbar_stop.setEnabled(True)
        
        # 更新正在破解统计
        self.stats["cracking"] = len(resume_infos)
        self.stat_cracking.set_value(str(self.stats["cracking"]))
        
        # 保存总密码数
        self._total_passwords = len(self.crack_engine.password_list)
        
        # 初始化进度跟踪
        self.wifi_progress_tracking.clear()
        
        # 获取续传信息
        resume_sessions = []
        ssids = []
        for info in resume_infos:
            ssid = info['ssid']
            ssids.append(ssid)
            session = self.resume_manager.get_session(ssid)
            if session:
                resume_sessions.append(session)
            
            # 创建进度组件
            network = self._last_scanned_networks.get(ssid)
            signal = network.signal if network else -70
            
            progress_widget = WiFiProgressWidget(ssid, signal, self._total_passwords)
            # 设置进度到上次位置
            progress_widget.update_progress(info['last_index'], "正在续传...")
            self.wifi_progress_widgets[ssid] = progress_widget
            
            # 初始化进度跟踪
            self.wifi_progress_tracking[ssid] = {
                'current': info['last_index'],
                'total': self._total_passwords,
                'start_time': None,
                'last_attempt': 0
            }
            
            # 添加到进度区域
            self.wifi_progress_layout.insertWidget(
                self.wifi_progress_layout.count() - 1,
                progress_widget
            )
        
        # 设置总体进度
        total_all = len(resume_infos) * self._total_passwords
        total_current = sum(info['last_index'] for info in resume_infos)
        self.overall_progress.setRange(0, total_all)
        self.overall_progress.setValue(total_current)
        self.overall_progress.setFormat(f"%p% - %v/{total_all} 密码")
        
        # 停止当前线程
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait(1000)
        
        anti_detect = self.chk_anti_detect.isChecked()
        anti_delay = (3, 8) if anti_detect else (0, 0)
        
        # 创建续传破解线程
        self.current_thread = ResumableCrackThread(
            self.wifi_core, self.crack_engine, self.resume_manager,
            ssids, resume_infos,
            anti_detect=anti_detect, anti_detect_delay=anti_delay
        )
        self.current_thread.finished.connect(self._on_crack_finished)
        self.current_thread.error.connect(self._on_crack_error)
        self.current_thread.log.connect(lambda msg: self._on_log_message(msg, "info"))
        self.current_thread.password_try.connect(self._on_password_try_with_save)
        self.current_thread.password_success.connect(self._on_password_success)
        self.current_thread.start()
        
        # 启动自动保存定时器
        self.auto_save_timer.start(self.auto_save_interval)
    
    def _pause_crack(self):
        """暂停/继续破解"""
        if self.current_thread and self.current_thread.isRunning():
            if self.toolbar_pause.text() == "⏸️ 暂停":
                self.current_thread.pause()
                self.toolbar_pause.setText("⏸️ 继续")
                self.set_top_status_message("⏸️ 已暂停", "#f39c12")
                self._on_log_message("破解已暂停", "warning")
            else:
                self.current_thread.resume()
                self.toolbar_pause.setText("⏸️ 暂停")
                self.set_top_status_message("▶️ 继续破解...", "#3498db")
                self._on_log_message("破解继续", "info")
    
    def _stop_crack(self):
        """停止破解 - 保存进度"""
        # 停止自动保存定时器
        if self.auto_save_timer.isActive():
            self.auto_save_timer.stop()
        
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait(1000)
        
        # 保存所有正在破解的WiFi的进度
        for ssid in self.wifi_progress_widgets.keys():
            self.resume_manager.pause_session(ssid)
        
        # 强制保存待保存的进度
        self.resume_manager.save_pending()
        
        self.toolbar_start.setEnabled(True)
        self.toolbar_pause.setEnabled(False)
        self.toolbar_stop.setEnabled(False)
        self.toolbar_pause.setText("⏸️ 暂停")
        self.set_top_status_message("⏹️ 已停止，进度已保存", "#e74c3c")
        self._on_log_message("破解已停止，进度已保存", "error")
    
    def _on_crack_finished(self, results):
        """破解完成 - 标记状态"""
        # 停止自动保存定时器
        if self.auto_save_timer.isActive():
            self.auto_save_timer.stop()
        
        # 强制保存待保存的进度
        self.resume_manager.save_pending()
        
        self.toolbar_start.setEnabled(True)
        self.toolbar_pause.setEnabled(False)
        self.toolbar_stop.setEnabled(False)
        self.toolbar_pause.setText("⏸️ 暂停")
        
        success_count = 0
        total = len(results)
        
        for ssid, result in results.items():
            success = result.get('success', False)
            password = result.get('password')
            attempts = result.get('attempts', 0)
            
            if success:
                success_count += 1
                self.resume_manager.mark_success(ssid, password, attempts)
            else:
                self.resume_manager.mark_failed(ssid, attempts)
        
        self._on_log_message(f"破解完成！成功: {success_count}/{total}", "success")
        self.status_progress.setText("📊 进度: 100%")
        self.set_top_status_message("🎯 就绪")
        
        # 发送系统通知
        try:
            from utils.notification_manager import get_notification_manager
            notification_mgr = get_notification_manager()
            if success_count > 0:
                notification_mgr.show_notification(
                    "🎉 破解成功",
                    f"成功破解 {success_count}/{total} 个WiFi！",
                )
            else:
                notification_mgr.show_notification(
                    "📋 破解完成",
                    f"已完成 {total} 个WiFi的破解，未找到正确密码。",
                )
        except:
            pass
        
        # 更新统计
        self.stats["success"] += success_count
        self.stats["failed"] += (total - success_count)
        self.stat_success.set_value(str(self.stats["success"]))
        self.stat_failed.set_value(str(self.stats["failed"]))
    
    def _on_crack_error(self, error_msg):
        """破解错误 - 保存进度"""
        # 停止自动保存定时器
        if self.auto_save_timer.isActive():
            self.auto_save_timer.stop()
        
        # 保存所有正在破解的WiFi的进度
        for ssid in self.wifi_progress_widgets.keys():
            self.resume_manager.pause_session(ssid)
        
        # 强制保存待保存的进度
        self.resume_manager.save_pending()
        
        self.toolbar_start.setEnabled(True)
        self.toolbar_pause.setEnabled(False)
        self.toolbar_stop.setEnabled(False)
        self.toolbar_pause.setText("⏸️ 暂停")
        self._on_log_message(f"破解出错，进度已保存: {error_msg}", "error")
        self.set_top_status_message("❌ 破解出错，进度已保存", "#e74c3c")
    
    def _auto_save_progress(self):
        """自动保存进度快照"""
        if self.resume_manager:
            self.resume_manager.save_pending()
    
    def _update_overall_progress(self):
        """更新总体进度"""
        if not self.wifi_progress_tracking:
            return
        
        total_current = 0
        total_all = 0
        completed_count = 0
        in_progress_count = 0
        
        for ssid, tracking in self.wifi_progress_tracking.items():
            total_current += tracking['current']
            total_all += tracking['total']
            
            # 检查WiFi进度组件的状态
            if ssid in self.wifi_progress_widgets:
                widget = self.wifi_progress_widgets[ssid]
                if widget.current_progress >= widget.total_passwords:
                    completed_count += 1
                else:
                    in_progress_count += 1
        
        if total_all > 0:
            progress = int(total_current / total_all * 100)
            self.status_progress.setText(f"📊 进度: {progress}%")
            self.overall_progress.setValue(total_current)
            self.stats["total_attempts"] = total_current
            self.stat_attempts.set_value(str(self.stats["total_attempts"]))
            
            # 更新总体状态标签
            status_text = f"已完成: {completed_count}/{len(self.wifi_progress_tracking)} WiFi"
            if in_progress_count > 0:
                status_text += f" | 进行中: {in_progress_count}"
            self.label_overall_status.setText(status_text)
    
    def _on_crack_progress(self, current, total, password):
        """破解进度更新"""
        if total > 0:
            progress = int(current / total * 100)
            self.status_progress.setText(f"📊 进度: {progress}%")
            # 更新总体进度条
            self.overall_progress.setValue(current)
            # 更新尝试次数统计
            self.stats["total_attempts"] = current
            self.stat_attempts.set_value(str(self.stats["total_attempts"]))
    
    def _on_wifi_crack_completed(self, ssid, success, attempts):
        """单个WiFi破解完成"""
        if ssid in self.wifi_progress_widgets:
            widget = self.wifi_progress_widgets[ssid]
            if success:
                widget.set_status("成功", True)
            else:
                widget.set_status("失败", False)
        
        # 更新正在破解统计
        self.stats["cracking"] -= 1
        self.stat_cracking.set_value(str(max(0, self.stats["cracking"])))
    
    def _on_password_try_with_save(self, ssid, password, attempt, speed=0):
        """密码尝试 - 自动保存进度"""
        if ssid in self.wifi_progress_widgets:
            widget = self.wifi_progress_widgets[ssid]
            widget.update_progress(attempt, password, speed)
        
        # 发送WiFi进度更新信号（带速度）
        self.wifi_progress_updated.emit(ssid, attempt, password, speed)
        
        # 更新WiFi进度跟踪
        if ssid in self.wifi_progress_tracking:
            self.wifi_progress_tracking[ssid]['current'] = attempt
        
        # 计算并更新总体进度
        self._update_overall_progress()
        
        # 自动保存进度（每10个密码保存一次，避免太频繁）
        if attempt % 10 == 0:
            self.resume_manager.update_progress(ssid, attempt, 'cracking', attempt)
        
        # 每次都显示密码，并且显示总数和进度
        total = getattr(self, '_total_passwords', 0)
        if total > 0:
            progress = int(attempt / total * 100)
            self._on_log_message(f"[{ssid}] 尝试密码 #{attempt}/{total} ({progress}%): {password}", "info")
        else:
            self._on_log_message(f"[{ssid}] 尝试密码 #{attempt}: {password}", "info")
    
    def _on_password_try(self, ssid, password, attempt):
        """密码尝试（保留旧方法兼容性）"""
        self._on_password_try_with_save(ssid, password, attempt)
    
    def _on_password_success(self, ssid, password, attempts):
        """破解成功"""
        self._on_log_message(f"[{ssid}] 破解成功！密码: {password}", "success")
    
    def _show_resume_dialog(self):
        """显示断点续传对话框"""
        self._on_log_message("打开断点续传...", "info")
        
        # 获取所有可续传的会话
        all_sessions = self.resume_manager.get_all_sessions()
        resumable_sessions = [
            s for s in all_sessions 
            if s.status in ['cracking', 'paused']
        ]
        
        if not resumable_sessions:
            QMessageBox.information(self, "断点续传", "没有可续传的破解会话")
            return
        
        from .resume_dialog import ResumeSelectionDialog
        dialog = ResumeSelectionDialog(resumable_sessions, parent=self)
        
        if dialog.exec():
            selected_sessions = dialog.get_selected()
            if selected_sessions:
                # 设置选中的WiFi
                ssids = [s.ssid for s in selected_sessions]
                self.selected_wifi = ssids
                self.label_selected_wifi.setText(f"✅ 已选择: {', '.join(ssids)}")
                self.label_selected_wifi.setStyleSheet("""
                    QLabel {
                        color: #27ae60;
                        font-size: 13px;
                        font-weight: 600;
                        padding: 8px 12px;
                        background: #eafaf1;
                        border-radius: 6px;
                        border: 1px solid #abebc6;
                    }
                """)
                
                # 同步更新下拉框
                if ssids:
                    first_ssid = ssids[0]
                    for i in range(self.combo_wifi.count()):
                        data = self.combo_wifi.itemData(i)
                        if data == first_ssid:
                            self.combo_wifi.setCurrentIndex(i)
                            break
                
                # 启用开始按钮
                self.toolbar_start.setEnabled(True)
                
                # 获取续传信息
                resume_infos = [
                    self.resume_manager.get_resume_info(s.ssid) 
                    for s in selected_sessions
                ]
                
                # 开始续传
                self._start_resume_crack(resume_infos)
    
    def _view_progress(self):
        """查看进度 - 切换到实时进度TAB"""
        self._on_log_message("查看进度...", "info")
        self.tab_widget.setCurrentIndex(0)
    
    def _reset_progress(self):
        """重置进度 - 清空所有WiFi进度组件"""
        reply = QMessageBox.question(
            self,
            "确认重置",
            "确定要重置所有进度显示吗？（不会删除历史记录）",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 清空进度组件字典
            self.wifi_progress_widgets.clear()
            
            # 清空进度区域（保留stretch）
            while self.wifi_progress_layout.count() > 1:
                item = self.wifi_progress_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # 重置总体进度
            self.overall_progress.setValue(0)
            self.overall_progress.setRange(0, 100)
            self.label_overall_status.setText("准备就绪")
            
            self._on_log_message("进度已重置", "info")
    
    def _load_history(self):
        """加载历史记录 - 显示所有会话（包括未完成的）"""
        self._on_log_message("加载历史记录...", "info")
        
        # 获取所有会话
        all_sessions = self.resume_manager.get_all_sessions()
        
        # 清空表格
        self.table_history.setRowCount(0)
        
        # 填充表格
        for session in all_sessions:
            row = self.table_history.rowCount()
            self.table_history.insertRow(row)
            
            # 复选框
            from PySide6.QtWidgets import QCheckBox
            checkbox = QCheckBox()
            checkbox.setChecked(False)
            checkbox.setProperty("session_id", session.id)
            self.table_history.setCellWidget(row, 0, checkbox)
            
            # 时间
            try:
                time_str = session.updated_at[:19].replace('T', ' ')
            except:
                time_str = ''
            
            # WiFi名称
            self.table_history.setItem(row, 1, QTableWidgetItem(time_str))
            self.table_history.setItem(row, 2, QTableWidgetItem(session.ssid))
            
            # 密码（只在成功时显示）
            password = session.success_password if session.success_password else '-'
            self.table_history.setItem(row, 3, QTableWidgetItem(password))
            
            # 尝试次数
            self.table_history.setItem(row, 4, QTableWidgetItem(str(session.attempts)))
            
            # 状态
            status_text = {
                'cracking': '破解中',
                'paused': '已暂停',
                'success': '成功',
                'failed': '失败'
            }.get(session.status, session.status)
            
            status_item = QTableWidgetItem(status_text)
            # 根据状态设置颜色
            status_colors = {
                'success': '#2ecc71',
                'failed': '#e74c3c',
                'cracking': '#3498db',
                'paused': '#f39c12'
            }
            if session.status in status_colors:
                status_item.setForeground(QColor(status_colors[session.status]))
            self.table_history.setItem(row, 5, status_item)
            
            # 操作按钮
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(0, 0, 0, 0)
            
            # 如果是未完成的会话，添加续传按钮
            if session.status in ['cracking', 'paused']:
                resume_btn = QPushButton("▶️ 续传")
                resume_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #3498db;
                        color: white;
                        border: none;
                        padding: 5px 10px;
                        border-radius: 3px;
                        font-size: 11px;
                    }
                    QPushButton:hover {
                        background-color: #2980b9;
                    }
                """)
                resume_btn.clicked.connect(lambda _, s=session: self._resume_from_history(s))
                btn_layout.addWidget(resume_btn)
            
            # 删除按钮
            delete_btn = QPushButton("🗑️ 删除")
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    border-radius: 3px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)
            delete_btn.clicked.connect(lambda _, s=session: self._delete_session(s.ssid))
            btn_layout.addWidget(delete_btn)
            
            btn_layout.addStretch()
            self.table_history.setCellWidget(row, 6, btn_widget)
        
        self.table_history.resizeColumnsToContents()
        self._on_log_message(f"已加载 {len(all_sessions)} 条历史记录", "success")
    
    def _resume_from_history(self, session):
        """从历史记录续传"""
        # 检查WiFi是否在扫描结果中
        if session.ssid not in self._last_scanned_networks:
            reply = QMessageBox.question(
                self,
                "续传确认",
                f"WiFi [{session.ssid}] 不在当前扫描结果中，是否先扫描WiFi？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            if reply == QMessageBox.StandardButton.Yes:
                self._scan_wifi()
                return
        
        # 设置选中的WiFi
        self.selected_wifi = [session.ssid]
        self.label_selected_wifi.setText(f"✅ 已选择: {session.ssid}")
        self.label_selected_wifi.setStyleSheet("""
            QLabel {
                color: #27ae60;
                font-size: 13px;
                font-weight: 600;
                padding: 8px 12px;
                background: #eafaf1;
                border-radius: 6px;
                border: 1px solid #abebc6;
            }
        """)
        
        # 同步更新下拉框
        for i in range(self.combo_wifi.count()):
            data = self.combo_wifi.itemData(i)
            if data == session.ssid:
                self.combo_wifi.setCurrentIndex(i)
                break
        
        # 启用开始按钮
        self.toolbar_start.setEnabled(True)
        
        # 开始续传
        resume_info = self.resume_manager.get_resume_info(session.ssid)
        self._start_resume_crack([resume_info])
    
    def _delete_session(self, ssid):
        """删除会话"""
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除 WiFi [{ssid}] 的历史记录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.resume_manager.delete_session(ssid)
            self._load_history()
            self._on_log_message(f"已删除 WiFi [{ssid}] 的历史记录", "success")
    
    def _clear_history(self):
        """清空历史记录"""
        reply = QMessageBox.question(
            self,
            "确认清空",
            "确定要清空所有历史记录吗？此操作不可恢复！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 获取所有会话并逐个删除
            all_sessions = self.resume_manager.get_all_sessions()
            for session in all_sessions:
                self.resume_manager.delete_session(session.ssid)
            
            self._load_history()
            self._on_log_message("已清空所有历史记录", "success")
    
    def _export_history(self):
        """导出历史记录"""
        from datetime import datetime
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出历史记录",
            f"wifi_crack_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            "文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                all_sessions = self.resume_manager.get_all_sessions()
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("=" * 80 + "\n")
                    f.write("WiFi破解历史记录\n")
                    f.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 80 + "\n\n")
                    
                    for session in all_sessions:
                        f.write(f"WiFi名称: {session.ssid}\n")
                        f.write(f"状态: {session.status}\n")
                        f.write(f"尝试次数: {session.attempts}/{session.total_passwords}\n")
                        f.write(f"进度: {session.progress_percent}%\n")
                        if session.success_password:
                            f.write(f"密码: {session.success_password}\n")
                        f.write(f"创建时间: {session.created_at}\n")
                        f.write(f"更新时间: {session.updated_at}\n")
                        f.write("-" * 80 + "\n")
                
                self._on_log_message(f"历史记录已导出到: {file_path}", "success")
                QMessageBox.information(self, "导出成功", f"历史记录已成功导出到:\n{file_path}")
            except Exception as e:
                self._on_log_message(f"导出失败: {e}", "error")
                QMessageBox.critical(self, "导出失败", f"导出历史记录失败:\n{e}")
    
    def _select_all_history(self):
        """全选/取消全选历史记录"""
        # 获取第一行的复选框状态，作为目标状态
        target_state = True
        if self.table_history.rowCount() > 0:
            checkbox = self.table_history.cellWidget(0, 0)
            if checkbox and checkbox.isChecked():
                target_state = False
        
        # 设置所有复选框状态
        for row in range(self.table_history.rowCount()):
            checkbox = self.table_history.cellWidget(row, 0)
            if checkbox:
                checkbox.setChecked(target_state)
    
    def _get_selected_session_ids(self) -> List[int]:
        """获取选中的会话ID列表"""
        selected_ids = []
        for row in range(self.table_history.rowCount()):
            checkbox = self.table_history.cellWidget(row, 0)
            if checkbox and checkbox.isChecked():
                session_id = checkbox.property("session_id")
                if session_id:
                    selected_ids.append(session_id)
        return selected_ids
    
    def _batch_delete_history(self):
        """批量删除历史记录"""
        selected_ids = self._get_selected_session_ids()
        if not selected_ids:
            QMessageBox.information(self, "提示", "请先选择要删除的历史记录")
            return
        
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除选中的 {len(selected_ids)} 条历史记录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            all_sessions = self.resume_manager.get_all_sessions()
            deleted_count = 0
            for session in all_sessions:
                if session.id in selected_ids:
                    self.resume_manager.delete_session(session.ssid)
                    deleted_count += 1
            
            self._load_history()
            self._on_log_message(f"已删除 {deleted_count} 条历史记录", "success")
    
    def _batch_export_history(self):
        """批量导出历史记录"""
        selected_ids = self._get_selected_session_ids()
        if not selected_ids:
            QMessageBox.information(self, "提示", "请先选择要导出的历史记录")
            return
        
        from datetime import datetime
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "批量导出历史记录",
            f"wifi_crack_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            "文本文件 (*.txt);;CSV文件 (*.csv);;JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                all_sessions = self.resume_manager.get_all_sessions()
                selected_sessions = [s for s in all_sessions if s.id in selected_ids]
                
                ext = os.path.splitext(file_path)[1].lower()
                
                if ext == '.csv':
                    # CSV格式
                    import csv
                    with open(file_path, 'w', encoding='utf-8-sig', newline='') as f:
                        writer = csv.writer(f)
                        writer.writerow(["时间", "WiFi名称", "密码", "尝试次数", "状态"])
                        for session in selected_sessions:
                            password = session.success_password if session.success_password else '-'
                            writer.writerow([
                                session.updated_at[:19].replace('T', ' '),
                                session.ssid,
                                password,
                                session.attempts,
                                session.status
                            ])
                elif ext == '.json':
                    # JSON格式
                    import json
                    data = []
                    for session in selected_sessions:
                        data.append({
                            "time": session.updated_at,
                            "ssid": session.ssid,
                            "password": session.success_password,
                            "attempts": session.attempts,
                            "status": session.status
                        })
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                else:
                    # TXT格式
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write("=" * 80 + "\n")
                        f.write("WiFi破解历史记录（批量导出）\n")
                        f.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"导出数量: {len(selected_sessions)}\n")
                        f.write("=" * 80 + "\n\n")
                        
                        for session in selected_sessions:
                            f.write(f"WiFi名称: {session.ssid}\n")
                            f.write(f"状态: {session.status}\n")
                            f.write(f"尝试次数: {session.attempts}/{session.total_passwords}\n")
                            f.write(f"进度: {session.progress_percent}%\n")
                            if session.success_password:
                                f.write(f"密码: {session.success_password}\n")
                            f.write(f"创建时间: {session.created_at}\n")
                            f.write(f"更新时间: {session.updated_at}\n")
                            f.write("-" * 80 + "\n")
                
                self._on_log_message(f"已批量导出 {len(selected_sessions)} 条历史记录到: {file_path}", "success")
                QMessageBox.information(self, "导出成功", f"已成功导出 {len(selected_sessions)} 条历史记录到:\n{file_path}")
            except Exception as e:
                self._on_log_message(f"批量导出失败: {e}", "error")
                QMessageBox.critical(self, "导出失败", f"批量导出历史记录失败:\n{e}")
    
    def _export_results(self):
        """导出破解结果"""
        self._on_log_message("导出破解结果...", "info")
        
        # 从历史记录中获取成功的结果
        all_sessions = self.resume_manager.get_all_sessions()
        successful_sessions = [s for s in all_sessions if s.status == 'success']
        
        if not successful_sessions:
            QMessageBox.information(self, "提示", "没有成功的破解结果可导出")
            return
        
        # 选择导出文件
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出破解结果", "", 
            "文本文件 (*.txt);;CSV文件 (*.csv);;JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            ext = os.path.splitext(file_path)[1].lower()
            
            if ext == '.csv':
                # CSV格式
                import csv
                with open(file_path, 'w', encoding='utf-8-sig', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['时间', 'WiFi名称', '密码', '尝试次数', '信号强度'])
                    for session in successful_sessions:
                        writer.writerow([
                            session.start_time.strftime('%Y-%m-%d %H:%M:%S') if session.start_time else '',
                            session.ssid,
                            session.password or '',
                            session.attempt_count,
                            session.signal or ''
                        ])
            
            elif ext == '.json':
                # JSON格式
                import json
                data = []
                for session in successful_sessions:
                    data.append({
                        'time': session.start_time.strftime('%Y-%m-%d %H:%M:%S') if session.start_time else '',
                        'ssid': session.ssid,
                        'password': session.password,
                        'attempt_count': session.attempt_count,
                        'signal': session.signal
                    })
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
            
            else:
                # 文本格式（默认）
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("="*60 + "\n")
                    f.write("WiFi破解结果\n")
                    f.write("="*60 + "\n\n")
                    
                    for i, session in enumerate(successful_sessions, 1):
                        f.write(f"[{i}] WiFi名称: {session.ssid}\n")
                        f.write(f"    密码: {session.password or '未知'}\n")
                        f.write(f"    尝试次数: {session.attempt_count}\n")
                        if session.signal:
                            f.write(f"    信号强度: {session.signal} dBm\n")
                        if session.start_time:
                            f.write(f"    破解时间: {session.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write("\n")
                    
                    f.write("="*60 + "\n")
                    f.write(f"总计: {len(successful_sessions)} 个成功破解\n")
                    f.write("="*60 + "\n")
            
            self._on_log_message(f"已成功导出 {len(successful_sessions)} 个破解结果到: {file_path}", "success")
            QMessageBox.information(self, "成功", f"已导出 {len(successful_sessions)} 个破解结果！")
        
        except Exception as e:
            self._on_log_message(f"导出失败: {e}", "error")
    
    def _show_statistics(self):
        """显示统计分析和可视化图表"""
        self._on_log_message("生成统计分析和可视化图表...", "info")
        
        try:
            from utils.statistics import StatisticsAnalyzer
            analyzer = StatisticsAnalyzer(self.resume_manager)
            stats = analyzer.analyze()
            
            # 显示图表对话框
            dialog = ChartsDialog(stats, self)
            self._on_log_message("统计分析和可视化图表已生成", "success")
            dialog.exec()
            
        except Exception as e:
            self._on_log_message(f"生成统计分析失败: {e}", "error")
            QMessageBox.critical(self, "错误", f"生成统计分析失败:\n{e}")
    
    def _export_statistics_report(self, analyzer):
        """导出统计报告"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出统计报告", "",
                "文本文件 (*.txt);;JSON文件 (*.json);;所有文件 (*.*)"
            )
            
            if file_path:
                ext = os.path.splitext(file_path)[1].lower()
                
                if ext == '.json':
                    analyzer.export_report(file_path)
                else:
                    report = analyzer.get_text_report()
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(report)
                
                self._on_log_message(f"统计报告已导出到: {file_path}", "success")
                QMessageBox.information(self, "成功", f"统计报告已导出到:\n{file_path}")
        
        except Exception as e:
            self._on_log_message(f"导出统计报告失败: {e}", "error")
            QMessageBox.critical(self, "错误", f"导出统计报告失败:\n{e}")
    
    def _check_update(self):
        """检查更新"""
        self._on_log_message("检查更新...", "info")
        
        try:
            from utils.update_manager import UpdateManager
            
            # 初始化更新管理器（当前版本和更新URL可以从配置中读取）
            update_manager = UpdateManager(
                current_version="1.0.0",
                update_url=self.config_manager.get('update_url', '')
            )
            
            # 连接信号
            update_manager.update_available.connect(self._on_update_available)
            update_manager.update_finished.connect(self._on_update_finished)
            update_manager.error_occurred.connect(self._on_update_error)
            
            # 检查更新（不自动）
            has_update = update_manager.check_update(auto=False)
            
            if not has_update:
                QMessageBox.information(self, "检查更新", "当前已是最新版本！")
                
        except Exception as e:
            self._on_log_message(f"检查更新失败: {e}", "error")
            QMessageBox.critical(self, "错误", f"检查更新失败:\n{e}")
    
    def _on_update_available(self, update_info: dict):
        """有新版本可用"""
        self._on_log_message(f"发现新版本: {update_info.get('version', '未知')}", "info")
        
        version = update_info.get('version', '未知')
        release_notes = update_info.get('release_notes', '暂无更新说明')
        download_url = update_info.get('download_url', '')
        
        msg = f"""发现新版本！

当前版本: 1.0.0
最新版本: {version}

更新内容:
{release_notes}

是否现在下载更新？"""
        
        reply = QMessageBox.question(
            self, "发现新版本", msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes and download_url:
            self._download_update(download_url)
    
    def _download_update(self, download_url: str):
        """下载更新"""
        try:
            from utils.update_manager import UpdateManager
            from utils.path_manager import get_path_manager
            
            # 获取数据目录
            data_dir = get_path_manager().get_data_dir()
            save_path = os.path.join(data_dir, "update.zip")
            
            update_manager = UpdateManager(current_version="1.0.0")
            
            # 连接信号
            update_manager.update_progress.connect(self._on_update_progress)
            update_manager.update_finished.connect(self._on_update_download_finished)
            update_manager.error_occurred.connect(self._on_update_error)
            
            # 下载更新
            update_manager.download_update(download_url, save_path)
            
            self._on_log_message("开始下载更新...", "info")
            
        except Exception as e:
            self._on_log_message(f"启动下载失败: {e}", "error")
    
    def _on_update_progress(self, downloaded: int, total: int):
        """下载进度更新"""
        if total > 0:
            percent = int(downloaded / total * 100)
            self.set_top_status_message(f"📥 下载更新中: {percent}%", "#3498db")
    
    def _on_update_download_finished(self, success: bool, message: str):
        """下载完成"""
        if success:
            self._on_log_message(message, "success")
            QMessageBox.information(self, "下载完成", f"{message}\n\n请手动解压并替换文件。")
            self.set_top_status_message("🎯 就绪")
        else:
            self._on_log_message(message, "error")
            QMessageBox.critical(self, "下载失败", message)
            self.set_top_status_message("🎯 就绪")
    
    def _on_update_finished(self, success: bool, message: str):
        """更新完成"""
        if success:
            self._on_log_message(message, "success")
        else:
            self._on_log_message(message, "error")
    
    def _on_update_error(self, error_msg: str):
        """更新错误"""
        self._on_log_message(error_msg, "error")
        self.set_top_status_message("🎯 就绪")
    
    def _share_results(self):
        """分享破解结果"""
        # 从历史记录中获取成功的结果
        try:
            # 收集所有成功的结果
            success_results = []
            sessions = self.resume_manager.get_all_sessions()
            for session in sessions:
                # 处理 session 对象（可能是对象或字典）
                if hasattr(session, 'status'):
                    is_success = session.status == 'success'
                    ssid = session.ssid
                    password = getattr(session, 'success_password', '')
                    security = getattr(session, 'security', '')
                    signal = getattr(session, 'signal', '')
                    completed_at = getattr(session, 'updated_at', '')
                else:
                    is_success = session.get('success', False) or session.get('status') == 'success'
                    ssid = session.get('ssid', '')
                    password = session.get('password', '') or session.get('success_password', '')
                    security = session.get('security', '')
                    signal = session.get('signal', '')
                    completed_at = session.get('completed_at', '') or session.get('updated_at', '')
                
                if is_success:
                    result = {
                        'ssid': ssid,
                        'password': password,
                        'security': security,
                        'signal': signal,
                        'completed_at': completed_at
                    }
                    success_results.append(result)
            
            if not success_results:
                QMessageBox.information(self, "提示", "暂无成功破解的结果可分享！")
                return
            
            # 显示分享对话框
            dialog = ShareResultDialog(success_results, self)
            dialog.exec()
            
        except Exception as e:
            self._on_log_message(f"分享结果失败: {e}", "error")
            QMessageBox.critical(self, "错误", f"分享结果失败:\n{e}")
    
    def _decrypt_results(self):
        """解密破解结果"""
        try:
            from utils.audit_logger import get_audit_logger, AuditAction
            get_audit_logger().log(AuditAction.DECRYPT_RESULTS)
            
            dialog = DecryptResultDialog(self)
            dialog.exec()
            
        except Exception as e:
            self._on_log_message(f"解密结果失败: {e}", "error")
            QMessageBox.critical(self, "错误", f"解密结果失败:\n{e}")
    
    def _show_audit_log(self):
        """显示审计日志"""
        try:
            dialog = AuditLogDialog(self)
            dialog.exec()
            
        except Exception as e:
            self._on_log_message(f"显示审计日志失败: {e}", "error")
            QMessageBox.critical(self, "错误", f"显示审计日志失败:\n{e}")
    
    def _audit_log(self, action, details=None, session_id=None):
        """记录审计日志（辅助方法）"""
        try:
            from utils.audit_logger import get_audit_logger
            get_audit_logger().log(action, details, session_id)
        except Exception:
            pass
    
    def _show_plugin_list(self):
        """显示插件列表"""
        self._on_log_message("显示插件列表...", "info")
        # 切换到插件TAB
        self.tab_widget.setCurrentIndex(3)
    
    def _reload_plugins(self):
        """重新加载插件"""
        self._on_log_message("重新加载插件...", "info")
        self._load_plugin_table()
    
    def _show_about(self):
        """显示关于对话框"""
        QMessageBox.about(self, "关于", "WiFi钥匙侠 v1.0\n\n作者: 笑哈哈\n\n一款专业的WiFi密码破解工具")
    
    def _load_config(self):
        """加载配置"""
        import os
        
        # 加载插件列表
        QTimer.singleShot(500, self._refresh_plugins_list)
        
        # 加载历史记录
        QTimer.singleShot(800, self._load_history)
        
        # 刷新网卡列表
        QTimer.singleShot(500, self._refresh_interfaces)
        
        # 加载保存的配置
        scan_time = self.config_manager.get('scan_time', 8)
        connect_time = self.config_manager.get('connect_time', 3)
        anti_detect = self.config_manager.get('anti_detect', False)
        
        # 应用配置到UI
        self.spin_scan_time.setValue(scan_time)
        self.spin_connect_time.setValue(connect_time)
        self.chk_anti_detect.setChecked(anti_detect)
        
        # 加载保存的密码文件
        pwd_file = self.config_manager.get('password_file', '')
        if pwd_file and os.path.exists(pwd_file):
            QTimer.singleShot(1000, lambda: self._load_password_file_async(pwd_file))
        else:
            # 加载默认密码文件
            default_pwd_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'passwords.txt')
            default_pwd_file = os.path.normpath(default_pwd_file)
            if os.path.exists(default_pwd_file):
                QTimer.singleShot(1000, lambda: self._load_password_file_async(default_pwd_file))
            else:
                self._on_log_message("未找到密码文件", "warning")
    
    def _save_config(self):
        """保存配置"""
        self.config_manager.set('scan_time', self.spin_scan_time.value())
        self.config_manager.set('connect_time', self.spin_connect_time.value())
        self.config_manager.set('anti_detect', self.chk_anti_detect.isChecked())
        self.config_manager.save()
    
    def _save_password_file_config(self, pwd_file: str):
        """保存密码文件路径"""
        self.config_manager.set('password_file', pwd_file)
        self.config_manager.save()


# 保持向后兼容
__all__ = ['MainWindow']
