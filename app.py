import os
import uuid
from pathlib import Path
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_session import Session
from dotenv import load_dotenv

from scraper import fetch_and_extract
from gemini_parser import parse_site_with_gemini
from scoring import compute_final_score

load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash")

app = Flask(__name__)

# Sessions stored on disk (Cloud Run: use /tmp)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_USE_SIGNER"] = True
app.config["SESSION_FILE_DIR"] = os.path.join("/tmp", "flask_session")
Session(app)

# Minimal in-memory job store (MVP)
JOBS = {}


def parse_urls_from_input(text: str) -> list[str]:
    if not text:
        return []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    urls = []
    for ln in lines:
        first = ln.split("\t")[0].strip()
        if first:
            urls.append(first)
    seen, out = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/set_gemini_key")
def set_gemini_key():
    data = request.get_json(force=True) or {}
    api_key = (data.get("api_key") or "").strip()
    if not api_key:
        return jsonify({"ok": False, "error": "Missing API key"}), 400
    if len(api_key) < 20:
        return jsonify({"ok": False, "error": "API key looks too short"}), 400
    session["gemini_api_key"] = api_key
    return jsonify({"ok": True})


@app.get("/api/has_gemini_key")
def has_gemini_key():
    return jsonify({"has_key": bool(session.get("gemini_api_key"))})


@app.post("/api/clear_gemini_key")
def clear_gemini_key():
    session.pop("gemini_api_key", None)
    return jsonify({"ok": True})


@app.post("/run")
def run():
    api_key = session.get("gemini_api_key")
    if not api_key:
        return jsonify({"ok": False, "error": "Set your Gemini API key first."}), 401

    urls_raw = (request.form.get("urls") or "").strip()
    product_desc = (request.form.get("product_desc") or "").strip()

    urls = parse_urls_from_input(urls_raw)
    if not urls:
        return jsonify({"ok": False, "error": "Please enter at least one URL."}), 400
    if not product_desc:
        return jsonify({"ok": False, "error": "Please enter your product/service description."}), 400

    max_urls = 25
    urls = urls[:max_urls]

    job_id = str(uuid.uuid4())[:8]
    rows = []

    for url in urls:
        extracted = fetch_and_extract(url)
        text = extracted.get("text", "") or ""

        gem = parse_site_with_gemini(
            api_key=api_key,
            model_name=MODEL_NAME,
            product_desc=product_desc,
            site_url=url,
            site_text=text,
            site_title=extracted.get("title") or ""
        )

        row = {
            "url": url,
            "title": extracted.get("title"),
            "extract_ok": extracted.get("ok", False),
            "extract_error": extracted.get("error"),
            "extracted_chars": len(text),
            "gemini_ok": gem.get("ok", False),
            "gemini_error": gem.get("error"),
            "gemini": gem.get("data"),
            "final_score": None
        }

        if row["gemini_ok"] and row["gemini"]:
            row["final_score"] = compute_final_score(row["gemini"])

        rows.append(row)

    JOBS[job_id] = {"product_desc": product_desc, "rows": rows}
    return redirect(url_for("results", job_id=job_id))


@app.get("/results/<job_id>")
def results(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        flash("Job not found (server restart clears MVP storage).", "danger")
        return redirect(url_for("index"))

    rows = sorted(
        job["rows"],
        key=lambda r: (r["final_score"] is None, -(r["final_score"] or 0))
    )
    return render_template("results.html", job_id=job_id, product_desc=job["product_desc"], rows=rows)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")), debug=False)
