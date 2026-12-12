# Nahuatl Neologism Creator — Claude Context

Community platform for coining new Nahuatl words for technical concepts.
Based on the Hawaiian Lexicon Committee / Kuene (ACL 2025) model.

## Python environment

**Interpreter:** `/data/data/com.termux/files/usr/bin/python3` (Termux Python — always use this)

**Package check before installing:** Run the line below first. Only install if it raises `ModuleNotFoundError`.
```bash
/data/data/com.termux/files/usr/bin/python3 -c "import <package>; print('ok')"
```

**Installed packages:** See workspace CLAUDE.md (`/storage/self/primary/PY_Projects/CLAUDE.md`) → "Termux Python — installed packages manifest". Do NOT reinstall packages listed there.

**Additional installs for this project:**
- `flask` — installed via `pip3 install flask`
- `gunicorn` — install on VPS only: `pip3 install --user gunicorn`

## Architecture

```
lookup.py      — certainty gate: IDIEZ → Sullivan → Vocab → DB
generator.py   — Claude API (requests, not SDK) → 3-5 Nahuatl candidates
db.py          — SQLite schema: users, concepts, candidates, votes
api.py         — Flask REST API on port 8001
deploy/        — systemd service, nginx block, deploy.sh
```

## Key design decisions
- **No borrowing**: native Nahuatl morphemes only (no -ción, -ismo, etc.)
- **ACK orthography**: IDIEZ standard, h for glottal stop
- **Chinese calque strategy**: decompose concept → Nahuatl morphemes → compound
- **Ratification threshold**: 5 unique voters + 60% approval
- **Multi-user from day one**: schema has users table with email identity
- **Claude model**: `claude-haiku-4-5-20251001` (cost-efficient; upgrade to sonnet-4-6 if needed)

## Env vars required
```
ANTHROPIC_API_KEY   — for generator.py
NEOLOGISM_API_KEY   — write-auth for /propose endpoint
```

## API endpoints
```
GET  /health
GET  /lookup?q=...&lang=en|es
POST /propose          (X-API-Key required)
GET  /proposals        (?status=voting|ratified|...)
GET  /proposals/<id>
POST /vote             (X-User-Email required)
GET  /dictionary
GET  /dictionary/export.json
```

## VPS deploy
- Server: 163.176.183.234 (Oracle VPS, same as finapp)
- Port: 8001 (finapp is on 8000)
- Subdomain: cdn.nahuatl.tools (or similar — update neologism.nginx)
- Service: `sudo systemctl restart neologism`
- First deploy: `bash deploy/deploy.sh` on VPS

## Dictionary sources (read-only, in Nahuatl_Translator2/)
- `dictionaries/dictionary_idiez.json` — 6,345 EN→NAH entries
- `dictionaries/normalized_sullivan_enriched.json` — 9,782 NAH→NAH
- `../Huehuei_Tlahtolli/sources/Nahuatl_Notlahtolxitlauhacayotl.txt` — vocab mirror
