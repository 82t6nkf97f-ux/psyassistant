"""
心测助手 - 心理科普页面
通过对话方式学习心理健康知识，支持流式输出
"""
import streamlit as st
from models.deepseek_client import DeepSeekClient
from database import save_message, get_session_messages
from config import EDUCATION_PERSONA, QUICK_COMMANDS


def render_education_page():
    """渲染心理科普页面"""
    st.header("📖 心理科普")
    st.caption("在这里学习心理健康知识，了解各种心理学概念和理论～")

    # 初始化教育频道对话列表
    if "education_messages" not in st.session_state:
        st.session_state.education_messages = [
            {"role": "assistant", "content": _education_welcome_message()}
        ]

    session_id = st.session_state.session_id
    client = DeepSeekClient()

    # ── 快捷话题按钮 ──
    st.markdown("**💡 试试问我：**")
    topic_cols = st.columns(4)
    topics = [
        ("什么是抑郁症？", "💬"),
        ("什么是TA自我状态？", "🧠"),
        ("什么是格式塔疗法？", "✨"),
        ("如何应对焦虑？", "🌱"),
    ]
    for i, (topic, emoji) in enumerate(topics):
        if topic_cols[i].button(f"{emoji} {topic}", key=f"edu_topic_{i}", use_container_width=True):
            st.session_state.edu_pending_input = topic

    st.divider()

    # ── 显示历史消息 ──
    for msg in st.session_state.education_messages:
        with st.chat_message(msg["role"], avatar=_get_edu_avatar(msg["role"])):
            st.markdown(msg["content"])

    # ── 用户输入 ──
    pending = st.session_state.pop("edu_pending_input", None)
    # 处理从侧边栏快捷指令跳转过来的输入
    if not pending and st.session_state.get("pending_input"):
        pending_cmd = st.session_state.pop("pending_input")
        if pending_cmd == "#科普":
            pending = "我想了解一些心理健康的基础知识，有什么推荐的方向吗？"
        else:
            pending = pending_cmd  # 其他指令也转发过来

    user_input = pending or st.chat_input("问我任何心理学问题吧… 📖")

    if user_input:
        # 添加用户消息到界面
        st.session_state.education_messages.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(user_input)

        # 保存用户消息到数据库（channel="education"）
        save_message(session_id, "user", user_input, "education", channel="education")

        if client.is_configured:
            # API 已配置：流式输出
            # 构建教育频道的历史上下文
            history = get_session_messages(session_id, limit=20, channel="education")
            messages = [{"role": m["role"], "content": m["content"]} for m in history]

            with st.chat_message("assistant", avatar="📖"):
                full_response = st.write_stream(
                    client.chat_stream(messages, EDUCATION_PERSONA, max_tokens=800)
                )

            st.session_state.education_messages.append({"role": "assistant", "content": full_response})
            # 保存助手回复到数据库
            save_message(session_id, "assistant", full_response, "education", channel="education")
        else:
            # API 未配置：降级处理
            response = _fallback_response(user_input)
            with st.chat_message("assistant", avatar="📖"):
                st.markdown(response)
            st.session_state.education_messages.append({"role": "assistant", "content": response})
            save_message(session_id, "assistant", response, "education", channel="education")

        st.rerun()


def _education_welcome_message() -> str:
    """科普页面欢迎语"""
    return (
        "你好！欢迎来到心理科普 📖\n\n"
        "我是你的心理学知识小助手，可以和你聊聊：\n\n"
        "🧠 **变态心理学** — 各种心理障碍的症状与成因\n"
        "🤝 **TA理论** — 人际沟通分析的有趣概念\n"
        "✨ **格式塔疗法** — 此时此地的觉察艺术\n"
        "👨‍👩‍👧 **家庭治疗** — 家庭系统的奥秘\n"
        "🌱 **心理卫生** — 压力管理、情绪调节等实用技巧\n\n"
        "你可以直接输入你的问题，或者点击上方的话题按钮开始探索！💡"
    )


def _fallback_response(user_input: str) -> str:
    """API 未配置时的降级回复"""
    return (
        "📖 我听到你的问题了！不过目前 API 还没有配置，我暂时无法给出详细的回答。\n\n"
        "等管理员配好 DeepSeek API Key 后，我就能为你详细讲解各种心理学知识了～\n\n"
        "💡 你可以先浏览一下左侧的快捷话题，稍后再来探索！"
    )


def _get_edu_avatar(role: str) -> str:
    """获取科普频道消息头像"""
    return "📖" if role == "assistant" else "🧑"
