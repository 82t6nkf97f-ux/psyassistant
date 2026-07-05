"""
心测助手 - 测评页面
量表选择 → 逐题作答 → 自动计分 → 结果展示
"""
import streamlit as st
from services.assessment_service import AssessmentService
from config import DISCLAIMER


def render_assessment_page():
    """渲染测评页面"""
    st.header("📋 心理测评")
    st.caption("选择一个量表，花几分钟了解一下自己的状态～")

    service = AssessmentService()
    session_id = st.session_state.session_id

    # ── 量表选择 ──
    if "current_scale" not in st.session_state:
        st.session_state.current_scale = None
    if "current_answers" not in st.session_state:
        st.session_state.current_answers = {}
    if "current_question_idx" not in st.session_state:
        st.session_state.current_question_idx = 0
    if "assessment_done" not in st.session_state:
        st.session_state.assessment_done = False

    scales = service.get_available_scales()

    if st.session_state.current_scale is None and not st.session_state.assessment_done:
        # 显示量表列表
        _render_scale_list(scales, service)

    elif st.session_state.assessment_done:
        # 显示测评结果
        _render_result()

    elif st.session_state.current_scale:
        # 答题中
        _render_questions()


def _render_scale_list(scales: list, service: AssessmentService):
    """渲染量表选择列表"""
    if not scales:
        st.info("暂无可用量表，请联系管理员配置。")
        return

    for s in scales:
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader(s["name"])
                st.caption(s["description"])
                if s["question_count"] == 0:
                    st.warning("⚠️ 该量表题目尚未配置，暂时无法使用。")

            with col2:
                ready = service.is_scale_ready(s["scale_id"])
                if ready:
                    if st.button("开始测评", key=f"start_{s['scale_id']}", type="primary"):
                        scale_data = service.get_scale(s["scale_id"])
                        st.session_state.current_scale = scale_data
                        st.session_state.current_answers = {}
                        st.session_state.current_question_idx = 0
                        st.rerun()
                else:
                    st.button("待配置", key=f"disabled_{s['scale_id']}", disabled=True)
            st.write("")


def _render_questions():
    """渲染逐题作答界面"""
    scale = st.session_state.current_scale
    questions = scale["questions"]
    idx = st.session_state.current_question_idx
    total = len(questions)

    # 进度条
    st.progress((idx) / total, text=f"第 {idx + 1} / {total} 题")

    q = questions[idx]
    st.markdown(f"### {q['text']}")

    # 选项
    options = q["options"]
    selected = st.radio(
        "请选择最符合你情况的选项：",
        options=[o["label"] for o in options],
        key=f"q_{q['id']}",
        index=None,
        label_visibility="collapsed",
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        if idx > 0:
            if st.button("← 上一题"):
                st.session_state.current_question_idx -= 1
                st.rerun()

    with col2:
        st.caption(f"{idx + 1} / {total}")

    with col3:
        if selected is not None:
            option_idx = next(i for i, o in enumerate(options) if o["label"] == selected)
            st.session_state.current_answers[str(q["id"])] = option_idx

            if idx < total - 1:
                if st.button("下一题 →", type="primary"):
                    st.session_state.current_question_idx += 1
                    st.rerun()
            else:
                if st.button("提交测评 📋", type="primary"):
                    _submit_assessment()

    st.divider()
    if st.button("放弃本次测评"):
        _reset_assessment()
        st.rerun()


def _submit_assessment():
    """提交测评并计算结果"""
    service = AssessmentService()
    scale = st.session_state.current_scale
    answers = st.session_state.current_answers
    session_id = st.session_state.session_id

    total_score, raw_score, level, advice, crisis_alert = service.calculate_score(scale["scale_id"], answers)

    if total_score is None:
        st.error("计分出错，请重试。")
        return

    # 保存到数据库
    service.save_result(session_id, scale["scale_id"], answers, total_score, raw_score, level)

    # 危机信号处理
    if crisis_alert:
        st.session_state.pending_crisis = True

    # 保存结果到 session_state
    st.session_state.assessment_done = True
    st.session_state.last_result = {
        "scale_name": scale["name"],
        "total_score": total_score,
        "total_max": scale["total_score_max"],
        "level": level,
        "advice": advice,
    }


def _render_result():
    """渲染测评结果页"""
    result = st.session_state.last_result

    st.success(f"🎉 测评完成！")

    with st.container(border=True):
        st.subheader(f"📊 {result['scale_name']}")
        st.metric(label="得分", value=f"{result['total_score']} / {result['total_max']}")
        st.info(f"**状态评估**：{result['level']}")

        if result["advice"]:
            st.markdown(f"🌱 **温馨建议**：{result['advice']}")

    st.warning(DISCLAIMER)

    # 危机信号警告
    if st.session_state.get("pending_crisis"):
        st.warning(
            "⚠️ **重要提醒**：你的回答中包含需要关注的内容。"
            "如果你此刻正经历痛苦，请立即联系身边信任的人，"
            "或拨打全国心理援助热线：**400-161-9995**\n\n"
            "你不需要独自面对这些。"
        )
        st.session_state.pending_crisis = False

    if st.button("再做一次测评", type="primary"):
        _reset_assessment()
        st.rerun()


def _reset_assessment():
    """重置测评状态"""
    st.session_state.current_scale = None
    st.session_state.current_answers = {}
    st.session_state.current_question_idx = 0
    st.session_state.assessment_done = False
    st.session_state.last_result = None
