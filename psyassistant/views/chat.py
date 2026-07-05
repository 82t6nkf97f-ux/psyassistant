"""
心测助手 - 聊天页面
主要交互入口，支持流式输出和意图分流
"""
import streamlit as st
from services.chat_service import ChatService
from models.deepseek_client import DeepSeekClient
from config import ASSISTANT_NAME, CRISIS_RESPONSE, QUICK_COMMANDS


def render_chat_page():
    """渲染聊天页面"""
    st.header("💬 和心测助手聊聊")
    st.caption("在这里倾诉你的想法，我会认真听～")

    # 初始化对话服务
    if "chat_service" not in st.session_state:
        st.session_state.chat_service = ChatService()

    chat_service = st.session_state.chat_service
    session_id = st.session_state.session_id

    # ── 快捷指令按钮 ──
    cols = st.columns(len(QUICK_COMMANDS))
    for i, (cmd, desc) in enumerate(QUICK_COMMANDS.items()):
        if cols[i].button(desc, key=f"quick_{cmd}"):
            st.session_state.pending_input = cmd

    st.divider()

    # ── 显示历史消息 ──
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {"role": "assistant", "content": _welcome_message()}
        ]

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"], avatar=_get_avatar(msg["role"])):
            st.markdown(msg["content"])

    # ── 用户输入 ──
    # 处理快捷指令产生的待发送消息
    pending = st.session_state.pop("pending_input", None)
    user_input = pending or st.chat_input("说点什么吧… 💬")

    if user_input:
        # 添加用户消息到界面
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(user_input)

        # 调用对话服务
        client = DeepSeekClient()

        if client.is_configured:
            # API 已配置：使用流式输出
            response, intent = chat_service.process_message(session_id, user_input)

            if response is not None:
                # 预设回复（危机/转人工/帮助等）
                with st.chat_message("assistant", avatar="🌱"):
                    st.markdown(response)
                st.session_state.chat_messages.append({"role": "assistant", "content": response})
            else:
                # 流式输出
                with st.chat_message("assistant", avatar="🌱"):
                    full_response = st.write_stream(
                        chat_service.stream_response(session_id, user_input)
                    )
                st.session_state.chat_messages.append({"role": "assistant", "content": full_response})
        else:
            # API 未配置：降级处理
            response = chat_service.get_sync_response(session_id, user_input)
            with st.chat_message("assistant", avatar="🌱"):
                st.markdown(response)
            st.session_state.chat_messages.append({"role": "assistant", "content": response})

        st.rerun()


def _welcome_message() -> str:
    """欢迎语"""
    return (
        "你好呀～我是心测助手 🌱\n\n"
        "无论你是想聊聊最近的心情，还是想做个心理小测评，"
        "我都在这里陪你 💬\n\n"
        "你可以直接和我说话，也可以用快捷指令：\n"
        "• **#测评** — 做个心理测评\n"
        "• **#报告** — 查看测评报告\n"
        "• **#帮助** — 了解我的功能\n"
        "• **#转人工** — 找专业老师聊聊"
    )


def _get_avatar(role: str) -> str:
    """获取消息头像"""
    return "🌱" if role == "assistant" else "🧑"
