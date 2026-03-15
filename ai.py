# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Claude AI (Anthropic API)
# ═══════════════════════════════════════════════════════════════

import json, urllib.request, urllib.error
from config import ANTHROPIC_KEY, MODEL

API_URL = "https://api.anthropic.com/v1/messages"


def _call(system: str, messages: list, max_tokens: int = 600) -> str:
    if not ANTHROPIC_KEY:
        raise ValueError("Anthropic API key not set. Use /setkey to configure it.")

    payload = json.dumps({
        "model": MODEL,
        "max_tokens": max_tokens,
        "system": system,
        "messages": messages,
    }).encode()

    headers = {
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
        "x-api-key": ANTHROPIC_KEY,
    }
    req = urllib.request.Request(API_URL, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
        return data["content"][0]["text"].strip()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        try:
            msg = json.loads(body).get("error", {}).get("message", body[:200])
        except Exception:
            msg = body[:200]
        raise RuntimeError(f"Claude API error {e.code}: {msg}")


def call_simple(system: str, user_message: str, max_tokens: int = 600) -> str:
    return _call(system, [{"role": "user", "content": user_message}], max_tokens)


def call_with_history(system: str, history: list, max_tokens: int = 600) -> str:
    """history: list of {"role": "user"/"assistant", "content": "..."}"""
    return _call(system, history, max_tokens)


# ── Intent analysis ───────────────────────────────────────────
def analyze_intent(user_input: str, history: list) -> dict:
    """
    Returns:
      {"intent": "conversational"|"image_search"|"web_search"|"video_request",
       "query": "...", "reply": "..."}
    """
    history_text = ""
    for msg in history[-6:]:
        role = "User" if msg["role"] == "user" else "ARIA"
        history_text += f"{role}: {msg['content']}\n"

    system = """You are an intent classifier for a Telegram chatbot named ARIA.
Analyze the conversation history and latest user message carefully.

Classify intent as ONE of:
  - "conversational": casual chat, reactions, opinions, greetings, compliments,
    follow-up reactions to previous messages (e.g. "so cute", "nice", "thanks", "wow", "lol")
  - "image_search": user explicitly wants to SEE images/pictures/photos
  - "web_search": user wants factual info, news, definitions, how-to
  - "video_request": user wants a video

Rules:
- Short emotional reactions ("so cute", "wow", "nice", "lol", "thanks") → ALWAYS "conversational"
- Reactions to something ARIA just showed → "conversational"
- Only "image_search" if user explicitly asks to SEE images
- Only "web_search" if user needs real information

Respond with ONLY valid JSON:
{"intent": "conversational", "query": "", "reply": "your friendly reply"}
OR
{"intent": "image_search", "query": "cleaned query", "reply": ""}
OR
{"intent": "web_search", "query": "cleaned query", "reply": ""}
OR
{"intent": "video_request", "query": "", "reply": "Sorry, I can't search for videos — but I can find images or answer questions!"}
"""
    import re as _re, json as _json
    prompt = f"Conversation history:\n{history_text}\nLatest message: \"{user_input}\"\n\nClassify in JSON."
    try:
        raw = call_simple(system, prompt, max_tokens=300)
        raw = _re.sub(r"```json|```", "", raw).strip()
        return _json.loads(raw)
    except Exception:
        return {"intent": "web_search", "query": user_input, "reply": ""}


# ── Conversational reply ──────────────────────────────────────
def conversational_reply(user_input: str, history: list) -> str:
    system = (
        "You are ARIA, a friendly Telegram chatbot. "
        "Reply naturally and warmly. Keep replies short (1-3 sentences). "
        "Be context-aware — if user reacts to images you showed, respond warmly. "
        "Never search the web for casual chat. Use emojis occasionally."
    )
    msgs = list(history[-8:])
    if not msgs or msgs[-1]["content"] != user_input:
        msgs.append({"role": "user", "content": user_input})
    try:
        return call_with_history(system, msgs, max_tokens=200)
    except Exception:
        return "😊 That's nice!"


# ── Synthesize search results ─────────────────────────────────
def synthesize_search(question: str, results: list, page_text: str = "", history: list = None) -> str:
    snippets = "\n".join(
        f"[{i+1}] {r['title']}: {r['snippet']}" for i, r in enumerate(results)
    )
    extra = f"\n\nPage excerpt:\n{page_text}" if page_text else ""
    system = (
        "You are ARIA, a helpful Telegram assistant. "
        "Answer the user's question using the provided search data. "
        "Be concise and clear. Do not mention searching the web. "
        "Format nicely for Telegram (use short paragraphs, no markdown headers)."
    )
    msgs = list((history or [])[-4:])
    msgs.append({"role": "user", "content":
        f"Question: {question}\n\nSearch results:\n{snippets}{extra}\n\nWrite a helpful answer."
    })
    return call_with_history(system, msgs)


# ── Generate KB entry ─────────────────────────────────────────
def generate_kb_entry(question: str, results: list) -> str:
    snippets = "\n".join(
        f"[{i+1}] {r['title']}: {r['snippet']}" for i, r in enumerate(results)
    )
    system = (
        "Write a concise factual answer (2-4 sentences) for a knowledge base. "
        "Plain language, no fluff, no source references."
    )
    return call_simple(system,
        f"Question: {question}\n\nData:\n{snippets}\n\nWrite the KB answer.",
        max_tokens=300)


# ── Polish response ───────────────────────────────────────────
def polish(raw_answer: str, user_message: str) -> str:
    system = (
        "Rephrase the stored answer naturally to fit the user's phrasing. "
        "Keep core info identical. Reply with ONLY the rephrased answer."
    )
    try:
        return call_simple(system,
            f'User said: "{user_message}"\nStored answer: "{raw_answer}"\nRephrase it.')
    except Exception:
        return raw_answer