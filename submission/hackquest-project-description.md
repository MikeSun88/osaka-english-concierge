# HackQuest project description — DRAFT (Track 3: Build with Bittensor Subnets)

> Draft prepared Dec 17, 2026. Erick approves final text before submitting.
> Submit by **Jan 11, 2027** (deadline Jan 13, 12:59 AM JST).

## Project name

Osaka English Concierge

## One-liner

Japanese shop posts become natural English, and tourist menu questions
get clear answers — powered by decentralized inference on Bittensor
Subnet 64 (Chutes), not a central AI API.

## Problem

Osaka is one of Japan's top tourist cities, yet most small cafés,
restaurants, and shops post on Instagram in Japanese only. Foreign
tourists scroll past, and in front of a Japanese menu they can't order
with confidence. English-marketing agencies charge ¥100,000+/month —
out of reach for a family shop. The result: shops lose customers they
never knew existed, every single day.

## Solution

One picture-first, phone-friendly web app with two sides:

1. **For shop owners** — paste a Japanese caption, get a ready-to-post
   natural English Instagram post with hashtags. Prices, times, and place
   names are preserved exactly; nothing is invented.
2. **For tourists** — paste menu text, ask in English ("What should I
   order? Is anything spicy?"), get a clear answer grounded only in what
   the menu says, with unfamiliar dishes explained in one phrase.

Tap-a-sample examples (takoyaki stand, matcha café, ramen shop, izakaya
menu) make the flow obvious in seconds, with copy-to-clipboard output.

## How it uses Bittensor

All AI inference runs on **Subnet 64 (Chutes)**, Bittensor's serverless
inference subnet, via its OpenAI-compatible gateway
(`llm.chutes.ai/v1`). Independent GPU miners serve open-weight models;
we use a strong multilingual model (Qwen family — excellent Japanese)
with feature-specific system prompts that forbid inventing prices, items,
or allergens. Remove Chutes and there is no product — the app is
subnet-native, not a wrapper with a Bittensor sticker.

Why decentralized inference fits this customer:

- **No vendor lock-in** for a small shop's own content and customer data.
- **Pay-per-token, no subscription** — one caption costs a fraction of a
  cent, versus agency retainers or SaaS seats.
- **Open models + TEE-served options** on the subnet for privacy-sensitive
  business content.
- The provider interface is OpenAI-compatible, so the app can follow the
  best subnet gateway as the ecosystem evolves — config change, not rewrite.

We evaluated Targon (SN4) first; its inference endpoint is retired
(HTTP 410, pivoted to GPU rental), so we built on Chutes — documented in
the repo (`docs/subnet-research.md`).

## Technical execution

- Zero-dependency Python server + static phone-first UI; runs anywhere,
  judges can clone and run in one command.
- Provider interface with an honestly-labelled offline mock (badge,
  API responses, and logs all say MOCK) so the repo works with zero setup;
  live mode is one env var + key, badge flips to "LIVE · Bittensor SN64".
- API key from environment only — never in code, repo, or browser.
- Friendly error handling end-to-end (empty input, oversized input,
  API auth/balance/model/rate-limit hints, timeouts) and 13 offline tests.

## Market & go-to-market

The customer is real and already being approached: Osaka shops targeted
by the builder's English-media service for inbound businesses
(@osaka.english.media). The concierge is the product behind that outreach
— shops get English posts at a price a family business can pay
(¥15,000–50,000/month service tiers vs ¥100,000+ agency pricing), and
every shop onboarded is a recurring subnet-inference user. Expansion:
other tourist cities, more languages, photo-menu input via subnet vision
models.

## Team

Erick (@MikeSun88), Osaka, Japan — builder of English-media services for
Osaka shops; living the customer problem daily.

## Links (fill at submission)

- GitHub repo: [TODO — publish public repo]
- Working prototype: [TODO — deployed URL or recorded live demo]
- Demo video (≤3 min): [TODO — upload link]
