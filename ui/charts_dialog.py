# -*- coding: UTF-8 -*-
"""
图表对话框 - 使用图表展示统计数据
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
    QWidget, QLabel, QPushButton
)
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QBrush
from typing import Dict, List


class BarChartWidget(QWidget):
    """柱状图组件"""
    
    def __init__(self, data: List[Dict], title: str = "", parent=None):
        super().__init__(parent)
        self.data = data
        self.title = title
        self.setMinimumHeight(300)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        padding = 60
        
        if not self.data:
            painter.drawText(QRectF(0, 0, width, height), Qt.AlignmentFlag.AlignCenter, "暂无数据")
            return
        
        # 计算最大值
        max_value = max(item['value'] for item in self.data) if self.data else 1
        
        # 绘制标题
        if self.title:
            painter.setFont(QFont("Arial", 12, QFont.Weight.Bold))
            painter.drawText(QRectF(0, 10, width, 30), Qt.AlignmentFlag.AlignCenter, self.title)
        
        # 绘制柱状图
        bar_width = (width - padding * 2) / len(self.data) * 0.7
        bar_spacing = (width - padding * 2) / len(self.data) * 0.3
        
        for i, item in enumerate(self.data):
            x = padding + i * (bar_width + bar_spacing)
            bar_height = (item['value'] / max_value) * (height - padding * 2 - 50)
            y = height - padding - bar_height
            
            # 绘制柱子
            color = QColor(item.get('color', '#3498db'))
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(QColor('#2c3e50'), 1))
            painter.drawRect(int(x), int(y), int(bar_width), int(bar_height))
            
            # 绘制标签
            painter.setPen(QColor('#2c3e50'))
            painter.setFont(QFont("Arial", 9))
            label_rect = QRectF(x, height - padding + 5, bar_width, 30)
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, item['label'])
            
            # 绘制数值
            value_rect = QRectF(x, y - 25, bar_width, 20)
            painter.drawText(value_rect, Qt.AlignmentFlag.AlignCenter, str(item['value']))


class PieChartWidget(QWidget):
    """饼图组件"""
    
    def __init__(self, data: List[Dict], title: str = "", parent=None):
        super().__init__(parent)
        self.data = data
        self.title = title
        self.setMinimumSize(400, 350)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        center_x = width // 2
        center_y = height // 2 + 20
        radius = min(width, height) // 2 - 80
        
        if not self.data:
            painter.drawText(QRectF(0, 0, width, height), Qt.AlignmentFlag.AlignCenter, "暂无数据")
            return
        
        total = sum(item['value'] for item in self.data)
        
        # 绘制标题
        if self.title:
            painter.setFont(QFont("Arial", 12, QFont.Weight.Bold))
            painter.drawText(QRectF(0, 10, width, 30), Qt.AlignmentFlag.AlignCenter, self.title)
        
        # 绘制饼图
        start_angle = 0
        colors = ['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22', '#34495e']
        
        for i, item in enumerate(self.data):
            value = item['value']
            if total == 0:
                continue
            
            span_angle = int((value / total) * 360 * 16)
            
            color = QColor(colors[i % len(colors)])
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(QColor('#2c3e50'), 1))
            
            painter.drawPie(
                int(center_x - radius),
                int(center_y - radius),
                int(radius * 2),
                int(radius * 2),
                start_angle,
                span_angle
            )
            
            start_angle += span_angle
        
        # 绘制图例
        legend_y = center_y + radius + 40
        for i, item in enumerate(self.data):
            legend_x = 50 + (i % 3) * 150
            legend_row = i // 3
            
            color = QColor(colors[i % len(colors)])
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(QColor('#2c3e50'), 1))
            painter.drawRect(legend_x, legend_y + legend_row * 30, 15, 15)
            
            painter.setPen(QColor('#2c3e50'))
            painter.setFont(QFont("Arial", 9))
            label = f"{item['label']} ({item['value']})"
            painter.drawText(legend_x + 25, legend_y + legend_row * 30 + 12, label)


class ChartsDialog(QDialog):
    """图表对话框"""
    
    def __init__(self, statistics, parent=None):
        super().__init__(parent)
        self.stats = statistics
        self.setWindowTitle("📊 数据可视化")
        self.setMinimumSize(900, 700)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        tab_widget = QTabWidget()
        
        # 状态分布饼图
        if self.stats.total_sessions > 0:
            pie_data = [
                {'label': '成功', 'value': self.stats.success_count},
                {'label': '失败', 'value': self.stats.failed_count},
                {'label': '进行中', 'value': self.stats.paused_count}
            ]
            pie_widget = PieChartWidget(pie_data, "破解状态分布")
            tab_widget.addTab(pie_widget, "🍕 状态分布")
        
        # 密码长度分布图
        if self.stats.password_analysis and self.stats.password_analysis.get('length_distribution'):
            len_data = [
                {'label': f'{k}位', 'value': v}
                for k, v in sorted(self.stats.password_analysis['length_distribution'].items())
            ]
            len_widget = BarChartWidget(len_data, "密码长度分布")
            tab_widget.addTab(len_widget, "📏 密码长度")
        
        # 密码类型分布图
        if self.stats.password_analysis and self.stats.password_analysis.get('type_distribution'):
            type_names = {
                'numeric': '纯数字',
                'alpha': '纯字母',
                'alphanumeric': '字母数字',
                'special': '特殊字符',
                'mixed': '混合'
            }
            type_data = [
                {'label': type_names.get(k, k), 'value': v}
                for k, v in self.stats.password_analysis['type_distribution'].items()
                if v > 0
            ]
            type_widget = PieChartWidget(type_data, "密码类型分布")
            tab_widget.addTab(type_widget, "🔤 密码类型")
        
        # 最常破解的WiFi
        if self.stats.top_wifis:
            wifi_data = [
                {'label': w['ssid'][:10], 'value': w['total_attempts']}
                for w in self.stats.top_wifis[:8]
            ]
            wifi_widget = BarChartWidget(wifi_data, "最常破解的WiFi（尝试次数）")
            tab_widget.addTab(wifi_widget, "📶 Top WiFi")
        
        layout.addWidget(tab_widget)
        
        # 关闭按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)
