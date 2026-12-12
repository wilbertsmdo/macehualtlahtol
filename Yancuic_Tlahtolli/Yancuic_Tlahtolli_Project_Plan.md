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
