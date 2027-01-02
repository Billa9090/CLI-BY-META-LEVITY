import json
import os
from typing import Any, Dict
from uctp.providers.base import NormalizedPlan, ProviderAdapter, ProviderCapabilities


class GeminiProviderAdapter(ProviderAdapter):
    """Gemini provider adapter (lazy SDK import, Gate 7)."""

    def __init__(self, api_key: str | None = None, model: str = "gemini-3.5-flash-lite"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        self.model = model

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(name="gemini", supports_json=True, supports_vision=True, supports_tools=True)

    def plan_task(self, request_text: str, target_url: str, context: Dict[str, Any] | None = None) -> NormalizedPlan:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=self.api_key)
        prompt = (
            f"Return JSON with key 'steps' (list of {{action, selector, value, url}}) for task: {request_text} "
            f"on target URL: {target_url}. Allowed actions: navigate, links, click, fill, select, read, snapshot. Understand the user's task even if it is written in Hindi, Hinglish, broken English, without commas or full stops, or in short words. First understand what they want, then make steps. Always start with navigate, then links to read real links on the page, then click only a link that was seen. If target URL is given, navigate there. If target URL is empty, choose the best well-known website for this task yourself, prefer the direct website for the task (for example a shopping, property, government or information site) and NEVER use google.com, Google blocks automated search with a robot check. For used items or price comparison in India, use a direct site like olx.in or quikr.com and navigate to its real homepage URL. Never invent a fake website. If they ask for information, data, list, names, dates or details from the page, add a read step. If they ask for a photo or snapshot, or if no snapshot is mentioned, add snapshot at the end. For click, use a simple selector like a[href*='word'] or text selector. For search or typing, navigate directly to the category listing page URL of that site instead of using its home page search box, then read the listings. Keep steps few and in correct order."
        )
        resp = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        data = json.loads(resp.text)
        steps = data if isinstance(data, list) else data.get("steps", [])
        return NormalizedPlan(provider="gemini", steps=steps, raw_summary=resp.text[:200])
