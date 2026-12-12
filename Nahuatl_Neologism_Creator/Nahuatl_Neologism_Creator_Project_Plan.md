# Nahuatl_Neologism_Creator — Project Plan

**Created:** 2026-12-12
**Last updated:** 2026-12-12
**Status:** Active

---

## Overview

Community platform for coining new Nahuatl words for technical concepts that lack native terms. Based on the Hawaiian Lexicon Committee / Kuene (ACL 2025) model. Users submit concepts in English or Spanish, the system checks all known dictionaries first (certainty gate), then generates 3–5 Nahuatl candidates using Claude with native morpheme compounding. Community members vote; ratified entries enter a dictionary with discarded alternatives preserved.

**Design constraints:** No Spanish/English borrowing — native Nahuatl morphemes only. ACK orthography (IDIEZ standard). Chinese calque parallels shown to voters as derivation rationale.

---

## Checkpoint — 2026-12-12

### Work completed this session

- **P0 — `db.py`**: SQLite schema with 4 tables (users, concepts, candidates, votes). Full CRUD helpers for all tables. `cast_vote()` auto-triggers `ratify_candidate()` when threshold reached (5 voters + 60% approval). `export_dictionary()` returns ratified entries with archived alternatives embedded. Tested and working.
- **P0 — `lookup.py`**: 4-source certainty gate: IDIEZ exact + filtered multi-word substring → Sullivan ES gloss scan → vocab mirror (headword + gloss fields) → ratified DB. Fixed bugs: single-word substring false positive (e.g. "intelligence" matching "artificial intelligence"), IDIEZ key `" in"` false positive, vocab headword-only match missing. `LookupResult.to_dict()` for JSON serialization. Tested against live dictionaries.
- **P1 — `generator.py`**: Claude API caller using `requests` (not anthropic SDK — SDK requires `jiter`/Rust which won't compile on ARM Android). Builds morpheme palette from IDIEZ + Sullivan (up to 18 hints). System prompt encodes ACK orthography rules, 4 compounding strategies in priority order (native_compound > calque > classical_root > three_root), NNC combining-form rules (tl-class drops -tl, -liztli/-yotl nominalizers, -can/-yan locative, -qui agent). Parses JSON response, normalizes missing fields. Smoke-tested: "artificial intelligence / inteligencia artificial" → 5 candidates, all with fluent Nahuatl definitions and correct confidence ranking.
- **P2 — `api.py`**: Flask REST API, 8 endpoints. Auth: `X-API-Key` for `/propose`, `X-User-Email` for `/vote` (auto-creates user account). Error handlers for 400/401/404/409/500. Endpoints: `/health`, `/lookup`, `/propose`, `/proposals`, `/proposals/<id>`, `/vote`, `/dictionary`, `/dictionary/export.json`. All routes smoke-tested with Flask test client.
- **Deploy artifacts** (`deploy/`): `neologism.service` (systemd unit, port 8001, 2 gunicorn workers, env var placeholders), `neologism.nginx` (nginx proxy block), `deploy.sh` (one-shot VPS setup script).
- **`CLAUDE.md`** written for the project folder.
- **`.gitignore`**: excludes `neologisms.db`, `__pycache__/`, `.env`.
- **Flask installed** in Termux Python: `pip3 install flask`.

### Current state

The full P0–P2 stack is locally complete and tested:
- Certainty gate correctly gates known words (e.g. "web" → IDIEZ hit) and passes unknowns (e.g. "artificial intelligence" → `proceed_to_generation`)
- Generator calls Claude Haiku and returns valid structured JSON with all required fields
- Flask API enforces auth, returns correct HTTP status codes, routes all requests correctly
- SQLite DB initializes cleanly; ratification logic is wired end-to-end

### Next steps

1. **P3 — VPS deploy**: SSH to 163.176.183.234; clone or pull the Macehualtlahtol repo; edit `deploy/neologism.service` with real `ANTHROPIC_API_KEY` and `NEOLOGISM_API_KEY`; update subdomain in `deploy/neologism.nginx`; run `bash deploy/deploy.sh`; run `certbot --nginx -d <subdomain>` for HTTPS
2. **P4 — Morpheme inventory**: write `morphology.py` to extract productive roots from IDIEZ + Sullivan → save as `morpheme_inventory.json`; use this to seed the generator palette more systematically and reduce missed morphemes
3. **P5 — FT/NYT batch intake**: extract technical terms from user's PDF samples → pipe through `lookup` → batch-propose all gaps → build initial ~200–300 word list for community
4. **Frontend (optional)**: minimal HTML voting UI at the same subdomain — form for concept submission, card view for candidates with Approve/Reject/Alternative buttons

### Notes

- `gunicorn` must be installed on VPS: `pip3 install --user gunicorn` (not in Termux manifest)
- `neologisms.db` is gitignored — initialize on VPS with `python3 db.py` on first deploy
- Subdomain placeholder in `neologism.nginx` is `cdn.nahuatl.tools` — update before deploying
- Env vars `ANTHROPIC_API_KEY` / `NEOLOGISM_API_KEY` go in `[Service]` section of `neologism.service` (marked REPLACE_ME)
- Generator model: `claude-haiku-4-5-20251001` (cost-efficient); upgrade constant `MODEL` in `generator.py` to `claude-sonnet-4-6` if output quality is insufficient
- VPS SSH: `ssh -i ~/.ssh/finapp_oracle ubuntu@163.176.183.234`
