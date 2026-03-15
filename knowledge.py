# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Knowledge Base
# ═══════════════════════════════════════════════════════════════

import json, re, difflib, os
from config import KNOWLEDGE_FILE, SIMILARITY_THRESHOLD


def load_kb() -> dict:
    if os.path.exists(KNOWLEDGE_FILE):
        with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_kb(kb: dict):
    with open(KNOWLEDGE_FILE, "w", encoding="utf-8") as f:
        json.dump(kb, f, indent=2, ensure_ascii=False)


def normalize(text: str) -> str:
    return re.sub(r"[^\w\s]", "", text.lower()).strip()


def find_best_match(user_input: str, kb: dict):
    """Returns (best_key, ratio) or (None, 0) if nothing matches."""
    norm = normalize(user_input)
    best_ratio, best_key = 0.0, None
    for key in kb:
        r = difflib.SequenceMatcher(None, norm, normalize(key)).ratio()
        if r > best_ratio:
            best_ratio, best_key = r, key
    if best_ratio >= SIMILARITY_THRESHOLD:
        return best_key, best_ratio
    return None, 0.0


def add_rule(kb: dict, trigger: str, answer: str):
    kb[normalize(trigger)] = answer
    save_kb(kb)


def delete_rule(kb: dict, trigger: str) -> bool:
    key = normalize(trigger)
    if key in kb:
        del kb[key]
        save_kb(kb)
        return True
    return False


def list_rules(kb: dict) -> str:
    if not kb:
        return "📭 Knowledge base is empty."
    lines = []
    for i, (k, v) in enumerate(kb.items(), 1):
        short_v = v[:80] + "…" if len(v) > 80 else v
        lines.append(f"[{i}] 🔑 {k}\n    💬 {short_v}")
    return "\n\n".join(lines)