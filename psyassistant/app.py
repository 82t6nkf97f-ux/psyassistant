"""
心测助手 —— 校园心理健康辅助助手
========================================
主入口文件，基于 Streamlit 构建 Web 界面

启动方式：
    streamlit run app.py

部署时请确保已配置 DeepSeek API Key（环境变量或 .env 文件）
"""
import sys
import os

# 确保项目根目录在 sys.path 中（支持 streamlit run 和直接 python 运行）
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
from database import init_db, create_session
from views.chat import render_chat_page
from views.assessment import render_assessment_page
from views.report import render_report_page
from views.education import render_education_page
from config import ASSISTANT_NAME, HOTLINES, QUICK_COMMANDS


# ─────────────────────────────────────────────
# 页面配置（必须是第一个 Streamlit 命令）
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="心测助手",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# 自定义样式
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* 整体色调偏暖 */
    .stApp {
        background-color: #fafaf5;
    }
    /* 侧边栏 */
    [data-testid="stSidebar"] {
        background-color: #f0f5e9;
    }
    /* 聊天输入框 */
    .stChatInput textarea {
        border-radius: 12px;
    }
    /* 指标卡片 */
    [data-testid="stMetricValue"] {
        font-size: 28px;
        color: #4a7c59;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# 初始化（首次加载）
# ─────────────────────────────────────────────
def initialize():
    """初始化数据库和会话"""
    init_db()

    if "session_id" not in st.session_state:
        st.session_state.session_id = create_session()

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []


initialize()


# ─────────────────────────────────────────────
# 侧边栏
# ─────────────────────────────────────────────
def render_sidebar():
    """渲染左侧边栏：功能导航 + 快捷指令 + 热线信息"""
    with st.sidebar:
        # Logo / 标题
        st.markdown("# 🌱 心测助手")
        st.caption("校园心理健康辅助助手")

        st.divider()

        # 功能导航
        st.markdown("### 📌 功能导航")
        nav = st.radio(
            "导航",
            options=["💬 聊天倾诉", "📋 心理测评", "📊 我的报告", "📖 心理科普"],
            label_visibility="collapsed",
        )

        # 映射导航选项到页面标识
        page_map = {
            "💬 聊天倾诉": "chat",
            "📋 心理测评": "assessment",
            "📊 我的报告": "report",
            "📖 心理科普": "education",
        }
        st.session_state.current_page = page_map.get(nav, "chat")

        st.divider()

        # 快捷指令
        st.markdown("### ⚡ 快捷指令")
        for cmd, desc in QUICK_COMMANDS.items():
            if st.button(f"{cmd} {desc}", key=f"sidebar_{cmd}", use_container_width=True):
                # #科普 指令导航到科普页面，其他指令导航到聊天页面
                target_page = "education" if cmd == "#科普" else "chat"
                if st.session_state.current_page != target_page:
                    st.session_state.current_page = target_page
                    st.rerun()
                else:
                    st.session_state.pending_input = cmd
                    st.rerun()

        st.divider()

        # 心理援助热线
        st.markdown("### 📞 心理援助热线")
        for name, number in HOTLINES.items():
            st.markdown(f"- **{name}**：{number}")

        st.divider()

        # 会话信息
        st.caption(f"会话ID：{st.session_state.session_id[:8]}...")
        if st.button("🔄 开始新会话"):
            # 重置所有状态
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

        # 免责声明
        st.divider()
        st.caption(
            "⚠️ 本工具仅供心理健康自助参考，不构成医学诊断。"
            "如有严重困扰，请及时寻求专业心理咨询师的帮助。"
        )


render_sidebar()


# ─────────────────────────────────────────────
# 欢迎页（首次访问时展示）
# ─────────────────────────────────────────────
def render_welcome():
    """渲染欢迎页面"""
    st.markdown(
        """
        <div style="text-align:center; padding: 2rem 0;">
            <h1>🌱 欢迎来到心测助手</h1>
            <p style="font-size: 1.2rem; color: #666;">
                你的校园心理健康小帮手
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div style="text-align:center; padding: 1rem; background: #f0f5e9; border-radius: 12px;">
                <h2>💬</h2>
                <h3>聊天倾诉</h3>
                <p>有什么烦心事，随时来找我聊聊。我会认真听你说的每一句话～</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div style="text-align:center; padding: 1rem; background: #f0f5e9; border-radius: 12px;">
                <h2>📋</h2>
                <h3>心理测评</h3>
                <p>通过专业量表了解自己的焦虑、抑郁和压力水平。</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
            <div style="text-align:center; padding: 1rem; background: #f0f5e9; border-radius: 12px;">
                <h2>📊</h2>
                <h3>状态报告</h3>
                <p>查看测评结果和温馨建议，了解自己的心理状态变化。</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div style="text-align:center; padding: 1rem; background: #e9f0f5; border-radius: 12px; margin: 0.5rem 0;">
            <h2>📖</h2>
            <h3>心理科普</h3>
            <p>探索心理健康知识：变态心理学、TA理论、格式塔疗法、家庭治疗……</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        """
        ### 🌟 使用小贴士

        - **直接和我说话** — 在聊天页输入任何想说的话
        - **学习心理知识** — 在「心理科普」页面探索专业知识
        - **使用快捷指令** — 在左侧边栏点击 **#测评** **#报告** **#科普** **#帮助** **#转人工**
        - **保护隐私** — 我们不会存储你的真实姓名等身份信息
        - **寻求帮助** — 如果遇到紧急情况，请立即联系学校心理咨询中心或拨打 **400-161-9995**

        👈 点击左侧边栏开始使用吧～
        """
    )


# ─────────────────────────────────────────────
# 路由：根据当前页面渲染对应内容
# ─────────────────────────────────────────────
def main():
    """主路由"""
    page = st.session_state.get("current_page", "welcome")

    if page == "chat":
        render_chat_page()
    elif page == "assessment":
        render_assessment_page()
    elif page == "report":
        render_report_page()
    elif page == "education":
        render_education_page()
    else:
        render_welcome()


main()
