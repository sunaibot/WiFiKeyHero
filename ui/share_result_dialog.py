# -*- coding: UTF-8 -*-
"""
结果分享对话框
支持加密分享破解结果
"""
from typing import Optional, List, Dict
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QLineEdit, QFileDialog, QMessageBox, QCheckBox,
    QGroupBox, QSpinBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class ShareResultDialog(QDialog):
    """结果分享对话框"""
    
    def __init__(self, results: List[Dict], parent=None):
        super().__init__(parent)
        self.results = results
        self.encrypted_content: Optional[str] = None
        self.share_key: Optional[str] = None
        
        self.setWindowTitle("🔐 分享破解结果")
        self.setMinimumSize(600, 500)
        
        self._init_ui()
        self._generate_share()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 说明
        info_label = QLabel(
            "以下是加密后的破解结果，请妥善保管密钥！\n"
            "只有使用相同的密钥才能解密查看。"
        )
        info_label.setStyleSheet("color: #2c3e50; font-size: 14px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # 密钥设置
        key_group = QGroupBox("密钥设置")
        key_layout = QVBoxLayout(key_group)
        
        key_input_layout = QHBoxLayout()
        key_input_layout.addWidget(QLabel("密钥:"))
        
        self.key_input = QLineEdit()
        self.key_input.setReadOnly(True)
        self.key_input.setStyleSheet("font-family: Consolas, monospace; font-size: 12px;")
        key_input_layout.addWidget(self.key_input)
        
        self.regenerate_key_btn = QPushButton("🔄 重新生成")
        self.regenerate_key_btn.clicked.connect(self._regenerate_key)
        key_input_layout.addWidget(self.regenerate_key_btn)
        
        self.copy_key_btn = QPushButton("📋 复制密钥")
        self.copy_key_btn.clicked.connect(self._copy_key)
        key_input_layout.addWidget(self.copy_key_btn)
        
        key_layout.addLayout(key_input_layout)
        layout.addWidget(key_group)
        
        # 加密内容
        content_group = QGroupBox("加密内容")
        content_layout = QVBoxLayout(content_group)
        
        self.content_text = QTextEdit()
        self.content_text.setReadOnly(True)
        self.content_text.setFont(QFont("Consolas", 10))
        self.content_text.setMaximumHeight(200)
        content_layout.addWidget(self.content_text)
        
        content_btn_layout = QHBoxLayout()
        
        self.copy_content_btn = QPushButton("📋 复制内容")
        self.copy_content_btn.clicked.connect(self._copy_content)
        content_btn_layout.addWidget(self.copy_content_btn)
        
        self.save_file_btn = QPushButton("💾 保存到文件")
        self.save_file_btn.clicked.connect(self._save_to_file)
        content_btn_layout.addWidget(self.save_file_btn)
        
        content_btn_layout.addStretch()
        content_layout.addLayout(content_btn_layout)
        layout.addWidget(content_group)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        close_btn.setMinimumWidth(100)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
    
    def _generate_share(self):
        """生成分享内容"""
        try:
            from utils.crypto_manager import CryptoManager
            
            # 准备数据
            share_data = {
                "version": "1.0",
                "generated_at": "",
                "results": self.results
            }
            
            # 生成随机密钥
            crypto = CryptoManager()
            self.share_key = crypto.generate_random_key(16)
            
            # 使用密钥加密
            crypto_with_key = CryptoManager(self.share_key)
            self.encrypted_content = crypto_with_key.encrypt(share_data)
            
            # 显示密钥和内容
            self.key_input.setText(self.share_key)
            self.content_text.setPlainText(self.encrypted_content)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"生成分享内容失败:\n{e}")
    
    def _regenerate_key(self):
        """重新生成密钥"""
        self._generate_share()
    
    def _copy_key(self):
        """复制密钥"""
        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(self.key_input.text())
        QMessageBox.information(self, "成功", "密钥已复制到剪贴板！")
    
    def _copy_content(self):
        """复制内容"""
        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(self.content_text.toPlainText())
        QMessageBox.information(self, "成功", "加密内容已复制到剪贴板！")
    
    def _save_to_file(self):
        """保存到文件"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存加密结果", "",
                "加密文件 (*.wcr);;文本文件 (*.txt);;所有文件 (*.*)"
            )
            
            if file_path:
                # 保存加密内容
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.encrypted_content)
                
                # 保存密钥到单独的文件
                key_file_path = f"{file_path}.key"
                with open(key_file_path, 'w', encoding='utf-8') as f:
                    f.write(self.share_key)
                
                QMessageBox.information(
                    self, "成功", 
                    f"加密结果已保存到:\n{file_path}\n\n密钥已保存到:\n{key_file_path}"
                )
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存文件失败:\n{e}")


class DecryptResultDialog(QDialog):
    """解密结果对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.decrypted_results: Optional[List[Dict]] = None
        
        self.setWindowTitle("🔓 解密破解结果")
        self.setMinimumSize(500, 400)
        
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 说明
        info_label = QLabel("请输入密钥并粘贴或加载加密内容进行解密。")
        info_label.setStyleSheet("color: #2c3e50; font-size: 14px;")
        layout.addWidget(info_label)
        
        # 密钥输入
        key_layout = QHBoxLayout()
        key_layout.addWidget(QLabel("密钥:"))
        
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("请输入解密密钥")
        key_layout.addWidget(self.key_input)
        
        self.load_key_btn = QPushButton("📂 加载密钥文件")
        self.load_key_btn.clicked.connect(self._load_key_file)
        key_layout.addWidget(self.load_key_btn)
        
        layout.addLayout(key_layout)
        
        # 加密内容输入
        content_group = QGroupBox("加密内容")
        content_layout = QVBoxLayout(content_group)
        
        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText("请粘贴加密内容...")
        self.content_input.setMaximumHeight(150)
        content_layout.addWidget(self.content_input)
        
        content_btn_layout = QHBoxLayout()
        
        self.load_file_btn = QPushButton("📂 从文件加载")
        self.load_file_btn.clicked.connect(self._load_content_file)
        content_btn_layout.addWidget(self.load_file_btn)
        
        content_btn_layout.addStretch()
        content_layout.addLayout(content_btn_layout)
        layout.addWidget(content_group)
        
        # 解密结果
        result_group = QGroupBox("解密结果")
        result_layout = QVBoxLayout(result_group)
        
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMaximumHeight(150)
        result_layout.addWidget(self.result_text)
        layout.addWidget(result_group)
        
        # 按钮
        btn_layout = QHBoxLayout()
        
        decrypt_btn = QPushButton("🔓 解密")
        decrypt_btn.setObjectName("primary")
        decrypt_btn.clicked.connect(self._decrypt)
        btn_layout.addWidget(decrypt_btn)
        
        btn_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
    
    def _load_key_file(self):
        """加载密钥文件"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择密钥文件", "",
                "密钥文件 (*.key);;文本文件 (*.txt);;所有文件 (*.*)"
            )
            
            if file_path:
                with open(file_path, 'r', encoding='utf-8') as f:
                    key = f.read().strip()
                    self.key_input.setText(key)
                    
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载密钥文件失败:\n{e}")
    
    def _load_content_file(self):
        """加载内容文件"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择加密文件", "",
                "加密文件 (*.wcr);;文本文件 (*.txt);;所有文件 (*.*)"
            )
            
            if file_path:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.content_input.setPlainText(content)
                    
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载文件失败:\n{e}")
    
    def _decrypt(self):
        """解密"""
        key = self.key_input.text().strip()
        content = self.content_input.toPlainText().strip()
        
        if not key:
            QMessageBox.warning(self, "警告", "请输入密钥！")
            return
        
        if not content:
            QMessageBox.warning(self, "警告", "请输入加密内容！")
            return
        
        try:
            from utils.crypto_manager import CryptoManager
            
            crypto = CryptoManager(key)
            decrypted_data = crypto.decrypt(content, as_dict=True)
            
            if isinstance(decrypted_data, dict) and "results" in decrypted_data:
                self.decrypted_results = decrypted_data["results"]
                
                # 显示结果
                result_text = ""
                for i, result in enumerate(self.decrypted_results, 1):
                    result_text += f"[{i}] {result.get('ssid', 'N/A')}\n"
                    result_text += f"    密码: {result.get('password', 'N/A')}\n"
                    result_text += f"    安全类型: {result.get('security', 'N/A')}\n"
                    result_text += f"    信号强度: {result.get('signal', 'N/A')}\n\n"
                
                self.result_text.setPlainText(result_text)
                QMessageBox.information(self, "成功", f"解密成功！共 {len(self.decrypted_results)} 条结果。")
            else:
                self.result_text.setPlainText(str(decrypted_data))
                QMessageBox.information(self, "成功", "解密成功！")
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"解密失败:\n{e}\n\n请检查密钥是否正确。")
