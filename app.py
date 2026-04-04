"""Campus Map — standalone CCCC interactive campus map application.

Runs on port 4300 alongside the work-notes app (port 4200).
"""

import json
import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "static" / "data"

app = Flask(
    __name__,
    static_folder=str(BASE_DIR / "static"),
    template_folder=str(BASE_DIR / "templates"),
)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "campus-map-dev-key")

# Optional: work-notes base URL for cross-linking
WORK_NOTES_URL = os.environ.get("WORK_NOTES_URL", "http://127.0.0.1:4200")


# ── JSON data loaders ────────────────────────────────────

def _load_json(filename):
    path = DATA_DIR / filename
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ── Routes ───────────────────────────────────────────────

@app.route("/")
def index():
    """Main campus map page."""
    campus_map_urls = {
        "LMC": "https://www.cccc.edu/student-life/campuses-parking/lee-county-locations",
        "HMC": "https://www.cccc.edu/student-life/campuses-parking/harnett-county-locations",
        "PMC": "https://www.cccc.edu/student-life/campuses-parking/chatham-county-locations",
        "CMC": "https://www.cccc.edu/student-life/campuses-parking/chatham-county-locations",
    }
    return render_template(
        "map.html",
        campus_map_urls=campus_map_urls,
        work_notes_url=WORK_NOTES_URL,
    )


# ── API endpoints ────────────────────────────────────────

@app.route("/api/campus-pins")
def api_campus_pins():
    return jsonify(_load_json("campus_pins.json"))


@app.route("/api/campus-geo")
def api_campus_geo():
    return jsonify(_load_json("campus_geo.json"))


@app.route("/api/campus-pdf/<campus_code>")
def api_campus_pdf(campus_code: str):
    """Proxy a campus map PDF from cccc.edu to avoid CORS issues."""
    data = _load_json("campus_pins.json")
    campus = data.get("campuses", {}).get(campus_code.upper())
    if not campus or not campus.get("pdf_url"):
        return "Unknown campus", 404
    pdf_url = campus["pdf_url"]
    if not pdf_url.startswith("https://www.cccc.edu/"):
        return "Invalid URL", 400
    try:
        import requests as _req

        resp = _req.get(pdf_url, timeout=30, stream=True)
        resp.raise_for_status()
        return app.response_class(
            resp.content,
            mimetype="application/pdf",
            headers={"Cache-Control": "public, max-age=86400"},
        )
    except Exception:
        return "Failed to fetch PDF", 502


@app.route("/api/map/people")
def api_map_people():
    """Proxy people search to work-notes app."""
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])
    try:
        import requests as _req

        resp = _req.get(
            f"{WORK_NOTES_URL}/api/map/people",
            params={"q": q},
            timeout=10,
        )
        resp.raise_for_status()
        return jsonify(resp.json())
    except Exception:
        return jsonify([])


@app.route("/api/map/floor-people")
def api_map_floor_people():
    """Proxy floor-people to work-notes app."""
    campus_code = request.args.get("campus", "")
    page_str = request.args.get("page", "")
    if not campus_code or not page_str:
        return jsonify([])
    try:
        import requests as _req

        resp = _req.get(
            f"{WORK_NOTES_URL}/api/map/floor-people",
            params={"campus": campus_code, "page": page_str},
            timeout=10,
        )
        resp.raise_for_status()
        return jsonify(resp.json())
    except Exception:
        return jsonify([])


@app.route("/api/campus-pins", methods=["POST"])
def api_campus_pins_update():
    """Debug-only: update pin coordinates."""
    if not app.debug:
        return jsonify({"error": "Edit mode only available in debug"}), 403
    req = request.get_json(silent=True)
    if not req:
        return jsonify({"error": "Missing JSON body"}), 400
    campus_code = req.get("campus", "").upper()
    pin_id = req.get("pin_id", "")
    x = req.get("x")
    y = req.get("y")
    if not campus_code or not pin_id or x is None or y is None:
        return jsonify({"error": "Missing campus, pin_id, x, or y"}), 400

    pins_path = DATA_DIR / "campus_pins.json"
    if not pins_path.exists():
        return jsonify({"error": "Pin data file not found"}), 404
    with open(pins_path, encoding="utf-8") as f:
        pin_data = json.load(f)
    campus = pin_data.get("campuses", {}).get(campus_code)
    if not campus:
        return jsonify({"error": f"Unknown campus {campus_code}"}), 404
    for pin in campus.get("pins", []):
        if pin["id"] == pin_id:
            pin["x"] = float(x)
            pin["y"] = float(y)
            with open(pins_path, "w", encoding="utf-8") as f:
                json.dump(pin_data, f, indent=2)
            return jsonify({"ok": True, "pin_id": pin_id, "x": pin["x"], "y": pin["y"]})
    return jsonify({"error": f"Pin {pin_id} not found"}), 404


# ── Main ─────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=4300, debug=True)
