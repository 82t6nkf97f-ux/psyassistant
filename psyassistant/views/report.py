"""
心测助手 - 报告页面
展示测评记录、综合报告和对话分析报告
"""
import streamlit as st
from services.report_service import ReportService
from database import get_assessments
from services.assessment_service import ALL_SCALES


def render_report_page():
    """渲染报告查看页"""
    st.header("📊 我的报告")
    st.caption("查看你的测评记录、状态概览和对话分析～")

    session_id = st.session_state.session_id
    records = get_assessments(session_id)

    # ── 三个 Tab ──
    tab1, tab2, tab3 = st.tabs(["📊 综合报告", "📋 逐条记录", "💬 对话分析"])

    with tab1:
        if not records:
            st.info(
                "📋 你还没有做过测评哦～\n\n"
                "去「心理测评」页面选一个量表试试吧 💬"
            )
        else:
            report = ReportService.generate_report(session_id)
            st.markdown(report)

            # 导出按钮
            st.download_button(
                label="📥 导出报告（Markdown）",
                data=report,
                file_name="心理状态报告.md",
                mime="text/markdown",
            )

    with tab2:
        if not records:
            st.info(
                "📋 你还没有做过测评哦～\n\n"
                "去「心理测评」页面选一个量表试试吧 💬"
            )
        else:
            for record in records:
                scale = ALL_SCALES.get(record["scale_id"], {})
                scale_name = scale.get("name", record["scale_id"])

                with st.container(border=True):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown(f"**{scale_name}**")
                    with col2:
                        st.markdown(f"得分：**{record['total_score']}** / {scale.get('total_score_max', '?')}")
                    with col3:
                        st.markdown(f"状态：{record['result_level']}")

                    st.caption(f"测评时间：{record['created_at'][:16].replace('T', ' ')}")

                    # 查看详情
                    if st.button("查看完整报告", key=f"detail_{record['id']}"):
                        detail = ReportService.generate_single_report(session_id, record["id"])
                        st.markdown(detail)

    with tab3:
        _render_chat_analysis_tab(session_id)


def _render_chat_analysis_tab(session_id: str):
    """渲染对话分析 tab"""
    st.markdown("### 💬 对话分析报告")
    st.caption(
        "基于你的聊天记录，AI 会生成一份专业的心理状态总结报告。\n"
        "报告可供心理咨询师参考，包含情绪观察、认知模式分析等内容。"
    )

    # 初始化状态
    if "chat_report_generated" not in st.session_state:
        st.session_state.chat_report_generated = False
    if "chat_report_content" not in st.session_state:
        st.session_state.chat_report_content = None

    # 生成报告按钮
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("🔍 生成对话分析报告", type="primary", key="gen_chat_report"):
            with st.spinner("正在分析对话记录，请稍候..."):
                report = ReportService.generate_chat_report(session_id)
                st.session_state.chat_report_content = report
                st.session_state.chat_report_generated = True
            st.rerun()

    # 显示报告
    if st.session_state.chat_report_generated and st.session_state.chat_report_content:
        st.divider()
        st.markdown(st.session_state.chat_report_content)

        # 导出按钮
        st.download_button(
            label="📥 导出对话分析报告（Markdown）",
            data=st.session_state.chat_report_content,
            file_name="对话心理分析报告.md",
            mime="text/markdown",
            key="download_chat_report",
        )

        # 重新生成按钮
        if st.button("🔄 重新生成报告", key="regen_chat_report"):
            st.session_state.chat_report_generated = False
            st.session_state.chat_report_content = None
            st.rerun()
    else:
        st.info(
            "💡 **提示**：点击上方按钮生成对话分析报告。\n\n"
            "报告会包含以下内容：\n"
            "- 📝 主诉问题提取\n"
            "- 🎭 情绪模式观察\n"
            "- 🧠 认知模式分析\n"
            "- 🏃 行为变化观察\n"
            "- ⚠️ 风险评估\n"
            "- 📋 测评结果汇总\n"
            "- 💡 建议与资源推荐"
        )
