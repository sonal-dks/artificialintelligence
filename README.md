# artificialintelligence
Collection of all AI projects.

---

## Zomato – AI Restaurant Recommendation Service

### Run with Groq API (real LLM calls)

1. **Install dependencies**
   ```bash
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Set your Groq API key** (get one at https://console.groq.com/)
   ```bash
   export GROQ_API_KEY="gsk_your_key_here"
   ```
   Or copy `.env.example` to `.env` and add your key (requires `python-dotenv`).

3. **Prepare the dataset** (one-time, downloads from Hugging Face):
   ```bash
   python scripts/prepare_hf_dataset.py
   ```
   This creates `data/processed_zomato.csv` (~9k rows).

4. **Run**
   ```bash
   python run_recommendations.py
   ```
   Optional: pass a custom CSV path:
   ```bash
   python run_recommendations.py path/to/processed_zomato.csv
   ```

### Streamlit UI (alternative to React + Flask)

1. Install dependencies (includes `streamlit`).
2. Prepare the dataset: `python scripts/prepare_hf_dataset.py`
3. Set `GROQ_API_KEY` in `.env` or environment.
4. Run:
   ```bash
   streamlit run streamlit_app.py
   ```
   Opens at http://localhost:8501

### Deploy on Streamlit Cloud

1. Push your repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in.
3. Click "New app", select your repo, branch, and main file: `streamlit_app.py`.
4. Add secret: `GROQ_API_KEY` (App settings → Secrets).
5. Deploy. Ensure `data/processed_zomato.csv` is in the repo (run `prepare_hf_dataset.py` locally and commit, or add a setup step).
