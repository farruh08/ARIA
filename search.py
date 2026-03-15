# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Search (Google + DuckDuckGo fallback)
# ═══════════════════════════════════════════════════════════════

import json, re, html, urllib.request, urllib.parse, urllib.error
import config


# ── Web search ────────────────────────────────────────────────
def google_search(query: str, num: int = 5) -> list:
    if not config.GOOGLE_API_KEY or not config.GOOGLE_CSE_ID:
        raise ValueError("Google keys not configured.")
    params = urllib.parse.urlencode({
        "key": config.GOOGLE_API_KEY, "cx": config.GOOGLE_CSE_ID,
        "q": query, "num": num,
    })
    url = f"https://www.googleapis.com/customsearch/v1?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "ARIA-Bot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        try:
            msg = json.loads(body).get("error", {}).get("message", body[:200])
        except Exception:
            msg = body[:200]
        raise ValueError(f"Google API {e.code}: {msg}")
    return [
        {
            "title":   html.unescape(item.get("title", "")),
            "snippet": html.unescape(item.get("snippet", "")),
            "link":    item.get("link", ""),
        }
        for item in data.get("items", [])
    ]


def duckduckgo_search(query: str, max_results: int = 5) -> list:
    params = urllib.parse.urlencode({"q": query, "kl": "wt-wt"})
    url = f"https://html.duckduckgo.com/html/?{params}"
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read().decode("utf-8", errors="ignore")
    results = []
    blocks = re.findall(
        r'class="result__title".*?<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>.*?'
        r'class="result__snippet"[^>]*>(.*?)</div>',
        raw, re.DOTALL
    )
    for link, title, snippet in blocks[:max_results]:
        title   = html.unescape(re.sub(r"<[^>]+>", "", title).strip())
        snippet = html.unescape(re.sub(r"<[^>]+>", "", snippet).strip())
        if title and snippet:
            results.append({"title": title, "snippet": snippet, "link": link})
    return results


def search_web(query: str) -> tuple[list, str]:
    """Try Google, fall back to DuckDuckGo. Returns (results, engine_name)."""
    if config.GOOGLE_API_KEY and config.GOOGLE_CSE_ID:
        try:
            results = google_search(query)
            if results:
                return results, "Google"
        except Exception:
            pass
    results = duckduckgo_search(query)
    return results, "DuckDuckGo"


def scrape_page(url: str, max_chars: int = 3000) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
        text = re.sub(r"<style[^>]*>.*?</style>", " ", raw, flags=re.DOTALL)
        text = re.sub(r"<script[^>]*>.*?</script>", " ", text, flags=re.DOTALL)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:max_chars]
    except Exception:
        return ""


# ── Image search ──────────────────────────────────────────────
def google_image_search(query: str, num: int = 4) -> list:
    if not config.GOOGLE_API_KEY or not config.GOOGLE_CSE_ID:
        raise ValueError("Google keys not configured.")
    params = urllib.parse.urlencode({
        "key": config.GOOGLE_API_KEY, "cx": config.GOOGLE_CSE_ID,
        "q": query, "searchType": "image", "num": num, "safe": "active",
    })
    url = f"https://www.googleapis.com/customsearch/v1?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "ARIA-Bot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        try:
            msg = json.loads(body).get("error", {}).get("message", body[:200])
        except Exception:
            msg = body[:200]
        raise ValueError(f"Google Image API {e.code}: {msg}")
    images = []
    for item in data.get("items", []):
        img = item.get("image", {})
        images.append({
            "url":   item.get("link", ""),
            "title": html.unescape(item.get("title", "")),
            "thumb": img.get("thumbnailLink", item.get("link", "")),
        })
    return images


def duckduckgo_image_search(query: str, max_results: int = 4) -> list:
    params = urllib.parse.urlencode({"q": query})
    url = f"https://duckduckgo.com/?{params}&iax=images&ia=images"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        html_content = resp.read().decode("utf-8", errors="ignore")
    vqd_match = re.search(r'vqd=([\d-]+)', html_content)
    if not vqd_match:
        return []
    vqd = vqd_match.group(1)
    params2 = urllib.parse.urlencode({
        "q": query, "vqd": vqd, "f": ",,,,,", "p": "1", "v7exp": "a", "o": "json",
    })
    img_url = f"https://duckduckgo.com/i.js?{params2}"
    req2 = urllib.request.Request(img_url, headers={
        "User-Agent": "Mozilla/5.0", "Referer": "https://duckduckgo.com/",
    })
    with urllib.request.urlopen(req2, timeout=10) as resp:
        data = json.loads(resp.read())
    images = []
    for item in data.get("results", [])[:max_results]:
        images.append({
            "url":   item.get("image", ""),
            "title": item.get("title", ""),
            "thumb": item.get("thumbnail", item.get("image", "")),
        })
    return images


def search_images(query: str) -> tuple[list, str]:
    """Try Google Images, fall back to DuckDuckGo. Returns (images, engine_name)."""
    if config.GOOGLE_API_KEY and config.GOOGLE_CSE_ID:
        try:
            images = google_image_search(query)
            if images:
                return images, "Google"
        except Exception:
            pass
    images = duckduckgo_image_search(query)
    return images, "DuckDuckGo"


def fetch_image_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.read()