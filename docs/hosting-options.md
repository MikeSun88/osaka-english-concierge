# Demo hosting options (researched Dec 17, 2026 — nothing deployed)

## Recommendation: Render free web service (live demo)

- Free Python web service, **no credit card**, deploys from GitHub.
- Sleeps after 15 min idle; first visit wakes in ~1 minute (Render shows
  a loading page). 750 free instance-hours/month — plenty for judging.
- `render.yaml` is already in the repo root. Steps for Erick:
  1. Publish this repo on GitHub (MikeSun88).
  2. render.com → sign up with GitHub → New → Blueprint → pick the repo.
  3. When asked, paste the Chutes API key as the `CHUTES_API_KEY`
     environment variable (secret, server-side only — never in code).
  4. Deploy → public URL like `osaka-english-concierge.onrender.com`.
  5. Open it once before submitting so judges don't hit a cold start
     first; note "first load may take ~1 minute to wake" in submission.
- Spend safety: public live demo spends from the Chutes balance.
  The $5 balance is a natural cap (~$0.00003/call = 100k+ calls);
  do not top up beyond that before judging ends.

## Alternatives considered

- **GitHub Pages / static hosting** — free and instant, but static only:
  the UI would run in mock mode with no server, so no live SN64 call.
  Good as a backup link, weak as the main demo.
- **Hugging Face Spaces** — free accounts can now create only static
  Spaces (and up to 2 Gradio ZeroGPU Spaces for older accounts);
  Docker/CPU Spaces need PRO ($9/mo). Would also mean rewriting the UI
  in Gradio. Not worth it.
- **Railway free plan** — ~$5 usage credit/month, no card; viable
  backup if Render signup hits a snag.

## Mock vs live

Judges should see LIVE. Mock mode exists for zero-setup repo runs and
is labelled everywhere; the public demo URL should run live with the
key held server-side in the host's secret env vars.
