import os
import base64
import requests
from io import BytesIO
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "static" / "generated"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "image1.jpg"

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
MODEL = "@cf/black-forest-labs/flux-1-schnell"

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/health")
def health():
    configured = bool(ACCOUNT_ID and API_TOKEN)
    return jsonify({"status": "ok", "configured": configured})

@app.post("/api/generate")
def generate():
    body = request.get_json(silent=True) or {}
    prompt = (body.get("prompt") or "").strip()

    if not prompt:
        return jsonify({"error": "Please enter an image prompt."}), 400
    if len(prompt) > 1000:
        return jsonify({"error": "Prompt must be 1,000 characters or fewer."}), 400
    if not ACCOUNT_ID or not API_TOKEN:
        return jsonify({"error": "Cloudflare credentials are missing. Add them to your .env file."}), 500

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{ACCOUNT_ID}/ai/run/{MODEL}"
    )
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            url, headers=headers, json={"prompt": prompt}, timeout=180
        )
        response.raise_for_status()
        result = response.json()

        if not result.get("success") or not result.get("result", {}).get("image"):
            details = result.get("errors") or result.get("messages") or "The provider returned no image."
            return jsonify({"error": str(details)}), 502

        image_bytes = base64.b64decode(result["result"]["image"])
        with Image.open(BytesIO(image_bytes)) as generated:
            generated.convert("RGB").save(OUTPUT_FILE, format="JPEG", quality=95)

        return jsonify({
            "success": True,
            "image_url": f"/static/generated/image1.jpg?v={int(OUTPUT_FILE.stat().st_mtime)}",
            "message": "Your image is ready."
        })

    except requests.exceptions.Timeout:
        return jsonify({"error": "The image service took too long to respond. Please try again."}), 504
    except requests.exceptions.HTTPError:
        try:
            details = response.json()
        except Exception:
            details = response.text[:500]
        return jsonify({"error": f"Cloudflare API error ({response.status_code}): {details}"}), 502
    except requests.exceptions.RequestException as exc:
        return jsonify({"error": f"Could not connect to Cloudflare: {exc}"}), 502
    except (KeyError, ValueError) as exc:
        return jsonify({"error": f"Could not process the image response: {exc}"}), 502
    except Exception as exc:
        app.logger.exception("Image generation failed")
        return jsonify({"error": f"Unexpected error: {exc}"}), 500

@app.get("/api/download")
def download():
    if not OUTPUT_FILE.exists():
        return jsonify({"error": "Generate an image first."}), 404
    return send_file(OUTPUT_FILE, as_attachment=True, download_name="image1.jpg")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=True)
