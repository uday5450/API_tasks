"""Simple Flask server to serve api_task.zip on root URL (/)."""

import os
from pathlib import Path
from flask import Flask, jsonify, send_file

BASE_DIR = Path(__file__).resolve().parent
ZIP_PATH = Path(os.environ.get("ZIP_FILE_PATH", BASE_DIR / "api_task.zip"))

app = Flask(__name__)


def _serve_zip():
    if not ZIP_PATH.is_file():
        return jsonify({"error": f"File not found: {ZIP_PATH.name}"}), 404

    return send_file(
        ZIP_PATH,
        mimetype="application/zip",
        as_attachment=True,
        download_name=ZIP_PATH.name,
    )


@app.route("/", methods=["GET"])
def index():
    """Download api_task.zip directly when requesting the root domain."""
    return _serve_zip()


@app.route("/download", methods=["GET"])
def download():
    """Alias route to download api_task.zip."""
    return _serve_zip()


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify(
        {
            "status": "ok",
            "file": ZIP_PATH.name,
            "file_exists": ZIP_PATH.is_file(),
            "size_bytes": ZIP_PATH.stat().st_size if ZIP_PATH.is_file() else 0,
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)
