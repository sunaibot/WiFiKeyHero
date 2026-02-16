# -*- coding: UTF-8 -*-
"""
断点续传对话框 - 选择继续之前的破解任务
"""
from typing import List, Optional
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QListWidget, QListWidgetItem, QMessageBox,
    QGroupBox, QRadioButton, QButtonGroup
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from core.resume_manager import CrackSession


class ResumeDialog(QDialog):
    """断点续传对话框"""
    
    def __init__(self, sessions: List[CrackSession], parent=None):
        super().__init__(parent)
        
        self.sessions = sessions
        self.selected_session: Optional[CrackSession] = None
        self.action = None  # 'resume', 'restart', 'skip'
        
        self.setWindowTitle("断点续传")
        self.setMinimumSize(500, 400)
        
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("🔙 发现未完成的破解任务")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # 说明
        desc_label = QLabel("以下WiFi的破解任务尚未完成，您可以选择继续之前的进度：")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        # 会话列表
        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        
        for session in self.sessions:
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, session)
            
            # 格式化显示信息
            status_text = {
                'cracking': '破解中',
                'paused': '已暂停',
                'success': '已完成',
                'failed': '已失败'
            }.get(session.status, session.status)
            
            remaining = session.remaining_count
            progress = session.progress_percent
            
            display_text = (
                f"📶 {session.ssid}\n"
                f"   状态: {status_text} | "
                f"进度: {session.last_index}/{session.total_passwords} ({progress}%) | "
                f"剩余: {remaining}个密码\n"
                f"   上次更新: {session.updated_at[:19]}"
            )
            
            item.setText(display_text)
            self.list_widget.addItem(item)
        
        # 默认选中第一个
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)
        
        layout.addWidget(self.list_widget)
        
        # 操作选项
        options_group = QGroupBox("操作选项")
        options_layout = QVBoxLayout(options_group)
        
        self.button_group = QButtonGroup(self)
        
        self.radio_resume = QRadioButton("继续破解（从上次进度继续）")
        self.radio_resume.setChecked(True)
        self.button_group.addButton(self.radio_resume)
        options_layout.addWidget(self.radio_resume)
        
        self.radio_restart = QRadioButton("重新开始（清空进度从头破解）")
        self.button_group.addButton(self.radio_restart)
        options_layout.addWidget(self.radio_restart)
        
        self.radio_skip = QRadioButton("暂不处理（跳过，稍后手动选择）")
        self.button_group.addButton(self.radio_skip)
        options_layout.addWidget(self.radio_skip)
        
        layout.addWidget(options_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.btn_ok = QPushButton("确定")
        self.btn_ok.setMinimumWidth(100)
        self.btn_ok.clicked.connect(self._on_ok)
        button_layout.addWidget(self.btn_ok)
        
        self.btn_cancel = QPushButton("取消")
        self.btn_cancel.setMinimumWidth(100)
        self.btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(self.btn_cancel)
        
        layout.addLayout(button_layout)
    
    def _on_ok(self):
        """确定按钮点击"""
        if self.radio_skip.isChecked():
            self.action = 'skip'
            self.accept()
            return
        
        # 获取选中的会话
        current_item = self.list_widget.currentItem()
        if not current_item:
            QMessageBox.warning(self, "提示", "请先选择一个WiFi")
            return
        
        self.selected_session = current_item.data(Qt.ItemDataRole.UserRole)
        
        if self.radio_resume.isChecked():
            self.action = 'resume'
        elif self.radio_restart.isChecked():
            self.action = 'restart'
        
        self.accept()
    
    def get_result(self) -> dict:
        """
        获取对话框结果
        :return: {
            'action': 'resume'|'restart'|'skip'|None,
            'session': CrackSession|None
        }
        """
        return {
            'action': self.action,
            'session': self.selected_session
        }


class ResumeSelectionDialog(QDialog):
    """选择要恢复的破解任务对话框（简化版）"""
    
    def __init__(self, sessions: List[CrackSession], parent=None):
        super().__init__(parent)
        
        self.sessions = sessions
        self.selected_sessions: List[CrackSession] = []
        
        self.setWindowTitle("选择要恢复的破解任务")
        self.setMinimumSize(450, 350)
        
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title = QLabel("📋 选择要恢复的WiFi")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # 说明
        desc = QLabel("勾选要恢复的WiFi，将自动从上次进度继续破解：")
        layout.addWidget(desc)
        
        # 列表
        self.list_widget = QListWidget()
        
        for session in self.sessions:
            item = QListWidgetItem()
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, session)
            
            progress = session.progress_percent
            remaining = session.remaining_count
            
            display_text = (
                f"{session.ssid} - "
                f"进度: {progress}% | "
                f"剩余: {remaining}个密码"
            )
            
            item.setText(display_text)
            self.list_widget.addItem(item)
        
        layout.addWidget(self.list_widget)
        
        # 全选/取消按钮
        select_layout = QHBoxLayout()
        
        btn_select_all = QPushButton("全选")
        btn_select_all.clicked.connect(self._select_all)
        select_layout.addWidget(btn_select_all)
        
        btn_deselect_all = QPushButton("取消全选")
        btn_deselect_all.clicked.connect(self._deselect_all)
        select_layout.addWidget(btn_deselect_all)
        
        select_layout.addStretch()
        layout.addLayout(select_layout)
        
        # 确定/取消按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        btn_ok = QPushButton("恢复选中项")
        btn_ok.setMinimumWidth(100)
        btn_ok.clicked.connect(self._on_ok)
        button_layout.addWidget(btn_ok)
        
        btn_cancel = QPushButton("取消")
        btn_cancel.setMinimumWidth(100)
        btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(btn_cancel)
        
        layout.addLayout(button_layout)
    
    def _select_all(self):
        """全选"""
        for i in range(self.list_widget.count()):
            self.list_widget.item(i).setCheckState(Qt.CheckState.Checked)
    
    def _deselect_all(self):
        """取消全选"""
        for i in range(self.list_widget.count()):
            self.list_widget.item(i).setCheckState(Qt.CheckState.Unchecked)
    
    def _on_ok(self):
        """确定按钮"""
        self.selected_sessions = []
        
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                session = item.data(Qt.ItemDataRole.UserRole)
                self.selected_sessions.append(session)
        
        if not self.selected_sessions:
            QMessageBox.warning(self, "提示", "请至少选择一个WiFi")
            return
        
        self.accept()
    
    def get_selected(self) -> List[CrackSession]:
        """获取选中的会话"""
        return self.selected_sessions
