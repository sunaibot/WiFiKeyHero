# -*- coding: UTF-8 -*-
"""
AI密码推荐模块 - 基于大模型的智能密码推荐
"""
import json
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from .ai_client import get_ai_client, AIResponse
from .config import ConfigManager


@dataclass
class WiFiInfo:
    """WiFi信息"""
    ssid: str
    bssid: str = ""
    signal_strength: int = 0
    security_type: str = ""
    channel: int = 0
    frequency: str = ""
    vendor: str = ""


@dataclass
class PasswordRecommendation:
    """密码推荐"""
    password: str
    reason: str
    confidence: float
    category: str = "general"


class AIPasswordRecommender:
    """AI密码推荐器"""

    def __init__(self):
        self.ai_client = get_ai_client()
        self.config_manager = ConfigManager()

    def recommend_passwords(self, wifi_info, count=20, callback=None):
        """
        推荐密码
        :param wifi_info: WiFi信息
        :param count: 推荐数量
        :param callback: 异步回调
        :return: 密码推荐列表
        """
        if not self.ai_client.is_configured():
            if callback:
                callback([])
            return []

        prompt = self._build_recommendation_prompt(wifi_info, count)

        messages = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": prompt}
        ]

        if callback:
            def on_response(response):
                if response.success:
                    passwords = self._parse_recommendations(response.content)
                    callback(passwords)
                else:
                    callback([])

            self.ai_client.chat(messages, callback=on_response)
            return []
        else:
            response = self.ai_client.chat(messages)
            if response.success:
                return self._parse_recommendations(response.content)
            return []

    def analyze_password_patterns(self, success_passwords, callback=None):
        """
        分析密码模式
        :param success_passwords: 成功的密码列表
        :param callback: 异步回调
        :return: 分析结果
        """
        if not self.ai_client.is_configured():
            if callback:
                callback({})
            return {}

        prompt = self._build_analysis_prompt(success_passwords)

        messages = [
            {"role": "system", "content": self._get_analysis_system_prompt()},
            {"role": "user", "content": prompt}
        ]

        if callback:
            def on_response(response):
                if response.success:
                    result = self._parse_analysis(response.content)
                    callback(result)
                else:
                    callback({})

            self.ai_client.chat(messages, callback=on_response)
            return {}
        else:
            response = self.ai_client.chat(messages)
            if response.success:
                return self._parse_analysis(response.content)
            return {}

    def generate_cracking_strategy(self, wifi_info, callback=None):
        """
        生成破解策略
        :param wifi_info: WiFi信息
        :param callback: 异步回调
        :return: 破解策略
        """
        if not self.ai_client.is_configured():
            if callback:
                callback({})
            return {}

        prompt = self._build_strategy_prompt(wifi_info)

        messages = [
            {"role": "system", "content": self._get_strategy_system_prompt()},
            {"role": "user", "content": prompt}
        ]

        if callback:
            def on_response(response):
                if response.success:
                    result = self._parse_strategy(response.content)
                    callback(result)
                else:
                    callback({})

            self.ai_client.chat(messages, callback=on_response)
            return {}
        else:
            response = self.ai_client.chat(messages)
            if response.success:
                return self._parse_strategy(response.content)
            return {}

    def _get_system_prompt(self):
        """获取密码推荐系统提示词"""
        prompts = self.config_manager.get('ai_system_prompts', {})
        return prompts.get('password_recommendation', self._get_default_recommendation_prompt())
    
    def _get_analysis_system_prompt(self):
        """获取密码分析系统提示词"""
        prompts = self.config_manager.get('ai_system_prompts', {})
        return prompts.get('password_analysis', self._get_default_analysis_prompt())
    
    def _get_strategy_system_prompt(self):
        """获取破解策略系统提示词"""
        prompts = self.config_manager.get('ai_system_prompts', {})
        return prompts.get('cracking_strategy', self._get_default_strategy_prompt())
    
    def set_system_prompt(self, prompt_type: str, content: str):
        """
        设置系统提示词
        
        :param prompt_type: 提示词类型 ('password_recommendation', 'password_analysis', 'cracking_strategy')
        :param content: 提示词内容
        """
        prompts = self.config_manager.get('ai_system_prompts', {})
        prompts[prompt_type] = content
        self.config_manager.set('ai_system_prompts', prompts)
        self.config_manager.save()
    
    def get_system_prompt(self, prompt_type: str) -> str:
        """
        获取系统提示词
        
        :param prompt_type: 提示词类型
        :return: 提示词内容
        """
        if prompt_type == 'password_recommendation':
            return self._get_system_prompt()
        elif prompt_type == 'password_analysis':
            return self._get_analysis_system_prompt()
        elif prompt_type == 'cracking_strategy':
            return self._get_strategy_system_prompt()
        return ''
    
    def reset_system_prompt(self, prompt_type: str):
        """
        重置系统提示词为默认值
        
        :param prompt_type: 提示词类型
        """
        if prompt_type == 'password_recommendation':
            default = self._get_default_recommendation_prompt()
        elif prompt_type == 'password_analysis':
            default = self._get_default_analysis_prompt()
        elif prompt_type == 'cracking_strategy':
            default = self._get_default_strategy_prompt()
        else:
            return
        
        prompts = self.config_manager.get('ai_system_prompts', {})
        prompts[prompt_type] = default
        self.config_manager.set('ai_system_prompts', prompts)
        self.config_manager.save()
    
    def _get_default_recommendation_prompt(self):
        """获取默认的密码推荐系统提示词"""
        return """你是一位专业的WiFi密码分析与推荐专家，拥有丰富的网络安全和密码学知识。

你的核心职责是根据WiFi的SSID、厂商等信息，基于常见密码模式和社会工程学原理，智能推荐高可能性的WiFi密码。

请严格遵循以下工作规范：
1. 输出格式要求：必须返回纯JSON格式数据，不得包含任何其他文本说明、Markdown标记或额外注释
2. 推荐原则：
   - 优先推荐基于SSID变体的密码（如SSID前后添加数字、特殊字符等）
   - 考虑常见默认密码模式（如厂商名+数字、admin系列等）
   - 包含日期相关组合（如生日、年份等）
   - 推荐常见的数字序列和键盘模式
   - 考虑本地文化特色的密码组合
3. 评估标准：
   - 每个密码必须给出合理的推荐理由
   - 置信度评分范围为0-1的浮点数，精确到小数点后两位
   - 置信度越高表示该密码被使用的可能性越大
4. 分类标准：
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
}"""
    
    def _get_default_analysis_prompt(self):
        """获取默认的密码分析系统提示词"""
        return """你是一位资深的密码分析专家，专注于密码模式识别和密码学统计分析。

你的核心职责是分析成功破解的WiFi密码，提取它们的共同特征、模式和规律，为后续的密码破解策略提供数据支持。

请严格遵循以下分析框架：
1. 输出格式要求：必须返回纯JSON格式数据，不得包含任何其他文本说明
2. 分析维度：
   - 密码长度分布：统计不同长度密码的占比
   - 字符类型分析：纯数字、纯字母、数字+字母、含特殊字符等
   - 常见前缀/后缀：识别高频出现的开头和结尾
   - 命名模式：品牌名、人名、地名等
   - 数字组合：生日、年份、手机号段、幸运数字等
   - 键盘模式：qwerty序列、相邻键位等
   - 社会工程学特征：与SSID的关联、本地特色等
3. 输出要求：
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
}"""
    
    def _get_default_strategy_prompt(self):
        """获取默认的破解策略系统提示词"""
        return """你是一位专业的网络安全专家，擅长制定高效的WiFi密码破解策略。

你的核心职责是根据目标WiFi的特征信息，制定科学、高效的密码破解策略，最大化破解成功率，同时最小化时间成本。

请严格遵循以下策略制定框架：
1. 输出格式要求：必须返回纯JSON格式数据
2. 策略内容：
   - 推荐的密码尝试顺序（从高可能性到低可能性）
   - 应该优先尝试的密码类型清单
   - 预计成功率最高的密码模式分析
   - 具体的破解建议和注意事项
   - 时间预估和资源分配建议
3. 制定原则：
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

    def _build_recommendation_prompt(self, wifi_info, count):
        """构建推荐提示词"""
        prompt = f"""请为以下WiFi推荐{count}个可能的密码：

WiFi信息：
- SSID: {wifi_info.ssid}
- 信号强度: {wifi_info.signal_strength}
- 安全类型: {wifi_info.security_type}"""

        if wifi_info.vendor:
            prompt += f"\n- 厂商: {wifi_info.vendor}"

        if wifi_info.channel:
            prompt += f"\n- 信道: {wifi_info.channel}"

        prompt += "\n\n请返回JSON格式的推荐结果。"
        return prompt

    def _build_analysis_prompt(self, passwords):
        """构建分析提示词"""
        prompt = f"""请分析以下成功的WiFi密码，找出它们的共同特征和规律：

密码列表：
{chr(10).join(f'- {pwd}' for pwd in passwords[:50])}

请分析：
1. 密码长度分布
2. 常见字符组合
3. 命名模式
4. 其他规律

请以JSON格式返回分析结果。"""
        return prompt

    def _build_strategy_prompt(self, wifi_info):
        """构建策略提示词"""
        prompt = f"""请为以下WiFi制定破解策略：

WiFi信息：
- SSID: {wifi_info.ssid}
- 安全类型: {wifi_info.security_type}"""

        if wifi_info.vendor:
            prompt += f"\n- 厂商: {wifi_info.vendor}"

        prompt += """

请提供：
1. 推荐的密码尝试顺序
2. 应该优先尝试的密码类型
3. 预计成功率最高的密码模式
4. 破解建议

请以JSON格式返回。"""
        return prompt

    def _parse_recommendations(self, content):
        """解析推荐结果"""
        try:
            # 提取JSON
            json_match = re.search(r'\{[\s\S]*\}', content)
            if not json_match:
                return []

            data = json.loads(json_match.group())
            recommendations = []

            for item in data.get("recommendations", []):
                rec = PasswordRecommendation(
                    password=item.get("password", ""),
                    reason=item.get("reason", ""),
                    confidence=float(item.get("confidence", 0.5)),
                    category=item.get("category", "general")
                )
                recommendations.append(rec)

            # 按置信度排序
            recommendations.sort(key=lambda x: x.confidence, reverse=True)
            return recommendations

        except Exception as e:
            print(f"解析推荐结果失败: {e}")
            return []

    def _parse_analysis(self, content):
        """解析分析结果"""
        try:
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                return json.loads(json_match.group())
            return {"raw_analysis": content}
        except Exception as e:
            print(f"解析分析结果失败: {e}")
            return {"raw_analysis": content}

    def _parse_strategy(self, content):
        """解析策略结果"""
        try:
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                return json.loads(json_match.group())
            return {"raw_strategy": content}
        except Exception as e:
            print(f"解析策略结果失败: {e}")
            return {"raw_strategy": content}


# 单例
_password_recommender = None


def get_password_recommender():
    """获取密码推荐器单例"""
    global _password_recommender
    if _password_recommender is None:
        _password_recommender = AIPasswordRecommender()
    return _password_recommender
