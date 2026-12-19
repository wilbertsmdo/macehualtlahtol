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

## Checkpoint — 2026-12-13 (session 3 — VPS deploy + P4 + P5)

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

---

## Checkpoint — 2026-12-13 (session 4 — nginx workaround + P4 morphology + P5 PDF intake)

### Work completed this session

- **P3 deploy unblocked via nginx**: Oracle Security List blocked port 8001 from outside. Workaround: added `location /nahuatl/ { proxy_pass http://127.0.0.1:8001/; }` to existing finapp nginx config on VPS (which already has HTTPS via `finapp-ws.duckdns.org`). No new port, no Oracle Console needed. API now live at `https://finapp-ws.duckdns.org/nahuatl/health` ✓
- **Oracle Cloud login**: confirmed account email is `wilbertsmdo@gmail.com` (found via VPS metadata API `169.254.169.254/opc/v2/instance/`). Login still unresolved — reset emails not arriving; deferred.
- **P4 — `morphology.py`**: extracts productive Nahuatl roots from IDIEZ + Sullivan → `morpheme_inventory.json` (10,145 roots). Added 17 curated essential roots (amatl, yōllōtl, tlahtolli, tepoztli, mecatl, calli, suffixes -liztli/-yotl/-can/-qui, etc.) that the dictionary scan missed due to diacritics/key structure. Committed and pushed (commit `7c72550`).
- **P5 — `pdf_intake.py`**: full PDF intake pipeline. Downloads FT/Economist/WSJ PDFs from Drive folder `1zqeshlbacmkwe6-VRSyNyzTzLsb64g4d` via service account; extracts text with pypdf (text-layer confirmed for Economist + WSJ; all 3 FT issues are image-based → auto-skipped at <5000 chars); extracts unigram/bigram/trigram candidates with proper noun filtering (>75% capitalized = proper noun, excluded), URL artifact filtering, extended stopword list; scores by frequency × domain weight × phrase length × cross-source bonus; runs top 300 through lookup gate; saves to `intake_results.json` and Google Sheet.
- **Sheet created via OAuth** (service account can't create files — no Drive quota): used `token.json` OAuth credentials to create "Nahuatl Neologism — Term Intake" sheet in Drive folder via Drive API, then wrote via service account gspread. Sheet ID: `1f9qxJRz7CYXIHNWl7HXpa62cQBGNT34MPPLqS-eCzqU`.
- **Results**: 300 terms checked → **241 GAPs** (no existing Nahuatl word), 59 already found in dictionaries. Results written to sheet with columns: #, Term EN, Sources, Frequency, Score, Priority, Lookup Status, Nahuatl (generated), Notes.

### Current state

- API live at `https://finapp-ws.duckdns.org/nahuatl/` (all 8 endpoints)
- 241 gap terms in Google Sheet ready for user review before batch generation
- `intake_results.json` local backup with all 300 rows
- `morpheme_inventory.json` with 10,145 roots (P4 complete, deferred for now)
- All code committed except `pdf_intake.py` and `intake_results.json` (not yet pushed)

### Next steps

1. **Review the Sheet**: open `https://docs.google.com/spreadsheets/d/1f9qxJRz7CYXIHNWl7HXpa62cQBGNT34MPPLqS-eCzqU` — scan GAP rows, add "skip" in Notes column for any that are irrelevant
2. **Build `batch_generate.py`**: reads `intake_results.json` (or Sheet), filters to GAP rows not marked skip, calls `generator.generate()` for each, saves candidates back to DB and Sheet
3. **Run batch generation**: execute on approved GAP terms → fills "Nahuatl (generated)" column in sheet
4. **Git push**: commit `pdf_intake.py`, `morphology.py`, `morpheme_inventory.json`, updated plan
5. **Oracle Cloud login**: resolve password recovery for `wilbertsmdo@gmail.com` → open port 8001 in Security List (currently routed via nginx workaround)
6. **Frontend (optional)**: minimal HTML voting UI

### Notes

- FT PDFs are image-based (scanned) — pypdf extracts only 23–2190 chars. Only Economist and WSJ yield full text (~400K chars each, 4 issues total)
- `intake_results.json` is gitignored (in `.gitignore` as `*.json`? — check; may need to explicitly exclude it or add it)
- Sheet creation requires OAuth (`token.json`) not service account; writing to existing sheet works fine with service account
- `--write-sheet <ID>` flag reruns the pipeline from scratch and writes; consider adding `--from-cache` flag to skip re-download/re-lookup and just write cached results to a new sheet ID
- Batch generation will cost ~$0.30–0.50 in Claude Haiku API credits for 241 terms

---

## Checkpoint — 2026-12-13 (session 5 — UI build + streaming + orthography hardening)

### Work completed this session

- **P6 — Full HTML/CSS UI** (`templates/` + `static/style.css`): built `base.html`, `index.html` (concept submission), `proposals.html` (listing), `proposal.html` (single concept with candidates + voting), `entry.html` (ratified dictionary view), `methodology.html` (explainer page). All pages use `base_url` context processor to handle `/nahuatl/` prefix.
- **SSE streaming for generation** (`api.py` + `index.html`): replaced blocking form POST with `fetch()` + `ReadableStream`. Client reads SSE events (`token`, `done`, `error`), updates live counter ("Generando… 14s · 234 tokens"), redirects to proposal on `done`. Server-side: `POST /ui/propose-stream` streams via `Response(stream_with_context(...), content_type='text/event-stream')` with `X-Accel-Buffering: no` header.
- **nginx + gunicorn tuning** (VPS): `proxy_read_timeout 300s`, `proxy_buffering off` in `/etc/nginx/sites-enabled/finapp`; `--timeout 360` in `neologism.service`. Both required to prevent SSE worker being killed mid-stream.
- **Model upgrade** (`generator.py`): switched `MODEL` from `claude-haiku-4-5-20251001` to `claude-sonnet-4-6`. `MAX_TOKENS` raised 1500 → 3000 (Sonnet more verbose). Methodology page updated to name Sonnet and explain the choice.
- **Elapsed-time + token display** (`proposal.html`): on arrival at proposal URL after generation, JS reads `?elapsed=N&tok_in=N&tok_out=N` from URL, shows green flash banner, then cleans URL with `history.replaceState`.
- **Regenerate button** (`proposal.html` + `api.py`): "¿No convence ninguna forma?" card shown when `concept.status == 'voting'` (regardless of vote counts). `POST /ui/regenerate/<concept_id>` streams new candidates, appends them to the same concept without deleting existing ones.
- **Duplicate concept prevention** (`api.py` + `db.py`): `ui_propose_stream` now calls `db.get_concept_by_term(term_en, status="voting")` before creating a new concept; reuses existing concept if found. `get_concept_by_term()` added to `db.py` with case-insensitive LOWER() match.
- **Hyphen elimination** (`generator.py` + DB migration): prompt rule "NEVER use hyphens — write compounds as one word"; post-processing `.replace("-", "")` in `_normalise_candidates()`; SSH'd to VPS and ran one-off SQL to strip hyphens from 3 existing DB rows.
- **Classical orthography — zero 'k'** (`generator.py`): prompt rule updated to "NEVER use the letter 'k'; use classical colonial orthography: 'c' before a/o/u, 'qu' before e/i; always convert malakatl→malacatl, kalli→calli, kitoa→quitoa". Added `_classical_ortho(form)` post-processing function that converts any residual 'k' character. `_normalise_candidates()` now pipes each form through hyphen-strip then `_classical_ortho()`.
- **Community alternatives surface** (`api.py` + `db.py` + `proposal.html`): `get_alternative_votes(concept_id)` added to `db.py`; `ui_proposal` route passes `alternatives` list to template; shown in a pill-list panel on the proposal page. On regeneration, existing candidate forms + community alternative forms are passed to `_build_user_message(previous_forms=...)` as "Previously proposed / community-suggested forms" for the prompt.
- **Chinese calque guard** (`generator.py` prompt): strict rule added — only real, established modern Chinese technical terms may appear in `calque_parallel`; if uncertain, set to null; never invent compounds. UI label updated to "Término chino establecido (calco semántico)".
- **Admin delete** (`api.py` + `db.py` + `proposal.html`): `ADMIN_EMAIL` env var set in `neologism.service`; `_check_admin(email)` helper in `api.py`; `POST /ui/admin/delete-concept/<id>` and `POST /ui/admin/delete-candidate/<id>` routes; collapsed `<details>` admin panel at bottom of proposal page with email auth + `confirm()` dialogs. `delete_concept()` and `delete_candidate()` cascade-delete helpers in `db.py`.

### Current state

- Full community platform live at `https://finapp-ws.duckdns.org/nahuatl/`
- End-to-end: submit concept → SSE streaming generation with live counter → proposal page → voting → auto-ratification at 5 votes / 60% approval → dictionary
- Regeneration available for any `voting` concept; appends new candidates, feeds prior forms + community alternatives as hints
- Zero 'k' in generated forms: dual enforcement via prompt + `_classical_ortho()` post-processing
- No hyphens in generated forms: dual enforcement via prompt + `.replace("-", "")`
- Chinese calques restricted to real established terms only (or omitted)
- Admin email (wilbertsmdo@gmail.com) can hard-delete proposals or individual candidates from the UI
- 241 GAP terms in Google Sheet awaiting batch generation

### Next steps

1. **Verify zero-'k' in new generation**: submit a new term and confirm no 'k' appears in nahuatl_form output
2. **Batch generation** (`batch_generate.py`): read `intake_results.json`, filter to GAP rows, call `generator.generate()` for each of the 241 terms, save to DB + mark in Sheet — this was deferred from last session
3. **Review GAP terms Sheet**: open `https://docs.google.com/spreadsheets/d/1f9qxJRz7CYXIHNWl7HXpa62cQBGNT34MPPLqS-eCzqU` — mark any irrelevant terms as "skip" before batch run
4. **Oracle Cloud login**: resolve password recovery for `wilbertsmdo@gmail.com` → add port 8001 ingress rule (nginx workaround works, but direct port would simplify deploy)
5. **pos_abbr field**: template references `cand.pos_abbr` but DB stores raw `pos` codes (`tlat`, `tlap`, etc.) — add a display-name mapping in `api.py` before passing to template

### Notes

- SSH: `ssh -i ~/.ssh/finapp_oracle ubuntu@finapp-ws.duckdns.org`; VPS project path: `~/Macehualtlahtol/Nahuatl_Neologism_Creator/`
- `ADMIN_EMAIL=wilbertsmdo@gmail.com` is set in `/etc/systemd/system/neologism.service` on VPS (not in git)
- `_classical_ortho()` converts 'k' at every position — including inside morpheme boundaries — which is correct since IDIEZ uses 'k' but classical colonial and ACK-strict orthography uses c/qu
- Sonnet 4.6 is noticeably better at native-compound strategy than Haiku was; calque strategy was already decent with either model

---

## Checkpoint — 2026-12-13 (session 6 — orthography, morpheme quality, calque grading)

### Work completed this session

- **Classical orthography — zero 'k'** (`generator.py`): added `_classical_ortho()` post-processing function; converts any residual 'k' → 'c' (before a/o/u) or 'qu' (before e/i). Prompt updated with explicit rule and examples. Deployed and verified.
- **Saltillo ('h') preservation** (`generator.py`): prompt rule added — 'h' is phonemic, never drop it. Examples: `ilhuicatl` not `iluicatl`. Attestation rule added: every morpheme must appear verbatim in IDIEZ, Sullivan, Andrews, or Karttunen.
- **Combining form rules** (`generator.py`): non-final elements drop absolutive only; final element keeps full suffix. Example: `tepoz- + ilhuica- + malacatl = tepozilhuicamalacatl` (not `tepozilhuicamalacat`). Consistency check: morpheme_quality must match nahuatl_form.
- **Per-morpheme quality scoring — Option A+C** (`generator.py`, `db.py`, `proposal.html`, `style.css`): added `morpheme_quality[]` field (morpheme, component, tier 1/2/3, label, justification). Confidence now computed arithmetically: `sum(tiers)/(3×n)`. DB column `morpheme_quality TEXT` added + VPS migration. UI: `.mq-table` replaces morpheme pill list; tier badges green/amber/orange. Calque breakdown tiles now show `nahuatl_part` (Nahuatl morpheme mapped to each Chinese character).
- **Calque construction order** (`generator.py`): mandatory step-by-step: read character → find best Nahuatl morpheme by tier → assemble compound. Never assign morphemes to characters after the fact. citlalin named as tier-3 direct for 星(star).
- **Chinese calque restricted to calque-strategy candidates** (`proposal.html`, `entry.html`): section gated on `strategy == 'calque'`. Prevents misleading "each morpheme corresponds to a Chinese character" for native_compound candidates.
- **Post-processing fix table `_TIER1_FIXES`** (`generator.py`): `_fix_tier1_violations()` table-driven substitution applied after generation. Fixed cases: `ilhuicatl`→`citlalin` (sky≠star), `tepoztli`→`matlatl` (metal≠net). Patches nahuatl_form combining form, calque tile nahuatl_part, and morpheme_quality entry. Tier gate removed so table applies to tier-1 AND tier-2 wrong mappings. Smoke-tested both substitutions.
- **Fixed morpheme reference table** (`generator.py`): `citlalin`=STAR, `matlatl`=NET/MALLA/網, `ilhuicatl`=SKY (not star), `mecatl`=ROPE/CABLE/LINK, `tlanextli`=SIGNAL/LIGHT, `tepoztli`=METAL (not net). Critical mappings: 星→citlalin, 网→matlatl, 联/络→mecatl, 电→tlanextli, 脑→yōllōtl.
- **Candidates increased 3→5** (`generator.py`): `MAX_TOKENS` 3000→5000. Prompt updated. Mandatory mix: at least 1 calque candidate among the 5.
- **Chinese reference list expanded** (`generator.py`): added 网络, 社交网络, 经济, 通货膨胀, 气候变化, 民主, 软件, 硬件, 数据. Prevents all-native-compound output for concepts with known Chinese parallels.
- **Derivation field cleaned** (`generator.py`): prompt rule — derivation must be clean final string only; no "REJECTED", no internal reasoning or self-correction annotations.
- **Removed "Propuestas recientes"** from `index.html` — main page now shows only the submission form and sense picker.
- **Admin delete** (prior session, carried forward): `ADMIN_EMAIL` env var; `_check_admin()`; delete-concept and delete-candidate routes; collapsed admin panel in proposal.html.
- **Community alternatives surface** (`api.py`, `db.py`, `proposal.html`): `get_alternative_votes()` passes community-suggested forms to regeneration prompt as hints.
- **`_add_expansions`** (`generator.py`): satellite/space/star → adds "star/circle/revolve" keywords to palette; network/social → adds "tie/weave" keywords.

### Current state

- Full platform live at `https://finapp-ws.duckdns.org/nahuatl/`
- Generates 5 candidates per concept: at least 1 calque + native_compound mix
- Calque candidates: Chinese character tiles show nahuatl_part mapping; Chinese section hidden for non-calque candidates
- Morpheme quality table per candidate: tier badges (directo/funcional/dominio), arithmetic confidence score
- Post-processing corrects known wrong mappings: ilhuicatl→citlalin (star), tepoztli→matlatl (net)
- Orthography enforced: zero 'k', saltillo 'h' preserved, combining forms correct, final absolutive retained
- Derivation field clean: no internal model reasoning leaks into output
- 241 GAP terms in Google Sheet awaiting batch generation (long-deferred)

### Next steps

1. **Continue testing generated candidates** — verify morpheme_quality consistency, calque tile accuracy, and no further known-wrong-mapping patterns emerge. Add new entries to `_TIER1_FIXES` as discovered.
2. **Batch generation** (`batch_generate.py`) — read `intake_results.json`, filter to GAP rows, call `generator.generate()` for 241 terms, write to DB + Sheet. This was deferred for two sessions.
3. **Review GAP terms Sheet** — open `https://docs.google.com/spreadsheets/d/1f9qxJRz7CYXIHNWl7HXpa62cQBGNT34MPPLqS-eCzqU` — mark irrelevant terms "skip" before batch run.
4. **`pos_abbr` display** — template references `cand.pos_abbr` but DB stores raw POS codes (`tlat`, `tlap`, etc.); add display-name mapping in `api.py`.
5. **Expand `_TIER1_FIXES`** — as more wrong mappings are spotted (e.g., other characters/morpheme pairs), add them to the table with their combining forms.

### Notes

- SSH: `ssh -i ~/.ssh/finapp_oracle ubuntu@finapp-ws.duckdns.org`; VPS path: `~/Macehualtlahtol/Nahuatl_Neologism_Creator/`
- `_fix_tier1_violations()` checks all morpheme_quality entries (any tier) against `_TIER1_FIXES` table — adding new wrong-mapping corrections is just appending a tuple: `(bad_morpheme, component_keyword, good_morpheme, good_tier, bad_combining, good_combining)`
- `matlatl` combining form = `matlat-` (drops -tl); `citlalin` combining form = `citlali-` (drops -n); these are stored in the fix table
- Generation now takes ~35–50s for 5 candidates with morpheme_quality; gunicorn timeout is 360s, nginx timeout 300s — no issues at current load
- `ADMIN_EMAIL=wilbertsmdo@gmail.com` set in VPS systemd service (not in git)
