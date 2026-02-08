import json
from datetime import datetime
from typing import Any, Dict, List
from .db import get_conn


def _now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


def save_message(session_id: str, role: str, content: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (session_id, role, content, _now_iso()),
        )
        return cur.lastrowid


def load_messages(session_id: str) -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, session_id, role, content, created_at FROM messages WHERE session_id = ? ORDER BY id ASC",
            (session_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def save_tool_call(session_id: str, name: str, args: Dict[str, Any], result: Any) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tool_calls (session_id, name, args_json, result_json, created_at) VALUES (?, ?, ?, ?, ?)",
            (session_id, name, json.dumps(args), json.dumps(result), _now_iso()),
        )
        return cur.lastrowid


def list_sessions() -> List[str]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT DISTINCT session_id
            FROM messages
            ORDER BY session_id ASC
            """
        ).fetchall()
    return [r["session_id"] for r in rows]