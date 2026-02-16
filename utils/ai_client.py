# -*- coding: UTF-8 -*-
"""
AI客户端模块 - 支持大模型API调用
"""
import json
import time
import threading
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum

import requests


class AIServiceType(Enum):
    """AI服务类型"""
    DEEPSEEK = "deepseek"
    OPENAI = "openai"
    QWEN = "qwen"


@dataclass
class AIConfig:
    """AI配置"""
    api_key: str
    service_type: AIServiceType = AIServiceType.DEEPSEEK
    base_url: str = ""
    model: str = ""
    max_tokens: int = 2048
    temperature: float = 0.7
    timeout: int = 30


@dataclass
class AIResponse:
    """AI响应"""
    success: bool
    content: str = ""
    error: str = ""
    tokens_used: int = 0
    response_time: float = 0.0


class AIClient:
    """AI客户端"""

    # 默认模型配置
    DEFAULT_MODELS = {
        AIServiceType.DEEPSEEK: {
            "base_url": "https://api.deepseek.com/v1",
            "model": "deepseek-chat"
        },
        AIServiceType.OPENAI: {
            "base_url": "https://api.openai.com/v1",
            "model": "gpt-3.5-turbo"
        },
        AIServiceType.QWEN: {
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "model": "qwen-turbo"
        }
    }

    def __init__(self, config=None):
        self.config = config
        self._session = requests.Session()
        self._lock = threading.Lock()

    def set_config(self, config):
        """设置配置"""
        with self._lock:
            self.config = config

    def get_config(self):
        """获取配置"""
        return self.config

    def is_configured(self):
        """检查是否已配置"""
        return self.config is not None and bool(self.config.api_key)

    def chat(self, messages, callback=None, **kwargs):
        """
        聊天对话
        :param messages: 消息列表，格式：[{"role": "user", "content": "..."}, ...]
        :param callback: 异步回调函数
        :param kwargs: 额外参数
        :return: AI响应
        """
        if callback:
            thread = threading.Thread(target=self._chat_sync, args=(messages, callback, kwargs))
            thread.daemon = True
            thread.start()
            return AIResponse(success=True, content="请求已发送")

        return self._chat_sync(messages, None, kwargs)

    def _chat_sync(self, messages, callback, kwargs):
        """同步聊天"""
        start_time = time.time()

        try:
            if not self.config or not self.config.api_key:
                raise ValueError("未配置AI服务，请先设置API密钥")

            # 获取默认配置
            default_config = self.DEFAULT_MODELS.get(self.config.service_type, {})
            base_url = self.config.base_url or default_config.get("base_url", "")
            model = self.config.model or default_config.get("model", "")

            if not base_url:
                raise ValueError(f"不支持的服务类型: {self.config.service_type}")

            headers = {
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": model,
                "messages": messages,
                "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
                "temperature": kwargs.get("temperature", self.config.temperature)
            }

            response = self._session.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=self.config.timeout
            )

            response.raise_for_status()
            result = response.json()

            content = result["choices"][0]["message"]["content"]
            tokens_used = result.get("usage", {}).get("total_tokens", 0)
            response_time = time.time() - start_time

            ai_response = AIResponse(
                success=True,
                content=content,
                tokens_used=tokens_used,
                response_time=response_time
            )

            if callback:
                callback(ai_response)

            return ai_response

        except requests.exceptions.RequestException as e:
            error_msg = f"网络请求失败: {str(e)}"
            ai_response = AIResponse(success=False, error=error_msg)
            if callback:
                callback(ai_response)
            return ai_response
        except Exception as e:
            error_msg = f"AI调用失败: {str(e)}"
            ai_response = AIResponse(success=False, error=error_msg)
            if callback:
                callback(ai_response)
            return ai_response


# 单例
_ai_client = None


def get_ai_client():
    """获取AI客户端单例"""
    global _ai_client
    if _ai_client is None:
        _ai_client = AIClient()
    return _ai_client


def set_ai_client_config(config):
    """设置AI客户端配置"""
    get_ai_client().set_config(config)
