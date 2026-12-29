"""LLM layer: free APIs only, mock/demo fallback. No paid key required.

Provider chain (first configured that succeeds wins):
  1. Groq        free tier  - GROQ_API_KEY        (console.groq.com)
  2. Gemini      free tier  - GEMINI_API_KEY      (aistudio.google.com/apikey)
                              or GOOGLE_API_KEY
  3. OpenRouter  :free models - OPENROUTER_API_KEY (openrouter.ai/keys)
  4. Ollama      local, no key - set OLLAMA_ENABLED=1 (ollama.com)
  5. Mock/demo   deterministic, always works offline

All four speak the OpenAI chat-completions format, so one helper serves all.
Set LLM_PROVIDER=groq|gemini|openrouter|ollama|mock to force one provider
(mock is still the fallback if it fails). Keys can go in a .env file in the
project root (see .env.example) or in real environment variables.
Any failure falls through to the next provider, then mock, so the demo
never breaks in an interview.
"""
import json
import os
import urllib.request
from pathlib import Path

SYSTEM_PROMPT = (
    "You are an AI interview coach. Answer in strict JSON only. "
    "Be specific, measurable, and honest about skill gaps."
)

# name -> (base_url, key env vars, default model, model env var)
PROVIDERS = {
    "groq": ("https://api.groq.com/openai/v1", ("GROQ_API_KEY",),
             "llama-3.3-70b-versatile", "GROQ_MODEL"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai",
               ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
               "gemini-2.5-flash", "GEMINI_MODEL"),
    "openrouter": ("https://openrouter.ai/api/v1", ("OPENROUTER_API_KEY",),
                   "meta-llama/llama-3.3-70b-instruct:free", "OPENROUTER_MODEL"),
    "ollama": (None, (), "llama3.2", "OLLAMA_MODEL"),  # base from OLLAMA_BASE_URL
}
CHAIN = ["groq", "gemini", "openrouter", "ollama"]


def _load_dotenv():
    """Tiny .env loader (no dependency): project root or cwd, never overrides env."""
    for path in (Path.cwd() / ".env", Path(__file__).resolve().parent.parent / ".env"):
        try:
            for line in path.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    os.environ.setdefault(key.strip(), value.strip().strip("'\""))
            return
        except OSError:
            continue


_load_dotenv()


def build_context(resume: str, jd: str, retrieved: list, token_budget: int = 1200) -> str:
    """Context engineering: priority-pack JD > retrieved docs > resume, truncating to budget."""
    parts = [f"[JOB DESCRIPTION]\n{jd.strip()}"]
    for r in retrieved:
        parts.append(f"[RETRIEVED: {r.get('title') or r.get('id')}]\n{r.get('text') or r.get('question', '')}")
    parts.append(f"[RESUME]\n{resume.strip()}")
    ctx, used = [], 0
    for p in parts:
        words = p.split()
        if used + len(words) > token_budget:
            words = words[: max(token_budget - used, 0)]
        if words:
            ctx.append(" ".join(words))
            used += len(words)
    return "\n\n".join(ctx)


def _post(url, payload, headers, timeout=30):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def _configured(name: str):
    """Return (base_url, api_key, model) if provider is set up, else None."""
    base, key_vars, default_model, model_var = PROVIDERS[name]
    model = os.getenv(model_var, default_model)
    if name == "ollama":
        # Only try local Ollama when explicitly enabled, so mock mode stays instant.
        if os.getenv("OLLAMA_ENABLED") not in ("1", "true", "yes") \
                and os.getenv("LLM_PROVIDER", "").lower() != "ollama":
            return None
        return (os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
                "ollama", model)  # key ignored by Ollama, required by the format
    key = next((os.getenv(v) for v in key_vars if os.getenv(v)), None)
    return (base, key, model) if key else None


def provider_status() -> dict:
    """Which free providers are configured (names/models only, never keys)."""
    status = {}
    for name in CHAIN:
        cfg = _configured(name)
        status[name] = cfg[2] if cfg else None
    status["mock"] = "always available (fallback)"
    return status


def _call(name: str, prompt: str) -> str:
    base, key, model = _configured(name)
    out = _post(f"{base.rstrip('/')}/chat/completions",
                {"model": model,
                 "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                              {"role": "user", "content": prompt}]},
                {"Authorization": f"Bearer {key}"},
                timeout=15 if name == "ollama" else 30)
    return out["choices"][0]["message"]["content"]


def generate(prompt: str) -> dict:
    """Return {'provider': ..., 'model': ..., 'text': ...}; mock if nothing works."""
    forced = os.getenv("LLM_PROVIDER", "").lower()
    if forced == "mock":
        return {"provider": "mock/demo (forced)", "text": _mock(prompt)}
    order = [forced] if forced in PROVIDERS else CHAIN
    errors = {}
    for name in order:
        cfg = _configured(name)
        if not cfg:
            continue
        try:
            return {"provider": name, "model": cfg[2], "text": _call(name, prompt)}
        except Exception as e:  # free tiers throttle: fall through, never break
            errors[name] = str(e)
    result = {"provider": "mock/demo (no free API configured)" if not errors
              else "mock/demo (free APIs failed, fell back)",
              "text": _mock(prompt)}
    if errors:
        result["errors"] = errors
    return result


def _mock(prompt: str) -> str:
    return json.dumps({"summary": "Demo mode: deterministic multi-agent analysis below. "
                                  "Add a free GROQ_API_KEY, GEMINI_API_KEY or "
                                  "OPENROUTER_API_KEY (or run Ollama locally) "
                                  "for live LLM coaching.",
                       "prompt_chars": len(prompt)})
