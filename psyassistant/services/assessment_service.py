"""
心测助手 - 心理测评服务
管理量表加载、答题流程、自动计分和结果解读
"""
from database import save_assessment


# ─────────────────────────────────────────────
# 量表数据结构说明：
#   scale_id:        量表唯一标识
#   name:            量表名称
#   description:     量表简介
#   duration:        预计完成时间
#   questions:       题目列表
#     - id:          题号
#     - text:        题目文本
#     - options:     选项列表 [{"label": "没有", "score": 0}, ...]
#     - reverse:     是否反向计分（可选，默认False）
#   scoring:         计分规则
#     - ranges:      分数区间及对应解读
#   total_score_max: 满分
#   standard_score:  是否需要计算标准分（如SAS/SDS）
#   crisis_question: 危机信号题目ID（如PHQ-9第9题）
# ─────────────────────────────────────────────


# ═════════════════════════════════════════════
# 量表1：GAD-7 广泛性焦虑障碍量表
# ═════════════════════════════════════════════
GAD7_SCALE = {
    "scale_id": "gad7",
    "name": "GAD-7 广泛性焦虑障碍量表",
    "description": "评估过去两周内的焦虑情绪程度",
    "duration": "2-3分钟",
    "questions": [
        {"id": 1, "text": "感到紧张、焦虑或急切",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 2, "text": "不能够停止或控制忧惧",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 3, "text": "对各种不同的事情过度忧惧",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 4, "text": "很难让自己放松下来",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 5, "text": "由于不安而无法静坐",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 6, "text": "变得容易烦恼或急躁",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 7, "text": "感到似乎将有可怕的事情发生",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
    ],
    "scoring": {
        "ranges": [
            {"min": 0, "max": 4, "level": "无/极轻度焦虑", "advice": "你的焦虑水平在正常范围内，继续保持好的心态🌱"},
            {"min": 5, "max": 9, "level": "轻度焦虑", "advice": "你可能有一些焦虑情绪，建议尝试放松练习，如深呼吸、冥想或适度运动💬"},
            {"min": 10, "max": 14, "level": "中度焦虑", "advice": "你的焦虑程度偏高，建议和学校的心理老师聊一聊，学习一些应对焦虑的方法🌱"},
            {"min": 15, "max": 21, "level": "重度焦虑", "advice": "你现在的焦虑程度较高，建议尽快联系学校心理咨询中心或专业心理咨询师寻求帮助。"},
        ]
    },
    "total_score_max": 21,
    "disclaimer": "本结果仅为初步筛查参考，不能替代专业心理诊断。",
    "reference": "Spitzer RL, Kroenke K, Williams JBW, Lowe B. A brief measure for assessing generalized anxiety disorder. Arch Intern Med. 2006;166:1092-1097.",
}


# ═════════════════════════════════════════════
# 量表2：PHQ-9 患者健康问卷（抑郁筛查）
# ═════════════════════════════════════════════
PHQ9_SCALE = {
    "scale_id": "phq9",
    "name": "PHQ-9 患者健康问卷",
    "description": "评估过去两周内的情绪低落程度",
    "duration": "2-3分钟",
    "questions": [
        {"id": 1, "text": "做事时提不起劲或没有乐趣",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 2, "text": "感到心情低落、沮丧或绝望",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 3, "text": "入睡困难、睡不安稳或睡眠过多",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 4, "text": "感觉疲倦或没有精力",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 5, "text": "食欲不振或吃太多",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 6, "text": "觉得自己很糟——或觉得自己是失败者，或让自己或家人失望",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 7, "text": "对事物专注有困难，例如阅读报纸或看电视",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 8, "text": "动作或说话速度缓慢到别人已经察觉？或正好相反，烦躁或坐立不安、动来动去的情况比平常多",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}]},
        {"id": 9, "text": "有不如死掉或用某种方式伤害自己的念头",
         "options": [{"label": "完全不会", "score": 0}, {"label": "好几天", "score": 1},
                     {"label": "一半以上的天数", "score": 2}, {"label": "几乎每天", "score": 3}],
         "crisis_trigger": True},  # 标记此题为危机信号触发题
    ],
    "scoring": {
        "ranges": [
            {"min": 0, "max": 4, "level": "无/极轻度抑郁", "advice": "你的情绪状态良好，继续保持🌱"},
            {"min": 5, "max": 9, "level": "轻度抑郁", "advice": "你可能有些情绪低落，可以尝试和朋友聊聊，或做些喜欢的事💬"},
            {"min": 10, "max": 14, "level": "中度抑郁", "advice": "你的情绪需要关注，建议和学校的心理老师聊一聊🌱"},
            {"min": 15, "max": 19, "level": "中重度抑郁", "advice": "建议尽快联系学校心理咨询中心或专业心理咨询师。"},
            {"min": 20, "max": 27, "level": "重度抑郁", "advice": "你的情绪状态需要专业帮助，请尽快联系心理咨询师或拨打心理援助热线 400-161-9995。"},
        ]
    },
    "total_score_max": 27,
    "disclaimer": "本结果仅为初步筛查参考，不能替代专业心理诊断。",
}


# ═════════════════════════════════════════════
# 量表3：SAS 焦虑自评量表
# ═════════════════════════════════════════════
SAS_SCALE = {
    "scale_id": "sas",
    "name": "SAS 焦虑自评量表",
    "description": "评估过去一周的焦虑水平",
    "duration": "5-8分钟",
    "questions": [
        {"id": 1, "text": "我觉得比平时容易紧张或着急",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 2, "text": "我无缘无故地感到害怕",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 3, "text": "我容易心里烦乱或觉得惊恐",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 4, "text": "我觉得我可能将要发疯",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 5, "text": "我觉得一切都很好，也不会发生什么不幸",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 6, "text": "我手脚发抖打颤",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 7, "text": "我因为头痛、颈痛和背痛而苦恼",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 8, "text": "我觉得容易衰弱和疲乏",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 9, "text": "我觉得心平气和，并且容易安静坐着",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 10, "text": "我觉得心跳得很快",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 11, "text": "我因为一阵阵头晕而苦恼",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 12, "text": "我有晕倒发作，或觉得要晕倒似的",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 13, "text": "我吸气呼气都感到很容易",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 14, "text": "我的手脚麻木和刺痛",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 15, "text": "我因为胃痛和消化不良而苦恼",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 16, "text": "我常常要小便",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 17, "text": "我的手脚常常是干燥温暖的",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 18, "text": "我脸红发热",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 19, "text": "我容易入睡并且一夜睡得很好",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 20, "text": "我做恶梦",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
    ],
    "scoring": {
        "ranges": [
            {"min": 0, "max": 49, "level": "正常范围", "advice": "你的焦虑水平在正常范围内，继续保持好的心态🌱"},
            {"min": 50, "max": 59, "level": "轻度焦虑", "advice": "你可能有一些焦虑情绪，建议尝试放松练习，如深呼吸、冥想或适度运动💬"},
            {"min": 60, "max": 69, "level": "中度焦虑", "advice": "你的焦虑程度偏高，建议和学校的心理老师聊一聊🌱"},
            {"min": 70, "max": 100, "level": "重度焦虑", "advice": "你现在的焦虑程度较高，建议尽快联系学校心理咨询中心或专业心理咨询师寻求帮助。"},
        ]
    },
    "total_score_max": 100,  # 标准分满分
    "raw_score_max": 80,     # 粗分满分
    "standard_score": True,  # 需要计算标准分（粗分×1.25）
    "disclaimer": "该量表仅用于焦虑水平自评提示，并不能作为诊断依据。",
    "reference": "Zung WW. A rating instrument for anxiety disorders. Psychosomatics. 1971.",
}


# ═════════════════════════════════════════════
# 量表4：SDS 抑郁自评量表
# ═════════════════════════════════════════════
SDS_SCALE = {
    "scale_id": "sds",
    "name": "SDS 抑郁自评量表",
    "description": "评估过去一周的抑郁水平",
    "duration": "5-8分钟",
    "questions": [
        {"id": 1, "text": "我觉得闷闷不乐，情绪低沉",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 2, "text": "我觉得一天中早晨最好",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 3, "text": "一阵阵哭出来或觉得想哭",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 4, "text": "我晚上睡眠不好",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 5, "text": "我吃得跟平常一样多",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 6, "text": "我与异性密切接触时和以往一样感到愉快",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 7, "text": "我发觉我的体重在下降",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 8, "text": "我有便秘的苦恼",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 9, "text": "心跳比平常快",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 10, "text": "我无缘无故地感到疲乏",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 11, "text": "我的头脑和平常一样清楚",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 12, "text": "我觉得经常做的事情并没有困难",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 13, "text": "我觉得不安而平静不下来",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 14, "text": "我对未来抱有希望",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 15, "text": "我比平常容易生气激动",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}]},
        {"id": 16, "text": "我觉得做出决定是容易的",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 17, "text": "我觉得自己是个有用的人，有人需要我",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 18, "text": "我的生活过得很有意思",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
        {"id": 19, "text": "我认为如果我死了，别人会生活得更好",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "crisis_trigger": True},
        {"id": 20, "text": "平常感兴趣的事我仍然感兴趣",
         "options": [{"label": "A. 没有或很少时间（≤1天）", "score": 1}, {"label": "B. 小部分时间（1-2天）", "score": 2},
                     {"label": "C. 相当多时间（3-4天）", "score": 3}, {"label": "D. 绝大部分或全部时间（5-7天）", "score": 4}],
         "reverse": True},
    ],
    "scoring": {
        "ranges": [
            {"min": 0, "max": 49, "level": "正常范围", "advice": "你的抑郁水平在正常范围内，继续保持好的心态🌱"},
            {"min": 50, "max": 59, "level": "轻度抑郁倾向", "advice": "你可能有些情绪低落，可以尝试和朋友聊聊，或做些喜欢的事💬"},
            {"min": 60, "max": 69, "level": "中度抑郁倾向", "advice": "你的情绪需要关注，建议和学校的心理老师聊一聊🌱"},
            {"min": 70, "max": 100, "level": "重度抑郁倾向", "advice": "你的情绪状态需要专业帮助，请尽快联系心理咨询师或拨打心理援助热线 400-161-9995。"},
        ]
    },
    "total_score_max": 100,
    "raw_score_max": 80,
    "standard_score": True,
    "disclaimer": "该量表仅用于抑郁水平自评提示，并不能作为诊断依据。",
    "reference": "Zung WW. A self-rating depression scale. Arch Gen Psychiatry. 1965.",
}


# ═════════════════════════════════════════════
# 量表5：PSS-4 压力知觉量表简版
# ═════════════════════════════════════════════
PSS4_SCALE = {
    "scale_id": "pss4",
    "name": "PSS-4 压力知觉量表简版",
    "description": "快速评估最近一个月的压力感受",
    "duration": "1分钟",
    "questions": [
        {"id": 1, "text": "你感到不能控制自己生活中重要的事情",
         "options": [{"label": "0. 从不", "score": 0}, {"label": "1. 几乎从不", "score": 1},
                     {"label": "2. 有时", "score": 2}, {"label": "3. 相当频繁", "score": 3},
                     {"label": "4. 非常频繁", "score": 4}]},
        {"id": 2, "text": "你感到自信能处理好自己的个人问题",
         "options": [{"label": "0. 从不", "score": 0}, {"label": "1. 几乎从不", "score": 1},
                     {"label": "2. 有时", "score": 2}, {"label": "3. 相当频繁", "score": 3},
                     {"label": "4. 非常频繁", "score": 4}],
         "reverse": True},
        {"id": 3, "text": "你感到事情是按照你的方式进行的",
         "options": [{"label": "0. 从不", "score": 0}, {"label": "1. 几乎从不", "score": 1},
                     {"label": "2. 有时", "score": 2}, {"label": "3. 相当频繁", "score": 3},
                     {"label": "4. 非常频繁", "score": 4}],
         "reverse": True},
        {"id": 4, "text": "你感到困难堆积到无法克服的程度",
         "options": [{"label": "0. 从不", "score": 0}, {"label": "1. 几乎从不", "score": 1},
                     {"label": "2. 有时", "score": 2}, {"label": "3. 相当频繁", "score": 3},
                     {"label": "4. 非常频繁", "score": 4}]},
    ],
    "scoring": {
        "ranges": [
            {"min": 0, "max": 5, "level": "低压力", "advice": "你目前的压力水平较低，状态不错🌱"},
            {"min": 6, "max": 10, "level": "中等压力", "advice": "你有一些压力，可以适当放松，比如运动、听音乐或和朋友聊天💬"},
            {"min": 11, "max": 13, "level": "较高压力", "advice": "你承受的压力偏大，建议和信任的人聊聊，或寻求学校心理老师的帮助🌱"},
            {"min": 14, "max": 16, "level": "高压力", "advice": "你的压力水平较高，建议尽快联系学校心理咨询中心寻求专业支持。"},
        ]
    },
    "total_score_max": 16,
    "disclaimer": "本结果仅为初步筛查参考，不能替代专业心理诊断。",
    "reference": "Cohen S, Kamarck T, Mermelstein R. A global measure of perceived stress. J Health Soc Behav. 1983.",
}


# ═════════════════════════════════════════════
# 所有可用量表
# ═════════════════════════════════════════════
ALL_SCALES = {
    "gad7": GAD7_SCALE,
    "phq9": PHQ9_SCALE,
    "sas": SAS_SCALE,
    "sds": SDS_SCALE,
    "pss4": PSS4_SCALE,
}


# 量表分类（用于引导用户选择）
SCALE_CATEGORIES = {
    "焦虑相关": ["gad7", "sas"],
    "抑郁相关": ["phq9", "sds"],
    "压力评估": ["pss4"],
}


class AssessmentService:
    """测评服务"""

    @staticmethod
    def get_available_scales():
        """获取所有可用量表列表（返回摘要信息）"""
        scales_info = []
        for sid, scale in ALL_SCALES.items():
            scales_info.append({
                "scale_id": sid,
                "name": scale["name"],
                "description": scale["description"],
                "duration": scale.get("duration", ""),
                "question_count": len(scale["questions"]),
                "total_score_max": scale["total_score_max"],
                "category": None,
            })
        # 添加分类信息
        for category, scale_ids in SCALE_CATEGORIES.items():
            for info in scales_info:
                if info["scale_id"] in scale_ids:
                    info["category"] = category
        return scales_info

    @staticmethod
    def get_scale(scale_id: str) -> dict:
        """获取指定量表的完整数据"""
        return ALL_SCALES.get(scale_id)

    @staticmethod
    def calculate_score(scale_id: str, answers: dict) -> tuple:
        """
        计算测评得分并解读结果

        参数:
            scale_id: 量表ID
            answers:  {question_id: selected_option_index}

        返回:
            (total_score, raw_score, level, advice, crisis_alert)
            - total_score: 最终得分（标准分或粗分）
            - raw_score: 粗分
            - level: 结果等级
            - advice: 建议
            - crisis_alert: 是否触发危机信号
        """
        scale = ALL_SCALES.get(scale_id)
        if not scale:
            return None, None, None, None, False

        raw_score = 0
        crisis_alert = False

        for q in scale["questions"]:
            qid = str(q["id"])
            if qid in answers:
                option_idx = answers[qid]
                if 0 <= option_idx < len(q["options"]):
                    option_score = q["options"][option_idx]["score"]

                    # 检查是否触发危机信号
                    if q.get("crisis_trigger") and option_score > 0:
                        crisis_alert = True

                    # 处理反向计分
                    if q.get("reverse"):
                        # 反向计分：5分制反向（1->4, 2->3, 3->2, 4->1）
                        max_score = q["options"][-1]["score"]
                        option_score = max_score + 1 - option_score

                    raw_score += option_score

        # 计算最终得分
        if scale.get("standard_score"):
            # SAS/SDS：标准分 = 粗分 × 1.25
            total_score = round(raw_score * 1.25)
        else:
            total_score = raw_score

        # 根据分数区间解读
        level = "未知"
        advice = ""
        for r in scale["scoring"]["ranges"]:
            if r["min"] <= total_score <= r["max"]:
                level = r["level"]
                advice = r["advice"]
                break

        return total_score, raw_score, level, advice, crisis_alert

    @staticmethod
    def save_result(session_id: str, scale_id: str, answers: dict,
                    total_score: int, raw_score: int, result_level: str):
        """保存测评结果到数据库"""
        save_assessment(session_id, scale_id, answers, total_score, result_level, raw_score=raw_score)

    @staticmethod
    def is_scale_ready(scale_id: str) -> bool:
        """检查量表是否已配置题目数据"""
        scale = ALL_SCALES.get(scale_id)
        if not scale:
            return False
        return len(scale.get("questions", [])) > 0

    @staticmethod
    def get_scale_by_category(category: str) -> list:
        """根据分类获取量表列表"""
        scale_ids = SCALE_CATEGORIES.get(category, [])
        return [ALL_SCALES[sid] for sid in scale_ids if sid in ALL_SCALES]

    @staticmethod
    def get_crisis_scales() -> list:
        """获取包含危机信号检测的量表"""
        crisis_scales = []
        for sid, scale in ALL_SCALES.items():
            for q in scale.get("questions", []):
                if q.get("crisis_trigger"):
                    crisis_scales.append(sid)
                    break
        return crisis_scales
