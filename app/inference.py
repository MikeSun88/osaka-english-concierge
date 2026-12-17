"""Inference layer for Osaka English Concierge.

Two providers behind one interface:

- MockProvider  -- deterministic, offline, NO network. This is what runs
  today, before any API key exists. Every response is labelled
  provider="mock" so a demo can never be mistaken for live subnet output.
- ChutesProvider -- real Bittensor Subnet 64 (Chutes) inference via its
  OpenAI-compatible gateway at https://llm.chutes.ai/v1.
  Auth: Authorization: Bearer $CHUTES_API_KEY (key starts with cpk_).
  Billing: pay-as-you-go per token from a topped-up balance. There is
  NO free tier (ended March 2026). The key is read from the environment
  only -- never hard-code it, never commit it, never ship it to the browser.

Provider selection (env INFERENCE_PROVIDER):
  mock    -> always mock (default)
  chutes  -> Chutes; fails loudly if CHUTES_API_KEY is missing
  auto    -> Chutes if CHUTES_API_KEY is set, otherwise mock
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class InferenceResult:
    text: str
    provider: str          # "mock" or "chutes-sn64"
    model: str
    usage: dict | None = None


# --------------------------------------------------------------------------
# Prompts (shared by both providers so mock and live behave alike in shape)
# --------------------------------------------------------------------------

CAPTION_SYSTEM = """You write Instagram captions for small Osaka shops.
Turn the shop's Japanese caption into a natural, warm English Instagram post
for foreign tourists. Rules:
- Do not translate word-for-word; write what a friendly local would post.
- Keep prices, times, and place names exactly as given.
- 2-4 short lines, then a blank line, then 5 hashtags mixing English
  discovery tags (#osakafood #dotonbori style) and one Japanese tag.
- Never invent menu items, prices, or opening hours not in the input.
Output only the post text."""

MENU_SYSTEM = """You are a friendly Osaka food concierge for foreign tourists.
Answer the tourist's question about the menu/shop text provided, in clear
simple English. Rules:
- Only use facts from the menu text. If it is not in the text, say so.
- Explain unfamiliar Japanese dishes in one short phrase.
- Flag common allergens only when the menu text mentions them.
- End with one concrete recommendation when the menu supports it.
Keep it under 120 words."""


# --------------------------------------------------------------------------
# Mock provider -- clearly marked, deterministic, offline
# --------------------------------------------------------------------------

# Small dictionary so the mock demo feels real on common Osaka food words.
# This is a demo stub, NOT a translator. Live output comes from Chutes.
_FOOD_WORDS = {
    "たこ焼き": "takoyaki (crispy octopus balls)",
    "お好み焼き": "okonomiyaki (savoury Osaka pancake)",
    "串カツ": "kushikatsu (deep-fried skewers)",
    "串かつ": "kushikatsu (deep-fried skewers)",
    "ラーメン": "ramen",
    "うどん": "udon noodles",
    "そば": "soba noodles",
    "寿司": "sushi",
    "抹茶": "matcha",
    "ケーキ": "cake",
    "コーヒー": "coffee",
    "プリン": "pudding",
    "本日": "today",
    "限定": "limited edition",
    "新メニュー": "new menu item",
    "おすすめ": "our recommendation",
    "人気": "popular",
    "手作り": "handmade",
    "焼きたて": "freshly grilled",
    "ランチ": "lunch",
    "ディナー": "dinner",
    "営業中": "now open",
    "定休日": "closed day",
    "予約": "reservations",
    "鶏白湯": "rich chicken broth (tori paitan)",
    "替え玉": "extra noodles refill",
    "餃子": "gyoza dumplings",
    "唐揚げ": "karaage fried chicken",
    "枝豆": "edamame",
    "生ビール": "draft beer",
    "ほうじ茶": "roasted hojicha tea",
    "バスクチーズケーキ": "Basque cheesecake",
    "たまごサンド": "egg sandwich",
    "濃厚": "rich and creamy",
    "週末": "weekend",
    "テイクアウト": "takeout",
    "売り切れ": "sold out",
    "数量限定": "limited quantity each day",
}


def _mock_caption(japanese: str) -> str:
    found = [en for jp, en in _FOOD_WORDS.items() if jp in japanese]
    price = re.search(r"¥\s?[\d,]+|[\d,]+\s?円", japanese)
    subject = found[0] if found else "today's special"
    lines = [
        f"Fresh in Osaka: {subject} 🇯🇵",
        "Made with care at our little shop — come taste the real Osaka.",
    ]
    if price:
        lines.append(f"{price.group(0)} — simple, honest, delicious.")
    lines.append("Save this for your Osaka trip 📌")
    lines.append("")
    lines.append("#osakafood #osakajapan #japantravel #visitjapan #大阪グルメ")
    return "\n".join(lines)


def _mock_menu(question: str, menu_text: str) -> str:
    found = [en for jp, en in _FOOD_WORDS.items() if jp in menu_text]
    q = question.lower()
    if found:
        items = ", ".join(dict.fromkeys(found))
        base = f"On this menu you'll find: {items}."
    else:
        base = "I can only see a short menu text, so I can't list everything."
    if "spicy" in q or "hot" in q:
        if "辛" in menu_text:
            base += " Yes — the menu marks a 辛 (spicy) item. Everything else listed looks mild; ask for 辛くない (not spicy) to be safe."
        else:
            base += " Nothing in the menu text says spicy — ask the staff for 辛くない (not spicy) if you prefer mild."
    elif "vegetarian" in q or "vegan" in q:
        base += " The menu text doesn't mark vegetarian options — many Osaka dishes use dashi (fish stock), so please confirm with staff."
    elif "recommend" in q or "order" in q or "best" in q:
        base += " If it's your first time, start with the house specialty — it's what locals queue for."
    else:
        base += " Point at what looks good and say これください (kore kudasai) — 'this one, please'."
    return base


class MockProvider:
    name = "mock"
    model = "mock-deterministic-v1 (NO subnet call)"

    def caption(self, japanese: str) -> InferenceResult:
        return InferenceResult(_mock_caption(japanese), self.name, self.model)

    def menu_answer(self, question: str, menu_text: str) -> InferenceResult:
        return InferenceResult(_mock_menu(question, menu_text), self.name, self.model)


# --------------------------------------------------------------------------
# Chutes provider -- Bittensor Subnet 64, OpenAI-compatible
# --------------------------------------------------------------------------

class ChutesProvider:
    """Real subnet inference. Requires CHUTES_API_KEY in the environment.

    Docs (official): https://chutes.ai/docs/inference/chat-completions/
    Base URL: https://llm.chutes.ai/v1  (POST /v1/chat/completions)
    Default model is a cheap, strong multilingual option; override with
    CHUTES_MODEL. Check current model IDs/prices at https://chutes.ai/pricing
    before demo day -- catalog and prices change often.
    """

    name = "chutes-sn64"
    BASE_URL = "https://llm.chutes.ai/v1"

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.environ.get("CHUTES_API_KEY", "")
        if not self.api_key:
            raise RuntimeError(
                "CHUTES_API_KEY is not set. Create a key at chutes.ai "
                "(account -> API keys) after topping up a small balance, "
                "then export it in your shell. Never commit it."
            )
        # Default verified live Dec 17, 2026: Gemma 4 26B TEE answers in
        # ~3-6s, strong JA->EN, listed $0.032 in / $0.117 out per 1M tokens.
        # Qwen/Qwen3.5-27B-TEE exists in catalog but burned 1200+ reasoning
        # tokens and returned empty content in live tests -- do not default.
        self.model = model or os.environ.get(
            "CHUTES_MODEL", "google/gemma-4-26B-A4B-it-TEE")

    def _chat(self, system: str, user: str) -> InferenceResult:
        payload = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.7,
            "max_tokens": 600,
        }).encode()
        req = urllib.request.Request(
            f"{self.BASE_URL}/chat/completions",
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:500]
            hint = ""
            if e.code in (401, 403):
                hint = " (check CHUTES_API_KEY is valid)"
            elif e.code == 402:
                hint = " (balance may be empty — top up at chutes.ai)"
            elif e.code == 404:
                hint = " (model ID may have changed — check chutes.ai/pricing)"
            elif e.code == 429:
                hint = " (rate limited — wait a moment and retry)"
            raise RuntimeError(f"Chutes API error {e.code}{hint}: {body}") from e
        except (urllib.error.URLError, TimeoutError) as e:
            raise RuntimeError(
                f"Could not reach Chutes (Bittensor SN64): {e}. "
                "Check network, then retry."
            ) from e
        try:
            text = data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as e:
            raise RuntimeError(
                f"Unexpected Chutes response shape: {str(data)[:300]}"
            ) from e
        if not text:
            raise RuntimeError("Chutes returned an empty answer — please retry.")
        return InferenceResult(text, self.name, self.model, data.get("usage"))

    def caption(self, japanese: str) -> InferenceResult:
        return self._chat(CAPTION_SYSTEM, japanese)

    def menu_answer(self, question: str, menu_text: str) -> InferenceResult:
        return self._chat(
            MENU_SYSTEM,
            f"MENU TEXT:\n{menu_text}\n\nTOURIST QUESTION:\n{question}",
        )


def get_provider():
    mode = os.environ.get("INFERENCE_PROVIDER", "mock").lower()
    if mode == "chutes":
        return ChutesProvider()
    if mode == "auto" and os.environ.get("CHUTES_API_KEY"):
        return ChutesProvider()
    return MockProvider()
