# -*- coding: UTF-8 -*-
"""
增强的日志组件 - 支持搜索、过滤、导出等功能
"""
import os
import datetime
from typing import List, Dict, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QLineEdit, QPushButton, QComboBox, QLabel,
    QFileDialog, QMessageBox, QCheckBox, QGroupBox,
    QSplitter, QFrame, QMenu, QApplication
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QTextCharFormat, QColor, QTextCursor, QAction, QTextDocument


class LogWidget(QWidget):
    """增强的日志组件"""
    
    log_cleared = Signal()
    
    def __init__(self, parent=None, max_lines: int = 10000):
        super().__init__(parent)
        
        self.max_lines = max_lines
        self.log_entries: List[Dict] = []
        self.auto_scroll = True
        
        self._init_ui()
        self._init_context_menu()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # === 工具栏 ===
        toolbar = QGroupBox("日志控制")
        toolbar_layout = QHBoxLayout(toolbar)
        
        # 搜索框
        toolbar_layout.addWidget(QLabel("🔍 搜索:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入关键词搜索日志...")
        self.search_input.setMinimumWidth(200)
        self.search_input.textChanged.connect(self._on_search_changed)
        toolbar_layout.addWidget(self.search_input)
        
        self.btn_search_prev = QPushButton("⬆️ 上一个")
        self.btn_search_prev.clicked.connect(self._search_prev)
        toolbar_layout.addWidget(self.btn_search_prev)
        
        self.btn_search_next = QPushButton("⬇️ 下一个")
        self.btn_search_next.clicked.connect(self._search_next)
        toolbar_layout.addWidget(self.btn_search_next)
        
        toolbar_layout.addSpacing(20)
        
        # 级别过滤
        toolbar_layout.addWidget(QLabel("级别过滤:"))
        self.filter_level = QComboBox()
        self.filter_level.addItems(["全部", "信息", "成功", "警告", "错误", "调试"])
        self.filter_level.currentTextChanged.connect(self._apply_filter)
        toolbar_layout.addWidget(self.filter_level)
        
        toolbar_layout.addStretch()
        
        # 自动滚动
        self.chk_auto_scroll = QCheckBox("自动滚动")
        self.chk_auto_scroll.setChecked(True)
        self.chk_auto_scroll.stateChanged.connect(self._on_auto_scroll_changed)
        toolbar_layout.addWidget(self.chk_auto_scroll)
        
        layout.addWidget(toolbar)
        
        # === 日志显示区域 ===
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        
        # 设置等宽字体
        font = self.log_text.font()
        font.setFamily("Consolas, Monaco, Courier New")
        font.setPointSize(10)
        self.log_text.setFont(font)
        
        layout.addWidget(self.log_text)
        
        # === 底部工具栏 ===
        bottom_bar = QHBoxLayout()
        
        # 统计信息
        self.label_stats = QLabel("日志: 0 条")
        bottom_bar.addWidget(self.label_stats)
        
        bottom_bar.addStretch()
        
        # 功能按钮
        self.btn_clear = QPushButton("🗑️ 清空")
        self.btn_clear.clicked.connect(self.clear_log)
        bottom_bar.addWidget(self.btn_clear)
        
        self.btn_export = QPushButton("💾 导出")
        self.btn_export.clicked.connect(self._export_log)
        bottom_bar.addWidget(self.btn_export)
        
        self.btn_copy = QPushButton("📋 复制")
        self.btn_copy.clicked.connect(self._copy_selected)
        bottom_bar.addWidget(self.btn_copy)
        
        layout.addLayout(bottom_bar)
        
        # 定时清理旧日志
        self.cleanup_timer = QTimer(self)
        self.cleanup_timer.timeout.connect(self._cleanup_old_logs)
        self.cleanup_timer.start(60000)  # 每分钟清理一次
    
    def _init_context_menu(self):
        """初始化右键菜单"""
        self.log_text.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.log_text.customContextMenuRequested.connect(self._show_context_menu)
    
    def _show_context_menu(self, position):
        """显示右键菜单"""
        menu = QMenu(self)
        
        copy_action = QAction("复制", self)
        copy_action.triggered.connect(self._copy_selected)
        menu.addAction(copy_action)
        
        copy_all_action = QAction("复制全部", self)
        copy_all_action.triggered.connect(self._copy_all)
        menu.addAction(copy_all_action)
        
        menu.addSeparator()
        
        clear_action = QAction("清空日志", self)
        clear_action.triggered.connect(self.clear_log)
        menu.addAction(clear_action)
        
        menu.addSeparator()
        
        export_action = QAction("导出日志...", self)
        export_action.triggered.connect(self._export_log)
        menu.addAction(export_action)
        
        menu.exec(self.log_text.mapToGlobal(position))
    
    def append_log(self, message: str, level: str = "info"):
        """
        添加日志
        
        Args:
            message: 日志消息
            level: 日志级别 (info, success, warning, error, debug)
        """
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 颜色映射
        color_map = {
            "info": "#3498db",
            "success": "#2ecc71",
            "warning": "#f39c12",
            "error": "#e74c3c",
            "debug": "#95a5a6"
        }
        
        color = color_map.get(level, "#333333")
        
        # 保存日志条目
        entry = {
            'timestamp': timestamp,
            'message': message,
            'level': level,
            'color': color
        }
        self.log_entries.append(entry)
        
        # 检查过滤
        if not self._should_show_entry(entry):
            self._update_stats()
            return
        
        # 添加到显示
        self._append_to_display(entry)
        self._update_stats()
        
        # 限制行数
        if len(self.log_entries) > self.max_lines:
            self._cleanup_old_logs()
    
    def _should_show_entry(self, entry: Dict) -> bool:
        """检查是否应该显示该日志条目"""
        # 级别过滤
        level_filter = self.filter_level.currentText()
        level_map = {
            "全部": None,
            "信息": "info",
            "成功": "success",
            "警告": "warning",
            "错误": "error",
            "调试": "debug"
        }
        
        if level_filter != "全部":
            if entry['level'] != level_map.get(level_filter):
                return False
        
        # 搜索过滤
        search_text = self.search_input.text().strip().lower()
        if search_text:
            if search_text not in entry['message'].lower():
                return False
        
        return True
    
    def _append_to_display(self, entry: Dict):
        """追加到显示区域"""
        # 创建格式
        format = QTextCharFormat()
        format.setForeground(QColor(entry['color']))
        
        # 插入文本
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        
        # 添加时间戳
        cursor.insertText(f"[{entry['timestamp']}] ", format)
        
        # 添加消息
        cursor.insertText(f"{entry['message']}\n", format)
        
        # 自动滚动
        if self.auto_scroll:
            self.log_text.verticalScrollBar().setValue(
                self.log_text.verticalScrollBar().maximum()
            )
    
    def _apply_filter(self):
        """应用过滤器"""
        # 清空显示
        self.log_text.clear()
        
        # 重新显示符合条件的日志
        for entry in self.log_entries:
            if self._should_show_entry(entry):
                self._append_to_display(entry)
        
        self._update_stats()
    
    def _on_search_changed(self):
        """搜索文本改变"""
        self._apply_filter()
    
    def _search_prev(self):
        """搜索上一个"""
        search_text = self.search_input.text()
        if not search_text:
            return
        
        # 查找上一个匹配项
        cursor = self.log_text.textCursor()
        cursor.setPosition(cursor.selectionStart())
        
        if cursor.atStart():
            cursor.movePosition(QTextCursor.MoveOperation.End)
        
        # 使用findPrevious
        found = self.log_text.find(search_text, QTextDocument.FindFlag.FindBackward)
        if not found:
            # 从头开始查找
            cursor.movePosition(QTextCursor.MoveOperation.End)
            self.log_text.setTextCursor(cursor)
            self.log_text.find(search_text, QTextDocument.FindFlag.FindBackward)
    
    def _search_next(self):
        """搜索下一个"""
        search_text = self.search_input.text()
        if not search_text:
            return
        
        # 查找下一个匹配项
        found = self.log_text.find(search_text)
        if not found:
            # 从头开始查找
            cursor = self.log_text.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            self.log_text.setTextCursor(cursor)
            self.log_text.find(search_text)
    
    def _on_auto_scroll_changed(self, state):
        """自动滚动状态改变"""
        self.auto_scroll = (state == Qt.CheckState.Checked.value)
    
    def _update_stats(self):
        """更新统计信息"""
        visible_count = self.log_text.document().blockCount() - 1
        total_count = len(self.log_entries)
        self.label_stats.setText(f"显示: {visible_count} / 总计: {total_count} 条")
    
    def _cleanup_old_logs(self):
        """清理旧日志"""
        if len(self.log_entries) > self.max_lines:
            # 保留最新的日志
            self.log_entries = self.log_entries[-self.max_lines:]
            self._apply_filter()
    
    def clear_log(self):
        """清空日志"""
        self.log_text.clear()
        self.log_entries.clear()
        self._update_stats()
        self.log_cleared.emit()
    
    def _export_log(self):
        """导出日志"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出日志", 
            f"wifi_crack_log_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            "文本文件 (*.txt);;HTML文件 (*.html);;所有文件 (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            if file_path.endswith('.html'):
                # 导出为HTML
                html_content = self._generate_html_log()
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(html_content)
            else:
                # 导出为文本
                with open(file_path, 'w', encoding='utf-8') as f:
                    for entry in self.log_entries:
                        f.write(f"[{entry['timestamp']}] {entry['message']}\n")
            
            QMessageBox.information(self, "成功", f"日志已导出到:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败:\n{str(e)}")
    
    def _generate_html_log(self) -> str:
        """生成HTML格式的日志"""
        html = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>WiFi钥匙侠 - 日志</title>
    <style>
        body { font-family: Consolas, Monaco, monospace; margin: 20px; }
        .log-entry { margin: 2px 0; }
        .timestamp { color: #666; }
        .info { color: #333; }
        .success { color: #4CAF50; }
        .warning { color: #FF9800; }
        .error { color: #F44336; }
        .debug { color: #9E9E9E; }
    </style>
</head>
<body>
    <h1>WiFi钥匙侠 - 日志记录</h1>
    <p>生成时间: {}</p>
    <hr>
""".format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        for entry in self.log_entries:
            html += f"""
    <div class="log-entry">
        <span class="timestamp">[{entry['timestamp']}]</span>
        <span class="{entry['level']}">{entry['message']}</span>
    </div>
"""
        
        html += """
</body>
</html>
"""
        return html
    
    def _copy_selected(self):
        """复制选中的内容"""
        selected_text = self.log_text.textCursor().selectedText()
        if selected_text:
            QApplication.clipboard().setText(selected_text)
    
    def _copy_all(self):
        """复制全部内容"""
        QApplication.clipboard().setText(self.log_text.toPlainText())
    
    def get_log_count(self) -> int:
        """获取日志总数"""
        return len(self.log_entries)
    
    def get_logs_by_level(self, level: str) -> List[Dict]:
        """获取指定级别的日志"""
        return [entry for entry in self.log_entries if entry['level'] == level]
    
    def search_logs(self, keyword: str) -> List[Dict]:
        """搜索日志"""
        keyword = keyword.lower()
        return [entry for entry in self.log_entries if keyword in entry['message'].lower()]
