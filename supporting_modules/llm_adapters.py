"""Real API adapters for the System-2 (S2) language models, with cached answers and quota guards.

Endpoint and protocol
  Requests are sent to Google's OpenAI-compatible Gemini chat endpoint:
      POST {S1S2_LLM_API_BASE}/chat/completions
  with the default base  https://generativelanguage.googleapis.com/v1beta/openai/
  and a bearer token (a Google AI Studio API key). Each request sends one user message,
  temperature 0.0, and no thinking-budget or tool configuration, so the model's default
  reasoning behaviour applies.

Profiles (set in PROFILES below)
  "cheap"     gemini-3.1-flash-lite  USD 0.25 per 1M input tokens, 1.50 per 1M output tokens
  "frontier"  gemini-3.8-flash        USD 0.75 per 1M input tokens, 3.75 per 1M output tokens
  Both prices are Google's Standard paid-tier rates. The free tier is listed at no charge for
  both models. The frontier model's promotional rate is listed as valid through 2026-12-31.
  Prices were checked against Google's pricing page (archived copy dated 24 October 2026, the
  first week of the experiments, and the live page on 4 November 2026). See
  FINAL_SUBMISSION/GEMINI_PRICING_AUDIT.md. Output prices include thinking tokens, per the
  pricing page.

Configuration (environment variables; config_keys.txt and .env are read by load_env())
  S1S2_LLM_API_BASE       default https://generativelanguage.googleapis.com/v1beta/openai/
  S1S2_LLM_API_KEY        bearer token (a Gemini key starts with AIza...); GEMINI_API_KEY also accepted
  S1S2_S2CHEAP_MODEL      default gemini-3.1-flash-lite (profile "cheap")
  S1S2_S2CHEAP_PRICE_IN   USD per 1M input tokens  (default 0.25, profile value)
  S1S2_S2CHEAP_PRICE_OUT  USD per 1M output tokens (default 1.50, profile value)
  S1S2_S2FRONTIER_MODEL      default gemini-3.8-flash (profile "frontier")
  S1S2_S2FRONTIER_PRICE_IN   default 0.75 (profile value)
  S1S2_S2FRONTIER_PRICE_OUT  default 3.75 (profile value)
  S1S2_LLM_RPM            max requests per minute (default 10; the cheap profile is paced at 12/min
                          in usage_limits.md, and UG.MIN_GAP_S applies a per-model gap)
  S1S2_JEV_API_BASE / S1S2_JEV_API_KEY / S1S2_JEV_MODEL   Jev slot. Not used by any reported result.

Retries and errors
  There is one HTTP attempt per predict() call (no automatic retry). Before every attempt the
  usage guard reserves a ledger entry and raises if the daily cap for that model is reached. On HTTP
  429, 500, 502 or 503 the adapter waits 60 seconds and re-raises the HTTPError; the caller records
  the item as an error and counts it as wrong. A 429 whose body reports "limit: 0" (no free quota
  for the model) is re-raised at once. Failed attempts are still recorded in the ledger and count
  against the daily quota, but a failed attempt returns no usage, so it has no token-based cost.

Cost accounting
  cost = prompt_tokens * price_in + completion_tokens * price_out, using the usage object of the
  response. If a response has no usage object, token counts fall back to characters divided by 4,
  which is an estimate. The stored cost is a list-price estimate computed from the configured
  price. It is not a charge record. Whether any charge was made depends on the billing status
  of the AI Studio project, which this sandbox cannot see (see GEMINI_PRICING_AUDIT.md).

Caching
  Every live call is appended to logs/live_cache.jsonl, keyed by (model, item, contract, prompt
  hash). Re-runs reuse cached answers at their original recorded cost and latency, so an interrupted
  run does not pay twice.
"""
import json
import os
import time
import hashlib
import urllib.request
import urllib.error

from bench import Contract, Item
from adapters import BaseAdapter, MechanismOutput, InadmissibleContract
import usage_guard as UG

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(ROOT, "logs", "live_cache.jsonl")

DEFAULT_BASE = "https://generativelanguage.googleapis.com/v1beta/openai/"

# Standard paid-tier prices (USD per 1M tokens) from Google's Gemini API pricing page, checked against
# the archived copy of 24 October 2026 and the live page of 4 November 2026. Override via env.
PROFILES = {
    "cheap": {
        "env": "S1S2_S2CHEAP_",
        "model": "gemini-3.1-flash-lite",
        "price_in": 0.25, "price_out": 1.50,
    },
    "frontier": {
        "env": "S1S2_S2FRONTIER_",
        "model": "gemini-3.8-flash",
        "price_in": 0.75, "price_out": 3.75,
    },
}


def load_env(path=None):
    """Load KEY=VALUE lines from config_keys.txt (visible) and .env (hidden).
    Reads both, in that order. Existing environment variables win. Blank values are skipped."""
    paths = [path] if path else [os.path.join(ROOT, "config_keys.txt"),
                                 os.path.join(ROOT, ".env")]
    loaded = {}
    for p in paths:
        if not os.path.exists(p):
            continue
        with open(p) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip().strip('"').strip("'")
                if not v:
                    continue
                if k and k not in os.environ:
                    os.environ[k] = v
                loaded[k] = v
    return loaded


class APINotConfigured(Exception):
    pass


class OpenAICompatLLM(BaseAdapter):
    """Any OpenAI-compatible chat endpoint, with cost accounting from token usage."""

    def __init__(self, name=None, api_base=None, api_key=None, model=None,
                 price_in=None, price_out=None, timeout=120, profile=None,
                 rpm=None, use_cache=True):
        load_env()
        prof = PROFILES.get(profile, {}) if profile else {}
        prefix = prof.get("env", "S1S2_LLM_")

        def _p(key, default):
            return os.environ.get(prefix + key) or os.environ.get("S1S2_LLM_" + key, default)

        self.api_base = api_base or os.environ.get("S1S2_LLM_API_BASE") or DEFAULT_BASE
        self.api_key = api_key or os.environ.get("S1S2_LLM_API_KEY") \
            or os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENAI_API_KEY")
        self.model = model or _p("MODEL", prof.get("model", "gpt-4o-mini"))   # fallback model/prices below apply only when no profile is given; the reported experiments always use a profile
        self.price_in = float(price_in if price_in is not None else
                              _p("PRICE_IN", prof.get("price_in", 0.15))) / 1e6
        self.price_out = float(price_out if price_out is not None else
                               _p("PRICE_OUT", prof.get("price_out", 0.60))) / 1e6
        self.timeout = timeout
        self.rpm = float(rpm or os.environ.get("S1S2_LLM_RPM", 10))
        self.use_cache = use_cache
        self.name = name or f"LLM:{self.model}"
        self.n_calls = 0          # live network calls this session
        self.n_cached = 0         # cache hits this session
        self._last_call = 0.0
        self._cache = _load_cache() if use_cache else {}

    def available(self) -> bool:
        return bool(self.api_base and self.api_key)

    def _prompt(self, contract: Contract, item: Item):
        if contract.output_type in ("choice", "nullable"):
            ls = contract.label_space or []
            return (f"Answer with exactly one label from: {ls}. "
                    f"Reply with only the label, nothing else.\n"
                    f"Question: {item.prompt}\nAnswer:")
        if contract.output_type == "label_rationale":
            ls = contract.label_space or []
            return (f"First give one label from {ls}, then ' — ' and a one-sentence rationale.\n"
                    f"Question: {item.prompt}\nAnswer:")
        return item.prompt

    def _throttle(self):
        if self.rpm <= 0:
            return
        min_gap = 60.0 / self.rpm
        wait = self._last_call + min_gap - time.time()
        if wait > 0:
            time.sleep(wait)

    def _http(self, body: dict):
        """POST with guard + backoff. Every attempt (incl. failures) is reserved in the ledger
        BEFORE it is sent, and counts against the daily cap. One attempt per call."""
        data = json.dumps(body).encode()
        url = self.api_base.rstrip("/") + "/chat/completions"
        ukey = f"gemini:{self.model}"
        last = None
        for attempt in range(1):   # ONE try per row (quota-safe); busy errors pause 60 s
            UG.reserve(ukey, note=f"attempt {attempt + 1}")      # raises QuotaExceeded at cap
            gap = UG.MIN_GAP_S.get(ukey, 60.0 / max(self.rpm, 1))
            wait = self._last_call + gap - time.time()
            if wait > 0:
                time.sleep(wait)
            self._last_call = time.time()
            req = urllib.request.Request(url, data=data, headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"})
            try:
                resp = json.loads(urllib.request.urlopen(req, timeout=self.timeout).read())
                UG.close(ukey, "ok")
                self.n_calls += 1
                return resp
            except urllib.error.HTTPError as e:
                UG.close(ukey, f"http{e.code}")
                last = e
                if e.code in (429, 500, 502, 503):
                    if e.code == 429 and "limit: 0" in str(e.read()[:2000]):
                        raise   # model has no free quota at all: never retry
                    time.sleep(60.0)   # busy/overloaded: pause before the caller moves on
                    continue
                raise
        raise last

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        if not self.available():
            raise APINotConfigured(
                "No API key. Set S1S2_LLM_API_KEY (or GEMINI_API_KEY) in s1s2bench/.env")
        prompt = self._prompt(contract, item)
        key = hashlib.md5(f"{self.model}|{item.id}|{contract.output_type}|{prompt}".encode()).hexdigest()
        if self.use_cache and key in self._cache:
            self.n_cached += 1
            c = self._cache[key]
            return MechanismOutput(c["answer"], c.get("confidence"), c["cost_usd"],
                                   c["latency_ms"],
                                   {"kind": "LLM", "real": True, "cached": True,
                                    "model": self.model, "usage": c.get("usage")})

        t0 = time.time()
        resp = self._http({
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
        })
        dt = (time.time() - t0) * 1000
        text = resp["choices"][0]["message"]["content"] or ""
        usage = resp.get("usage", {})
        tin = usage.get("prompt_tokens", len(prompt) // 4)
        tout = usage.get("completion_tokens", len(text) // 4)
        cost = tin * self.price_in + tout * self.price_out
        out = MechanismOutput(text.strip(), None, cost, dt,
                              {"kind": "LLM", "real": True, "model": self.model,
                               "usage": {"prompt_tokens": tin, "completion_tokens": tout}})
        if self.use_cache:
            self._cache[key] = {"answer": out.answer, "confidence": out.confidence,
                                "cost_usd": out.cost_usd, "latency_ms": out.latency_ms,
                                "usage": out.meta.get("usage")}
            _append_cache(key, self._cache[key])
        return out


def _load_cache():
    cache = {}
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH) as f:
            for line in f:
                try:
                    d = json.loads(line)
                    cache[d["key"]] = d["val"]
                except (json.JSONDecodeError, KeyError):
                    continue
    return cache


def _append_cache(key, val):
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    with open(CACHE_PATH, "a") as f:
        f.write(json.dumps({"key": key, "val": val}) + "\n")


def build_s2(profile: str) -> OpenAICompatLLM:
    """Build a named S2 profile ('cheap' | 'frontier'). Raises APINotConfigured if no key."""
    m = OpenAICompatLLM(profile=profile,
                        name=f"LLM-{profile}:{PROFILES.get(profile, {}).get('model', '?')}")
    if not m.available():
        raise APINotConfigured(
            f"S2 profile '{profile}' has no API key. Open s1s2bench/config_keys.txt and fill "
            f"S1S2_LLM_API_KEY (a Google AI Studio key works).")
    return m


JEV_DEFAULT_BASE = "https://jev-ai.pro/api"   # from https://jev-ai.pro/docs (Base URL)
JEV_PRICE_IN_USD_PER_M = 0.042                  # list price of the TypeSafe model; ESTIMATE


class JevError(Exception):
    """Jev API failure, with the documented HTTP status."""
    def __init__(self, status, message, retry_after=None):
        super().__init__(f"Jev HTTP {status}: {message}")
        self.status = status
        self.retry_after = retry_after


class JevAdapter(BaseAdapter):
    """Jev AI decision API — follows https://jev-ai.pro/docs.

    Endpoint : POST {base}/v1/systemone   (base = https://jev-ai.pro/api)
    Body     : {"model", "state", "questions"}; each question {"type","instructions","criteria"}
    Answer   : answers[qid] = {"type":"choice","choice":..,"probabilities":{..},"confidence":..}
    Auth     : Authorization: Bearer <JEV_AI_API_KEY>  (server-side only, never logged)

    Retry policy (docs, #errors): decision POSTs are NOT retried automatically, because an
    outcome can be uncertain after a timeout. The single exception is 429, where we wait
    for Retry-After once and resend.

    Scope: only typed choice contracts. label_rationale / free_text are inadmissible here.
    """
    name = "Jev"
    QID = "label"

    def __init__(self, api_base=None, api_key=None, model=None, timeout=60, use_cache=True):
        load_env()
        self.api_base = (api_base or os.environ.get("S1S2_JEV_API_BASE") or JEV_DEFAULT_BASE).rstrip("/")
        self.api_key = (api_key or os.environ.get("JEV_AI_API_KEY")
                        or os.environ.get("S1S2_JEV_API_KEY"))
        self.model = model or os.environ.get("S1S2_JEV_MODEL") or "jev-latest"
        self.price_in = float(os.environ.get("S1S2_JEV_PRICE_IN", JEV_PRICE_IN_USD_PER_M)) / 1e6
        self.timeout = timeout
        self.use_cache = use_cache
        self.n_calls = 0
        self.n_cached = 0
        self._cache = _load_cache() if use_cache else {}

    # ---- configuration -------------------------------------------------------
    def available(self) -> bool:
        return bool(self.api_key)

    def endpoint(self) -> str:
        return self.api_base + "/v1/systemone"

    def models_url(self) -> str:
        return self.api_base + "/v1/models"

    def _require_key(self):
        if not self.available():
            raise APINotConfigured(
                "No Jev key. Set JEV_AI_API_KEY (or S1S2_JEV_API_KEY) in s1s2bench/config_keys.txt")

    # ---- transport -----------------------------------------------------------
    def _request(self, method, url, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        })
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            try:
                msg = json.loads(raw).get("error", {}).get("message", raw)
            except (json.JSONDecodeError, AttributeError):
                msg = raw
            ra = e.headers.get("Retry-After")
            raise JevError(e.code, str(msg)[:300],
                           retry_after=float(ra) if ra and ra.replace('.', '', 1).isdigit() else None) from None

    def list_models(self):
        """GET /v1/models — authenticated, runs NO inference, costs no balance."""
        self._require_key()
        resp = self._request("GET", self.models_url())
        return [m.get("name") for m in resp.get("models", [])]

    # ---- request / response shape --------------------------------------------
    def _build_body(self, prompt: str, contract: Contract) -> dict:
        if contract.output_type != "choice":
            raise InadmissibleContract(
                f"Jev supports typed choice contracts only, not '{contract.output_type}'")
        labels = list(contract.label_space or [])
        if not (2 <= len(labels) <= 255):
            raise InadmissibleContract("Jev choice needs 2-255 options")
        return {
            "model": self.model,
            "state": prompt,
            "questions": {
                self.QID: {
                    "type": "choice",
                    "instructions": "Choose the single label that best fits the input.",
                    "criteria": {lab: None for lab in labels},
                }
            },
        }

    # ---- prediction ----------------------------------------------------------
    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        body = self._build_body(item.prompt, contract)   # raises InadmissibleContract early
        self._require_key()
        key = hashlib.md5(f"jev|{self.model}|{item.id}|{contract.output_type}|"
                          f"{','.join(contract.label_space or [])}|{item.prompt}".encode()).hexdigest()
        if self.use_cache and key in self._cache:
            self.n_cached += 1
            c = self._cache[key]
            return MechanismOutput(c["answer"], c["confidence"], c["cost_usd"], c["latency_ms"],
                                   {"kind": "S1", "real": True, "cached": True, "model": c["model"],
                                    "probabilities": c.get("probabilities"),
                                    "cost_basis": "estimate"})

        t0 = time.time()
        UG.reserve("jev", note=f"model={self.model}")          # lifetime cap; raises at cap
        try:
            resp = self._request("POST", self.endpoint(), body)
            UG.close("jev", "ok")
        except JevError as e:
            UG.close("jev", f"http{e.status}")
            if e.status == 429 and e.retry_after is not None:
                time.sleep(min(60.0, e.retry_after))
                UG.reserve("jev", note="429 resend")
                resp = self._request("POST", self.endpoint(), body)   # one resend only
                UG.close("jev", "ok-after-429")
            else:
                raise
        self.n_calls += 1
        dt = (time.time() - t0) * 1000

        ans = (resp.get("answers") or {}).get(self.QID)
        if not ans or ans.get("type") != "choice":
            raise JevError(200, f"unexpected answer shape: {str(resp)[:200]}")
        usage = resp.get("usage") or {}
        tin = usage.get("input_tokens", len(prompt_text(item)) // 4)
        cost = tin * self.price_in                      # ESTIMATE; Jev bills in balance tokens
        out = MechanismOutput(
            str(ans.get("choice")), ans.get("confidence"), cost, dt,
            {"kind": "S1", "real": True, "model": resp.get("model"),
             "probabilities": ans.get("probabilities"),
             "usage": {"input_tokens": tin, "output_tokens": usage.get("output_tokens", 0)},
             "cost_basis": "estimate"})
        if self.use_cache:
            self._cache[key] = {"answer": out.answer, "confidence": out.confidence,
                                "cost_usd": cost, "latency_ms": dt, "model": out.meta["model"],
                                "probabilities": out.meta["probabilities"]}
            _append_cache(key, self._cache[key])
        return out


def prompt_text(item: Item) -> str:
    return item.prompt
