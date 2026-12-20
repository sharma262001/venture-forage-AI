# VentureForge AI

VentureForge AI combines rule-based startup advisory agents with a leakage-controlled historical ML
risk model and a responsive web dashboard.

## Run locally

```powershell
python -m pip install -r requirements.txt
npm --prefix frontend install
npm --prefix frontend run build
python -m uvicorn app:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000`.

## Enable OpenAI synthesis

Copy `.env.example` to `.env`, set `OPENAI_API_KEY`, and optionally set `OPENAI_MODEL`
(default: `gpt-4.1-mini`). The key is read locally and must not be committed.

When OpenAI is configured, it summarizes the existing structured report and returns JSON.
It does not calculate the ML risk score or perform live market research. If the key is missing
or the provider fails, the deterministic report remains available.
The API health response reports whether an OpenAI key is configured; it does not validate the key
with a paid provider request. Configure `OPENAI_API_KEY` as a secret environment variable on Render.

The historical risk model uses Crunchbase-era funding breakdown, company founding year, time to
first funding, market/category, and location. Enter those fields for an input-specific estimate.
Other metrics (such as revenue, burn, and retention) inform the advisory agents but are not model
features. Missing model inputs are imputed and flagged. The estimate predicts acquisition versus
closure among historical labeled companies, not real-world startup success.

## Deploy to Render

The repository includes a Render Blueprint and Docker build. Connect the GitHub repository to
Render and create a Blueprint from `render.yaml`. The service builds the frontend and API together;
`OPENAI_API_KEY` is optional and should be added in Render's environment settings if synthesis is
desired. The free instance uses ephemeral storage, so analysis history may be lost on redeploy/restart.

For frontend development, run `npm --prefix frontend run dev` and keep the API on port 8000. Vite
must be configured with `/api` proxying in a local development environment.

## API

- `GET /api/health`
- `GET /api/dashboard`
- `POST /api/analyze`
- `GET /api/history`
- `GET /api/history/{id}`

## Responsible use

The model predicts an acquired-versus-closed label in historical Crunchbase-attributed data, not
general startup success. The deployed result is advisory only and must not be presented as financial,
legal, investment, or causal advice.
