# ARIA Telegram Bot

Adaptive Response Intelligence Agent — self-learning Telegram bot.

## Project Structure

```
aria_bot/
├── main.py            ← Entry point, starts the bot
├── config.py          ← All keys and settings
├── knowledge.py       ← Knowledge base (load/save/search rules)
├── ai.py              ← Claude API: intent, chat, synthesis
├── search.py          ← Google + DuckDuckGo web & image search
├── session.py         ← Per-user conversation history
├── handlers_admin.py  ← Admin commands & FSM flows
├── handlers_chat.py   ← User chat handler & pipeline
├── requirements.txt
└── knowledge_base.json  ← Auto-created when first rule is saved
```

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your API keys in config.py
```python
ANTHROPIC_KEY  = "sk-ant-..."   # console.anthropic.com
GOOGLE_API_KEY = "AIza..."      # console.cloud.google.com
GOOGLE_CSE_ID  = "..."          # programmablesearchengine.google.com
```
Or set them live via the bot: /admin → Set Keys

### 3. Run
```bash
python main.py
```

---

## Admin Commands

Send `/admin` to get the admin panel with buttons:

| Button | What it does |
|--------|-------------|
| 📚 View KB | List all knowledge base rules |
| ➕ Add Rule | Add a trigger + answer pair |
| 🗑 Delete Rule | Remove a rule by key |
| 🔑 Set Anthropic Key | Update API key (message is auto-deleted) |
| 🔍 Set Google Keys | Update Google API key + CSE ID |
| 📊 Stats | Show key status and KB count |

### Auto-training review
When ARIA learns something from the web, it sends the admin a message like:

> 🤖 Auto-learned answer
> ❓ Q: what is photosynthesis
> 💬 A: Photosynthesis is the process...
> [✅ Approve] [✏️ Correct] [🗑 Discard]

### Teaching unknown questions
When a user asks something ARIA can't answer and search also fails, the admin gets:

> ❓ Unknown question from user
> 👤 User: @username
> 💬 Question: ...
> Please send the standard answer to teach ARIA:

Just reply with the answer — ARIA saves it and sends it to the user automatically.

---

## How the bot processes messages

```
User message
     ↓
Analyze intent (Claude API or keyword fallback)
     ↓
  "conversational" → Reply naturally with context
  "image_search"   → Google/DDG images → send as photos
  "web_search"     → Check KB → web search → Claude synthesis
                     → Auto-save to KB → notify admin to review
  "video_request"  → Politely decline
```

---

## Google Keys Setup

1. **API Key**: console.cloud.google.com → Enable "Custom Search API" → Credentials → Create API Key
2. **CSE ID**: programmablesearchengine.google.com → New engine → Search entire web → Copy "Search engine ID"

Free tier: 100 searches/day.