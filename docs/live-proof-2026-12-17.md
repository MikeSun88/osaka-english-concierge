# Live SN64 proof — Dec 17, 2026

Chutes account created (MikeSun88), $5 topped up, API key connected via
secure entry (never in chat/code). Calls made to
`https://llm.chutes.ai/v1/chat/completions` with the app's exact system
prompts (`app/inference.py`) and sample inputs (`app/samples.py`).

## Model choice (verified live)

- Catalog: 24 models via `GET /v1/models`.
- `Qwen/Qwen3.5-27B-TEE` exists but returned **empty content** twice,
  burning 300 then 1200 completion tokens entirely on reasoning.
  Not usable as default without thinking controls.
- **`google/gemma-4-26B-A4B-it-TEE` chosen as default**: listed
  $0.032 in / $0.117 out per 1M tokens, zero reasoning tokens,
  caption ~3s, menu ~6s, strong Japanese understanding.

## Caption feature

Input: 本日限定！焼きたてたこ焼き 8個 ¥600。ソースと塩、選べます🐙 道頓堀から徒歩3分、21時まで営業中！

Output (188 prompt / 84 completion tokens):

> Freshly baked takoyaki, available today only! 🐙 Get 8 pieces for ¥600.
> You can choose between classic sauce or delicious salt seasoning.
>
> Just a 3-minute walk from Dotonbori. We're open until 21:00!
>
> #osakafood #dotonbori #takoyaki #osakatravel #道頓堀

Price, walk time, and closing time preserved exactly. Nothing invented.

## Menu feature

Menu: たこ焼き 8個 ¥600 / お好み焼き ¥900 / 串カツ 5本 ¥750 / 唐揚げ ¥680 /
枝豆 ¥380 / 抹茶ラテ ¥500 / 生ビール ¥550
Question: "What should I order? Is anything spicy?"

Output (201 prompt / 176 completion tokens): correctly said no spicy
dishes listed, translated all 7 items with prices, noted no allergens
mentioned, recommended takoyaki.

## Cost

All live test calls together (including the two failed Qwen reasoning
runs): **under $0.01** of the $5 balance. Per real caption/menu call at
Gemma prices: roughly $0.00003. The $5 balance covers demo + judging
many times over.

## Remaining before submission

Public GitHub repo, demo URL, demo video (LIVE badge in frame),
submit by Jan 11, 2027 (deadline Jan 13, 12:59 AM JST).
