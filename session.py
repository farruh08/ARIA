# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Session / Conversation History Manager
# ═══════════════════════════════════════════════════════════════

from config import MAX_HISTORY

# In-memory store: {user_id: [{"role": ..., "content": ...}, ...]}
_sessions: dict[int, list] = {}

# Pending admin actions: {user_id: {"type": "...", "data": ...}}
_pending: dict[int, dict] = {}


def get_history(user_id: int) -> list:
    return _sessions.get(user_id, [])


def push(user_id: int, role: str, content: str):
    if user_id not in _sessions:
        _sessions[user_id] = []
    _sessions[user_id].append({"role": role, "content": content})
    # trim
    if len(_sessions[user_id]) > MAX_HISTORY * 2:
        _sessions[user_id] = _sessions[user_id][-(MAX_HISTORY * 2):]


def clear(user_id: int):
    _sessions[user_id] = []


def set_pending(user_id: int, action_type: str, data: dict):
    """Store a pending admin action waiting for input."""
    _pending[user_id] = {"type": action_type, "data": data}


def get_pending(user_id: int) -> dict | None:
    return _pending.get(user_id)


def clear_pending(user_id: int):
    _pending.pop(user_id, None)