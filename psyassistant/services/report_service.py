"""
心测助手 - 报告生成服务
根据测评记录生成状态概览报告
"""
import json
from datetime import datetime
from database import get_assessments, get_session_messages
from services.assessment_service import ALL_SCALES
from models.deepseek_client import DeepSeekClient
from config import DISCLAIMER


class ReportService:
    """报告生成服务"""

    @staticmethod
    def generate_report(session_id: str) -> str:
        """
        生成综合测评报告（Markdown 格式）

        返回:
            报告文本（Markdown）
        """
        records = get_assessments(session_id)
        if not records:
            return (
                "📋 **测评报告**\n\n"
                "你还没有完成过任何测评哦～\n\n"
                "💡 可以去「心理测评」页面选择一个感兴趣的量表试试看！"
            )

        report_lines = [
            "# 📊 我的心理状态报告",
            "",
            f"*生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}*",
            "",
            "---",
            "",
        ]

        # 逐条测评结果
        for idx, record in enumerate(records, 1):
            scale = ALL_SCALES.get(record["scale_id"], {})
            scale_name = scale.get("name", record["scale_id"])

            report_lines.append(f"## {idx}. {scale_name}")
            report_lines.append("")
            report_lines.append(f"- **测评时间**：{record['created_at'][:16].replace('T', ' ')}")
            report_lines.append(f"- **得分**：{record['total_score']} / {scale.get('total_score_max', '?')}")
            report_lines.append(f"- **状态**：{record['result_level']}")
            report_lines.append("")

            # 温馨建议
            level = record["result_level"]
            advice = _get_advice_by_level(record["scale_id"], record["total_score"])
            if advice:
                report_lines.append(f"🌱 **温馨建议**：{advice}")
                report_lines.append("")

            report_lines.append("---")
            report_lines.append("")

        # 下一步建议
        report_lines.append("## 💡 下一步建议")
        report_lines.append("")
        report_lines.append(_generate_next_steps(records))
        report_lines.append("")

        # 免责声明
        report_lines.append("---")
        report_lines.append("")
        report_lines.append(DISCLAIMER)

        return "\n".join(report_lines)

    @staticmethod
    def generate_single_report(session_id: str, assessment_id: int) -> str:
        """生成单次测评的详细报告"""
        records = get_assessments(session_id)
        target = None
        for r in records:
            if r["id"] == assessment_id:
                target = r
                break

        if not target:
            return "📋 未找到该测评记录。"

        scale = ALL_SCALES.get(target["scale_id"], {})
        advice = _get_advice_by_level(target["scale_id"], target["total_score"])

        lines = [
            f"# 📊 {scale.get('name', target['scale_id'])} 测评结果",
            "",
            f"*测评时间：{target['created_at'][:16].replace('T', ' ')}*",
            "",
            f"**得分**：{target['total_score']} / {scale.get('total_score_max', '?')}",
            "",
            f"**状态评估**：{target['result_level']}",
            "",
        ]

        if advice:
            lines.append(f"🌱 **建议**：{advice}")
            lines.append("")

        lines.append("---")
        lines.append("")
        lines.append(DISCLAIMER)

        return "\n".join(lines)

    @staticmethod
    def generate_chat_report(session_id: str) -> str:
        """
        生成对话分析报告（Markdown 格式）
        
        基于当前会话的聊天记录，使用 DeepSeek API 生成专业的心理状态总结报告。
        报告可供心理咨询师参考。

        参数:
            session_id: 会话ID

        返回:
            报告文本（Markdown 格式）
        """
        # 获取聊天频道的消息记录
        chat_messages = get_session_messages(session_id, limit=200, channel="chat")
        
        if not chat_messages or len(chat_messages) < 2:
            return (
                "💬 **对话分析报告**\n\n"
                "当前会话的聊天记录太少，暂时无法生成有意义的分析报告。\n\n"
                "💡 建议先去「聊天倾诉」页面多聊聊，之后再来生成报告～"
            )

        # 获取测评记录
        records = get_assessments(session_id)

        # 构建对话内容摘要（限制长度避免超出 API token 限制）
        dialogue_text = ""
        for msg in chat_messages:
            role_label = "来访者" if msg["role"] == "user" else "助手"
            content = msg["content"]
            # 截断过长的单条消息
            if len(content) > 500:
                content = content[:500] + "..."
            dialogue_text += f"【{role_label}】：{content}\n\n"

        # 截断总对话长度（避免超出 API 输入限制）
        if len(dialogue_text) > 8000:
            dialogue_text = dialogue_text[-8000:]
            dialogue_text = "...（对话内容过长，已截取最近的部分）\n\n" + dialogue_text

        # 构建测评摘要
        assessment_text = ""
        if records:
            for r in records:
                scale = ALL_SCALES.get(r["scale_id"], {})
                scale_name = scale.get("name", r["scale_id"])
                assessment_text += f"- {scale_name}：得分 {r['total_score']}/{scale.get('total_score_max', '?')}，状态评估：{r['result_level']}\n"
        else:
            assessment_text = "（本次会话未进行测评）"

        # 构建 prompt
        report_prompt = f"""你是一位资深的临床心理学专家，现在需要根据以下心理咨询对话记录，撰写一份专业的心理状态分析报告。
请注意：这份报告仅供心理咨询师参考，不是诊断结论。

## 对话记录
{dialogue_text}

## 测评结果（如有）
{assessment_text}

请按照以下结构生成报告（使用 Markdown 格式）：

# 💬 对话心理状态分析报告

*生成时间：[当前日期时间]*

---

## 一、基本信息
- 会话时间范围：根据对话记录推断
- 对话轮数：统计用户消息数
- 是否完成测评：列出完成的测评（如有）

## 二、主诉问题
从对话中提取来访者表达的主要困扰，按重要性排列。

## 三、情绪观察
描述对话中表现出的：
- 主要情绪类型和强度
- 情绪变化趋势（如有）
- 情绪触发因素

## 四、认知模式
识别到的认知扭曲或自动化思维，例如：
- 全或无思维
- 过度概括
- 灾难化思维
- 个人化
- "应该"陈述
- 否定正面经验
（根据实际对话内容填写，没有则注明"未观察到明显认知扭曲"）

## 五、行为观察
提到的行为变化，如：
- 睡眠情况
- 饮食变化
- 社交行为
- 学习/工作效率
- 其他行为变化

## 六、风险评估
- 是否检测到危机信号（自伤/自杀意念）
- 社会支持系统评估
- 功能受损程度

## 七、测评结果汇总
如果来访者完成了测评，整合测评数据进行分析。

## 八、初步印象
基于对话内容的初步观察（注意：这不是诊断），包括：
- 可能涉及的心理议题
- 来访者的资源与优势
- 来访者的需求

## 九、建议
- 是否建议专业咨询
- 推荐的干预方向
- 自助资源推荐
- 随访建议

## 十、免责声明
本分析由 AI 辅助生成，仅供心理咨询师参考，不构成医学诊断或治疗方案。所有临床判断需由持证专业人员做出。"""

        # 调用 DeepSeek API 生成报告
        client = DeepSeekClient()
        if not client.is_configured:
            return _generate_local_report(chat_messages, records)

        messages = [{"role": "user", "content": "请根据以下对话记录生成心理状态分析报告。"}]
        
        response = client.chat(messages, report_prompt, max_tokens=3000)
        
        # 检查是否为错误消息
        if response.startswith("😔") or response.startswith("⚙️"):
            return _generate_local_report(chat_messages, records)

        return response


def _get_advice_by_level(scale_id: str, score: int) -> str:
    """根据量表ID和得分获取建议"""
    scale = ALL_SCALES.get(scale_id)
    if not scale:
        return ""
    for r in scale["scoring"]["ranges"]:
        if r["min"] <= score <= r["max"]:
            return r["advice"]
    return ""


def _generate_next_steps(records) -> str:
    """根据所有测评记录生成下一步建议"""
    has_high = False
    for r in records:
        score = r["total_score"]
        scale = ALL_SCALES.get(r["scale_id"], {})
        for rng in scale.get("scoring", {}).get("ranges", []):
            if rng["min"] <= score <= rng["max"] and "重" in rng.get("level", ""):
                has_high = True
                break

    steps = []
    steps.append("1. 保持对自身情绪的关注，定期做测评追踪变化 📋")
    steps.append("2. 日常可以通过聊天功能倾诉压力 💬")

    if has_high:
        steps.append("3. ⚠️ 你的部分测评得分偏高，**强烈建议**联系学校心理咨询中心或专业咨询师")
    else:
        steps.append("3. 保持良好的作息和运动习惯 🌱")

    steps.append("4. 如有需要，随时使用「#转人工」寻找专业帮助")

    return "\n".join(steps)


def _generate_local_report(chat_messages: list, records: list) -> str:
    """
    API 未配置时，生成一份基于本地统计的简要对话分析报告
    """
    user_msgs = [m for m in chat_messages if m["role"] == "user"]
    assistant_msgs = [m for m in chat_messages if m["role"] == "assistant"]
    
    # 统计时间范围
    time_range = "未知"
    if chat_messages:
        first_time = chat_messages[0].get("created_at", "")
        last_time = chat_messages[-1].get("created_at", "")
        if first_time and last_time:
            time_range = f"{first_time[:16].replace('T', ' ')} ~ {last_time[:16].replace('T', ' ')}"

    # 统计测评信息
    assessment_info = ""
    if records:
        for r in records:
            scale = ALL_SCALES.get(r["scale_id"], {})
            scale_name = scale.get("name", r["scale_id"])
            assessment_info += f"  - {scale_name}：{r['total_score']}/{scale.get('total_score_max', '?')}（{r['result_level']}）\n"
    else:
        assessment_info = "  （本次会话未进行测评）\n"

    lines = [
        "# 💬 对话心理状态分析报告（简要版）",
        "",
        f"*生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}*",
        "",
        "---",
        "",
        "## 一、基本信息",
        "",
        f"- **会话时间范围**：{time_range}",
        f"- **对话轮数**：用户 {len(user_msgs)} 轮，助手 {len(assistant_msgs)} 轮",
        f"- **测评记录**：",
        assessment_info,
        "",
        "---",
        "",
        "## 二、对话统计",
        "",
        f"- 总消息数：{len(chat_messages)} 条",
        f"- 用户消息数：{len(user_msgs)} 条",
        "",
        "---",
        "",
        "## 三、完整对话内容",
        "",
    ]

    for msg in chat_messages:
        role_label = "**来访者**" if msg["role"] == "user" else "**助手**"
        content = msg["content"]
        if len(content) > 300:
            content = content[:300] + "..."
        lines.append(f"{role_label}：{content}")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("⚠️ **注意**：由于 AI 服务未配置，本报告仅包含对话统计信息，未包含专业分析。")
    lines.append("")
    lines.append(DISCLAIMER)

    return "\n".join(lines)
