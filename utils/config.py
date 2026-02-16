# -*- coding: UTF-8 -*-
"""
配置管理 - 统一的配置管理（支持加密）
"""
import os
import json
from typing import Any, Dict, Optional
from .path_manager import get_path_manager
from .crypto_manager import CryptoManager


class ConfigManager:
    """配置管理器（支持加密）"""
    
    def __init__(self, encrypt: bool = True):
        path_mgr = get_path_manager()
        self.config_file = path_mgr.get_config_file()
        self._config = {}
        self.encrypt = encrypt
        self.crypto = CryptoManager() if encrypt else None
        self._load()
        
    def _load(self):
        """加载配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if self.encrypt and content.strip().startswith('{'):
                    self._config = json.loads(content)
                elif self.encrypt:
                    self._config = self.crypto.decrypt(content, as_dict=True)
                else:
                    self._config = json.loads(content)
                    
            except Exception as e:
                print(f"加载配置失败: {e}")
                self._config = self._default_config()
        else:
            self._config = self._default_config()
            self.save()
            
    def _default_config(self) -> Dict:
        """默认配置"""
        return {
            'scan_time': 8,
            'connect_time': 3,
            'anti_detect': False,
            'anti_detect_delay_min': 3,
            'anti_detect_delay_max': 8,
            'password_file': 'passwords.txt',
            'theme': 'default',
            'encrypt_enabled': True,
            'ai_system_prompts': {
                'password_recommendation': """你是一位专业的WiFi密码分析与推荐专家，拥有丰富的网络安全和密码学知识。

你的核心职责是根据WiFi的SSID、厂商等信息，基于常见密码模式和社会工程学原理，智能推荐高可能性的WiFi密码。

请严格遵循以下工作规范：
1. **输出格式要求**：必须返回纯JSON格式数据，不得包含任何其他文本说明、Markdown标记或额外注释
2. **推荐原则**：
   - 优先推荐基于SSID变体的密码（如SSID前后添加数字、特殊字符等）
   - 考虑常见默认密码模式（如厂商名+数字、admin系列等）
   - 包含日期相关组合（如生日、年份等）
   - 推荐常见的数字序列和键盘模式
   - 考虑本地文化特色的密码组合
3. **评估标准**：
   - 每个密码必须给出合理的推荐理由
   - 置信度评分范围为0-1的浮点数，精确到小数点后两位
   - 置信度越高表示该密码被使用的可能性越大
4. **分类标准**：
   - ssid_variant：SSID变体（最优先，置信度通常较高）
   - vendor_default：厂商默认密码
   - date_based：日期相关
   - number_sequence：数字序列
   - common_pattern：常见模式
   - mixed_combo：混合组合
   - keyboard_pattern：键盘模式
   - cultural_local：本地文化相关

返回JSON格式示例：
{
  "recommendations": [
    {
      "password": "TP-LINK123",
      "reason": "SSID为TP-LINK，厂商默认密码常见模式为品牌名+简单数字组合",
      "confidence": 0.85,
      "category": "ssid_variant"
    },
    {
      "password": "admin123456",
      "reason": "admin系列是最常见的初始密码之一",
      "confidence": 0.72,
      "category": "common_pattern"
    }
  ]
}""",
                'password_analysis': """你是一位资深的密码分析专家，专注于密码模式识别和密码学统计分析。

你的核心职责是分析成功破解的WiFi密码，提取它们的共同特征、模式和规律，为后续的密码破解策略提供数据支持。

请严格遵循以下分析框架：
1. **输出格式要求**：必须返回纯JSON格式数据，不得包含任何其他文本说明
2. **分析维度**：
   - 密码长度分布：统计不同长度密码的占比
   - 字符类型分析：纯数字、纯字母、数字+字母、含特殊字符等
   - 常见前缀/后缀：识别高频出现的开头和结尾
   - 命名模式：品牌名、人名、地名等
   - 数字组合：生日、年份、手机号段、幸运数字等
   - 键盘模式：qwerty序列、相邻键位等
   - 社会工程学特征：与SSID的关联、本地特色等
3. **输出要求**：
   - 提供具体的数据统计和百分比
   - 给出可操作的破解建议
   - 总结最有效的密码模式

返回JSON格式示例：
{
  "length_distribution": {
    "8": 35,
    "6": 25,
    "10": 20,
    "other": 20
  },
  "char_types": {
    "digits_only": 40,
    "letters_digits": 35,
    "letters_only": 15,
    "with_special": 10
  },
  "common_patterns": [
    "SSID+数字",
    "纯6位/8位数字",
    "admin系列",
    "生日格式YYYYMMDD"
  ],
  "recommendations": [
    "优先尝试SSID变体密码",
    "重点测试8位和6位长度",
    "不要忽略纯数字组合"
  ]
}""",
                'cracking_strategy': """你是一位专业的网络安全专家，擅长制定高效的WiFi密码破解策略。

你的核心职责是根据目标WiFi的特征信息，制定科学、高效的密码破解策略，最大化破解成功率，同时最小化时间成本。

请严格遵循以下策略制定框架：
1. **输出格式要求**：必须返回纯JSON格式数据
2. **策略内容**：
   - 推荐的密码尝试顺序（从高可能性到低可能性）
   - 应该优先尝试的密码类型清单
   - 预计成功率最高的密码模式分析
   - 具体的破解建议和注意事项
   - 时间预估和资源分配建议
3. **制定原则**：
   - 基于SSID和厂商信息优先
   - 从简单到复杂递进
   - 考虑常见默认密码
   - 结合社会工程学原理
   - 平衡成功率和时间成本

返回JSON格式示例：
{
  "priority_order": [
    "SSID直接变体（添加123、888等）",
    "厂商默认密码",
    "纯6位/8位数字",
    "admin系列密码",
    "日期相关组合"
  ],
  "high_success_patterns": [
    {
      "pattern": "SSID+数字",
      "estimated_success": "45%",
      "description": "最常见的密码设置习惯"
    },
    {
      "pattern": "纯8位数字",
      "estimated_success": "25%",
      "description": "简单易记的数字组合"
    }
  ],
  "cracking_tips": [
    "先尝试SSID去掉特殊字符后加123",
    "不要跳过厂商的默认初始密码",
    "如果SSID含日期，优先尝试相关日期组合"
  ],
  "time_estimate": {
    "quick_check": "5-10分钟",
    "full_scan": "30-60分钟"
  }
}"""
            }
        }
        
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self._config.get(key, default)
        
    def set(self, key: str, value: Any):
        """设置配置项"""
        self._config[key] = value
        
    def save(self):
        """保存配置（支持加密）"""
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        
        if self.encrypt:
            encrypted = self.crypto.encrypt(self._config)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                f.write(encrypted)
        else:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=4, ensure_ascii=False)
            
    def get_all(self) -> Dict:
        """获取所有配置"""
        return self._config.copy()
    
    def set_encrypt_enabled(self, enabled: bool):
        """设置是否启用加密"""
        self.encrypt = enabled
        self._config['encrypt_enabled'] = enabled
        self.save()
