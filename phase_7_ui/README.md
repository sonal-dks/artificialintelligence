# Phase 7 – Frontend / UI Layer

## Structure

- **api/** – Flask server exposing `POST /recommendations` and `GET /metadata`
- **app/** – React SPA (Vite) for preference input and recommendation display
- **tests/** – Pytest tests for API endpoints

## Run

### 1. Prepare the dataset (one-time)

```bash
python scripts/prepare_hf_dataset.py
```

### 2. Start the API server (from project root)

```bash
source .venv/bin/activate
python phase_7_ui/run_api.py
```

API runs at http://localhost:5001 (proxied via frontend at /api)

### 3. Start the React frontend

```bash
cd phase_7_ui/app
npm install
npm run dev
```

App runs at http://localhost:3000 and proxies `/api` to the backend.

### 4. Run tests

```bash
pytest phase_7_ui/tests/ -v
```
