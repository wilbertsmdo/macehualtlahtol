"""
db.py — SQLite schema and query helpers for the Nahuatl Neologism Creator.

Tables:
  concepts   — a term submitted for neologism generation
  candidates — the generated Nahuatl forms for a concept
  votes      — one row per voter per candidate
  users      — community members (email-based, for accountability)
"""

import sqlite3
import uuid
import hashlib
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "neologisms.db"


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c


def init_db():
    with _conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id          TEXT PRIMARY KEY,
            email       TEXT UNIQUE NOT NULL,
            display_name TEXT,
            role        TEXT DEFAULT 'community',  -- 'community' | 'admin'
            created_at  TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS concepts (
            id          TEXT PRIMARY KEY,
            term_en     TEXT,
            term_es     TEXT,
            submitted_by TEXT REFERENCES users(id),
            created_at  TEXT NOT NULL,
            status      TEXT DEFAULT 'pending'
            -- 'pending' | 'voting' | 'ratified' | 'archived'
        );

        CREATE TABLE IF NOT EXISTS candidates (
            id                  TEXT PRIMARY KEY,
            concept_id          TEXT NOT NULL REFERENCES concepts(id),
            nahuatl_form        TEXT NOT NULL,
            derivation          TEXT NOT NULL,
            nahuatl_definition  TEXT,
            spanish_gloss       TEXT,
            english_gloss       TEXT,
            definition_es       TEXT,  -- full Spanish definition (1-2 sentences)
            definition_en       TEXT,  -- full English definition (1-2 sentences)
            pos                 TEXT,  -- 'tlat'=s. | 'tlap'=adj. | 'quen'=adv. | 'tlach1'=v.i. | 'tlach2'=v.t. | 'tlach3'=v.r.
            strategy            TEXT,
            -- 'native_compound' | 'calque' | 'classical_root' | 'three_root'
            calque_parallel     TEXT,
            calque_breakdown    TEXT,  -- JSON array: [{char, pinyin, meaning_es, meaning_en}]
            morpheme_sources    TEXT,  -- JSON array stored as text
            morpheme_quality    TEXT,  -- JSON array: [{morpheme, component, tier, label, justification}]
            confidence          REAL,
            votes_approve       INTEGER DEFAULT 0,
            votes_reject        INTEGER DEFAULT 0,
            status              TEXT DEFAULT 'active'
            -- 'active' | 'ratified' | 'archived'
        );

        CREATE TABLE IF NOT EXISTS votes (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id TEXT NOT NULL REFERENCES candidates(id),
            user_id      TEXT NOT NULL REFERENCES users(id),
            vote         TEXT NOT NULL,  -- 'approve' | 'reject' | 'alternative'
            alternative  TEXT,           -- filled when vote = 'alternative'
            voted_at     TEXT NOT NULL,
            UNIQUE(candidate_id, user_id)  -- one vote per user per candidate
        );

        CREATE INDEX IF NOT EXISTS idx_candidates_concept
            ON candidates(concept_id);
        CREATE INDEX IF NOT EXISTS idx_votes_candidate
            ON votes(candidate_id);
        CREATE INDEX IF NOT EXISTS idx_concepts_status
            ON concepts(status);
        """)
    print(f"DB initialised at {DB_PATH}")


# ── Users ──────────────────────────────────────────────────────────────────────

def create_user(email: str, display_name: str = None, role: str = "community") -> dict:
    uid = str(uuid.uuid4())
    now = _now()
    with _conn() as c:
        c.execute(
            "INSERT INTO users (id, email, display_name, role, created_at) VALUES (?,?,?,?,?)",
            (uid, email.lower().strip(), display_name, role, now),
        )
    return {"id": uid, "email": email, "display_name": display_name, "role": role}


def get_user_by_email(email: str) -> dict | None:
    with _conn() as c:
        row = c.execute(
            "SELECT * FROM users WHERE email = ?", (email.lower().strip(),)
        ).fetchone()
    return dict(row) if row else None


# ── Concepts ───────────────────────────────────────────────────────────────────

def create_concept(term_en: str, term_es: str, submitted_by: str) -> dict:
    cid = str(uuid.uuid4())
    now = _now()
    with _conn() as c:
        c.execute(
            "INSERT INTO concepts (id, term_en, term_es, submitted_by, created_at) VALUES (?,?,?,?,?)",
            (cid, term_en, term_es, submitted_by, now),
        )
    return {"id": cid, "term_en": term_en, "term_es": term_es, "status": "pending"}


def get_concept(concept_id: str) -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT * FROM concepts WHERE id = ?", (concept_id,)).fetchone()
    return dict(row) if row else None


def list_concepts(status: str = None) -> list[dict]:
    with _conn() as c:
        if status:
            rows = c.execute(
                "SELECT * FROM concepts WHERE status = ? ORDER BY created_at DESC", (status,)
            ).fetchall()
        else:
            rows = c.execute(
                "SELECT * FROM concepts ORDER BY created_at DESC"
            ).fetchall()
    return [dict(r) for r in rows]


def update_concept_status(concept_id: str, status: str):
    with _conn() as c:
        c.execute("UPDATE concepts SET status = ? WHERE id = ?", (status, concept_id))


def get_concept_by_term(term_en: str, status: str = None) -> dict | None:
    """Return the most recent concept matching term_en (case-insensitive), optionally filtered by status."""
    q = term_en.strip().lower()
    with _conn() as c:
        if status:
            row = c.execute(
                "SELECT * FROM concepts WHERE LOWER(term_en) = ? AND status = ? ORDER BY created_at DESC LIMIT 1",
                (q, status),
            ).fetchone()
        else:
            row = c.execute(
                "SELECT * FROM concepts WHERE LOWER(term_en) = ? ORDER BY created_at DESC LIMIT 1",
                (q,),
            ).fetchone()
    return dict(row) if row else None


# ── Candidates ─────────────────────────────────────────────────────────────────

def add_candidate(concept_id: str, candidate: dict) -> dict:
    cid = str(uuid.uuid4())
    import json
    breakdown = candidate.get("calque_breakdown")
    mq = candidate.get("morpheme_quality")
    with _conn() as c:
        c.execute(
            """INSERT INTO candidates
               (id, concept_id, nahuatl_form, derivation, nahuatl_definition,
                spanish_gloss, english_gloss, definition_es, definition_en, pos,
                strategy, calque_parallel, calque_breakdown, morpheme_sources,
                morpheme_quality, confidence)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                cid,
                concept_id,
                candidate["nahuatl_form"],
                candidate["derivation"],
                candidate.get("nahuatl_definition"),
                candidate.get("spanish_gloss"),
                candidate.get("english_gloss"),
                candidate.get("definition_es"),
                candidate.get("definition_en"),
                candidate.get("pos"),
                candidate.get("strategy"),
                candidate.get("calque_parallel"),
                json.dumps(breakdown) if breakdown else None,
                json.dumps(candidate.get("morpheme_sources", [])),
                json.dumps(mq) if mq else None,
                candidate.get("confidence"),
            ),
        )
    return {"id": cid, **candidate}


def delete_concept(concept_id: str):
    """Hard-delete a concept and all its candidates and votes."""
    with _conn() as c:
        c.execute(
            "DELETE FROM votes WHERE candidate_id IN (SELECT id FROM candidates WHERE concept_id = ?)",
            (concept_id,),
        )
        c.execute("DELETE FROM candidates WHERE concept_id = ?", (concept_id,))
        c.execute("DELETE FROM concepts WHERE id = ?", (concept_id,))


def delete_candidate(candidate_id: str):
    """Hard-delete a single candidate and its votes."""
    with _conn() as c:
        c.execute("DELETE FROM votes WHERE candidate_id = ?", (candidate_id,))
        c.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))


def get_alternative_votes(concept_id: str) -> list[str]:
    """Return unique alternative Nahuatl forms submitted by community voters for this concept."""
    with _conn() as c:
        rows = c.execute(
            """SELECT DISTINCT v.alternative
               FROM votes v
               JOIN candidates ca ON v.candidate_id = ca.id
               WHERE ca.concept_id = ? AND v.vote = 'alternative'
                 AND v.alternative IS NOT NULL AND v.alternative != ''
               ORDER BY v.voted_at""",
            (concept_id,),
        ).fetchall()
    return [row["alternative"] for row in rows]


def get_candidates(concept_id: str) -> list[dict]:
    import json
    with _conn() as c:
        rows = c.execute(
            "SELECT * FROM candidates WHERE concept_id = ? ORDER BY confidence DESC",
            (concept_id,),
        ).fetchall()
    results = []
    for r in rows:
        d = dict(r)
        d["calque_breakdown"]  = json.loads(d["calque_breakdown"])  if d.get("calque_breakdown")  else None
        d["morpheme_sources"]  = json.loads(d["morpheme_sources"])  if d.get("morpheme_sources")  else []
        d["morpheme_quality"]  = json.loads(d["morpheme_quality"])  if d.get("morpheme_quality")  else []
        results.append(d)
    return results


def ratify_candidate(candidate_id: str):
    """Mark winner as ratified, archive the rest for the same concept."""
    with _conn() as c:
        concept_id = c.execute(
            "SELECT concept_id FROM candidates WHERE id = ?", (candidate_id,)
        ).fetchone()["concept_id"]
        c.execute(
            "UPDATE candidates SET status = 'archived' WHERE concept_id = ? AND id != ?",
            (concept_id, candidate_id),
        )
        c.execute(
            "UPDATE candidates SET status = 'ratified' WHERE id = ?", (candidate_id,)
        )
        c.execute(
            "UPDATE concepts SET status = 'ratified' WHERE id = ?", (concept_id,)
        )


# ── Votes ──────────────────────────────────────────────────────────────────────

RATIFY_THRESHOLD_VOTERS  = 5    # minimum unique voters before ratification is triggered
RATIFY_THRESHOLD_APPROVE = 0.6  # minimum approval ratio

def cast_vote(candidate_id: str, user_id: str, vote: str, alternative: str = None):
    """
    vote must be 'approve' | 'reject' | 'alternative'.
    Returns updated vote counts and whether ratification was triggered.
    """
    now = _now()
    with _conn() as c:
        try:
            c.execute(
                "INSERT INTO votes (candidate_id, user_id, vote, alternative, voted_at) VALUES (?,?,?,?,?)",
                (candidate_id, user_id, vote, alternative, now),
            )
        except sqlite3.IntegrityError:
            raise ValueError(f"User {user_id} already voted on candidate {candidate_id}")

        # Update denormalised vote counts on the candidate row
        if vote == "approve":
            c.execute("UPDATE candidates SET votes_approve = votes_approve + 1 WHERE id = ?", (candidate_id,))
        elif vote == "reject":
            c.execute("UPDATE candidates SET votes_reject = votes_reject + 1 WHERE id = ?", (candidate_id,))

        counts = c.execute(
            "SELECT votes_approve, votes_reject FROM candidates WHERE id = ?", (candidate_id,)
        ).fetchone()
        approve, reject = counts["votes_approve"], counts["votes_reject"]
        total = approve + reject

    ratified = False
    if total >= RATIFY_THRESHOLD_VOTERS and total > 0:
        if approve / total >= RATIFY_THRESHOLD_APPROVE:
            ratify_candidate(candidate_id)
            ratified = True

    return {"votes_approve": approve, "votes_reject": reject, "ratified": ratified}


# ── Dictionary export ──────────────────────────────────────────────────────────

def export_dictionary() -> list[dict]:
    """Return all ratified entries with their archived candidates."""
    import json
    with _conn() as c:
        ratified = c.execute(
            """SELECT ca.*, co.term_en, co.term_es, co.id AS concept_id
               FROM candidates ca
               JOIN concepts co ON ca.concept_id = co.id
               WHERE ca.status = 'ratified'
               ORDER BY co.created_at DESC""",
        ).fetchall()

        entries = []
        for r in ratified:
            archived = c.execute(
                "SELECT * FROM candidates WHERE concept_id = ? AND status = 'archived'",
                (r["concept_id"],),
            ).fetchall()
            entries.append({
                "id": r["concept_id"],
                "nahuatl": r["nahuatl_form"],
                "spanish": r["spanish_gloss"],
                "english": r["english_gloss"],
                "term_en_input": r["term_en"],
                "term_es_input": r["term_es"],
                "nahuatl_definition": r["nahuatl_definition"],
                "definition_es": r["definition_es"],
                "definition_en": r["definition_en"],
                "pos": r["pos"],
                "derivation": r["derivation"],
                "strategy": r["strategy"],
                "calque_parallel": r["calque_parallel"],
                "calque_breakdown": json.loads(r["calque_breakdown"] or "null"),
                "morpheme_sources": json.loads(r["morpheme_sources"] or "[]"),
                "tag": "CDN",
                "votes": {"approve": r["votes_approve"], "reject": r["votes_reject"]},
                "archived_candidates": [
                    {
                        "nahuatl_form": a["nahuatl_form"],
                        "derivation": a["derivation"],
                        "votes": {"approve": a["votes_approve"], "reject": a["votes_reject"]},
                        "status": "archived",
                    }
                    for a in archived
                ],
            })
    return entries


# ── Helpers ────────────────────────────────────────────────────────────────────

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


if __name__ == "__main__":
    init_db()
