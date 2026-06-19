# 🔬 ResearchAI — Paper Summarizer & Gap Finder

AI-powered research tool using **Groq API (free)**. Upload PDFs → summaries, comparisons, research gaps, thesis topics.

---

## ⚡ Quick Start (Windows + VS Code)

```bash
# 1. Open folder in VS Code → Ctrl+` to open terminal

# 2. Create & activate virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your FREE Groq API key to .env
#    Get it at: https://console.groq.com  (no credit card needed)
#    Edit .env → GROQ_API_KEY=your_key_here

# 5. Run
streamlit run app.py
```

App opens at **http://localhost:8501**

---

## 🗂️ Files

```
app.py              ← Main UI (6 tabs)
paper_analyzer.py   ← Groq API calls per paper
gap_finder.py       ← Comparison + gap analysis
pdf_processor.py    ← PDF text extraction
prompts.py          ← All AI prompts
visualizer.py       ← Plotly charts
utils.py            ← Export helpers
.env                ← Your API key
requirements.txt
.streamlit/config.toml
```

---

## ☁️ Deploy to Streamlit Cloud

1. Push to GitHub (add `.env` to `.gitignore`)
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app
3. Under **Secrets** add: `GROQ_API_KEY = "your_key_here"`
4. Deploy

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| venv won't activate | Run `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| PDF text empty | Paper may be scanned; try a text-based PDF |
| Quota exceeded | Groq free tier limit hit; wait a minute and retry |
