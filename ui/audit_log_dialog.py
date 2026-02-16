# -*- coding: UTF-8 -*-
"""
审计日志查看对话框
"""
from typing import Optional
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog,
    QMessageBox, QComboBox, QDateEdit, QCheckBox
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont


class AuditLogDialog(QDialog):
    """审计日志对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle("📋 操作审计日志")
        self.setMinimumSize(900, 600)
        
        self._init_ui()
        self._load_logs()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 筛选区域
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("操作类型:"))
        self.action_combo = QComboBox()
        self.action_combo.addItem("全部", None)
        self._populate_actions()
        self.action_combo.currentIndexChanged.connect(self._load_logs)
        filter_layout.addWidget(self.action_combo)
        
        filter_layout.addWidget(QLabel("开始日期:"))
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.start_date.dateChanged.connect(self._load_logs)
        filter_layout.addWidget(self.start_date)
        
        filter_layout.addWidget(QLabel("结束日期:"))
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        self.end_date.dateChanged.connect(self._load_logs)
        filter_layout.addWidget(self.end_date)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # 日志表格
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "时间", "操作", "用户", "IP", "详情", "会话ID"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        
        # 设置列宽
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.table)
        
        # 统计信息
        self.stats_label = QLabel("共 0 条记录")
        self.stats_label.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        layout.addWidget(self.stats_label)
        
        # 按钮
        btn_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.clicked.connect(self._load_logs)
        btn_layout.addWidget(refresh_btn)
        
        export_btn = QPushButton("💾 导出")
        export_btn.clicked.connect(self._export_logs)
        btn_layout.addWidget(export_btn)
        
        clear_btn = QPushButton("🗑️ 清空")
        clear_btn.clicked.connect(self._clear_logs)
        btn_layout.addWidget(clear_btn)
        
        btn_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
    
    def _populate_actions(self):
        """填充操作类型"""
        from utils.audit_logger import AuditAction
        
        for action in AuditAction:
            self.action_combo.addItem(action.value, action)
    
    def _load_logs(self):
        """加载日志"""
        try:
            from utils.audit_logger import get_audit_logger, AuditAction
            
            logger = get_audit_logger()
            
            # 获取筛选条件
            action = self.action_combo.currentData()
            start_date = self.start_date.date().toString("yyyy-MM-dd")
            end_date = self.end_date.date().toString("yyyy-MM-dd") + " 23:59:59"
            
            # 获取日志
            logs = logger.get_logs(
                limit=500,
                action=action,
                start_date=start_date,
                end_date=end_date
            )
            
            # 填充表格
            self.table.setRowCount(len(logs))
            
            for row, log in enumerate(logs):
                self.table.setItem(row, 0, QTableWidgetItem(log.timestamp))
                self.table.setItem(row, 1, QTableWidgetItem(log.action_name))
                self.table.setItem(row, 2, QTableWidgetItem(log.user))
                self.table.setItem(row, 3, QTableWidgetItem(log.ip or ""))
                
                # 详情
                import json
                details_str = json.dumps(log.details, ensure_ascii=False) if log.details else ""
                self.table.setItem(row, 4, QTableWidgetItem(details_str))
                
                self.table.setItem(row, 5, QTableWidgetItem(log.session_id or ""))
            
            self.stats_label.setText(f"共 {len(logs)} 条记录")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载审计日志失败:\n{e}")
    
    def _export_logs(self):
        """导出日志"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出审计日志", "",
                "JSON文件 (*.json);;CSV文件 (*.csv);;文本文件 (*.txt);;所有文件 (*.*)"
            )
            
            if file_path:
                from utils.audit_logger import get_audit_logger
                
                logger = get_audit_logger()
                
                ext = file_path.split('.')[-1].lower()
                if ext == 'csv':
                    logger.export_logs(file_path, format='csv')
                elif ext == 'txt':
                    logger.export_logs(file_path, format='txt')
                else:
                    logger.export_logs(file_path, format='json')
                
                QMessageBox.information(self, "成功", f"审计日志已导出到:\n{file_path}")
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出审计日志失败:\n{e}")
    
    def _clear_logs(self):
        """清空日志"""
        reply = QMessageBox.question(
            self, "确认", "确定要清空所有审计日志吗？此操作不可恢复！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                from utils.audit_logger import get_audit_logger
                
                logger = get_audit_logger()
                logger.clear_logs()
                self._load_logs()
                
                QMessageBox.information(self, "成功", "审计日志已清空！")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"清空审计日志失败:\n{e}")
