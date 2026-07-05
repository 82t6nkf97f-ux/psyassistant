"""
心测助手 - SQLite 数据库操作模块
负责对话历史、测评记录的持久化存储
"""
import sqlite3
import uuid
import json
from datetime import datetime
from config import DATABASE_PATH


def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化数据库表结构"""
    conn = get_connection()
    cursor = conn.cursor()

    # 会话表（不存储任何真实身份信息）
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id   TEXT PRIMARY KEY,
            created_at   TEXT NOT NULL,
            updated_at   TEXT NOT NULL
        )
    """)

    # 聊天消息表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id   TEXT NOT NULL,
            role         TEXT NOT NULL,        -- user / assistant / system
            content      TEXT NOT NULL,
            intent       TEXT,                 -- crisis / assessment / chat / other
            channel      TEXT DEFAULT 'chat',  -- chat / education
            created_at   TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions(session_id)
        )
    """)

    # 兼容旧数据库：如果 messages 表已存在但没有 channel 字段，则添加
    try:
        cursor.execute("ALTER TABLE messages ADD COLUMN channel TEXT DEFAULT 'chat'")
    except sqlite3.OperationalError:
        pass  # channel 字段已存在

    # 测评记录表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id   TEXT NOT NULL,
            scale_id     TEXT NOT NULL,        -- gad7 / phq9 / sas / sds / pss4
            answers      TEXT NOT NULL,        -- JSON 格式存储答案
            total_score  INTEGER NOT NULL,     -- 最终得分（标准分或粗分）
            raw_score    INTEGER,              -- 粗分
            result_level TEXT NOT NULL,        -- 结果等级描述
            created_at   TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions(session_id)
        )
    """)

    conn.commit()
    conn.close()


def create_session():
    """创建新会话，返回 session_id"""
    session_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    conn = get_connection()
    conn.execute(
        "INSERT INTO sessions (session_id, created_at, updated_at) VALUES (?, ?, ?)",
        (session_id, now, now),
    )
    conn.commit()
    conn.close()
    return session_id


def save_message(session_id: str, role: str, content: str, intent: str = None, channel: str = "chat"):
    """保存一条消息
    
    参数:
        session_id: 会话ID
        role: 消息角色 (user / assistant / system)
        content: 消息内容
        intent: 意图类型
        channel: 消息频道 (chat / education)
    """
    now = datetime.now().isoformat()
    conn = get_connection()
    conn.execute(
        "INSERT INTO messages (session_id, role, content, intent, channel, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (session_id, role, content, intent, channel, now),
    )
    conn.execute("UPDATE sessions SET updated_at = ? WHERE session_id = ?", (now, session_id))
    conn.commit()
    conn.close()


def get_session_messages(session_id: str, limit: int = 50, channel: str = None):
    """获取会话消息列表
    
    参数:
        session_id: 会话ID
        limit: 最大返回数量
        channel: 消息频道过滤 (chat / education)，为 None 时返回所有消息
    """
    conn = get_connection()
    if channel:
        rows = conn.execute(
            "SELECT role, content, intent, channel, created_at FROM messages WHERE session_id = ? AND channel = ? ORDER BY id DESC LIMIT ?",
            (session_id, channel, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT role, content, intent, channel, created_at FROM messages WHERE session_id = ? ORDER BY id DESC LIMIT ?",
            (session_id, limit),
        ).fetchall()
    conn.close()
    return list(reversed(rows))


def save_assessment(session_id: str, scale_id: str, answers: dict, total_score: int, result_level: str, raw_score: int = None):
    """保存测评结果"""
    now = datetime.now().isoformat()
    conn = get_connection()
    conn.execute(
        "INSERT INTO assessments (session_id, scale_id, answers, total_score, raw_score, result_level, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (session_id, scale_id, json.dumps(answers, ensure_ascii=False), total_score, raw_score, result_level, now),
    )
    conn.commit()
    conn.close()


def get_assessments(session_id: str):
    """获取某会话的所有测评记录"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, scale_id, answers, total_score, result_level, created_at "
        "FROM assessments WHERE session_id = ? ORDER BY created_at DESC",
        (session_id,),
    ).fetchall()
    conn.close()
    return rows


def get_all_assessments(session_id: str):
    """获取所有测评记录（用于报告页）"""
    return get_assessments(session_id)
