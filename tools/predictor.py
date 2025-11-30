# ...existing code...
import json
import logging

try:
    import google.generativeai as genai
except Exception:
    genai = None

# Safe import of settings — avoid ImportError on partial/circular imports
try:
    import config.settings as settings
    GEMINI_API_KEY = getattr(settings, "GEMINI_API_KEY", None)
except Exception:
    GEMINI_API_KEY = None

log = logging.getLogger(__name__)

class ChurnPredictor:
    def __init__(self):
        # lazy configure; avoid network calls at import time
        self._configured = False
        self._model = None

    def _configure(self):
        if self._configured:
            return
        self._configured = True
        if genai and GEMINI_API_KEY:
            try:
                genai.configure(api_key=GEMINI_API_KEY)
                try:
                    self._model = genai.GenerativeModel("gemini-1.5-flash")
                except Exception:
                    self._model = None
            except Exception as e:
                log.warning("Gemini configure failed: %s", e)
                self._model = None
        else:
            self._model = None

    def _call_gemini(self, prompt: str) -> str:
        """Try common genai call patterns and return plain text."""
        if not genai or not GEMINI_API_KEY:
            raise RuntimeError("Gemini SDK/key not available")
        try:
            if self._model is not None:
                for method in ("generate_content", "generate", "create"):
                    func = getattr(self._model, method, None)
                    if callable(func):
                        resp = func(prompt)
                        text = getattr(resp, "text", None) or getattr(resp, "content", None)
                        if text:
                            return text
                        if isinstance(resp, dict):
                            for key in ("text", "output", "content"):
                                if key in resp and isinstance(resp[key], str):
                                    return resp[key]
                            cand = resp.get("candidates") or resp.get("outputs")
                            if cand and isinstance(cand, list) and cand:
                                first = cand[0]
                                if isinstance(first, dict):
                                    return first.get("content") or first.get("text") or json.dumps(first)
                                if isinstance(first, str):
                                    return first
            gen_fn = getattr(genai, "generate", None) or getattr(genai, "generative", None)
            if callable(gen_fn):
                resp = gen_fn(model="gemini-1.5-flash", prompt=prompt)
                if isinstance(resp, dict):
                    text = resp.get("text") or resp.get("output") or resp.get("content")
                    if text:
                        return text
                    cand = resp.get("candidates") or resp.get("outputs")
                    if cand and isinstance(cand, list) and cand:
                        first = cand[0]
                        if isinstance(first, dict):
                            return first.get("content") or first.get("text") or json.dumps(first)
                        if isinstance(first, str):
                            return first
                text = getattr(resp, "text", None) or getattr(resp, "content", None)
                if text:
                    return text
        except Exception as e:
            log.debug("Gemini call failed: %s", e)
            raise RuntimeError("Gemini call failed") from e

        raise RuntimeError("Gemini returned no usable text")

    def _fallback_decision(self, user_data) -> str:
        """Return a JSON string decision when Gemini is unavailable."""
        try:
            lf = int(user_data.get("LoginFrequency", 0))
            es = int(user_data.get("EngagementScore", 0))
        except Exception:
            lf, es = 0, 0
        decision = "Likely to churn" if (lf < 2 or es < 5) else "Not likely to churn"
        reason = "low activity" if decision.startswith("Likely") else "stable engagement"
        return json.dumps({"decision": decision, "reason": reason})

    def predict(self, user_data):
        """Return a JSON string or plain text describing churn decision."""
        self._configure()
        prompt = f"""
You are a churn prediction AI. Respond ONLY in JSON with keys 'decision' and 'reason'.

USER DATA:
{json.dumps(user_data)}
"""
        if (self._model is not None) or (genai and GEMINI_API_KEY):
            try:
                text = self._call_gemini(prompt)
                try:
                    parsed = json.loads(text)
                    return json.dumps(parsed)
                except Exception:
                    start = text.find("{")
                    end = text.rfind("}") + 1
                    if start != -1 and end > start:
                        snippet = text[start:end]
                        try:
                            parsed = json.loads(snippet)
                            return json.dumps(parsed)
                        except Exception:
                            return text
                return text
            except Exception:
                log.info("Using fallback decision due to Gemini failure")
                return self._fallback_decision(user_data)
        return self._fallback_decision(user_data)
# ...existing code...