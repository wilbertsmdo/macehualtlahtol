# Huehuei_Tlahtolli — Project Plan

**Created:** 2026-11-22
**Last updated:** 2026-11-26
**Status:** Active

---

## Overview

Classical Nahuatl philological and paleographic work. Focus is on colonial-era texts — primarily the Codex Osuna (folios 11r, 38r, 38v) and Tlatelolco records — analyzed through seminar sessions at the University of Utah (spring/fall 2025, spring 2026) and Yale (fall 2026).

The master output is a growing **consultation compilation** (`nahuatl_study_compilation.pdf`) documenting linguistic, morphological, and paleographic inquiries: each entry gives a morpheme breakdown, manuscript attestation, and grammar citations (Andrews 2003, Karttunen 1992, Lockhart 1992/2001, Molina 1880).

This thread is strictly Classical Nahuatl. The parallel Modern Nahuatl thread lives in `Yancuic_Tlahtolli/`.

---

## Checkpoint — 2026-11-22

### Work completed this session
- Established the Claude thread for Classical Nahuatl work in `Huehuei_Tlahtolli/`.
- Downloaded master compilation PDF (`nahuatl_study_compilation.pdf`) from Drive — 4 pages, 13 linguistic entries covering Codex Osuna folios 11r, 38r, 38v.
- Audited all 10 source files listed in the compilation's Section 1; corrected OCR errors in Drive IDs from the PDF.
- Downloaded all locally-feasible sources to `sources/`:
  - `Andrews_2003_Grammar.pdf` (35 MB)
  - `Molina_1880_Dictionary.pdf` (12.5 MB)
  - `Lockhart_2001_NAW_Examples.pdf` (221 KB)
  - `16_verb_tenses_modes.pdf` (314 KB)
  - `Nahuatl_as_Written_Full.pdf` (13 MB)
  - `Lockhart_As_Written_GoogleDoc.txt` (955 KB)
  - `Karttunen_Lockhart_1987.pdf` (9.2 MB — Bancroft Dialogues)
  - `Huehuei_Nahuatl_working_notes.txt` (198 KB — exported from live Google Doc; always re-fetch)
  - `Nahuatl_Notlahtolxitlauhacayotl.txt` (58 KB)
  - `AMATLANEHNEHUILIZTLI.txt` (2 KB)
- Identified large Drive-only sources (fetch by page range on demand):
  - Karttunen 1992 Dictionary — `1KDalsyg8G4T9aBJKscLcC1PPyaCA8J-m` (165 MB)
  - Lockhart 1992 *The Nahuas* — `1Xs3tSvN7id1EZLQ5PdiGaLlLH2cduzic` (68 MB)
- Discovered additional accessible sources in `_Classic_ Nahuas/` Drive folder: Florentine Codex folder, Cantares Mexicanos (OCR), Bierhorst Nahuatl-English Dictionary & Concordance, Sahagún.
- Created `sources/SOURCE_INDEX.json` with all Drive IDs, descriptions, and live-fetch flags.
- Saved memory: two-thread structure (Huehuei_Tlahtolli = Classical, Yancuic_Tlahtolli = Modern).

### Current state
- Source library is fully indexed and accessible via service account.
- Working docs (`Huehuei_Nahuatl_working_notes`, `Notlahtolxitlauhacayotl`) will be re-fetched live before each query session.
- Compilation covers 13 entries (§2.1–§2.13); the user continues adding entries as seminar work progresses (Direction A).
- No code or scripts written yet — this session was setup and orientation only.

### Next steps
1. Continue adding entries to the consultation compilation as new terms arise in seminar reading.
2. For each new query, re-fetch `Huehuei_Nahuatl_working_notes` from Drive before answering to ensure latest content.
3. When querying large sources (Karttunen 1992, Lockhart 1992), fetch relevant page ranges by Drive ID.
4. Consider whether a structured morpheme index (Direction C from brainstorm) would be useful as the entry count grows past ~25–30.

### Notes
- The working Google Docs change continuously — `live_fetch: true` files must always be re-downloaded before answering, never read from the cached `.txt` copy.
- The entire Drive is shared with service account `ws-financial-analysis@qwen-project-492821.iam.gserviceaccount.com` — no need to share individual files going forward.
- Correct Huehuei Nahuatl Google Doc ID: `1SLl9ZsJ6KplraIlOk3gv2ZEnX1-YsAKzTrokAI7sChs` (the PDF had OCR errors in several source IDs).
- Karttunen 1992 and Lockhart 1992 are too large to download in full; use page-range reads.

---

## Checkpoint — 2026-11-26

### Work completed this session
- Established session protocol: every linguistic answer must search ALL sources (Andrews, Karttunen, Molina, Lockhart) in parallel and provide explicit annotations (author, year, page/section) for every morpheme or claim. Saved as feedback memory (`feedback_cite_sources.md`).
- Downloaded `Karttunen_1992_Dictionary.pdf` (165 MB) from Drive to `sources/` — now locally available. Updated `SOURCE_INDEX.json` note accordingly.
- Re-fetched live working notes (`Huehuei_Nahuatl_working_notes.txt`) from Drive.
- Analyzed and verified **`amonotle`** (Codex Osuna 38v, line 7) across all sources:
  - Parsing: `amo` + `no` + `tle` = three separate particles written solid (standard Colonial orthographic practice confirmed in Molina).
  - Standardized ACK form: **`ahmo nō tleh`** = "not anything either / nothing whatsoever."
  - Citations: Karttunen 1992 (AHMO p. 7, NO p. 172, TLE(H) p. 307, TLEIN p. 308); Andrews 2003 (§3.3 p. 42, §3.2 p. 41, §3.4 p. 43, §16.4.1 p. 129); Molina 1571 (passim, `amono` written solid confirmed).
  - Key Andrews–Karttunen cross-reference: Andrews §3.4 explicitly cites Karttunen p. 172 on the short vowel of `nō` in particle collocations.
- Analyzed and verified **`cohuatequitl`** (Codex Osuna 38v, line 7) across all sources:
  - Parsing: `coā-tl` (snake/twin; abstract reciprocal/communal sense) + `tequi-tl` (tribute, labor, duty).
  - Meaning: "communal labor obligation / collective work."
  - Citations: Karttunen 1992 (COA-TL p. 37 — notes coatequitl is "transparently a compound" but unattested in her sources; TEQUI-TL p. 233); Molina 1571 (`coatequitini` = "trabajar en obras públicas", cited in working notes); Lockhart *Nahuatl as Written* (noun compounding pattern with `tequitl`, line 226).
  - Noted philological point: Karttunen flags `coatequitl` as unattested — yet it appears in Codex Osuna 38v.
- Connected both queries to their full manuscript context: Codex Osuna 38v, lines 7–8, full sentence: `Ca ahmo no tleh in tequiuh monoquichihua in cohuatequitl in Mexicatequitl ihuan ahmo no tleh in tlacalaquil in nitechpohui in altepetl in tributoh` ("Because nothing of the work was done of the communal labor, of the Mexica labor obligation, and nothing of the tribute belonging to the town").

### Current state
- `Karttunen_1992_Dictionary.pdf` is now local and queryable via `pdftotext` + `grep` (PDF too large for Read tool directly).
- Source query protocol established: use `pdftotext | grep` for Karttunen, Read tool with page ranges for Andrews and Molina, grep for local `.txt` files.
- Working notes confirmed to contain detailed annotations for Codex Osuna 38v (folios confirmed active).
- Two new entries (`ahmo nō tleh`, `cohuatequitl`) ready for addition to the consultation compilation.

### Next steps
1. Add `ahmo nō tleh` and `cohuatequitl` as new entries to `nahuatl_study_compilation.pdf` in Drive.
2. Continue analyzing remaining terms from Codex Osuna 38v — `Mexicatequitl`, `tlacalaquil`, and others in the same passage.
3. For each new query, always re-fetch working notes before answering.
4. Consider building a local search helper script for Karttunen (pdftotext output is large; a pre-extracted text file would speed lookups).

### Notes
- Karttunen 1992 PDF is now at `sources/Karttunen_1992_Dictionary.pdf` (165 MB) — too large for Read tool (100 MB limit). Access via `pdftotext` command + grep or by extracting a sub-PDF of target pages using `pypdf`.
- Molina Nahuatl→Spanish section (Parte Segunda) is not yet navigated in the PDF — OCR search for `coatequitini` returned nothing, possibly due to scan quality in that section. Navigate manually if needed.
- Andrews §3.4 (p. 43) cross-references Karttunen p. 172 directly — these two sources are designed to be used together.
- `ahmo nō tleh` and `cohuatequitl` both come from the same sentence in Codex Osuna 38v, lines 7–8 of the folio's transcription block.

---

## Checkpoint — 2026-12-01

### Work completed this session
- **Catch-up / session open:** Rebuilt context from memory and plan file; noted that `ahmo nō tleh` and `cohuatequitl` entries still pending addition to compilation PDF.
- **Analyzed `ayatleh`** across all sources:
  - Parsing: `aya` (not yet) + `tleh` (something/anything) — written solid per standard Colonial particle-collocation practice (Andrews §3.4, p. 43).
  - Standardized form: **`aya tleh`** = "nothing yet / as yet nothing / not yet anything."
  - Key distinction from `ahtleh` ("nothing"): `ayatleh` preserves the temporal force of `aya` — the absence is specifically not-yet, implying potential future existence.
  - Citations: Andrews §2.12.3.1 p. 35 (derivation `ah-` + `ye` → `aya`), §3.3 p. 40 (`aya = not yet`), §16.4.1 p. 129 (`tleh` with negation = "nothing"), p. 606 (attested example: *Ca aya tleh in icualiin Tloqueh Niihuaqueh* = "The Ever-Nigh's anger is nothing yet"); Karttunen 1992 p. 15 (AYA), p. 307 (TLE(H)).
  - Molina OCR search unsuccessful; Karttunen cites Molina for AHTLE(H) (p. 7) — `aya tleh` as collocation not separately listed.
  - Working notes contain a related but distinct entry `ayactleh` (= `ayac` + `tleh`?) glossed "no one / without."
- **Analyzed `moquetza`** across all sources:
  - Parsing: `mo-` (reflexive object prefix) + `quetza` (verb stem: to erect/raise).
  - **Reflexive** `mo-(quetza)` = "to stand up" (from a seated position) — not "stop."
  - "Stop" sense belongs to **transitive** `tē-(quetza)` = "to stop someone walking / to make someone stand up" (Karttunen p. 209). The reflexive compound `mo- tē-(tel-quetza)` = "to stop oneself or someone in amazement" (Andrews p. 269) is a distinct compound.
  - Additional use: `mo-(quetza)` as matrix in compound constructions = "to (do something) gradually / to become (some condition) gradually" (Andrews §28.9, p. 247).
  - Citations: Karttunen 1992 p. 209 (QUETZ(A) vrefl, vt — both Molina-sourced glosses); Andrews p. 159 (`tla-(quetza)` = "to stand something erect"), p. 269 (`mo-(quetza)` = "to stand up from seated"), p. 247 (gradual sense).
- **Clarified `in oncan` vs. `oncah itlah`** (user asked how to say "hay algo"):
  - `oncan` = locative adverb "there / in that place" (Karttunen p. 209: `ONcAN — there, middle distance / ahí, allí`); NOT existential.
  - `in oncan` = "where / in that place where" — the adjunctor `in` makes it a relative clause head (the "where" reading the user wanted to avoid).
  - `oncah` = existential VNC (`on-` + `cah`) = "there is / exists" (Andrews p. 139).
  - **"Hay algo" = `oncah itlah`** (`oncah` + `itlah` "something" — Andrews §16.4, p. 129).
  - Working notes confirmed: `Oncah nosilla` = "hay mi silla."
- **Practical note:** Molina PDF OCR is essentially unreadable via `pdftotext` (extracted text only 4 KB). Molina must be accessed via Karttunen's (M) citations or manually.
- Pre-extracted text files (`/tmp/karttunen_full.txt`, `/tmp/andrews_full.txt`) built this session and used for all lookups.

### Current state
- Three new entries ready for compilation: `aya tleh`, `moquetza`, `oncah itlah`.
- Plus two still pending from last session: `ahmo nō tleh`, `cohuatequitl`.
- Source query protocol working well: `pdftotext` + `grep` on Karttunen and Andrews full-text extracts, with `awk` for page-number lookup.
- Molina confirmed inaccessible via OCR — must be cited indirectly through Karttunen's (M) references.

### Next steps
1. Add all five pending entries to `nahuatl_study_compilation.pdf` in Drive: `ahmo nō tleh`, `cohuatequitl`, `aya tleh`, `moquetza`, `oncah itlah`.
2. Continue analyzing remaining terms from Codex Osuna 38v — `Mexicatequitl`, `tlacalaquil`.
3. Re-fetch working notes from Drive at the start of each session (live doc changes continuously).
4. Consider building a persistent Karttunen/Andrews index script to avoid re-running `pdftotext` each session (temp files are lost between sessions).

### Notes
- `/tmp/karttunen_full.txt` and `/tmp/andrews_full.txt` are session-only — must be re-extracted at the start of each new session before grepping.
- Molina 1880 PDF scan is too degraded for `pdftotext` — only 4 KB extracted. Cite Molina only via Karttunen's (M) tags.
- `ayactleh` in working notes (glossed "no one / without") is a distinct form from `ayatleh`; worth verifying its source when that manuscript line is encountered.
- Pre-extracted Karttunen text at ~35,000 lines; Andrews at ~27,000 lines — `awk` page-number lookup pattern: `awk '/^[0-9]+$/ {page=$0} NR==<target_line> {print page}' /tmp/<file>.txt`.
