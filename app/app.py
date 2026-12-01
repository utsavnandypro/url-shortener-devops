import os
import string
import random
import redis
from flask import Flask, request, jsonify, redirect, render_template_string

app = Flask(__name__)

r = redis.Redis(
    host=os.environ.get("REDIS_HOST", "redis"),
    port=int(os.environ.get("REDIS_PORT", 6379)),
    decode_responses=True
)

HTML_UI = """
<!DOCTYPE html>
<html>
<head>
  <title>3-Tier Docker URL Shortener</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; display: flex; justify-content: center; padding-top: 80px; }
    .card { background: #1e293b; padding: 32px; border-radius: 12px; width: 460px; box-shadow: 0 10px 25px rgba(0,0,0,0.4); }
    input { width: 100%; padding: 12px; margin: 12px 0; border-radius: 6px; border: 1px solid #334155; background: #0f172a; color: white; box-sizing: border-box; }
    button { width: 100%; padding: 12px; background: #3b82f6; color: white; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; }
    button:hover { background: #2563eb; }
    .result { margin-top: 20px; padding: 12px; background: #0f172a; border-radius: 6px; word-break: break-all; display: none; }
    a { color: #38bdf8; }
  </style>
</head>
<body>
  <div class="card">
    <h2>URL Shortener</h2>
    <p style="color:#94a3b8;font-size:14px;">Nginx &rarr; Flask &rarr; Redis (3-Tier Container Stack)</p>
    <input id="urlInput" type="url" placeholder="https://github.com/utsavnandypro" required />
    <button onclick="shorten()">Shorten URL</button>
    <div id="result" class="result"></div>
  </div>
  <script>
    async function shorten() {
      const url = document.getElementById('urlInput').value;
      const res = await fetch('/shorten', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({url})
      });
      const data = await res.json();
      const box = document.getElementById('result');
      box.style.display = 'block';
      if (data.short_url) {
        box.innerHTML = `Short Link: <a href="${data.short_url}" target="_blank">${data.short_url}</a>`;
      } else {
        box.innerText = data.error || 'Error';
      }
    }
  </script>
</body>
</html>
"""

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))

@app.route("/")
def index():
    return render_template_string(HTML_UI)

@app.route("/shorten", methods=["POST"])
def shorten():
    data = request.get_json() or {}
    long_url = data.get("url", "").strip()
    if not long_url.startswith(("http://", "https://")):
        return jsonify({"error": "Valid http:// or https:// URL required"}), 400
    code = generate_code()
    r.set(f"url:{code}", long_url)
    r.set(f"clicks:{code}", 0)
    short_url = f"{request.host_url}{code}"
    return jsonify({"code": code, "short_url": short_url, "clicks": 0}), 201

@app.route("/<code>")
def redirect_url(code):
    long_url = r.get(f"url:{code}")
    if not long_url:
        return jsonify({"error": "Short URL not found"}), 404
    r.incr(f"clicks:{code}")
    return redirect(long_url, code=302)

@app.route("/stats/<code>")
def stats(code):
    long_url = r.get(f"url:{code}")
    if not long_url:
        return jsonify({"error": "Short URL not found"}), 404
    clicks = int(r.get(f"clicks:{code}") or 0)
    return jsonify({"code": code, "url": long_url, "clicks": clicks})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
