# Osaka English Concierge 🏯

**Bittensor Global Hackathon (HackQuest) — Track 3: Build with Bittensor Subnets**
Deadline: **Wed Jan 13, 2027, 12:59 AM JST**

Small Osaka shops post on Instagram in Japanese only, so foreign tourists
scroll past. Tourists standing in front of a Japanese menu can't order with
confidence. Osaka English Concierge fixes both sides with one app whose AI
runs on **decentralized Bittensor subnet inference** instead of a central API:

1. **For shop owners** — paste a Japanese caption → natural English
   Instagram post + hashtags, ready to publish.
2. **For tourists** — paste menu text, ask in English ("What should I
   order? Is anything spicy?") → clear English answer grounded in the menu.

Real users: the Osaka cafés and restaurants in my English-media outreach
to local shops — the concierge is the product behind that service.
Built by Erick (@MikeSun88), Osaka, Japan.

## Live proof (Dec 17, 2026)

Both features were run end-to-end against Bittensor Subnet 64 via
`llm.chutes.ai` with model `google/gemma-4-26B-A4B-it-TEE`
($0.032 in / $0.117 out per 1M tokens). Full record:
`docs/live-proof-2026-12-17.md`.

**Caption in (Japanese):**
> 本日限定！焼きたてたこ焼き 8個 ¥600。ソースと塩、選べます🐙 道頓堀から徒歩3分、21時まで営業中！

**Post out (live SN64, ~3s):**
> Freshly baked takoyaki, available today only! 🐙 Get 8 pieces for ¥600.
> You can choose between classic sauce or delicious salt seasoning.
>
> Just a 3-minute walk from Dotonbori. We're open until 21:00!
>
> #osakafood #dotonbori #takoyaki #osakatravel #道頓堀

Price, walk time, and closing time preserved exactly — nothing invented.
The menu feature answered "What should I order? Is anything spicy?" in
~6s, translating all 7 izakaya items with prices. Total spend for all
live tests: **under $0.01**.

## What it looks like

Phone-first, picture-first UI (`static/index.html`), two big cards:

- **For shop owners** — paste a Japanese caption (or tap a sample:
  takoyaki stand, matcha café, ramen shop, cake shop) → English post +
  hashtags with a copy button and character count.
- **For tourists** — paste menu text (or tap a sample menu: izakaya,
  café, ramen), ask in English → grounded answer that never invents
  prices, items, or allergens.
- A badge always shows the mode honestly: **"● LIVE · Bittensor SN64"**
  or **"⚠️ MOCK MODE"**, so demo output is never mistaken for live
  subnet output.

A recorded demo presentation using the real live outputs above is in
`submission/demo-video.mp4` (captions in `submission/captions.srt`).

## Why Bittensor / why Subnet 64 (Chutes)

- **Chutes (SN64)** is Bittensor's serverless inference subnet: independent
  GPU miners serve open-weight models behind an **OpenAI-compatible API**
  (`https://llm.chutes.ai/v1`, `POST /v1/chat/completions`,
  `Authorization: Bearer <key>`). Docs:
  https://chutes.ai/docs/inference/chat-completions/
- **Billing:** pay-as-you-go per token from a topped-up balance, no minimum
  commitment, **no free tier** (ended March 2026). Cheap strong models make
  a demo cost cents: e.g. `Qwen/Qwen3.5-27B-TEE` listed Dec 2026 at
  $0.18 input / $1.50 output per 1M tokens; `google/gemma-4-26B-A4B-it-TEE`
  at $0.032 / $0.117. Qwen models are strong at Japanese — important here.
  Verify current model IDs and prices at https://chutes.ai/pricing before
  demo day; the catalog changes often.
- **Why not Targon (SN4)?** It was the other big inference subnet, but its
  OpenAI-compatible inference endpoint (`api.targon.com/v1`) now returns
  HTTP 410 Gone and Targon has pivoted to confidential GPU/VM rental
  (docs.targon.com covers workloads/inventory, not chat inference).
  Building on a dead endpoint would sink the submission. See
  `docs/subnet-research.md`.
- **Fit story for judges:** shop captions and menus are exactly the kind of
  small-business content owners don't want locked into one central AI
  vendor; subnet inference gives them open models, per-token pricing with
  no subscription, and TEE-served model options. The app is subnet-native:
  remove Chutes and there is no product.

## Architecture

```
Browser UI (static/index.html)
   │  POST /api/caption   {japanese}
   │  POST /api/menu      {question, menu}
   ▼
server.py  (Python stdlib HTTP server, zero dependencies)
   ▼
app/inference.py  ── provider interface ──┬─ MockProvider   (offline demo)
                                          └─ ChutesProvider ──► llm.chutes.ai/v1
                                                                (Bittensor SN64 miners)
```

- **Where subnet inference is called:** `ChutesProvider._chat()` in
  `app/inference.py` — one OpenAI-compatible chat-completions call per
  feature, with feature-specific system prompts (caption writer / menu
  concierge) that forbid inventing prices, items, or allergens.
- **Fallback if subnet access is blocked:** `MockProvider`, a deterministic
  offline stub. It is **clearly labelled** in the UI badge, in every API
  response (`"provider": "mock"`), and in server logs. It exists so the
  demo runs before a key exists and so judges can run the repo with zero
  setup. It is never presented as live subnet output. Because the provider
  interface is OpenAI-compatible, swapping in another subnet gateway later
  is a base-URL + key change, not a rewrite.
- **Secrets:** the API key is read from `CHUTES_API_KEY` in the environment
  only. It never appears in code, in the repo, or in browser JS
  (`.env.example` ships blank; `.env` is git-ignored).

## Run it

Requires Python 3.10+. No packages to install.

```bash
# 1) Mock demo (works right now, no key, no network)
python3 server.py
# open http://localhost:8000  -> badge shows "MOCK MODE"

# 2) Live Bittensor SN64 inference
export INFERENCE_PROVIDER=chutes
export CHUTES_API_KEY=cpk_...        # your key, from chutes.ai
# optional: export CHUTES_MODEL=google/gemma-4-26B-A4B-it-TEE (default)
python3 server.py
# badge shows "LIVE · Bittensor SN64"

# Tests (offline)
python3 -m unittest discover tests
```

## Status (Dec 17, 2026)

HackQuest registration done (MikeSun88). Chutes account created, $5
topped up, API key connected. **Live SN64 proof done Dec 17, 2026:**
both features answered through `llm.chutes.ai` with model
`google/gemma-4-26B-A4B-it-TEE` (caption in ~3s, menu in ~6s, total
spend under one cent). Outputs recorded in `docs/live-proof-2026-12-17.md`.
Note: `Qwen/Qwen3.5-27B-TEE` is in the catalog but returned empty
content after 1200+ reasoning tokens in live tests, so Gemma is the
default. Submission drafts live in `submission/` (demo video script,
project description, checklist).

## Submission checklist (HackQuest Track 3)

- [x] HackQuest account created + registered for the hackathon (Erick)
- [x] Chutes account + $5 top-up + API key created (Erick, Dec 17)
- [x] Live SN64 call verified end-to-end (both features, Dec 17 —
      see docs/live-proof-2026-12-17.md)
- [x] Public GitHub repo prepared (secret-scanned Dec 17; publish step pending)
- [ ] Working prototype link (deploy server.py anywhere Python runs, or
      recorded live demo if hosting is blocked)
- [ ] Demo video 2–3 min: real Osaka shop caption in → English post out;
      menu question answered; show the LIVE SN64 badge
- [ ] Pitch / go-to-market summary: customer = Osaka shops losing tourists;
      why decentralized inference; pricing story vs agency ¥100k+/mo
- [ ] Submit **before Wed Jan 13, 2027, 12:59 AM JST** (aim Jan 11)
- [ ] Wallet address + KYC only if we win (USDC payout)

## Roadmap after scaffold

1. Live-key smoke test + model bake-off on real shop captions (Japanese
   quality first, cost second).
2. Photo menu input (vision model on Chutes) — stretch, only if time.
3. Saved shop profiles (name, area, tone) so repeat posts stay on-brand.
4. Deploy public demo URL for judges.

## License

MIT — see `LICENSE`.
