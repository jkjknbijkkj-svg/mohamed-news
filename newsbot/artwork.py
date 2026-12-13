"""Collage artwork for the torn-paper news style, drawn by a Gemini image model.

The headline is never drawn by the model: the template writes it in Cairo on top
of the picture. When the model is busy, out of quota or turned off, the template
falls back to its own paper-collage drawing, so a post never fails because of
the artwork.
"""

from __future__ import annotations

import base64
import io
import logging
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from PIL import Image

from .config import Settings, redact
from .state import State

log = logging.getLogger(__name__)
PACIFIC = ZoneInfo("America/Los_Angeles")
ART_DAILY_BUDGET = 6

MOTIFS = {
    "ai": "a calm human profile facing a glowing paper circuit pattern, cut-out neural network lines",
    "ecommerce": "paper shopping bags, stacked parcels and a small delivery van cut from paper",
    "companies": "a skyline of brutalist office towers and a rising stair of concrete blocks",
}
VISUAL_MOTIFS = {
    "chip": "a computer chip", "robot": "a robot head", "phone": "a smartphone",
    "cart": "a shopping cart", "parcel": "stacked delivery parcels", "money": "banknotes and coins",
    "chart_up": "a rising bar chart", "chart_down": "a falling bar chart",
    "deal": "a signed agreement document", "factory": "a factory with chimneys", "car": "a car",
    "rocket": "a rocket and a planet", "globe": "a world globe", "lock": "a padlock",
    "energy": "a lightning bolt and a battery", "city": "office towers", "people": "a crowd of people",
    "health": "a medical cross and a pill",
}
DEFAULT_MOTIF = "brutalist concrete arches and a lone figure looking at a huge red sun"

PROMPT = (
    "Abstract torn-paper collage artwork with a handmade analog look. "
    "Several layers of torn paper are pasted on top of each other: crumpled off-white paper, "
    "bold red paper, deep black paper and grey paper with a concrete texture. "
    "Every layer has rough fibrous white torn edges, visible wrinkles, creases and crumpled "
    "paper texture, and soft shadows where the layers overlap. "
    "Subject, shown clearly as paper cut-outs: {motif}. The story is about: {story}. "
    "Add a large torn red circle like a sun. "
    "Minimal brutalist composition, editorial poster mood. "
    "Strict palette: off-white #ece6da, red #d0201b, black #111111, concrete grey. "
    "Keep the upper third mostly plain crumpled off-white paper. "
    "No text, no letters, no numbers, no words, no logos, no watermark, no frame."
)


def _quota_date() -> str:
    return datetime.now(PACIFIC).date().isoformat()


def _extract_image(response: Any) -> bytes | None:
    for candidate in getattr(response, "candidates", None) or []:
        content = getattr(candidate, "content", None)
        for part in getattr(content, "parts", None) or []:
            inline = getattr(part, "inline_data", None)
            data = getattr(inline, "data", None) if inline else None
            if data:
                return base64.b64decode(data) if isinstance(data, str) else bytes(data)
    return None


def _to_data_uri(raw: bytes) -> str:
    image = Image.open(io.BytesIO(raw)).convert("RGB")
    image.thumbnail((1400, 1400))
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def generate_collage_art(
    settings: Settings, state: State, category: str, story: str = "", visual: str = ""
) -> str:
    """Return a data URI of the collage picture, or "" to use the built-in drawing."""
    model = (settings.gemini_image_model or "").strip()
    if not model or model.lower() == "off" or not settings.gemini_api_key:
        return ""
    date = _quota_date()
    if state.llm_used(date, model) >= ART_DAILY_BUDGET:
        log.info("Collage artwork: daily budget for %s reached, using the built-in drawing", model)
        return ""
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=model,
            contents=PROMPT.format(
                motif=VISUAL_MOTIFS.get(visual) or MOTIFS.get(category, DEFAULT_MOTIF),
                story=story[:200] or "technology and business news",
            ),
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                image_config=types.ImageConfig(aspect_ratio="16:9"),
            ),
        )
        state.llm_add(date, model)
        raw = _extract_image(response)
        if not raw:
            log.warning("Collage artwork: %s returned no image, using the built-in drawing", model)
            return ""
        return _to_data_uri(raw)
    except Exception as exc:  # noqa: BLE001
        message = str(exc)
        if "429" in message or "RESOURCE_EXHAUSTED" in message:
            # No image quota on this key today: stop asking until tomorrow.
            state.llm_add(date, model, ART_DAILY_BUDGET)
        log.warning(
            "Collage artwork failed (%s), using the built-in drawing: %s",
            model, redact(str(exc))[:200],
        )
        return ""
