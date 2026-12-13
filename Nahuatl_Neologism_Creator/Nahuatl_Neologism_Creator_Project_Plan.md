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

---

## Checkpoint — 2026-12-12 (session 2)

### Work completed this session

- Smoke-tested `generator.py` end-to-end: "artificial intelligence / inteligencia artificial" → 5 candidates with fluent Nahuatl definitions, calque parallel on candidate 2, correct confidence ranking. P1 confirmed working.
- Smoke-tested `api.py` with Flask test client: all 8 endpoints returning correct responses; auth guards (401, 400, 404, 409) all verified.
- Installed Flask in Termux Python: `pip3 install flask`.
- Wrote `deploy/neologism.service`, `deploy/neologism.nginx`, `deploy/deploy.sh`.
- Wrote `CLAUDE.md` and `.gitignore` for the project.
- Wrote `Nahuatl_Neologism_Creator_Project_Plan.md` (this file).
- Committed and pushed all files to `https://github.com/wilbertsmdo/macehualtlahtol.git` (commit `91cabf4`).
- **P3 VPS deploy — partial**: SSH'd to 163.176.183.234; `git clone` of Macehualtlahtol repo; edited `neologism.service` with real API keys; changed bind from `127.0.0.1:8001` to `0.0.0.0:8001` via `sed`; opened iptables: `sudo iptables -I INPUT -p tcp --dport 8001 -j ACCEPT`; installed deps + init'd DB + installed systemd service; `curl localhost:8001/health` returns ok on VPS.
- **Blocker identified**: Oracle Security List (cloud-level firewall) is blocking port 8001 from outside. External `curl http://163.176.183.234:8001/health` times out. Need to add ingress rule in Oracle Cloud Console.

### Current state

- All code (P0–P2) working locally and on VPS internally
- VPS service (`neologism`) running and healthy on port 8001
- **Not yet reachable from internet** — Oracle Security List ingress rule for TCP 8001 not yet added

### Next steps

1. **Unblock port 8001**: cloud.oracle.com → Networking → VCN → Security Lists → Default → Add Ingress Rule (TCP, 0.0.0.0/0, port 8001) → retest `curl http://163.176.183.234:8001/health` from Termux
2. **P4 — Morpheme inventory**: write `morphology.py` to extract productive roots from IDIEZ + Sullivan → `morpheme_inventory.json` for systematic generator seeding
3. **P5 — FT/NYT batch intake**: extract technical terms from PDF samples → pipe through lookup → batch-propose gaps → initial ~200–300 word list
4. **Subdomain + HTTPS**: set up DuckDNS or real domain; update `neologism.nginx`; run `certbot --nginx`
5. **Frontend (optional)**: minimal HTML voting UI — concept submission form, candidate cards with Approve/Reject/Alternative buttons

### Notes

- Oracle Security List is separate from the VPS iptables firewall — both must allow port 8001
- The finapp (port 8000) presumably already has a Security List rule; check if port 8001 can be added alongside it
- ANTHROPIC_API_KEY is set in `/etc/systemd/system/neologism.service` on VPS — not in git
- NEOLOGISM_API_KEY is the write-auth secret for `/propose` — keep it safe alongside the Anthropic key

---

## Checkpoint — 2026-12-13

### Work completed this session

- Attempted to open Oracle Security List ingress rule for port 8001 via cloud.oracle.com — blocked by inability to log in (password unknown, reset email not received at ws@tcp-partners.com)
- No code changes this session

### Current state

Same as previous checkpoint: service running healthy on VPS internally (`curl localhost:8001/health` returns ok), but port 8001 not reachable from internet due to Oracle Security List blocking it.

### Next steps

1. **Recover Oracle Cloud access**: try "Forgot Password" at cloud.oracle.com with `ws@tcp-partners.com`; check spam folder; if no email arrives, contact Oracle support
2. **Once logged in**: Networking → VCN → Security Lists → Default → Add Ingress Rule (TCP, 0.0.0.0/0, port 8001) → retest `curl http://163.176.183.234:8001/health` from Termux
3. **P4 — Morpheme inventory**: write `morphology.py` → `morpheme_inventory.json`
4. **P5 — FT/NYT batch intake**: extract terms from PDF samples → batch-propose gaps
5. **Subdomain + HTTPS**: DuckDNS or real domain; update `neologism.nginx`; certbot

### Notes

- Oracle account email is likely `ws@tcp-partners.com` — no other email is known
- The VPS itself is accessible via SSH (`ssh -i ~/.ssh/finapp_oracle ubuntu@163.176.183.234`), so the service can be managed without Oracle Console access; only the Security List requires the Console
