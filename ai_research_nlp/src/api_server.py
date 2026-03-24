import json
import threading
from pathlib import Path

import numpy as np
from flask import Flask, jsonify, request, send_from_directory
from sklearn.decomposition import PCA

from agents.librarian import LibrarianAgent
from agents.analyst import AnalystAgent
from agents.critic import CriticAgent
from agents.evaluator import EvaluatorAgent

ROOT_DIR = Path(__file__).resolve().parent.parent


def _resolve_frontend_dir() -> Path:
    """Use frontend/ if present; otherwise frontend_final/ (saved snapshot)."""
    for name in ("frontend", "frontend_final"):
        d = ROOT_DIR / name
        if d.is_dir() and (d / "index.html").is_file():
            return d
    return ROOT_DIR / "frontend"


FRONTEND_DIR = _resolve_frontend_dir()

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")

_agents_lock = threading.Lock()
_agents = None


def _load_agents():
    # Heavy initialization (FAISS index + embedding model). Load once per server process.
    global _agents
    with _agents_lock:
        if _agents is not None:
            return _agents
        librarian = LibrarianAgent()
        analyst = AnalystAgent()
        critic = CriticAgent()
        evaluator = EvaluatorAgent()
        _agents = (librarian, analyst, critic, evaluator)
        return _agents


def _try_parse_accuracy(eval_raw: str):
    clean_eval = (
        (eval_raw or "")
        .strip()
        .replace("```json", "")
        .replace("```", "")
    )
    data = json.loads(clean_eval)
    # Ensure required keys exist.
    if "faithfulness" not in data or "relevance" not in data:
        raise ValueError("Missing required accuracy keys.")
    return data


def _parse_accuracy(eval_raw: str):
    default = {"faithfulness": 0.5, "relevance": 0.5, "reasoning": "Audit parsing failed."}
    try:
        return _try_parse_accuracy(eval_raw)
    except Exception:
        return default


def _compute_semantic_map(query_vector, papers):
    """
    Matches Streamlit behavior: PCA(2D) over [query_vector] + [paper vectors]
    and returns plot-ready points for Plotly.
    """
    vectors = [query_vector]
    labels = ["User Query"]
    ids = ["QUERY"]

    for paper in papers:
        vectors.append(paper["vector"])
        labels.append(paper["title"][:50] + "...")
        ids.append(paper["id"])

    X = np.array(vectors)
    if X.shape[0] < 3:
        return None

    pca = PCA(n_components=2)
    X_embedded = pca.fit_transform(X)

    points = []
    for i in range(len(labels)):
        point_type = "Query" if i == 0 else "Paper"
        points.append(
            {
                "x": float(X_embedded[i][0]),
                "y": float(X_embedded[i][1]),
                "label": labels[i],
                "id": ids[i],
                "type": point_type,
            }
        )
    return {"points": points}


def run_research(query: str, top_k: int):
    librarian, analyst, critic, evaluator = _load_agents()

    findings, q_vector = librarian.search(query, top_k=top_k)
    summary = analyst.summarize(query, findings)
    eval_raw = evaluator.evaluate(query, summary, findings)
    accuracy_data = _parse_accuracy(eval_raw)

    # RECURSIVE LOGIC (same threshold as Streamlit)
    if accuracy_data.get("relevance", 1.0) < 0.8:
        refined_query = critic.generate_refined_query(query, findings)
        new_findings, _ = librarian.search(refined_query, top_k=top_k)

        all_f = {f["id"]: f for f in (findings + new_findings)}
        findings = list(all_f.values())[:top_k]

        summary = analyst.summarize(query, findings)
        eval_raw = evaluator.evaluate(query, summary, findings)
        try:
            accuracy_data = _try_parse_accuracy(eval_raw)
        except Exception:
            # Mirror Streamlit behavior: if parsing fails after refinement, keep old accuracy_data.
            pass

    gaps = critic.find_gaps(query, findings)
    plot = _compute_semantic_map(q_vector, findings)

    findings_out = []
    for p in findings:
        findings_out.append(
            {
                "id": p.get("id"),
                "title": p.get("title"),
                "distance": p.get("distance"),
                "abstract": p.get("abstract", "N/A"),
            }
        )

    return {
        "query": query,
        "summary": summary,
        "gaps": gaps,
        "accuracy": accuracy_data,
        "findings": findings_out,
        "plot": plot,
    }


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/styles.css")
def styles_css():
    return send_from_directory(app.static_folder, "styles.css")


@app.route("/app.js")
def app_js():
    return send_from_directory(app.static_folder, "app.js")


@app.route("/api/run", methods=["POST"])
def api_run():
    payload = request.get_json(silent=True) or {}
    query = (payload.get("query") or "").strip()
    top_k = payload.get("top_k", 5)

    if not query:
        return jsonify({"ok": False, "error": "Query is required."}), 400
    try:
        top_k = int(top_k)
    except ValueError:
        return jsonify({"ok": False, "error": "top_k must be an integer."}), 400

    try:
        entry = run_research(query=query, top_k=top_k)
        return jsonify({"ok": True, "entry": entry})
    except FileNotFoundError as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    except Exception as e:
        return jsonify({"ok": False, "error": f"Server error: {str(e)}"}), 500


@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({"ok": True})


if __name__ == "__main__":
    # Run: python src/api_server.py
    app.run(host="0.0.0.0", port=8000, debug=True)

