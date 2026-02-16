# -*- coding: UTF-8 -*-
"""
AI助手对话框
"""
from typing import List, Dict
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QTextEdit, QMessageBox,
    QComboBox, QGroupBox, QSplitter, QWidget, QTabWidget
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont, QTextCursor

from utils.ai_client import get_ai_client, AIConfig, AIServiceType, AIResponse
from utils.ai_password_recommender import get_password_recommender


class AIThread(QThread):
    """AI调用线程"""
    response_received = Signal(AIResponse)
    error_occurred = Signal(str)
    
    def __init__(self, messages: List[Dict[str, str]]):
        super().__init__()
        self.messages = messages
    
    def run(self):
        try:
            ai_client = get_ai_client()
            response = ai_client.chat(self.messages)
            self.response_received.emit(response)
        except Exception as e:
            self.error_occurred.emit(str(e))


class AIAssistantDialog(QDialog):
    """AI助手对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle("🤖 AI助手")
        self.setMinimumSize(900, 700)
        
        self.messages: List[Dict[str, str]] = []
        self.current_thread: AIThread = None
        self.recommender = get_password_recommender()
        
        self._init_ui()
        self._load_config()
        self._load_system_prompts()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # 标题
        title = QLabel("🤖 AI智能助手")
        title_font = title.font()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 分割器
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # 对话区域
        chat_widget = QWidget()
        chat_layout = QVBoxLayout(chat_widget)
        chat_layout.setContentsMargins(0, 0, 0, 0)
        
        chat_label = QLabel("💬 对话")
        chat_label.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        chat_layout.addWidget(chat_label)
        
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setPlaceholderText("对话将显示在这里...")
        chat_layout.addWidget(self.chat_display)
        
        splitter.addWidget(chat_widget)
        
        # 配置区域 - 使用标签页
        config_tab_widget = QTabWidget()
        
        # API配置标签页
        api_config_widget = QWidget()
        api_config_layout = QVBoxLayout(api_config_widget)
        api_config_layout.setContentsMargins(10, 10, 10, 10)
        
        config_label = QLabel("⚙️ API配置")
        config_label.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        api_config_layout.addWidget(config_label)
        
        # 服务类型
        service_layout = QHBoxLayout()
        service_layout.addWidget(QLabel("服务类型:"))
        self.service_combo = QComboBox()
        self.service_combo.addItems([
            "DeepSeek",
            "OpenAI",
            "通义千问"
        ])
        self.service_combo.currentIndexChanged.connect(self._on_service_changed)
        service_layout.addWidget(self.service_combo)
        api_config_layout.addLayout(service_layout)
        
        # API Key
        key_layout = QHBoxLayout()
        key_layout.addWidget(QLabel("API Key:"))
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("请输入API密钥")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        key_layout.addWidget(self.api_key_input)
        api_config_layout.addLayout(key_layout)
        
        # Base URL
        url_layout = QHBoxLayout()
        url_layout.addWidget(QLabel("Base URL:"))
        self.base_url_input = QLineEdit()
        self.base_url_input.setPlaceholderText("可选，使用默认值可留空")
        url_layout.addWidget(self.base_url_input)
        api_config_layout.addLayout(url_layout)
        
        # Model
        model_layout = QHBoxLayout()
        model_layout.addWidget(QLabel("模型:"))
        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("可选，使用默认值可留空")
        model_layout.addWidget(self.model_input)
        api_config_layout.addLayout(model_layout)
        
        # 配置按钮
        config_btn_layout = QHBoxLayout()
        self.save_config_btn = QPushButton("💾 保存配置")
        self.save_config_btn.clicked.connect(self._save_config)
        config_btn_layout.addWidget(self.save_config_btn)
        
        self.test_config_btn = QPushButton("🔍 测试连接")
        self.test_config_btn.clicked.connect(self._test_config)
        config_btn_layout.addWidget(self.test_config_btn)
        
        config_btn_layout.addStretch()
        api_config_layout.addLayout(config_btn_layout)
        
        api_config_layout.addStretch()
        config_tab_widget.addTab(api_config_widget, "🔑 API配置")
        
        # 系统提示词配置标签页
        prompt_config_widget = QWidget()
        prompt_config_layout = QVBoxLayout(prompt_config_widget)
        prompt_config_layout.setContentsMargins(10, 10, 10, 10)
        
        prompt_label = QLabel("📝 系统提示词配置")
        prompt_label.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        prompt_config_layout.addWidget(prompt_label)
        
        # 提示词类型选择
        prompt_type_layout = QHBoxLayout()
        prompt_type_layout.addWidget(QLabel("提示词类型:"))
        self.prompt_type_combo = QComboBox()
        self.prompt_type_combo.addItem("密码推荐", "password_recommendation")
        self.prompt_type_combo.addItem("密码分析", "password_analysis")
        self.prompt_type_combo.addItem("破解策略", "cracking_strategy")
        self.prompt_type_combo.currentIndexChanged.connect(self._on_prompt_type_changed)
        prompt_type_layout.addWidget(self.prompt_type_combo)
        prompt_config_layout.addLayout(prompt_type_layout)
        
        # 提示词编辑区域
        self.prompt_text_edit = QTextEdit()
        self.prompt_text_edit.setPlaceholderText("在此编辑系统提示词...")
        self.prompt_text_edit.setMinimumHeight(250)
        prompt_config_layout.addWidget(self.prompt_text_edit)
        
        # 提示词操作按钮
        prompt_btn_layout = QHBoxLayout()
        self.save_prompt_btn = QPushButton("💾 保存提示词")
        self.save_prompt_btn.clicked.connect(self._save_system_prompt)
        prompt_btn_layout.addWidget(self.save_prompt_btn)
        
        self.reset_prompt_btn = QPushButton("🔄 重置为默认")
        self.reset_prompt_btn.clicked.connect(self._reset_system_prompt)
        prompt_btn_layout.addWidget(self.reset_prompt_btn)
        
        prompt_btn_layout.addStretch()
        prompt_config_layout.addLayout(prompt_btn_layout)
        
        config_tab_widget.addTab(prompt_config_widget, "📝 系统提示词")
        
        splitter.addWidget(config_tab_widget)
        
        # 设置分割器初始比例
        splitter.setSizes([350, 350])
        layout.addWidget(splitter)
        
        # 输入区域
        input_group = QGroupBox("✏️ 提问")
        input_layout = QVBoxLayout(input_group)
        
        self.input_text = QTextEdit()
        self.input_text.setMaximumHeight(80)
        self.input_text.setPlaceholderText("输入你的问题...")
        input_layout.addWidget(self.input_text)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.clear_btn = QPushButton("🗑️ 清空")
        self.clear_btn.clicked.connect(self._clear_chat)
        btn_layout.addWidget(self.clear_btn)
        
        self.send_btn = QPushButton("🚀 发送")
        self.send_btn.setMinimumWidth(100)
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:disabled {
                background-color: #90CAF9;
            }
        """)
        self.send_btn.clicked.connect(self._send_message)
        btn_layout.addWidget(self.send_btn)
        
        input_layout.addLayout(btn_layout)
        layout.addWidget(input_group)
        
        # 快捷问题
        quick_group = QGroupBox("⚡ 快捷问题")
        quick_layout = QHBoxLayout(quick_group)
        
        quick_questions = [
            "如何提高破解成功率？",
            "WiFi密码有哪些常见模式？",
            "如何保护自己的WiFi？",
            "什么是WPA3加密？"
        ]
        
        for q in quick_questions:
            btn = QPushButton(q)
            btn.clicked.connect(lambda checked, text=q: self._quick_question(text))
            quick_layout.addWidget(btn)
        
        layout.addWidget(quick_group)
        
        self._append_message("assistant", "你好！我是AI助手，有什么可以帮助你的吗？")
    
    def _load_config(self):
        """加载配置"""
        ai_client = get_ai_client()
        config = ai_client.get_config()
        
        if config:
            if config.service_type == AIServiceType.DEEPSEEK:
                self.service_combo.setCurrentIndex(0)
            elif config.service_type == AIServiceType.OPENAI:
                self.service_combo.setCurrentIndex(1)
            elif config.service_type == AIServiceType.QWEN:
                self.service_combo.setCurrentIndex(2)
            
            self.api_key_input.setText(config.api_key)
            self.base_url_input.setText(config.base_url)
            self.model_input.setText(config.model)
    
    def _load_system_prompts(self):
        """加载系统提示词"""
        self._on_prompt_type_changed(0)
    
    def _on_prompt_type_changed(self, index: int):
        """提示词类型变化"""
        prompt_type = self.prompt_type_combo.itemData(index)
        if prompt_type:
            prompt_content = self.recommender.get_system_prompt(prompt_type)
            self.prompt_text_edit.setPlainText(prompt_content)
    
    def _save_system_prompt(self):
        """保存系统提示词"""
        index = self.prompt_type_combo.currentIndex()
        prompt_type = self.prompt_type_combo.itemData(index)
        content = self.prompt_text_edit.toPlainText().strip()
        
        if not content:
            QMessageBox.warning(self, "警告", "提示词内容不能为空！")
            return
        
        self.recommender.set_system_prompt(prompt_type, content)
        QMessageBox.information(self, "成功", "系统提示词已保存！")
    
    def _reset_system_prompt(self):
        """重置系统提示词为默认值"""
        reply = QMessageBox.question(
            self, "确认", 
            "确定要重置为默认提示词吗？当前修改将丢失。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            index = self.prompt_type_combo.currentIndex()
            prompt_type = self.prompt_type_combo.itemData(index)
            self.recommender.reset_system_prompt(prompt_type)
            self._on_prompt_type_changed(index)
            QMessageBox.information(self, "成功", "系统提示词已重置为默认值！")
    
    def _save_config(self):
        """保存配置"""
        service_index = self.service_combo.currentIndex()
        if service_index == 0:
            service_type = AIServiceType.DEEPSEEK
        elif service_index == 1:
            service_type = AIServiceType.OPENAI
        else:
            service_type = AIServiceType.QWEN
        
        config = AIConfig(
            api_key=self.api_key_input.text().strip(),
            service_type=service_type,
            base_url=self.base_url_input.text().strip(),
            model=self.model_input.text().strip()
        )
        
        ai_client = get_ai_client()
        ai_client.set_config(config)
        
        QMessageBox.information(self, "成功", "配置已保存！")
    
    def _test_config(self):
        """测试配置"""
        ai_client = get_ai_client()
        if not ai_client.is_configured():
            QMessageBox.warning(self, "警告", "请先配置API密钥！")
            return
        
        self.send_btn.setEnabled(False)
        self.test_config_btn.setEnabled(False)
        
        self._append_message("user", "你好，请回复一句问候语")
        
        thread = AIThread([
            {"role": "user", "content": "你好，请回复一句问候语"}
        ])
        thread.response_received.connect(self._on_test_response)
        thread.error_occurred.connect(self._on_test_error)
        thread.start()
        
        self.current_thread = thread
    
    def _on_test_response(self, response: AIResponse):
        """测试响应"""
        self.send_btn.setEnabled(True)
        self.test_config_btn.setEnabled(True)
        
        if response.success:
            self._append_message("assistant", response.content)
            QMessageBox.information(
                self, "成功", 
                f"连接成功！\n耗时: {response.response_time:.2f}秒\nToken使用: {response.tokens_used}"
            )
        else:
            QMessageBox.critical(self, "错误", f"连接失败: {response.error}")
    
    def _on_test_error(self, error: str):
        """测试错误"""
        self.send_btn.setEnabled(True)
        self.test_config_btn.setEnabled(True)
        QMessageBox.critical(self, "错误", f"测试失败: {error}")
    
    def _on_service_changed(self, index: int):
        """服务类型变化"""
        default_urls = {
            0: "https://api.deepseek.com/v1",
            1: "https://api.openai.com/v1",
            2: "https://dashscope.aliyuncs.com/compatible-mode/v1"
        }
        default_models = {
            0: "deepseek-chat",
            1: "gpt-3.5-turbo",
            2: "qwen-turbo"
        }
        
        if not self.base_url_input.text().strip():
            self.base_url_input.setPlaceholderText(default_urls.get(index, ""))
        if not self.model_input.text().strip():
            self.model_input.setPlaceholderText(default_models.get(index, ""))
    
    def _send_message(self):
        """发送消息"""
        text = self.input_text.toPlainText().strip()
        if not text:
            return
        
        ai_client = get_ai_client()
        if not ai_client.is_configured():
            QMessageBox.warning(self, "警告", "请先配置API密钥！")
            return
        
        self._append_message("user", text)
        self.input_text.clear()
        
        self.messages.append({"role": "user", "content": text})
        
        self.send_btn.setEnabled(False)
        
        thread = AIThread(self.messages.copy())
        thread.response_received.connect(self._on_response)
        thread.error_occurred.connect(self._on_error)
        thread.start()
        
        self.current_thread = thread
    
    def _on_response(self, response: AIResponse):
        """响应回调"""
        self.send_btn.setEnabled(True)
        
        if response.success:
            self._append_message("assistant", response.content)
            self.messages.append({"role": "assistant", "content": response.content})
        else:
            self._append_message("assistant", f"❌ 错误: {response.error}")
    
    def _on_error(self, error: str):
        """错误回调"""
        self.send_btn.setEnabled(True)
        self._append_message("assistant", f"❌ 错误: {error}")
    
    def _append_message(self, role: str, content: str):
        """添加消息"""
        if role == "user":
            prefix = "👤 你:"
            color = "#1976D2"
        else:
            prefix = "🤖 AI:"
            color = "#388E3C"
        
        html = f"""
        <div style="margin: 10px 0;">
            <div style="font-weight: bold; color: {color}; margin-bottom: 5px;">{prefix}</div>
            <div style="background-color: #f5f5f5; padding: 10px; border-radius: 5px; white-space: pre-wrap;">{content}</div>
        </div>
        """
        
        self.chat_display.append(html)
        
        # 滚动到底部
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.chat_display.setTextCursor(cursor)
    
    def _clear_chat(self):
        """清空对话"""
        self.chat_display.clear()
        self.messages.clear()
        self._append_message("assistant", "对话已清空，有什么可以帮助你的吗？")
    
    def _quick_question(self, text: str):
        """快捷问题"""
        self.input_text.setPlainText(text)
        self._send_message()
