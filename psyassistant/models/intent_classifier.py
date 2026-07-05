"""
心测助手 - 意图识别模块
根据用户消息判断意图类型，用于对话分流
意图分类：
  - crisis:       危机信号（最高优先级）
  - assessment:   想做测评
  - chat:         想倾诉聊天
  - other:        其他（友好介绍功能）
"""
import re
from utils.crisis_detector import detect_crisis


# 测评相关关键词
ASSESSMENT_KEYWORDS = [
    "测评", "测试", "量表", "问卷", "评估", "检查",
    "焦虑测评", "抑郁测评", "压力测评", "心理测评",
    "测一下", "做个测评", "我想测", "能不能测",
    "#测评",
]

# 帮助/功能介绍关键词
HELP_KEYWORDS = [
    "帮助", "怎么用", "功能", "你能做什么", "你会什么",
    "介绍", "说明", "使用", "#帮助",
]

# 科普关键词
EDUCATION_KEYWORDS = [
    "科普", "心理知识", "心理学知识", "学习", "了解心理学",
    "什么是抑郁症", "什么是焦虑", "什么是TA", "什么是格式塔",
    "#科普",
]

# 转人工关键词
TRANSFER_KEYWORDS = [
    "转人工", "真人", "咨询师", "老师", "专家",
    "找老师", "找真人", "#转人工",
]

# 报告关键词
REPORT_KEYWORDS = [
    "报告", "结果", "查看报告", "我的报告", "测评结果",
    "#报告",
]


def classify_intent(user_message: str) -> str:
    """
    判断用户消息的意图类型

    优先级：crisis > transfer > report > education > assessment > help > chat
    返回: "crisis" | "assessment" | "chat" | "transfer" | "report" | "help" | "education"
    """
    msg = user_message.strip()

    # 最高优先级：危机信号检测
    if detect_crisis(msg):
        return "crisis"

    # 转人工
    if _match_keywords(msg, TRANSFER_KEYWORDS):
        return "transfer"

    # 查看报告
    if _match_keywords(msg, REPORT_KEYWORDS):
        return "report"

    # 科普相关
    if _match_keywords(msg, EDUCATION_KEYWORDS):
        return "education"

    # 想做测评
    if _match_keywords(msg, ASSESSMENT_KEYWORDS):
        return "assessment"

    # 帮助
    if _match_keywords(msg, HELP_KEYWORDS):
        return "help"

    # 默认为倾诉聊天
    return "chat"


def _match_keywords(message: str, keywords: list) -> bool:
    """检查消息中是否包含关键词列表中的任意一个"""
    msg_lower = message.lower()
    for kw in keywords:
        if kw.lower() in msg_lower:
            return True
    return False


def get_intent_response(intent: str) -> str:
    """根据意图类型返回预设引导语（在 API 未配置时使用）"""
    responses = {
        "crisis": None,  # 危机信号使用专用话术，不在此处处理
        "assessment": "📋 好的！我来帮你做个心理小测评吧～\n你可以从左侧边栏进入「心理测评」页面，选择一个感兴趣的量表开始。",
        "chat": "💬 我在的，你想聊什么都可以～\n不管是学习压力、人际关系还是心情起伏，我都在这里听着。",
        "transfer": "🌱 我理解你想找专业的老师聊聊。\n建议联系学校心理咨询中心，或者拨打全国心理援助热线 **400-161-9995**。\n那里的老师会更专业地帮助你。",
        "report": "📋 你可以在左侧边栏点击「我的报告」查看历次测评结果。\n💬 你也可以在「对话分析」中生成聊天分析报告。",
        "help": "🌱 我是心测助手，可以帮你：\n"
                "• 💬 **聊天倾诉** — 随时找我聊\n"
                "• 📋 **心理测评** — 了解自己的状态\n"
                "• 📊 **查看报告** — 回顾测评结果\n"
                "• 📖 **心理科普** — 学习心理健康知识\n\n"
                "快捷指令：#测评 #报告 #科普 #帮助 #转人工",
        "education": "📖 想了解心理健康知识？\n你可以在左侧边栏进入「心理科普」页面，通过对话的方式学习各种心理学知识～\n\n涵盖变态心理学、TA理论、格式塔疗法、家庭治疗等多个领域！",
    }
    return responses.get(intent, "")
