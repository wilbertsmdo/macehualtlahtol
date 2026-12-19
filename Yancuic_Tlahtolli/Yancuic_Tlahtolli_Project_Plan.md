# Yancuic_Tlahtolli — Project Plan

**Created:** 2026-11-21
**Last updated:** 2026-11-21
**Status:** Active

---

## Overview

A living study companion and reference build for **modern Nahuatl** (Eastern Huasteca Nahuatl, IDIEZ/ACK standard). The project is not a software tool — it is an evolving knowledge base driven by homework, translation questions, and linguistic research sessions. The master reference document is maintained on Google Drive as a PDF and edited collaboratively with Gemini.

**Google Drive master file:** `nahuatl-grammar-and-lexicon-guide.pdf`
- File ID: `1rNmxp5xyGDh8RMhMy6OtJzEK5as0hf1n`
- Drive folder: `1Kyb5fIAaDAkF1qyBEuenWycmjhKpwiQq`

**Scope:** Modern Nahuatl only (not classical). Classical Nahuatl work is in a separate Claude thread.

---

## Checkpoint — 2026-11-21

### Work completed this session

- Established the purpose of this Claude thread: Q&A and brainstorm companion for the modern Nahuatl study project.
- Retrieved and read the master PDF (`nahuatl-grammar-and-lexicon-guide.pdf`, 7 pages) from Google Drive via service account API.
- Performed a full document analysis and brainstorm covering:
  - What the document does well (orthography tables, double object constraint, lexical disambiguation, toponymic morphology)
  - Structural gaps: no full verb conjugation paradigms, no directional prefixes, no causative/reflexive morphology, no locative suffix inventory, thin neologisms section, no regional comparison, no number system
  - Potential project directions: expanded lexical matrix, vernacular-to-ACK normalizer, verb morphology grid, morphological parser
- Answered the first example Q&A question: "How do you say 'business' in Nahuatl?" — mapped the five semantic domains (factory, retail, commerce, enterprise, personal affairs) to their correct ACK terms using the document's disambiguation table.
- Corrected scope: confirmed this project is **modern** Nahuatl, not classical.

### Current state

The master reference document covers:
1. Grammatical framework (agglutinative/polysynthetic overview)
2. ACK orthographic standard (vernacular → ACK normalization rules)
3. Verbal morphosyntax (valency, double object constraint, tense harmony with *nihueli*)
4. Nominal morphology (absolutive state, compounding, possessive prefixes)
5. Gender/sociolinguistic categorization (*tēlpocatl* / *ichpocatl*)
6. Lexical precision / disambiguation (organization, educational spaces, commercial venues, messages)
7. Neologisms (math, engineering, telecom, navigation)
8. Master lexical matrix (19+ terms)

The Claude thread is set up as a live Q&A space: user asks translation/grammar questions, Claude answers using the document, and new terms/rules get flagged for addition to the master file.

### Next steps

1. Continue Q&A sessions — user brings homework questions and translation problems.
2. When a question surfaces a term not in the master lexical matrix, document it here as a candidate for the next revision.
3. Address document gaps as they become relevant:
   - Full verb conjugation paradigm table (preterite/imperfect/future × all person-number)
   - Directional prefixes (*on-*, *huāl-*)
   - Causative/reflexive morphology (*-ltia*, *-tia*, *mo-*)
   - Locative suffix inventory (*-co, -can, -pan, -tzinco, -nahuac*)
   - Expanded neologisms (health, law, government, biology)
   - Vigesimal number system

### Notes

- The master file is edited in Gemini (Google Drive); this Claude thread is for Q&A and research support, not direct file editing.
- Always use ACK orthography (macrons + *h* for glottal stop) in all responses.
- When answering translation questions, check the document first — many terms are already disambiguated there.
- Scope is strictly modern/contemporary Nahuatl (Huasteca variant unless otherwise specified).

---

## Checkpoint — 2026-11-22

### Work completed this session

- Clarified orthographic scope: macrons (ā, ē, ī, ō) are going into disuse and are lower priority; glottal-h marking is the correction priority.
- Mapped all Google Drive and local files accessible to this thread:
  - Drive folder `IDIEZ_Materials` confirmed: 6 PDFs (grammar guide + 5 IDIEZ course materials N1/N2).
  - Google Docs confirmed accessible: `Nahuatl: Notlahtolxitlauhcayotl`, `AMATLANEHNEHUILIZTLI`, `Yancuic Nahuatl: Language`, `YANCUIC TLAPOHUALIZTLI - 02 - #Coloquios`, `Nahuatl: NLP Focus`, `Nahuatl: Nochān oniquīz`.
  - Huehuei Tlahtolli thread (classical Nahuatl) has its own Google Doc `Huehuei Nahuatl` — separate scope.
  - Local mirror at `Huehuei_Tlahtolli/sources/` confirmed with Karttunen, Andrews, Lockhart PDFs + working .txt notes.
- Read the full `Nahuatl: Notlahtolxitlauhcayotl` vocabulary (1,900+ entries organized by Verb / Noun / Adjective / Expression / Grammatical terms / Neologism) from the local `.txt` mirror.
- Determined the vocabulary is in **vernacular orthography** (not ACK): consonant clusters correct, but macrons absent and glottal-h inconsistently marked.
- Wrote `fix_glottal_h.py` — Python script using the Google Docs API to find, replace, and yellow-highlight glottal-h corrections in the live Google Doc.
- Applied 5 corrections to `Nahuatl: Notlahtolxitlauhcayotl` (Doc ID: `1VVrd_fxaE_O5N_6p8OSiqTaOcYfApDSmn8zDcKQREiY`):
  1. `ilcuiloa` → `ihcuiloa` (**high confidence** — correct form already existed as separate entry)
  2. `iilpia` → `ihilpia` (**needs review** — double-ii may be long-ī typo, not glottal marker)
  3. `iillamiqui` → `ihillamiqui` (**needs review** — same double-ii ambiguity)
  4. `iixtemo` → `ihixtemo` (**needs review** — `ix-` prefix morphology uncertain with ih-)
  5. `iixco` → `ihixco` (**needs review** — same as above)
- All 5 changes are highlighted yellow in the Google Doc for user review.

### Current state

- `fix_glottal_h.py` is built and working. The CORRECTIONS list at the top can be extended as new high-confidence corrections are identified.
- The Google Doc `Nahuatl: Notlahtolxitlauhcayotl` has 5 yellow-highlighted corrections pending user verification.
- Full Drive and Docs access confirmed via service account. All 6 IDIEZ PDFs downloaded to `/tmp/`.
- Thread is live for Q&A: user brings homework questions, Claude answers from the grammar guide + vocabulary + IDIEZ course materials.

### Next steps

1. User reviews the 4 "needs review" yellow-highlighted corrections in the Google Doc and confirms or reverts.
2. Add more confirmed glottal-h corrections to `fix_glottal_h.py` CORRECTIONS list as they are identified (from IDIEZ materials, Karttunen cross-reference, or class homework).
3. Continue Q&A sessions — homework questions, translation problems, grammar questions.
4. Address grammar guide gaps as they arise in class:
   - Full verb conjugation paradigm table
   - Directional prefixes (*on-*, *huāl-*)
   - Causative/reflexive morphology
   - Locative suffix inventory
   - Expanded neologisms

### Notes

- `fix_glottal_h.py` processes corrections **last-to-first** by document index to avoid index-shift bugs after each replacement.
- Yellow highlight = applied; orange would be "uncertain" (not yet implemented).
- The Karttunen and Andrews PDFs in `Huehuei_Tlahtolli/sources/` are for classical Nahuatl — cross-reference with caution for modern Huasteca forms.
- ACK on macrons: agreed they are deprioritized vs. glottal-h. Script does not add macrons.

---

## Checkpoint — 2026-11-28

### Work completed this session

- No new code or document changes this session. Checkpoint written to record current project state.

### Current state

- `fix_glottal_h.py` is built and functional. Five glottal-h corrections were applied to the Google Doc `Nahuatl: Notlahtolxitlauhcayotl` in the previous session and are highlighted yellow awaiting user review.
- The project plan and vocabulary tool (`fix_glottal_h.py`) are untracked in git — not yet committed to the Macehualtlahtol monorepo.
- Thread is live for Q&A: user brings homework questions, grammar questions, or translation problems.

### Next steps

1. User reviews the 4 "needs review" yellow-highlighted corrections in `Nahuatl: Notlahtolxitlauhcayotl` and confirms or reverts.
2. Add more confirmed glottal-h corrections to the `CORRECTIONS` list in `fix_glottal_h.py` as they are identified.
3. Commit `Yancuic_Tlahtolli/` folder to the Macehualtlahtol monorepo (currently untracked).
4. Continue Q&A and homework sessions.
5. Address grammar guide gaps as they arise:
   - Full verb conjugation paradigm table
   - Directional prefixes (*on-*, *huāl-*)
   - Causative/reflexive morphology (*-ltia*, *-tia*, *mo-*)
   - Locative suffix inventory (*-co, -can, -pan, -tzinco, -nahuac*)
   - Expanded neologisms

---

## Checkpoint — 2026-11-29

### Work completed this session

- Ran `/catchup` to rebuild project context.
- Performed a full vernacular → ACK orthographic conversion of a blessing/prayer text: *"No uampoj kuali tonali xi pano iniua nochi meceualme kati tin tazojta una ti kin nejki. Totajta-Teoteotzin ma an mex Teochiua uan ma an mex majka chikaualistli."*
- Produced word-by-word conversion table with ACK rules applied:
  - `j` → `h` (glottal stop marker)
  - `k` → `c` / `qu` (before `a/o/u` → `c`; before `e/i` → `qu`)
  - `ua` → `hua`, initial `u-` /w/ → `hu-`
  - `una` → `ihuān` (dialectal/Spanish form → ACK comitative)
  - `meceualme` → `macehualme` (vowel normalised to root form + `ua→hua`)
  - `kin` → `quin`; `nejki` → `nequi`; `majka` → `mahca`; `chikaualistli` → `chicahualistli`
- Flagged two uncertain forms:
  - **`mex`** — likely ACK `no` (also/too) based on syntactic position in optative clause, but unconfirmed; needs IDIEZ text verification.
  - **`tazojta`** — conservative orthographic form `tazohta`; full morpheme restoration gives `titlazohtla` (ti- + tla- + zohtla).

### Current state

- ACK orthographic conversion rules (j→h, k→c/qu, ua→hua) are operationally understood and applied. One open lexical item (`mex`) needs confirmation from IDIEZ course materials.
- `fix_glottal_h.py` still built and working; 5 yellow-highlighted corrections still pending user review in Google Doc `Nahuatl: Notlahtolxitlauhcayotl`.
- `Yancuic_Tlahtolli/` folder remains untracked in git.

### Next steps

1. Confirm or revert the 5 yellow-highlighted corrections in `Nahuatl: Notlahtolxitlauhcayotl`.
2. Look up `mex` in IDIEZ N1/N2 materials — confirm whether it = `no` (also) or another form.
3. Add any new confirmed glottal-h corrections to `fix_glottal_h.py`.
4. Commit `Yancuic_Tlahtolli/` to the Macehualtlahtol monorepo.
5. Continue Q&A and homework sessions.

### Notes

- The blessing text structure (*ma an X ... ma an X ...*) follows the optative + 2pl pattern — useful template for other optative expressions.
- `tazojta` → `titlazohtla` morpheme restoration is a good candidate for a future verb-conjugation paradigm table entry.

---

## Checkpoint — 2026-12-12

### Work completed this session

- **Translation Q&A — "earn money"**: identified `tlanilia` (already in vocab) and `āxia` (new) as the key verbs; added `āxia: llegar, alcanzar, ganar; to arrive, reach, earn` to `#Verb` in both Google Doc and local mirror.
- **Translation Q&A — "a plan"**: brainstormed four nominalized forms from morphological roots; added `Tecpānaliztli`, `Tlatlaliliztli`, `Tlayeyecoliztli`, `Tlayocoyaliztli` to `#Nouns` as CDN entries.
- **Neologism brainstorm — "website"**: five candidates generated (`Tepoztlamanextilcanahya`, `Tepozamacanahya`, `Tepoztlachiyayan`, `Tepoztocamecayotl`, `Tepozixamatl`).
- **Neologism brainstorm — "internet"**: five candidates generated using `tepoz-`, `nehpanoa`, `cemanahuac`, `mecatl`, `nepantla` roots.
- **Vocabulary family lock-in**: `tocamecatl` (web) chosen as the bridge concept; locked in `tocamecatl` → `cemanahuactocamecatl` (internet) → `tocamecacanahya` (website); all three added to `#Nouns` as CDN.
- **`/yancuic-add-word` skill revised**: CDN entries now automatically include `[CDN] — De: morpheme "gloss" + ...` derivation string; both skill copies updated (`~/.claude/commands/` and project `.claude/commands/`).
- **All 7 CDN entries retrofitted** with derivation strings in both Google Doc (via `replaceAllText` batch) and local mirror.
- **Catch-up skills consolidated**: three overlapping skills (`catchup`, `catch-up`, `catchup-read`) merged into one canonical `~/.claude/commands/catchup.md`; ~20 project-level duplicate files deleted.
- **CDN format memory saved**: `feedback_cdn_format.md` added to project memory index.

### Current state

- Vocabulary (`Nahuatl: Notlahtolxitlauhcayotl`) now has a coherent digital/tech family: `tocamecatl` (web) · `cemanahuactocamecatl` (internet) · `tocamecacanahya` (website), plus plan-related nominalizations and `āxia` (to earn).
- All CDN entries carry `[CDN] — De: ...` derivation strings — both in Google Doc and local mirror.
- 5 yellow-highlighted glottal-h corrections from the Nov 22 session remain pending user review in the Google Doc.
- `/yancuic-add-word` skill is up to date in both global and project-level locations.
- Single canonical `/catchup` skill active across all projects.

### Next steps

1. Review and confirm/revert the 5 yellow-highlighted glottal-h corrections in `Nahuatl: Notlahtolxitlauhcayotl`.
2. Look up `mex` in IDIEZ N1/N2 materials — confirm whether it = ACK `no` (also) or another form.
3. Continue Q&A and homework sessions — bring class vocabulary and grammar questions.
4. Add more confirmed glottal-h corrections to `fix_glottal_h.py` CORRECTIONS list as they are identified.
5. Address grammar guide gaps as they arise (verb conjugation paradigm table, directional prefixes, causative/reflexive morphology).

### Notes

- The CDN tag is a provisional marker — entries should be verified against IDIEZ course materials as they become available and the tag removed if the form is confirmed attested.
- `tocamecacanahya` uses `-canahya` (locative suffix) as established in the grammar guide for `Tlamanextilcanahya` (map) — the pattern is consistent with IDIEZ neologism conventions.
- The blessing text structure (*ma an X ... ma an X ...*) remains a useful template for optative + 2pl patterns.

---

## Checkpoint — 2026-12-12

### Work completed this session

- **Recovered lost brainstorm** — system had crashed; recovered neologism generator research from Google Doc `15wEbCHRmjW09T5KgMLhHiGjyp4YcCRrNpBunnAiQURs` (Nahuatl Translator 2 — Project Plan), including WS annotations. All prior vocabulary CDN entries confirmed safe in git.
- **Designed Nahuatl Neologism Creator — full architecture:**
  - Community platform modeled on the **Hawaiian Kuene platform** (ACL 2025 paper)
  - Pipeline: EN/ES input → lookup (certainty gate) → Claude API generation → community vote → ratification → dictionary
  - Lookup checks IDIEZ (6,345), Sullivan (9,782), Notlahtolxitlauhcayotl vocab, ratified DB — returns existing form if found; only proceeds to generation if not found
  - Generator produces **3–5 candidates** per concept, each with: ACK nahuatl form, `De:` derivation string, Spanish/English gloss, Nahuatl monolingual definition (IDIEZ style), Chinese calque parallel, confidence score
  - Strategies: Native compounding (tepoztli + X), Chinese calque (semantic decomposition → morpheme mapping), Classical root + Modern Huasteca pattern (Hebrew/Arabic borrowing model)
  - Chinese calque parallel **shown to voters** as part of rationale — voters may choose the calque form itself as an alternative
  - Discarded candidates preserved in archive with vote counts (full provenance, Hawaiian model)
- **Key design decisions locked:**
  - **Voting identity:** email login (community accountability), initially single user but schema built for multi-user from day one
  - **Voting threshold:** minimum 5 voters + majority before ratification (TBD — can tune)
  - **Nahuatl monolingual definition:** LLM-generated per candidate, IDIEZ prose style
  - **FT/NYT PDF scraping:** user has PDF samples to scrape for the initial ~200–300 missing technical terms target list
- **Defined full output format** (all four pipeline stages): lookup JSON, generator JSON, voting UI, ratified dictionary entry
- **Infrastructure plan:** Oracle VPS (`163.176.183.234`) + nginx + gunicorn Flask app (port 8001) + SQLite — same pattern as Financial Analysis App (`api.py`); Cloudflare free tier for DNS/SSL/CDN; `GET /dictionary/export.json` for 3rd party and Claude access

### Current state

- Architecture is fully designed and agreed upon. No code written yet.
- Google Doc neologism research section preserved with WS annotations, including intent to scrape FT/NYT PDFs for target concept list.
- All prior vocabulary (tocamecatl, cemanahuactocamecatl, tocamecacanahya, āxia, CDN nominalizations) is committed and safe.

### Next steps

1. **P0 — SQLite schema + lookup layer:** create `neologism_creator/` folder in Yancuic_Tlahtolli; write `db.py` (3-table schema: concepts, candidates, votes) and `lookup.py` (checks IDIEZ → Sullivan → vocab → DB in order)
2. **P1 — Claude API generator:** write `generator.py` — semantic decomposition prompt, morpheme search against IDIEZ/Sullivan, 3–5 candidate output with all required fields including Nahuatl definition and Chinese calque
3. **P2 — Flask API:** write `api.py` — `/lookup`, `/propose`, `/proposals`, `/vote`, `/dictionary`, `/dictionary/export.json` endpoints; API key auth for write operations
4. **P3 — Deploy to Oracle VPS:** nginx block at new subdomain, systemd service, copy dictionaries to server
5. **P4 — Morpheme inventory builder:** extract productive roots from IDIEZ + Sullivan via `morphology.py`; save as `morpheme_inventory.json` for generator seeding
6. **P5 — FT/NYT batch scrape:** extract technical terms from PDF samples → run through lookup → batch-propose all gaps → initial word list for community

### Notes

- Project folder will be `Macehualtlahtol/Nahuatl_Neologism_Creator/` — separate from Yancuic_Tlahtolli (the Q&A thread) since it's an independent tool
- Oracle VPS reference: `ssh -i ~/.ssh/finapp_oracle ubuntu@163.176.183.234`; nginx config at `/etc/nginx/sites-available/`; systemd unit pattern at `/etc/systemd/system/finapp.service`
- DB starts as SQLite (`neologisms.db`) — no install required; migrate to PostgreSQL later if vote volume demands it
- Claude API model for generation: `claude-haiku-4-5` for cost (generation is not latency-sensitive); upgrade to Sonnet if quality is insufficient
- Chinese calque parallel is generated by Claude as part of the candidate — it is a **display field** to inform voters, not a separate candidate unless a voter explicitly proposes it

---

## Checkpoint — 2026-12-12

### Work completed this session

- **P0 — db.py** (completed prior session): 4-table SQLite schema (users, concepts, candidates, votes); all CRUD helpers; `cast_vote()` auto-triggers `ratify_candidate()` at 5 voters + 60% approval; `export_dictionary()` embeds archived candidates.
- **P0 — lookup.py** (completed prior session): 4-source certainty gate: IDIEZ exact + multi-word substring → Sullivan ES scan → vocab mirror (headword + gloss) → ratified DB. Fixed false-positive bugs: single-word substring filter, " in" key edge case, headword-only vocab match.
- **P1 — generator.py** (written + smoke-tested): Claude API via `requests` (not SDK — SDK requires Rust/jiter which won't compile on ARM Android). Builds morpheme palette (18 hints) from IDIEZ + Sullivan; constructs detailed system prompt with ACK orthography, 4 compounding strategies, NNC combining-form rules; parses JSON response. Tested with "artificial intelligence / inteligencia artificial" → 5 high-quality candidates with Nahuatl definitions and calque parallels.
- **P2 — api.py** (written + smoke-tested): Flask REST API on port 8001. All 8 endpoints verified: `/health`, `/lookup`, `/propose` (API-key auth), `/proposals`, `/proposals/<id>`, `/vote` (email auth, auto-creates user), `/dictionary`, `/dictionary/export.json`. Auth guards and 400/401/404/409 error handlers all tested.
- **Deploy artifacts**: `deploy/neologism.service` (systemd unit), `deploy/neologism.nginx` (nginx block, port 8001, proxy to 127.0.0.1:8001), `deploy/deploy.sh` (one-shot VPS deploy script). Flask installed in Termux Python (`pip3 install flask`).
- **CLAUDE.md** written for Nahuatl_Neologism_Creator project.
- **`.gitignore`** written (excludes `neologisms.db`, `__pycache__`, `.env`).

### Current state

All four P0–P2 layers are written and locally tested:
- `db.py` ✓ — schema init and all query helpers working
- `lookup.py` ✓ — certainty gate tested against live dictionaries
- `generator.py` ✓ — Claude API call producing valid structured JSON candidates
- `api.py` ✓ — all endpoints returning correct responses with correct auth guards
- Deploy files ready for first VPS push

### Next steps

1. **P3 — VPS deploy**: SSH to 163.176.183.234; clone/pull Macehualtlahtol repo; `bash deploy/deploy.sh`; configure real subdomain in `neologism.nginx`; run `certbot --nginx` for HTTPS; set env vars `ANTHROPIC_API_KEY` and `NEOLOGISM_API_KEY` in the service file
2. **P4 — Morpheme inventory**: write `morphology.py` to extract productive roots from IDIEZ + Sullivan → `morpheme_inventory.json`; use this to seed the generator palette more systematically
3. **P5 — FT/NYT batch scrape**: extract technical terms from user's PDF samples → run through lookup → batch-propose all gaps → initial ~200-300 word list
4. **Frontend (optional)**: minimal HTML voting UI at the same domain — form for submitting concepts, card view for candidates with Approve/Reject buttons

### Notes

- `gunicorn` needs to be installed on VPS: `pip3 install --user gunicorn`
- The neologisms.db file is gitignored — must be initialized on VPS with `python3 db.py` on first deploy
- Subdomain in `neologism.nginx` is placeholder `cdn.nahuatl.tools` — update before deploying
- Env vars go in the `[Service]` block of `neologism.service` — REPLACE_ME placeholders are there

---

## Checkpoint — 2026-12-14

### Work completed this session

- **Morpheme analysis — `manotza`**: confirmed as *ma-* (combining form of *maitl*, hand) + *notza* (to call/summon); meaning: **to beckon**; classified as CDN (not found as a compound in IDIEZ/Sullivan/Karttunen).
- **Morpheme analysis — `motlancuatetonihtoc`**: parsed as *mo-* (reflexive) + *tlancua-* (< *tlantli* + *cua*, to bite) + *tetonia-* (to lean/press — plausible but unverified in IDIEZ) + *-ihtoc* (durative, < *onoc*); meaning: **to be gnawing / grinding teeth**.
- **Morpheme analysis — `tlahtlacolmaca`**: corrected user's parse (user: *tlahtlaco* = middle; correct: *tlahtlacol-* = combining form of *tlahtlacolli*, sin/transgression) + *maca* (to give); meaning: **to cause to sin, to lead into temptation**. Cited Karttunen p. 274, Andrews p. 497, Molina f. 112v.
- **Morpheme analysis — `quechquechoa`**: parsed as reduplicated *quech-* (< *quechtli*, neck) + *-oa* (verbalizer); reduplication marks iterative motion; meaning: **to crane the neck**.
- **Sentence translation**: *Hueliz tlanecizza pampa cuapelechmeh moquechquechoah tlalchi* → "It can be seen because roosters crane their necks down to the ground." Identified all morphemes; *cuapelechmeh* was opaque until user confirmed *cuapelech* = rooster (IDIEZ, animate plural *-meh*).
- **New vocabulary — `cuapelech`**: rooster (IDIEZ-attested); *cua-* (head) + *pelech-* (comb/crest feature) — standard Nahuatl animal-naming by physical feature.
- **`/yancuic-add-word`**: added two entries to `Nahuatl: Notlahtolxitlauhcayotl` (Google Doc + local mirror):
  - `manotza` — updated wrong-format existing entry (`to beacon` → full CDN format with Spanish gloss + derivation string); also inserted in local mirror (was absent).
  - `tlahtlacolmaca` — new insertion after `Tlahtlachilia: investigar`, before `tlahtlacoltia`.

### Current state

- Vocabulary doc and local mirror are in sync for today's additions.
- Two words from this session not yet added to vocabulary: **`quechquechoa`** and **`cuapelech`** (skipped — /yancuic-add-word not invoked for them).
- `tetonia` (to lean/press) still unverified in IDIEZ/Sullivan — `motlancuatetonihtoc` analysis is pending confirmation of that component.
- NNC platform (`https://finapp-ws.duckdns.org/nahuatl/`) unchanged this session; 241 GAP terms in Sheet still awaiting batch generation.

### Next steps

1. Add **`quechquechoa`** and **`cuapelech`** to vocabulary via `/yancuic-add-word`.
2. Verify **`tetonia`** (to lean/press) in IDIEZ N1/N2 materials — confirm or correct the `motlancuatetonihtoc` analysis.
3. Continue Q&A and translation sessions — bring class vocabulary and homework.
4. Run **batch generation** (`batch_generate.py`) for 241 GAP terms — deferred for several sessions.
5. Review GAP terms Sheet before batch run: `https://docs.google.com/spreadsheets/d/1f9qxJRz7CYXIHNWl7HXpa62cQBGNT34MPPLqS-eCzqU`.

### Notes

- *cuapelech* = rooster is in IDIEZ — should be caught by dictionary lookup in future sessions before resorting to morphological inference.
- The sentence *Hueliz tlanecizza pampa cuapelechmeh moquechquechoah tlalchi* is a good example sentence for `quechquechoa` if a gloss example field is ever added to the vocabulary.
- *tlahtlaco* (half/middle, no saltillo) ≠ *tlahtlacol-* (from *tlahtlacolli*, sin, with saltillo + reduplication) — a useful minimal pair to remember.
