# Deploy — free hosting

The dashboard splits cleanly into a **FastAPI backend** (Render free tier) and a
**Vite/React frontend** (Vercel free tier). Total cost: $0.

## 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<you>/quant-hmm.git
git push -u origin main
```

## 2. Backend on Render

1. Get a free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html).
2. Render dashboard → **New +** → **Blueprint** → connect this repo → it picks
   up `render.yaml` at the root.
3. When prompted, paste your `FRED_API_KEY`.
4. First deploy takes ~4 minutes (Docker build). Note the URL it gives you,
   e.g. `https://hmm-sp500-backend.onrender.com`.

Render's free web service sleeps after 15 min idle and wakes on first request
(~30s cold start). That's fine for a demo — say so on the dashboard.

## 3. Frontend on Vercel

1. Vercel → **Add New** → **Project** → import this repo.
2. **Root directory:** `frontend`. Framework auto-detects as Vite.
3. Add environment variable:
   - `VITE_API_URL` = `https://<your-backend>.onrender.com/api/v1`
4. Deploy. You get a URL like `https://quant-hmm.vercel.app`.

CORS on the backend already whitelists any `*.vercel.app` origin, so no extra
config is needed there.

## 4. Verify

- Visit your Vercel URL.
- The first chart load triggers a backend wake-up — give it 20–30s if cold.
- Backend health: `https://<your-backend>.onrender.com/api/v1/docs`
