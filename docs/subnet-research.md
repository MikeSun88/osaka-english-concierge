# Subnet inference research — Dec 13, 2026

Question: which Bittensor subnets offer text inference usable via API today,
with what auth, cost, and docs quality? Verified from official docs/pages,
not hype posts.

## Chutes — Subnet 64 ✅ CHOSEN

- **What:** serverless inference on Bittensor SN64; independent GPU miners
  serve open-weight models (Qwen, DeepSeek, GLM, Kimi, Gemma…).
- **API:** OpenAI-compatible. Base `https://llm.chutes.ai/v1`,
  `POST /v1/chat/completions`, streaming/tools/JSON mode supported.
  Official docs: https://chutes.ai/docs/inference/chat-completions/
  Per-model machine-readable pages exist (chutes.ai/models/<id>/llms.txt)
  with exact model ID, price, context, and curl example — excellent docs.
- **Auth:** account at chutes.ai → API key (`cpk_…`) sent as
  `Authorization: Bearer <key>`. Key management in the app
  (chutes.ai/account/access/).
- **Cost:** pay-as-you-go per token from a topped-up balance (Stripe cards /
  crypto / bank, or TAO). **No free tier** — ended Mar 15, 2026; monthly
  plans stopped being sold Oct 2026. "No subscription, no minimum, no
  markup" per pricing page. Demo-scale cost is cents:
  - `google/gemma-4-26B-A4B-it-TEE`: $0.032 in / $0.117 out per 1M tokens
  - `Qwen/Qwen3.5-27B-TEE`: $0.18 in / $1.50 out per 1M tokens (262K ctx)
  - `deepseek-ai/DeepSeek-V4.1-Flash-1017`: $0.30 in / $1.20 out per 1M
  (Prices read from official model pages Dec 13, 2026; re-verify at
  chutes.ai/pricing before demo day.)
- **Japanese quality:** Qwen family is the safe pick for JA→EN shop copy.
- **Risks:** catalog/prices churn; capacity errors possible with no
  fallback; operator is pseudonymous (Nevis entity). Mitigated by mock
  fallback + provider abstraction + cheap-model default.

## Targon — Subnet 4 ❌ NOT USABLE for inference

- Historically the other major inference subnet (Manifold Labs,
  OpenAI-compatible API at api.targon.com/v1, TEE/confidential compute).
- **As of Dec 2026 the inference endpoint is gone:** probes of
  `api.targon.com/v1/models` return **HTTP 410 Gone** (permanently
  removed), and official docs (docs.targon.com) now cover confidential
  GPU/VM/sandbox rental — inventory, workloads, orgs, tokens — with no
  chat-inference API. Renting a GPU by the hour to self-host a model is
  possible in theory but is the wrong shape for this app and deadline.
- Verdict: do not build on Targon inference. Mention in pitch only as
  "evaluated and rejected because the endpoint was retired" if asked.

## Others considered briefly

- **SN1 Text Prompting / SN19 Nineteen:** miner-competition subnets without
  a stable public developer inference API comparable to Chutes; Nineteen's
  team (Rayon Labs) is behind Chutes. Not a practical API route.
- **Direct validator/dendrite calls:** possible in Bittensor generally, but
  requires wallet/stake plumbing and per-subnet protocol work — wrong
  trade-off for a Jan 13 deadline vs Chutes' hosted gateway, which is
  itself the subnet's product.

## Decision

**Primary: Chutes SN64** via OpenAI-compatible gateway, default model
`Qwen/Qwen3.5-27B-TEE` (verify at signup). **Fallback: labelled mock**
for offline demo/judge runs; provider interface keeps a future subnet
swap to a config change.
