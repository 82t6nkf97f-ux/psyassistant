"""
心测助手 - DeepSeek API 客户端
封装与大模型的对话调用，支持流式输出
"""
import json
import requests
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, ASSISTANT_PERSONA


class DeepSeekClient:
    """DeepSeek API 对话客户端"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or DEEPSEEK_API_KEY
        self.base_url = DEEPSEEK_BASE_URL
        self.model = DEEPSEEK_MODEL

    @property
    def is_configured(self) -> bool:
        """检查 API Key 是否已配置"""
        return bool(self.api_key)

    def chat(self, messages: list, system_prompt: str = None, max_tokens: int = 500) -> str:
        """
        非流式调用，返回完整回复文本
        messages: [{"role": "user"/"assistant", "content": "..."}]
        max_tokens: 最大输出 token 数，默认500，报告生成等场景可设置更大
        """
        if not self.is_configured:
            return "⚙️ 助手尚未配置 API Key，请联系管理员在 config.py 或环境变量中设置 DEEPSEEK_API_KEY。"

        full_messages = self._build_messages(messages, system_prompt)
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": full_messages,
            "temperature": 0.7,
            "max_tokens": max_tokens,
            "stream": False,
        }

        try:
            resp = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60 if max_tokens > 500 else 30,
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]
        except requests.exceptions.Timeout:
            return "😔 请求超时了，请稍后再试。"
        except requests.exceptions.RequestException as e:
            return f"😔 网络请求出错：{str(e)[:100]}"
        except (KeyError, IndexError):
            return "😔 模型返回格式异常，请稍后再试。"

    def chat_stream(self, messages: list, system_prompt: str = None, max_tokens: int = 500):
        """
        流式调用，生成器逐步 yield 文本片段
        max_tokens: 最大输出 token 数
        """
        if not self.is_configured:
            yield "⚙️ 助手尚未配置 API Key，请联系管理员在 config.py 或环境变量中设置 DEEPSEEK_API_KEY。"
            return

        full_messages = self._build_messages(messages, system_prompt)
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": full_messages,
            "temperature": 0.7,
            "max_tokens": max_tokens,
            "stream": True,
        }

        try:
            resp = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60,
                stream=True,
            )
            resp.raise_for_status()

            for line in resp.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data:"):
                    continue
                line_data = line[len("data:"):].strip()
                if line_data == "[DONE]":
                    break
                try:
                    chunk = json.loads(line_data)
                    delta = chunk["choices"][0].get("delta", {})
                    content = delta.get("content", "")
                    if content:
                        yield content
                except (json.JSONDecodeError, KeyError, IndexError):
                    continue

        except requests.exceptions.Timeout:
            yield "\n😔 请求超时了，请稍后再试。"
        except requests.exceptions.RequestException as e:
            yield f"\n😔 网络请求出错：{str(e)[:100]}"

    def _build_messages(self, messages: list, system_prompt: str = None) -> list:
        """构建发送给 API 的消息列表，加入系统人设"""
        full = [{"role": "system", "content": system_prompt or ASSISTANT_PERSONA}]
        for msg in messages:
            full.append({"role": msg["role"], "content": msg["content"]})
        return full
