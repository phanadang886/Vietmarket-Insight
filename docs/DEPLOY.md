# Deploy guide — VietMarket Insight

The app is a standard Streamlit app. **Do not use Vercel** (serverless ≠ long-running
WebSocket server). Pick one of the options below.

## 0. Pre-flight (same for every option)

- `requirements.txt` is pinned (see repo root).
- `runtime.txt` pins `python-3.12` (Streamlit Cloud / HF Spaces honour it).
- `.streamlit/config.toml` already sets theme + `headless = true`.
- Data is committed, so no build step is needed at deploy time.
- `data/raw/*.zip` and `*.pdf` are gitignored (regenerable via `scripts/fetch_*.py`).
- `data/customer_responses.csv` is gitignored (personal research data).

## 1. Streamlit Community Cloud (recommended, free)

1. Push this folder to a **public** GitHub repository.
2. Go to https://share.streamlit.io → *New app*.
3. Select the repo, branch `main`, main file path `app.py`.
4. Click *Deploy*. First build ~2–4 min.
5. URL: `https://<repo>-<user>.streamlit.app`.

Update: push to `main` → auto-rebuild.

Caveats: sleeps after ~7 days of no traffic; first wake ~30 s; 1 GB RAM (fine for this app).

## 2. Hugging Face Spaces (free, nicer URL, less aggressive sleeping)

1. Create a Space at https://huggingface.co/new-space, SDK = **Streamlit**.
2. Clone the Space repo, copy this project into it, push.
3. HF builds the Docker image automatically from `requirements.txt`.
4. URL: `https://<user>-<space>.hf.space`.

## 3. Render (free tier sleeps after 15 min idle)

- New → Web Service → connect GitHub repo.
- Environment: Python 3.
- Build command: `pip install -r requirements.txt`
- Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
- (Or use the provided `Dockerfile` and set environment to Docker.)

## 4. Any VPS / Docker host

```bash
docker build -t vietmarket-insight .
docker run -p 8501:8501 vietmarket-insight
```

## 5. Quick demo without hosting (Cloudflare Tunnel / ngrok)

Run locally, then expose:

```powershell
python -m streamlit run app.py --server.port 8512
# in another shell:
cloudflared tunnel --url http://localhost:8512
```

URL is temporary and dies when the machine sleeps.

## Notes specific to this app

- The customer-response store writes to `data/customer_responses.csv` inside the container.
  On Streamlit Cloud / Render the filesystem is ephemeral, so saved responses are lost on
  restart. For a persistent store, point `CUSTOMER_CSV` at a mounted volume or a small DB.
- `scripts/` are not needed at runtime; only `data/`, `lib/`, `views/`, `app.py` matter.
- Nothing is written outside the project folder (Rule R1 respected).
