import os
from typing import List, Optional, Dict, Any
from app.config.loader import Settings
from .providers.mock import MockProvider

try:
    from .providers.openai_provider import OpenAIProvider  # optional
except Exception:  # pragma: no cover
    OpenAIProvider = None  # type: ignore

class ClassifierService:
    def __init__(self, settings: Settings):
        self.settings = settings
        provider_env = os.getenv("PROVIDER", settings.provider)
        if provider_env == "openai" and OpenAIProvider is not None:
            self.provider = OpenAIProvider()
        else:
            self.provider = MockProvider()

    async def classify(self, task: str, text: str, request_id: Optional[str] = None) -> Dict[str, Any]:
        cfg = self.settings.tasks[task]
        prompt = cfg.prompt_template.format(text=text)
        raw = await self.provider.complete(prompt, request_id=request_id)
        label = self._normalize_and_validate(raw, cfg.labels)
        explanation = self._extract_explanation(raw, label)
        confidence = self._estimate_confidence(text=text, label=label, task=task)
        return {
            "task": task,
            "label": label,
            "raw_output": raw,
            "explanation": explanation,
            "confidence": confidence,
        }

    def _normalize_and_validate(self, raw: str, allowed: List[str]) -> str:
        candidate = raw.strip().lower().split()[0]
        if candidate not in [l.lower() for l in allowed]:
            # try to find any allowed label inside the text
            for l in allowed:
                if l.lower() in raw.lower():
                    candidate = l.lower()
                    break
        if candidate not in [l.lower() for l in allowed]:
            if any(l.lower() == "other" for l in allowed):
                return "other"
            raise ValueError(f"model_returned_invalid_label: '{raw}' not in {allowed}")
        return candidate

    def _extract_explanation(self, raw: str, label: str) -> str:
        lower = raw.lower()
        if lower.startswith(label):
            return raw[len(label):].strip(" -—:.") or f"Predicted {label}."
        return raw

    def _estimate_confidence(self, text: str, label: str, task: str) -> float:
        t = text.lower()
        if task == "imdb_sentiment":
            strong_pos = ["love", "great", "excellent", "awesome"]
            strong_neg = ["bad", "terrible", "awful", "hate"]
            if label == "positive" and any(k in t for k in strong_pos):
                return 0.95
            if label == "negative" and any(k in t for k in strong_neg):
                return 0.95
            return 0.6
        if task == "amazon_category":
            keywords = {
                "electronics": ["phone", "laptop", "usb", "charger"],
                "clothing": ["shirt", "jeans", "dress"],
                "home": ["sofa", "vacuum", "kettle"],
                "books": ["book", "novel", "author"],
            }
            for k, words in keywords.items():
                if label == k and any(w in t for w in words):
                    return 0.9
            return 0.5 if label != "other" else 0.4
        return 0.5
