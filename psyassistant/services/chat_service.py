"""
心测助手 - 对话服务
整合意图识别、大模型调用、消息存储的完整对话流程
"""
from models.deepseek_client import DeepSeekClient
from models.intent_classifier import classify_intent, get_intent_response
from utils.crisis_detector import detect_crisis
from database import save_message, get_session_messages
from config import CRISIS_RESPONSE, ASSISTANT_PERSONA


class ChatService:
    """对话服务：编排意图识别 → 分流 → 模型调用 → 存储"""

    def __init__(self):
        self.client = DeepSeekClient()

    def process_message(self, session_id: str, user_input: str):
        """
        处理一条用户消息，返回助手回复

        流程：
        1. 保存用户消息
        2. 意图识别
        3. 根据意图分流处理
        4. 保存助手回复
        5. 返回 (回复文本, 意图类型)
        """
        # 1. 保存用户消息
        intent = classify_intent(user_input)
        save_message(session_id, "user", user_input, intent)

        # 2. 分流处理
        if intent == "crisis":
            # 危机信号：直接输出转介话术，不调用大模型
            response = CRISIS_RESPONSE
            save_message(session_id, "assistant", response, intent)
            return response, intent

        if intent in ("transfer", "report", "help", "education"):
            # 预设引导语
            response = get_intent_response(intent)
            save_message(session_id, "assistant", response, intent)
            return response, intent

        if intent == "assessment":
            # 测评引导（由前端页面处理具体流程，这里给引导语）
            response = get_intent_response(intent)
            save_message(session_id, "assistant", response, intent)
            return response, intent

        # 3. 倾诉聊天 → 调用大模型（流式）
        # 这里返回 None 表示需要流式处理，由前端自行调用 stream 方法
        return None, intent

    def stream_response(self, session_id: str, user_input: str):
        """
        流式生成助手回复（用于聊天场景）
        生成器，逐片段 yield 文本
        """
        history = get_session_messages(session_id, limit=20)
        messages = [{"role": m["role"], "content": m["content"]} for m in history]

        # 构建上下文：加入当前用户输入
        full_response = ""
        for chunk in self.client.chat_stream(messages, ASSISTANT_PERSONA):
            full_response += chunk
            yield chunk

        # 流结束后保存完整回复
        if full_response:
            save_message(session_id, "assistant", full_response, "chat")

    def get_sync_response(self, session_id: str, user_input: str) -> str:
        """
        非流式获取回复（用于 API 未配置时的降级方案）
        """
        intent = classify_intent(user_input)
        save_message(session_id, "user", user_input, intent)

        if intent == "crisis":
            response = CRISIS_RESPONSE
        else:
            response = get_intent_response(intent) or (
                "💬 我听到你了。虽然现在 API 还没有配置，但我一直在这里。"
                "\n等管理员配好 DeepSeek API Key 后，我就能更好地陪你聊天了～🌱"
            )

        save_message(session_id, "assistant", response, intent)
        return response
