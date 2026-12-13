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

import json
import os
import time
import logging
from functools import wraps

from flask import Flask, request, jsonify, abort, render_template, redirect, url_for, flash, Response, stream_with_context

import db
import lookup as lk
import generator as gen

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "nahuatl-neologism-dev-secret")

# Inject base_url into every template so links include the nginx subpath prefix.
# Set URL_PREFIX=/nahuatl in the environment when serving behind a proxy prefix.
# (Do NOT use SCRIPT_NAME — gunicorn passes that into the WSGI environ causing errors.)
_BASE_URL = os.environ.get("URL_PREFIX", "").rstrip("/")

@app.context_processor
def _inject_base_url():
    return {"base_url": _BASE_URL}

API_KEY    = os.environ.get("NEOLOGISM_API_KEY", "")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "").strip().lower()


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

_ERROR_TITLES = {
    400: "Solicitud incorrecta",
    401: "No autorizado",
    404: "Página no encontrada",
    409: "Conflicto",
    500: "Error del servidor",
}

@app.errorhandler(400)
@app.errorhandler(401)
@app.errorhandler(404)
@app.errorhandler(409)
@app.errorhandler(500)
def _handle_error(e):
    # Return HTML for browser requests, JSON for API calls
    if request.accept_mimetypes.accept_html and not request.path.startswith("/lookup") \
            and not request.path.startswith("/propose") and not request.path.startswith("/vote") \
            and not request.path.startswith("/dictionary") and not request.path.startswith("/disambiguate") \
            and not request.path.startswith("/check-term"):
        return render_template(
            "error.html",
            code=e.code,
            title=_ERROR_TITLES.get(e.code, "Error"),
            message=str(e.description),
        ), e.code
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


# ── POST /disambiguate ─────────────────────────────────────────────────────────

@app.get("/check-term")
def check_term():
    """
    Query: ?q=satellite
    Returns any existing concepts in the DB whose term_en matches the query.
    """
    q = (request.args.get("q") or "").strip().lower()
    if not q:
        return jsonify({"existing": []})
    matches = [
        c for c in db.list_concepts()
        if q in c["term_en"].lower() or q in (c.get("term_es") or "").lower()
    ]
    return jsonify({"existing": matches[:5]})


@app.post("/disambiguate")
def disambiguate_endpoint():
    """
    Body: {"term_en": "satellite", "term_es": "satélite"}
    Returns: {"senses": [{id, domain, label, definition_en, definition_es}]}
    """
    body = request.get_json(force=True, silent=True) or {}
    term_en = (body.get("term_en") or "").strip()
    term_es = (body.get("term_es") or "").strip()
    if not term_en:
        abort(400, "term_en required")
    senses = gen.disambiguate(term_en, term_es)
    return jsonify({"senses": senses})


# ── UI helpers ─────────────────────────────────────────────────────────────────

_POS_LABELS = {
    "tlat":   ("s.",      "sustantivo"),
    "tlap":   ("adj.",    "adjetivo"),
    "quen":   ("adv.",    "adverbio"),
    "tlach1": ("v.i.",    "verbo intransitivo"),
    "tlach2": ("v.t.",    "verbo transitivo"),
    "tlach3": ("v.r.",    "verbo reflexivo"),
}

def _parse_candidate(c: dict) -> dict:
    """Deserialise JSON text fields and add pos_abbr / pos_label."""
    for field in ("calque_breakdown", "morpheme_sources"):
        if isinstance(c.get(field), str):
            try:
                c[field] = json.loads(c[field])
            except (ValueError, TypeError):
                c[field] = None
    pos = c.get("pos") or "tlat"
    abbr, label = _POS_LABELS.get(pos, ("s.", "sustantivo"))
    c["pos_abbr"]  = abbr
    c["pos_label"] = label
    return c


# ── UI routes ──────────────────────────────────────────────────────────────────

@app.get("/")
def ui_index():
    all_concepts = db.list_concepts()
    stats = {
        "total":    len(all_concepts),
        "voting":   sum(1 for c in all_concepts if c["status"] == "voting"),
        "ratified": sum(1 for c in all_concepts if c["status"] == "ratified"),
    }
    recent = all_concepts[:10]
    return render_template("index.html", stats=stats, recent=recent)


@app.post("/ui/propose")
def ui_propose():
    term_en         = request.form.get("term_en", "").strip()
    term_es         = request.form.get("term_es", "").strip()
    email           = request.form.get("email", "anonymous@nahuatl.community").strip().lower()
    sense_label     = request.form.get("sense_label", "").strip()
    sense_definition= request.form.get("sense_definition", "").strip()

    if not term_en:
        flash("El término en inglés es obligatorio.", "error")
        return redirect(_BASE_URL + url_for("ui_index"))

    result = lk.lookup(term_en, "en")
    if result.found:
        flash(f"Ya existe una palabra náhuatl: {result.nahuatl_form} — {result.gloss}", "info")
        return redirect(_BASE_URL + url_for("ui_index"))

    user = _get_or_create_user(email)
    t0 = time.time()
    try:
        gen_result = gen.generate(term_en, term_es, sense_label, sense_definition)
    except Exception as e:
        log.error(f"Generator error: {e}")
        flash(f"Error al generar candidatos: {e}", "error")
        return redirect(_BASE_URL + url_for("ui_index"))
    elapsed = int(time.time() - t0)

    # Store chosen sense in concept term_es field if no Spanish term given
    concept_note = f"{sense_label}: {sense_definition}" if sense_label else term_es
    concept = db.create_concept(term_en, concept_note or term_es, user["id"])
    db.update_concept_status(concept["id"], "voting")
    for c in gen_result.get("candidates", []):
        db.add_candidate(concept["id"], c)

    usage = gen_result.get("usage", {})
    tok_in  = usage.get("input_tokens", "?")
    tok_out = usage.get("output_tokens", "?")
    n_cands = len(gen_result.get("candidates", []))
    flash(
        f"¡{n_cands} candidatos generados en {elapsed}s — {tok_in} tokens entrada / {tok_out} salida!",
        "success",
    )
    return redirect(_BASE_URL + url_for("ui_proposal", concept_id=concept["id"]))


@app.post("/ui/propose-stream")
def ui_propose_stream():
    """
    SSE endpoint for streaming generation.
    Yields:
      data: {"type":"token","output_tokens":N}
      data: {"type":"done","concept_id":"...","elapsed":N,"usage":{...},"n_candidates":N}
      data: {"type":"error","message":"..."}
      data: {"type":"found","message":"..."}
    """
    term_en          = request.form.get("term_en", "").strip()
    term_es          = request.form.get("term_es", "").strip()
    email            = request.form.get("email", "anonymous@nahuatl.community").strip().lower()
    sense_label      = request.form.get("sense_label", "").strip()
    sense_definition = request.form.get("sense_definition", "").strip()

    def _sse(obj):
        return f"data: {json.dumps(obj, ensure_ascii=False)}\n\n"

    def _error_stream(msg):
        yield _sse({"type": "error", "message": msg})

    if not term_en:
        return Response(stream_with_context(_error_stream("El término en inglés es obligatorio.")),
                        content_type="text/event-stream")

    result_lk = lk.lookup(term_en, "en")
    if result_lk.found:
        def _found_stream():
            yield _sse({"type": "found",
                        "message": f"Ya existe: {result_lk.nahuatl_form} — {result_lk.gloss}"})
        return Response(stream_with_context(_found_stream()), content_type="text/event-stream")

    user = _get_or_create_user(email)
    # Reuse existing voting concept instead of creating a duplicate
    existing_concept = db.get_concept_by_term(term_en, status="voting")

    def _gen():
        t0 = time.time()
        try:
            full_result = None
            for event in gen.generate_stream(term_en, term_es, sense_label, sense_definition):
                if event["type"] == "delta":
                    yield _sse({"type": "token", "output_tokens": event["output_tokens"]})
                elif event["type"] == "done":
                    full_result = event["result"]

            if full_result is None:
                yield _sse({"type": "error", "message": "No se recibió respuesta del generador."})
                return

            elapsed = int(time.time() - t0)
            if existing_concept:
                concept = existing_concept
            else:
                concept_note = f"{sense_label}: {sense_definition}" if sense_label else term_es
                concept = db.create_concept(term_en, concept_note or term_es, user["id"])
                db.update_concept_status(concept["id"], "voting")

            for c in full_result.get("candidates", []):
                db.add_candidate(concept["id"], c)

            yield _sse({
                "type":         "done",
                "concept_id":   concept["id"],
                "elapsed":      elapsed,
                "usage":        full_result.get("usage", {}),
                "n_candidates": len(full_result.get("candidates", [])),
            })

        except Exception as e:
            log.error(f"SSE stream error: {e}")
            yield _sse({"type": "error", "message": str(e)})

    return Response(
        stream_with_context(_gen()),
        content_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/ui/regenerate/<concept_id>")
def ui_regenerate(concept_id: str):
    """SSE endpoint: generate new candidates and append them to an existing concept."""
    concept = db.get_concept(concept_id)
    if not concept:
        abort(404)

    term_en  = concept["term_en"]
    term_es  = concept.get("term_es", "") or ""
    sense_label = sense_definition = ""
    if ": " in term_es:
        parts = term_es.split(": ", 1)
        sense_label, sense_definition = parts[0], parts[1]

    # Collect all previously generated forms + community alternatives as hints
    existing_candidates = db.get_candidates(concept_id)
    previous_forms = [c["nahuatl_form"] for c in existing_candidates if c.get("nahuatl_form")]
    previous_forms += db.get_alternative_votes(concept_id)

    def _sse(obj):
        return f"data: {json.dumps(obj, ensure_ascii=False)}\n\n"

    def _gen():
        t0 = time.time()
        try:
            full_result = None
            for event in gen.generate_stream(term_en, term_es, sense_label, sense_definition,
                                             previous_forms=previous_forms or None):
                if event["type"] == "delta":
                    yield _sse({"type": "token", "output_tokens": event["output_tokens"]})
                elif event["type"] == "done":
                    full_result = event["result"]

            if full_result is None:
                yield _sse({"type": "error", "message": "No se recibió respuesta del generador."})
                return

            elapsed = int(time.time() - t0)
            for c in full_result.get("candidates", []):
                db.add_candidate(concept_id, c)

            yield _sse({
                "type":         "done",
                "concept_id":   concept_id,
                "elapsed":      elapsed,
                "usage":        full_result.get("usage", {}),
                "n_candidates": len(full_result.get("candidates", [])),
            })

        except Exception as e:
            log.error(f"Regenerate error: {e}")
            yield _sse({"type": "error", "message": str(e)})

    return Response(
        stream_with_context(_gen()),
        content_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/ui/proposals")
def ui_proposals():
    proposals = db.list_concepts("voting") + db.list_concepts("pending")
    return render_template("proposals.html", proposals=proposals)


@app.get("/ui/proposals/<concept_id>")
def ui_proposal(concept_id: str):
    concept = db.get_concept(concept_id)
    if not concept:
        abort(404)
    candidates   = [_parse_candidate(c) for c in db.get_candidates(concept_id)]
    alternatives = db.get_alternative_votes(concept_id)
    return render_template("proposal.html", concept=concept, candidates=candidates, alternatives=alternatives)


@app.post("/ui/vote")
def ui_vote():
    candidate_id = request.form.get("candidate_id", "").strip()
    concept_id   = request.form.get("concept_id", "").strip()
    vote_val     = request.form.get("vote", "").strip()
    alternative  = request.form.get("alternative", "").strip() or None
    email        = request.form.get("email", "").strip().lower()

    if not email or "@" not in email:
        flash("Correo electrónico inválido.", "error")
        return redirect(_BASE_URL + url_for("ui_proposal", concept_id=concept_id))

    if vote_val not in ("approve", "reject", "alternative"):
        flash("Voto inválido.", "error")
        return redirect(_BASE_URL + url_for("ui_proposal", concept_id=concept_id))

    user = _get_or_create_user(email)
    try:
        result = db.cast_vote(candidate_id, user["id"], vote_val, alternative)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(_BASE_URL + url_for("ui_proposal", concept_id=concept_id))

    if result["ratified"]:
        flash("¡Candidato ratificado! Ha entrado al diccionario.", "success")
        return redirect(_BASE_URL + url_for("ui_dictionary"))

    action_label = {"approve": "aprobado", "reject": "rechazado", "alternative": "alternativa enviada"}
    flash(f"Voto registrado ({action_label.get(vote_val, vote_val)}).", "success")
    return redirect(_BASE_URL + url_for("ui_proposal", concept_id=concept_id))


@app.get("/ui/methodology")
def ui_methodology():
    return render_template("methodology.html")


@app.get("/ui/dictionary")
def ui_dictionary():
    entries = db.export_dictionary()
    return render_template("dictionary.html", entries=entries)


@app.get("/ui/dictionary/<concept_id>")
def ui_entry(concept_id: str):
    entries = db.export_dictionary()
    entry = next((e for e in entries if e["id"] == concept_id), None)
    if not entry:
        abort(404)
    pos = entry.get("pos") or "tlat"
    abbr, label = _POS_LABELS.get(pos, ("s.", "sustantivo"))
    entry["pos_abbr"]  = abbr
    entry["pos_label"] = label
    return render_template("entry.html", entry=entry)


# ── Admin routes ───────────────────────────────────────────────────────────────

def _check_admin(email: str) -> bool:
    return bool(ADMIN_EMAIL) and email.strip().lower() == ADMIN_EMAIL


@app.post("/ui/admin/delete-concept/<concept_id>")
def admin_delete_concept(concept_id: str):
    email = request.form.get("email", "").strip().lower()
    if not _check_admin(email):
        flash("No autorizado.", "error")
        return redirect(_BASE_URL + url_for("ui_proposal", concept_id=concept_id))
    term = (db.get_concept(concept_id) or {}).get("term_en", concept_id)
    db.delete_concept(concept_id)
    flash(f"Propuesta '{term}' eliminada permanentemente.", "success")
    return redirect(_BASE_URL + url_for("ui_proposals"))


@app.post("/ui/admin/delete-candidate/<candidate_id>")
def admin_delete_candidate(candidate_id: str):
    email      = request.form.get("email", "").strip().lower()
    concept_id = request.form.get("concept_id", "").strip()
    if not _check_admin(email):
        flash("No autorizado.", "error")
        return redirect(_BASE_URL + url_for("ui_proposal", concept_id=concept_id))
    db.delete_candidate(candidate_id)
    flash("Candidato eliminado.", "success")
    return redirect(_BASE_URL + url_for("ui_proposal", concept_id=concept_id))


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    db.init_db()
    port = int(os.environ.get("PORT", 8001))
    app.run(host="0.0.0.0", port=port, debug=False)
