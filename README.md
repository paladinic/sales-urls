# Sales URLs — AI Sales Prospect Qualifier

**Open source** AI-powered web tool for sales support that scrapes prospect websites, summarizes them, and scores how well they match your product/service using Google Gemini (via `google-generativeai`). Great for lead qualification and research.

---

## Features ✅
- Website scraping and text extraction (BeautifulSoup + `requests`)
- AI-based analysis with Gemini (`google-generativeai`) to produce a structured summary and fit scores
- Deterministic final scoring for easy ranking of prospects
- Minimal Flask web UI and session-based API key handling (no server-side API key storage for MVP)

---

## Requirements ⚙️
- **Python 3.10+**
- Works on Windows, macOS, and Linux (Windows examples shown below)
- Dependencies in `requirements.txt`: `Flask`, `Flask-Session`, `python-dotenv`, `requests`, `beautifulsoup4`, `google-generativeai`

---

## Quickstart — Run locally (Windows) 💡

1. Create & activate a virtual environment:
```powershell
python -m venv .venv
.venv\Scripts\Activate
```

2. Install dependencies:
```powershell
pip install -r requirements.txt
```

3. Create a `.env` file with at least:
```
FLASK_SECRET_KEY=change-me
MODEL_NAME=gemini-2.5-flash
PORT=8080
```

4. Run the app:
```powershell
python app.py
```

5. Open http://localhost:8080 and set your Gemini API key in the web UI (the app stores it in your browser session).

---

## Configuration & Env vars 🔒
- `FLASK_SECRET_KEY` — session signing key (use a secure value in production)
- `MODEL_NAME` — Gemini model to use (default: `gemini-2.5-flash`)
- `PORT` — server port (default: `8080`)

> ⚠️ Privacy & Cost: The app sends scraped website text to Google Gemini. Avoid sending private or sensitive data and be mindful of API usage and associated costs.

---

## How it works 🔁
1. `scraper.fetch_and_extract()` fetches and extracts meaningful page text.
2. `gemini_parser.parse_site_with_gemini()` calls Gemini with a structured prompt and expects JSON output.
3. `scoring.compute_final_score()` maps Gemini outputs to a 0–100 score for ranking.

---

## Contributing & License 🧩
Open source — contributions welcome. 

---
