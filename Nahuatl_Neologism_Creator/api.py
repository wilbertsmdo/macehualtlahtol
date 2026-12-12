"""
api.py — Flask REST API for the Nahuatl Neologism Creator.

Endpoints:
  GET  /lookup                  certainty gate
  POST /propose                 submit concept → lookup → generate
  GET  /proposals               list all concepts with status
  GET  /proposals/<id>          one concept + its candidates + votes
  POST /vote                    cast a vote on a candidate
  GET  /dictionary              all ratified entries
  GET  /dictionary/export.json  full JSON export

Auth:
  Write endpoints require  X-API-Key: <NEOLOGISM_API_KEY env var>
  Voting also requires     X-User-Email: <email>  (auto-creates account)
"""

import os
import logging
from functools import wraps

from flask import Flask, request, jsonify, abort

import db
import lookup as lk
import generator as gen

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

app = Flask(__name__)

API_KEY = os.environ.get("NEOLOGISM_API_KEY", "")


# ── Auth helpers ───────────────────────────────────────────────────────────────

def _require_api_key(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not API_KEY:
            abort(500, "NEOLOGISM_API_KEY not configured on server")
        if request.headers.get("X-API-Key") != API_KEY:
            abort(401, "Invalid or missing X-API-Key")
        return f(*args, **kwargs)
    return wrapper


def _get_or_create_user(email: str, display_name: str = None) -> dict:
    user = db.get_user_by_email(email)
    if not user:
        user = db.create_user(email, display_name or email.split("@")[0])
    return user


def _require_user():
    """Extract user from X-User-Email header; create account if new."""
    email = request.headers.get("X-User-Email", "").strip().lower()
    if not email or "@" not in email:
        abort(400, "X-User-Email header required (valid email address)")
    return _get_or_create_user(email)


# ── Error handlers ─────────────────────────────────────────────────────────────

@app.errorhandler(400)
@app.errorhandler(401)
@app.errorhandler(404)
@app.errorhandler(500)
def _handle_error(e):
    return jsonify({"error": str(e.description)}), e.code


# ── GET /lookup ────────────────────────────────────────────────────────────────

@app.get("/lookup")
def lookup_endpoint():
    """
    Query: ?q=artificial+intelligence&lang=en
    Returns the LookupResult dict.
    """
    q = request.args.get("q", "").strip()
    lang = request.args.get("lang", "en").strip()
    if not q:
        abort(400, "Query parameter 'q' is required")
    if lang not in ("en", "es"):
        abort(400, "lang must be 'en' or 'es'")

    result = lk.lookup(q, lang)
    return jsonify(result.to_dict())


# ── POST /propose ──────────────────────────────────────────────────────────────

@app.post("/propose")
@_require_api_key
def propose():
    """
    Body: {"term_en": "...", "term_es": "...", "submitter_email": "..."}

    1. Runs the certainty gate.
    2. If a word exists: returns {found: true, existing: ...}
    3. If not: runs generator, saves concept + candidates, returns full data.
    """
    body = request.get_json(force=True, silent=True) or {}
    term_en = (body.get("term_en") or "").strip()
    term_es = (body.get("term_es") or "").strip()
    submitter_email = (body.get("submitter_email") or "anonymous@nahuatl.community").strip()

    if not term_en:
        abort(400, "term_en is required")

    # Certainty gate
    lang = "en" if term_en else "es"
    result = lk.lookup(term_en or term_es, lang)
    if result.found:
        return jsonify({
            "found": True,
            "action": "return_existing",
            "existing": result.to_dict(),
        })

    # Generate
    user = _get_or_create_user(submitter_email)
    try:
        gen_result = gen.generate(term_en, term_es)
    except Exception as e:
        log.error(f"Generator error: {e}")
        abort(500, f"Generation failed: {e}")

    concept = db.create_concept(term_en, term_es, user["id"])
    db.update_concept_status(concept["id"], "voting")

    saved_candidates = []
    for c in gen_result.get("candidates", []):
        saved = db.add_candidate(concept["id"], c)
        saved_candidates.append(saved)

    return jsonify({
        "found": False,
        "action": "generated",
        "concept": concept,
        "semantic_decomposition": gen_result.get("semantic_decomposition", {}),
        "candidates": saved_candidates,
    }), 201


# ── GET /proposals ─────────────────────────────────────────────────────────────

@app.get("/proposals")
def list_proposals():
    """
    Query: ?status=voting|pending|ratified|archived  (optional)
    Returns list of concepts ordered by newest first.
    """
    status = request.args.get("status", "").strip() or None
    concepts = db.list_concepts(status)
    return jsonify({"proposals": concepts, "count": len(concepts)})


# ── GET /proposals/<id> ────────────────────────────────────────────────────────

@app.get("/proposals/<concept_id>")
def get_proposal(concept_id: str):
    """Full concept with its candidates and vote counts."""
    concept = db.get_concept(concept_id)
    if not concept:
        abort(404, f"Proposal '{concept_id}' not found")
    candidates = db.get_candidates(concept_id)
    return jsonify({"concept": concept, "candidates": candidates})


# ── POST /vote ─────────────────────────────────────────────────────────────────

@app.post("/vote")
def vote():
    """
    Headers: X-User-Email (required)
    Body: {"candidate_id": "...", "vote": "approve|reject|alternative", "alternative": "..."}

    Returns updated vote counts and whether ratification was triggered.
    """
    user = _require_user()
    body = request.get_json(force=True, silent=True) or {}
    candidate_id = (body.get("candidate_id") or "").strip()
    vote_val = (body.get("vote") or "").strip()
    alternative = (body.get("alternative") or "").strip() or None

    if not candidate_id:
        abort(400, "candidate_id is required")
    if vote_val not in ("approve", "reject", "alternative"):
        abort(400, "vote must be 'approve', 'reject', or 'alternative'")
    if vote_val == "alternative" and not alternative:
        abort(400, "alternative text required when vote='alternative'")

    try:
        result = db.cast_vote(candidate_id, user["id"], vote_val, alternative)
    except ValueError as e:
        abort(409, str(e))

    return jsonify({
        "user_id": user["id"],
        "candidate_id": candidate_id,
        "vote": vote_val,
        **result,
    })


# ── GET /dictionary ────────────────────────────────────────────────────────────

@app.get("/dictionary")
def dictionary():
    """All ratified entries with archived candidates embedded."""
    entries = db.export_dictionary()
    return jsonify({"entries": entries, "count": len(entries)})


# ── GET /dictionary/export.json ────────────────────────────────────────────────

@app.get("/dictionary/export.json")
def dictionary_export():
    """Plain JSON download of the full ratified dictionary."""
    import json
    entries = db.export_dictionary()
    resp = app.response_class(
        response=json.dumps({"nahuatl_neologisms": entries}, ensure_ascii=False, indent=2),
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=nahuatl_neologisms.json"},
    )
    return resp


# ── GET /health ────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "nahuatl-neologism-creator"})


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    db.init_db()
    port = int(os.environ.get("PORT", 8001))
    app.run(host="0.0.0.0", port=port, debug=False)
