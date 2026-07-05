"""
心测助手 - 危机信号检测模块
当用户消息中出现自伤/自杀相关信号时，触发最高优先级响应
"""
import re

# 危机信号关键词和模式
CRISIS_PATTERNS = [
    # 直接表达
    r"想死", r"不想活", r"活着没意思", r"活不下去",
    r"去死", r"自杀", r"自残", r"割腕", r"跳楼",
    r"了结", r"了断", r"结束生命", r"结束自己",
    r"不想.*活", r"想.*死", r"死.*算了",
    # 间接表达
    r"没有意义", r"没有价值", r"多余的人",
    r"消失.*好", r"消失.*算了",
    r"全世界.*没我", r"没我.*世界",
    r"累了.*不想活", r"痛苦.*解脱",
    r"伤害自己", r"打自己", r"惩罚自己",
    r"安眠药.*吃", r"吃药.*死",
    r"上吊", r"割.*手腕",
    # 英文
    r"kill\s*(my)?self", r"suicid", r"self.?harm",
    r"don'?t\s*want\s*to\s*live", r"wanna\s*die",
]

# 编译正则表达式以提升匹配效率
_COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in CRISIS_PATTERNS]


def detect_crisis(message: str) -> bool:
    """
    检测消息中是否包含危机信号

    参数:
        message: 用户发送的消息文本

    返回:
        bool: True 表示检测到危机信号
    """
    if not message or not message.strip():
        return False

    msg = message.strip()
    for pattern in _COMPILED_PATTERNS:
        if pattern.search(msg):
            return True

    return False
