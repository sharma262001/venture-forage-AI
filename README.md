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

