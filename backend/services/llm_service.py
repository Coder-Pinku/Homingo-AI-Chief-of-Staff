"""One interface for Gemini, OpenAI, or no LLM at all (agents fall back to rules)."""
import os, json, re
import httpx
from security.permissions import redact

PROVIDER = lambda: os.getenv("LLM_PROVIDER", "mock").lower()


def _gemini(system: str, prompt: str, as_json: bool) -> str:
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    if as_json:
        body["generationConfig"] = {"responseMimeType": "application/json"}
    r = httpx.post(url, params={"key": os.getenv("GEMINI_API_KEY")}, json=body, timeout=40)
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]


def _openai(system: str, prompt: str, as_json: bool) -> str:
    body = {"model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}
    if as_json:
        body["response_format"] = {"type": "json_object"}
    r = httpx.post("https://api.openai.com/v1/chat/completions", json=body, timeout=40,
                   headers={"Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}"})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def _call(system: str, prompt: str, as_json: bool) -> str | None:
    p = PROVIDER()
    if p == "mock":
        return None
    prompt = redact(prompt)  # never send card/SSN/account numbers to a third party
    try:
        return _gemini(system, prompt, as_json) if p == "gemini" else _openai(system, prompt, as_json)
    except Exception as e:  # network/quota/etc -> agents use rule-based fallback
        print(f"[llm] {p} failed: {e}")
        return None


def ask_text(system: str, prompt: str) -> str | None:
    return _call(system, prompt, False)


def ask_json(system: str, prompt: str) -> dict | None:
    raw = _call(system + "\nRespond with a single valid JSON object only.", prompt, True)
    if not raw:
        return None
    try:
        return json.loads(re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip())
    except json.JSONDecodeError:
        return None
