from flask import Flask, request, jsonify
from flask_cors import CORS
import os, requests
from dotenv import load_dotenv

load_dotenv()
HF_TOKEN = (os.getenv("HF_TOKEN") or "").strip()
HF_MODEL = (os.getenv("HF_MODEL") or "nlptown/bert-base-multilingual-uncased-sentiment").strip()
HF_URL   = f"https://api-inference.huggingface.co/models/{HF_MODEL}"
TIMEOUT  = int((os.getenv("TIMEOUT") or "60").strip())

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

HEADERS = {"Content-Type": "application/json"}
if HF_TOKEN:
    HEADERS["Authorization"] = f"Bearer {HF_TOKEN}"

LABEL_MAP = {
    "1 star": "Muy negativo",
    "2 stars": "Negativo",
    "3 stars": "Neutral",
    "4 stars": "Positivo",
    "5 stars": "Muy positivo",
}

@app.get("/health")
def health():
    ok = bool(HF_TOKEN)
    return jsonify({"ok": ok, "msg": "OK" if ok else "Falta HF_TOKEN en .env"}), (200 if ok else 500)

@app.post("/analyze")
def analyze():
    try:
        data = request.get_json(force=True, silent=True) or {}
        text = (data.get("text") or "").strip()
        if not text:
            return jsonify({"error": "El texto es requerido."}), 400
        if len(text) > 3000:
            return jsonify({"error": "El texto supera el límite (3000 caracteres)."}), 413

        resp = requests.post(HF_URL, headers=HEADERS, json={"inputs": text}, timeout=TIMEOUT)
        if resp.status_code == 503:
            return jsonify({"error": "El modelo se está cargando. Intenta de nuevo en unos segundos."}), 503
        if not resp.ok:
            return jsonify({"error": f"Fallo en IA: {resp.status_code}, {resp.text[:200]}"}), 502

        payload = resp.json()
        scores = payload[0] if isinstance(payload, list) else payload
        best = max(scores, key=lambda x: x.get("score", 0.0))
        label = best.get("label", "")
        sentiment = LABEL_MAP.get(label, "Desconocido")

        return jsonify({
            "sentiment": sentiment,
            "confidence": round(best.get("score", 0.0), 4),
            "raw": scores
        }), 200

    except requests.Timeout:
        return jsonify({"error": "Tiempo de espera excedido al consultar la IA."}), 504
    except Exception as e:
        return jsonify({"error": f"Error inesperado: {str(e)[:200]}"}), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
