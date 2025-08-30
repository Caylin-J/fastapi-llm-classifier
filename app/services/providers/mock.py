import asyncio
from typing import Optional
from .base import Provider

class MockProvider(Provider):
    '''A deterministic provider for offline testing.
    Heuristic: if 'love' or 'great' -> positive; if 'bad' or 'terrible' -> negative; else 'positive'.
    For amazon categories, naive keyword mapping with simple confidence scores.
    '''

    async def complete(self, prompt: str, request_id: Optional[str] = None) -> str:
        await asyncio.sleep(0)  # yield control
        lower = prompt.lower()
        # Simulate an LLM reply that may contain both a label and reasoning.
        if "category:" in lower:
            if any(k in lower for k in ["phone", "laptop", "usb", "charger"]):
                return "electronics — choosing electronics because the text mentions a device."
            if any(k in lower for k in ["shirt", "jeans", "dress"]):
                return "clothing — mentions apparel keywords."
            if any(k in lower for k in ["sofa", "vacuum", "kettle"]):
                return "home — references household items."
            if any(k in lower for k in ["book", "novel", "author"]):
                return "books — mentions reading material."
            return "other — unknown category, defaulting to other."
        # sentiment
        if any(k in lower for k in ["love", "great", "excellent", "awesome"]):
            return "positive because the language is clearly enthusiastic."
        if any(k in lower for k in ["bad", "terrible", "awful", "hate"]):
            return "negative due to strong negative sentiment words."
        return "positive by default when sentiment is unclear."
