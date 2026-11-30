# app.py -- simple web UI for the search engine
# http://127.0.0.1:5000

from urllib.parse import urlparse

from flask import Flask, jsonify, render_template, request

import query

app = Flask(__name__)
query.load_resources()  # load the index once at startup

MAX_K = 50


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()
    try:
        k = max(1, min(int(request.args.get("k", 10)), MAX_K))
    except ValueError:
        k = 10

    if not q:
        return jsonify({"query": q, "results": [], "elapsed_ms": 0})

    urls, elapsed_ms = query.search(q, k)
    results = [{"url": u, "domain": urlparse(u).netloc} for u in urls]
    return jsonify({"query": q, "results": results, "elapsed_ms": round(elapsed_ms, 2)})


if __name__ == "__main__":
    app.run(debug=False, threaded=True)