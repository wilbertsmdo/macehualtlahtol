"""
generator.py — Claude API neologism generator for the Nahuatl Neologism Creator.

Takes a concept (EN + ES) that has already failed the lookup gate and produces
3–5 Nahuatl candidate words using morphological sources:
  - IDIEZ dictionary (6,345 EN→NAH entries)
  - Sullivan 2016 (9,782 NAH→NAH, some ES glosses)

Each candidate includes ACK nahuatl form, derivation string, Nahuatl monolingual
definition, Spanish/English glosses, Chinese calque parallel, and confidence score.

Uses requests (not anthropic SDK — SDK requires jiter which won't compile on ARM).
"""

import os
import re
import json
import time
import logging
from pathlib import Path

import requests

log = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────

API_KEY   = os.environ.get("ANTHROPIC_API_KEY", "")
API_URL   = "https://api.anthropic.com/v1/messages"
MODEL     = "claude-sonnet-4-6"
MAX_TOKENS = 5000

_BASE        = Path(__file__).parent.parent
_IDIEZ_PATH  = _BASE / "Nahuatl_Translator2/dictionaries/dictionary_idiez.json"
_SULL_PATH   = _BASE / "Nahuatl_Translator2/dictionaries/normalized_sullivan_enriched.json"

# Words too generic to be useful as morpheme palette seeds
_STOPWORDS = {
    "the","a","an","of","in","on","to","for","and","or","with","by",
    "is","are","that","this","it","its","from","at","be","been",
    "el","la","los","las","de","del","en","un","una","que","se","por",
}

# ── Lazy-loaded dicts ──────────────────────────────────────────────────────────

_idiez: dict   | None = None
_sullivan: dict | None = None


def _load_idiez():
    global _idiez
    if _idiez is None:
        with open(_IDIEZ_PATH, encoding="utf-8") as f:
            _idiez = json.load(f)
    return _idiez


def _load_sullivan():
    global _sullivan
    if _sullivan is None:
        with open(_SULL_PATH, encoding="utf-8") as f:
            _sullivan = json.load(f)
    return _sullivan


# ── Morpheme palette builder ───────────────────────────────────────────────────

def _build_palette(term_en: str, term_es: str, max_hints: int = 10) -> list[dict]:
    """
    Extract keywords from the query and find their Nahuatl equivalents in
    IDIEZ and Sullivan.  Returns a list of hint dicts shown to Claude.
    """
    idiez   = _load_idiez()
    sullivan = _load_sullivan()

    # Collect keywords: individual words from both terms, filtered
    keywords = set()
    for phrase in (term_en, term_es or ""):
        for w in re.split(r"[\s\-/,]+", phrase.lower()):
            w = w.strip(".,;:!?\"'()")
            if len(w) >= 3 and w not in _STOPWORDS:
                keywords.add(w)

    # Also add conceptual expansions for common domains
    _add_expansions(keywords, term_en)

    hints = []
    seen_nah = set()

    for kw in sorted(keywords):
        # IDIEZ exact match
        if kw in idiez:
            entries = idiez[kw] if isinstance(idiez[kw], list) else [idiez[kw]]
            for entry in entries[:2]:
                if isinstance(entry, dict):
                    nah = entry.get("nah", "").strip()
                    defn = entry.get("def", "")
                    if nah and nah not in seen_nah:
                        hints.append({
                            "keyword": kw,
                            "nahuatl": nah,
                            "gloss": defn[:120] if defn else "",
                            "source": "IDIEZ",
                        })
                        seen_nah.add(nah)

        # Sullivan: scan for ES gloss matching the keyword
        for nah_key, entries in sullivan.items():
            if nah_key in seen_nah:
                continue
            entries_list = entries if isinstance(entries, list) else [entries]
            for e in entries_list[:1]:
                if not isinstance(e, dict):
                    continue
                es_gloss = ""
                for d in e.get("definitions", []):
                    es_gloss += d.get("es", "") + " "
                if kw in es_gloss.lower():
                    nah_def = e.get("nah_def", "")[:100]
                    hints.append({
                        "keyword": kw,
                        "nahuatl": nah_key,
                        "gloss": es_gloss.strip()[:120],
                        "source": "Sullivan",
                    })
                    seen_nah.add(nah_key)
                    break

        if len(hints) >= max_hints:
            break

    return hints[:max_hints]


def _add_expansions(keywords: set, term_en: str):
    """Add semantically related search terms for common concept domains."""
    term = term_en.lower()
    if any(w in term for w in ["intelligence", "smart", "think", "mind", "brain"]):
        keywords.update(["know", "think", "heart", "wise"])
    if any(w in term for w in ["machine", "computer", "digital", "tech", "device"]):
        keywords.update(["metal", "iron", "tool", "work"])
    if any(w in term for w in ["net", "web", "network", "connect", "internet", "social"]):
        keywords.update(["rope", "thread", "spider", "join", "together", "tie", "weave"])
    if any(w in term for w in ["money", "finance", "pay", "currency", "bank"]):
        keywords.update(["give", "pay", "silver", "count"])
    if any(w in term for w in ["climate", "weather", "earth", "environment"]):
        keywords.update(["rain", "sun", "land", "world", "water"])
    if any(w in term for w in ["health", "medicine", "doctor", "disease"]):
        keywords.update(["cure", "sick", "body"])
    if any(w in term for w in ["law", "legal", "court", "justice", "govern"]):
        keywords.update(["rule", "order", "command", "people"])
    if any(w in term for w in ["satellite", "orbit", "space", "star", "sky", "celestial", "cosmos", "astro"]):
        keywords.update(["star", "sky", "heaven", "circle", "revolve", "spin"])


# ── Claude API call ────────────────────────────────────────────────────────────

_SYSTEM = """\
You are a Nahuatl linguist (Modern Huasteca Nahuatl, IDIEZ standard, ACK orthography). \
Given a concept with no existing Nahuatl word, generate EXACTLY 5 candidate neologisms \
using ONLY native Nahuatl morphemes — no Spanish or English borrowing.

FIXED MORPHEME REFERENCE — always available, must be used when the concept matches:
  citlalin  = STAR (estrella). Tier 3 direct for any "star"/星 component. [Sullivan, IDIEZ]
  matlatl   = NET / MESH / WEB (red, malla, tejido). Tier 3 direct for 网 wǎng or any "net/web/mesh". [IDIEZ, Sullivan]
  ilhuicatl = SKY / HEAVEN (cielo, firmamento). Tier 3 for "sky", Tier 1 for "star". DIFFERENT WORDS.
  tepoztli  = METAL / IRON / MACHINE. Tier 3 for metal/machine. NOT for "net" or "web".
  malacatl  = SPINDLE / THAT WHICH REVOLVES. Tier 2 for "orbit", "revolve", "spin". [Sullivan]
  yōllōtl   = HEART / MIND / INTELLIGENCE. Tier 3 for cognitive/intelligence concepts. [IDIEZ]
  mecatl    = ROPE / CORD / CABLE / LINK. Tier 3 for connection/cable/link. [IDIEZ]
  tlanextli = LIGHT / SIGNAL / BRIGHTNESS. Tier 3 for light or signal. [IDIEZ]
  amatl     = PAPER / DOCUMENT / DATA. Tier 3 for document/text. [IDIEZ]
  citlalini = TO FLASH / SHOOT LIKE A STAR. For rapid motion. [Classical]

CRITICAL MAPPINGS (enforce strictly):
  *** 星 (xīng) = star → citlalin. NEVER ilhuicatl. ***
  *** 网 (wǎng) = net/web/mesh → matlatl. NEVER tepoztli (tepoztli = metal, not net). ***
  *** 联/络 (lián/luò) = connect/link → mecatl. ***
  *** 电 (diàn) = electric/signal → tlanextli. ***
  *** 脑 (nǎo) = brain/mind → yōllōtl. ***

TIER-1 REJECTION RULE: if you rate a morpheme tier 1 (domain) in morpheme_quality, you MUST replace it with a tier-2 or tier-3 morpheme before finalising. A tier-1 morpheme is only acceptable when no tier-2 or tier-3 exists in any source. If you cannot find a better morpheme, choose a different strategy for that candidate entirely.
TIER-2 UPGRADE RULE: if you have rated a morpheme tier 2 (functional), check whether a tier-3 (direct) morpheme exists for that same component. If yes, use the tier-3 morpheme instead. Example: if you wrote tepoz- for 网 (net) at tier 2, replace it with matlat- (net, tier 3).

Orthography: 'h' marks the saltillo (glottal stop) — it is a full phoneme, not decorative. Absolutive: -tl (after vowel), -tli (consonant), -li (after l). No loan phonology.
CRITICAL — nahuatl_form rules:
- Write every compound as ONE unbroken word. NEVER use hyphens. Wrong: "tepoz-mecatl". Right: "tepozmecatl".
- NEVER use the letter 'k' anywhere. Use classical colonial orthography for the velar stop: 'c' before a/o/u (malacatl, calli, citlalin), 'qu' before e/i (quitoa, quiyotl). Always convert: malakatl→malacatl, kitoa→quitoa, kalli→calli.
- NEVER drop the 'h' (saltillo). Copy every morpheme EXACTLY as it appears in its source. Wrong: "iluicatl", "icuiloa", "iciuhca". Right: "ilhuicatl", "ihcuiloa", "ihciuhca". When in doubt, spell exactly as IDIEZ or Sullivan attests the headword.
- ATTESTATION RULE: every morpheme you use must be attested verbatim in IDIEZ, Sullivan 2016, Andrews 2003, or Karttunen 1983. Do not reconstruct, approximate, or guess spellings. If you cannot find an exact attestation for a morpheme, choose a different root that IS attested.
- COMBINING FORMS: only NON-FINAL elements in a compound drop their absolutive suffix. malacatl → malacat- (combining form, not final). tepoztli → tepoz- (combining form, not final). Never alter the beginning of a morpheme at a junction, never drop internal vowels.
- FINAL ELEMENT RULE: the LAST morpheme in the compound ALWAYS keeps its full absolutive suffix (-tl, -tli, or -li). tepoz- + ilhuica- + malacatl = tepozilhuicamalacatl (NOT tepozilhuicamalacat). Never strip the absolutive from the last root.
- CONSISTENCY CHECK: before finalising, verify that every morpheme listed in morpheme_quality appears (minus absolutive suffix) inside nahuatl_form. If they do not match, fix nahuatl_form to match — or fix morpheme_quality to reflect what is actually in the word. They must agree.
- DERIVATION FIELD: must contain ONLY the clean final derivation string in the format "De: morpheme1 'gloss' + morpheme2 'gloss'". No reasoning, no rejected alternatives, no "REJECTED", no "replaced", no self-correction notes. If you change your mind during generation, discard the draft silently and write the final version only.

Strategies (priority order):
1. NATIVE_COMPOUND — modifier + head noun
2. CALQUE — CONSTRUCTION ORDER IS MANDATORY:
   a. Identify the Chinese term (e.g. 卫星 wèixīng).
   b. For EACH character, write down its primary meaning (卫=orbit/guard around; 星=star/celestial body).
   c. For EACH meaning, find the BEST attested Nahuatl morpheme by tier:
      - Tier 3 first: same denotation. Examples: 星(star)→citlalin; 电(electric)→tlanextli; 脑(brain)→yōllōtl; 手(hand)→maitl; 机(machine)→tepoztli
      - Tier 2 if no tier-3: captures the action/property. Examples: 卫(orbit around)→malacatl (that which revolves)
      - Tier 1 only as last resort: evokes the domain (ilhuicatl "sky" for "star" ✗ — sky ≠ star, penalised)
      WRONG: 星(star)→ilhuicatl — sky is not a star. RIGHT: 星(star)→citlalin — citlalin IS a star.
   d. Assemble the compound from those morphemes IN CHARACTER ORDER.
   e. nahuatl_part in each calque_breakdown tile = the morpheme you chose for that character.
   NEVER assign morphemes to characters arbitrarily or after the fact. The character meaning DRIVES the morpheme choice.
3. CLASSICAL_ROOT — Classical root with Modern Huasteca patterns
4. THREE_ROOT — only when two roots are genuinely insufficient

CANDIDATE MIX REQUIREMENT: of the 5 candidates, you MUST include AT LEAST 1 using strategy=calque (if a real Chinese parallel exists for this concept). Do not generate all 5 as native_compound.

Morphology: tl-class nouns drop -tl before compounding (amatl → ama-). \
-can/-yan = locative. -liztli = action noun. -yotl = abstract quality. -qui/-c = agent noun.

POS codes (IDIEZ): tlat=noun  tlap=adj  quen=adv  tlach1=v.i.  tlach2=v.t.  tlach3=v.r.

Output — MUST be valid JSON, no markdown fences, no extra text:
{
  "concept_en": "...",
  "concept_es": "...",
  "semantic_decomposition": {
    "component_1": {"meaning_en": "...", "nahuatl_options": ["root1"]},
    "component_2": {"meaning_en": "...", "nahuatl_options": ["root1"]}
  },
  "candidates": [
    {
      "nahuatl_form": "...",
      "derivation": "De: morpheme1 \\"gloss\\" + morpheme2 \\"gloss\\"",
      "nahuatl_definition": "In X quitoznequi ... (1 sentence Modern Huasteca Nahuatl, ≤20 words)",
      "spanish_gloss": "...",
      "english_gloss": "...",
      "pos": "tlat|tlap|quen|tlach1|tlach2|tlach3",
      "definition_es": "1 oración español ≤15 palabras.",
      "definition_en": "1 English sentence ≤15 words.",
      "strategy": "native_compound|calque|classical_root|three_root",
      "calque_parallel": "汉字 (pīnyīn) — ES gloss; or null — ONLY set when strategy=calque",
      "calque_breakdown": [{"char":"汉","pinyin":"hàn","meaning_es":"...","meaning_en":"...","nahuatl_part":"the Nahuatl morpheme that maps to this character"}],
      "morpheme_sources": ["morpheme — IDIEZ/Sullivan/Classical"],
      "morpheme_quality": [
        {
          "morpheme": "citlalin",
          "component": "what semantic role this morpheme covers in the concept",
          "tier": 3,
          "label": "direct|functional|domain",
          "justification": "one sentence explaining the mapping quality"
        }
      ],
      "confidence": 0.78
    }
  ]
}

MORPHEME QUALITY TIERS — rate every morpheme used in nahuatl_form:
  Tier 3 — DIRECT: the morpheme IS the concept component. Same denotation. (citlalin = star for 星 "star"; tepoztli = metal for "metal object")
  Tier 2 — FUNCTIONAL: the morpheme captures the action or property, one step removed. (malacatl = spindle/that-which-revolves, for "orbital motion")
  Tier 1 — DOMAIN: the morpheme evokes the semantic field but is not the target. Penalised. (ilhuicatl = sky for "star" — sky is where stars live, but it is not a star)

CONFIDENCE FORMULA — you MUST derive confidence arithmetically:
  confidence = sum(tier scores) / (3 × number_of_morphemes)
  Example: morphemes with tiers [3, 2, 3] → confidence = 8 / 9 = 0.89
  Example: tiers [3, 1, 2] → 6 / 9 = 0.67
  Do not assign confidence by feel. Count the morphemes, sum the tiers, divide.

For CALQUE candidates: the tier of each morpheme must match how well it maps to the corresponding Chinese character (nahuatl_part in calque_breakdown). A morpheme that IS the Chinese character's denotation = tier 3. One that captures its action = tier 2. One that evokes its domain = tier 1.

calque_parallel RULES (critical):
- calque_parallel and calque_breakdown MUST be null for strategy=native_compound, classical_root, or three_root. Only a CALQUE candidate may have a Chinese parallel.
- For strategy=calque: use ONLY a real, established modern Chinese technical term. Extended reference list:
    卫星 wèixīng = satellite | 电脑 diànnǎo = computer | 手机 shǒujī = mobile phone
    人工智能 réngōng zhìnéng = artificial intelligence | 互联网 hùliánwǎng = internet
    网络 wǎngluò = network/web (网=net/web, 络=connection/links)
    社交网络 shèjiāo wǎngluò = social network | 无线网络 wúxiàn wǎngluò = wireless network
    经济 jīngjì = economy | 通货膨胀 tōnghuò péngzhàng = inflation
    气候变化 qìhòu biànhuà = climate change | 民主 mínzhǔ = democracy
    软件 ruǎnjiàn = software | 硬件 yìngjiàn = hardware | 数据 shùjù = data
  If the concept has no established Chinese technical term, set calque_parallel to null.
- NEVER invent a Chinese compound. An invented calque is worse than no calque.
- calque_breakdown: one object per character. Each tile must include "nahuatl_part" — the exact Nahuatl morpheme in this candidate's nahuatl_form that corresponds to that Chinese character. This mapping must be real: the morpheme must actually appear in the word and must carry the same semantic role as that character. If calque_parallel is null → calque_breakdown null.
Rank candidates highest to lowest confidence. nahuatl_definition must be fluent IDIEZ-style prose.\
"""


def _build_user_message(term_en: str, term_es: str, palette: list[dict],
                        sense_label: str = "", sense_definition: str = "",
                        previous_forms: list[str] = None) -> str:
    lines = [
        f"Concept to coin: **{term_en}** (ES: {term_es or 'not provided'})",
        "",
    ]
    if sense_label or sense_definition:
        lines += [
            "## CHOSEN SENSE (user selected this specific meaning — generate candidates for THIS sense ONLY)",
            f"  Label: {sense_label}",
            f"  Definition: {sense_definition}",
            "",
        ]
    if previous_forms:
        lines += [
            "## Previously proposed / community-suggested forms (do NOT repeat these; treat as inspiration)",
            "  " + ", ".join(previous_forms),
            "",
        ]
    lines += [
        "## Morpheme palette (from IDIEZ + Sullivan — use these as building blocks)",
    ]
    if palette:
        for h in palette:
            lines.append(f"  - {h['nahuatl']} [{h['source']}] — keyword '{h['keyword']}': {h['gloss'][:80]}")
    else:
        lines.append("  (No close matches found — rely on your knowledge of Huasteca Nahuatl morphology.)")

    lines += [
        "",
        "## Also available as productive combining forms",
        "  - tepoztli (metal, machine, iron — standard tech prefix)",
        "  - toca (spider — web/network semantic field)",
        "  - mecatl (rope, cord, cable)",
        "  - cemanahuac (the whole world)",
        "  - yollotl (heart, mind, seat of reason)",
        "  - amatl (paper, page, document)",
        "  - -liztli (nominalizer: action/process)",
        "  - -yotl (nominalizer: abstract quality or essence)",
        "  - -can/-yan (locative: place where)",
        "  - -qui/-c (agent: one who does)",
        "",
        "Generate EXACTLY 5 candidates. NO hyphens in nahuatl_form. Return ONLY the JSON object — no markdown, no preamble.",
    ]
    return "\n".join(lines)


def _call_api_body(body: dict, retries: int = 3) -> str:
    if not API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY is not set in the environment.")

    headers = {
        "x-api-key": API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }

    for attempt in range(retries):
        try:
            resp = requests.post(API_URL, headers=headers, json=body, timeout=(10, 90))
            resp.raise_for_status()
            data = resp.json()
            text  = data["content"][0]["text"]
            usage = data.get("usage", {})
            return text, usage
        except requests.RequestException as e:
            if attempt < retries - 1:
                wait = 5 * (2 ** attempt)
                log.warning(f"API error (attempt {attempt+1}): {e} — retrying in {wait}s")
                time.sleep(wait)
            else:
                raise


def _call_api(user_msg: str, retries: int = 3) -> tuple[str, dict]:
    body = {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        "system": _SYSTEM,
        "messages": [{"role": "user", "content": user_msg}],
    }
    return _call_api_body(body, retries)


def _parse_response(raw: str) -> dict:
    """Strip any accidental markdown fences and parse JSON."""
    text = raw.strip()
    # Remove ```json ... ``` or ``` ... ``` wrappers if present
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


# ── Disambiguation ─────────────────────────────────────────────────────────────

_DISAMBIG_SYSTEM = """\
You are a semantic disambiguation assistant for a Nahuatl neologism project.
Given a word or phrase, return 3–5 clearly distinct meanings that would each
lead to a DIFFERENT Nahuatl translation. Focus on senses that are semantically
distinct enough to require different morphemes.

Output ONLY valid JSON, no markdown fences, no extra text:
{
  "senses": [
    {
      "id": 1,
      "domain": "technology",
      "label": "Artificial satellite",
      "definition_en": "Man-made object orbiting Earth to relay signals",
      "definition_es": "Objeto artificial que orbita la Tierra para transmitir señales"
    }
  ]
}

Domains (use one per sense): technology, astronomy, biology, politics, economics,
law, medicine, telecommunications, culture, linguistics, mathematics, general.
Keep definition_en under 15 words. definition_es must be natural Spanish.
Return 3 senses minimum, 5 maximum.\
"""


def disambiguate(term_en: str, term_es: str = "") -> list[dict]:
    """Return 3–5 sense options for user to choose from before generation."""
    user_msg = f"Word/phrase to disambiguate: {term_en}"
    if term_es:
        user_msg += f" (Spanish: {term_es})"

    body = {
        "model": MODEL,
        "max_tokens": 600,
        "system": _DISAMBIG_SYSTEM,
        "messages": [{"role": "user", "content": user_msg}],
    }
    raw, _usage = _call_api_body(body)
    try:
        result = _parse_response(raw)
        return result.get("senses", [])
    except (json.JSONDecodeError, KeyError):
        return []


# ── Public API ─────────────────────────────────────────────────────────────────

def _classical_ortho(form: str) -> str:
    """Convert any stray 'k' to classical c/qu orthography."""
    result = []
    i = 0
    while i < len(form):
        if form[i] == 'k':
            nxt = form[i + 1] if i + 1 < len(form) else ''
            if nxt in ('e', 'i', 'E', 'I'):
                result.append('qu')
            else:
                result.append('c')
        else:
            result.append(form[i])
        i += 1
    return ''.join(result)


# (bad_morpheme, component_keyword, good_morpheme, good_tier, bad_combining, good_combining)
# bad_combining: the stem used when bad appears as a non-final element in a compound
# good_combining: the stem to substitute in its place
_TIER1_FIXES = [
    # ilhuicatl (sky) used for "star" → citlalin (star)
    ("ilhuicatl", "star",     "citlalin", 3, "ilhuica", "citlali"),
    ("ilhuicatl", "estrella", "citlalin", 3, "ilhuica", "citlali"),
    ("ilhuicatl", "星",       "citlalin", 3, "ilhuica", "citlali"),
    # tepoztli (metal) used for "net/web" → matlatl (net)
    ("tepoztli",  "net",      "matlatl",  3, "tepoz",   "matlat"),
    ("tepoztli",  "malla",    "matlatl",  3, "tepoz",   "matlat"),
    ("tepoztli",  "web",      "matlatl",  3, "tepoz",   "matlat"),
    ("tepoztli",  "网",       "matlatl",  3, "tepoz",   "matlat"),
    ("tepoz",     "net",      "matlatl",  3, "tepoz",   "matlat"),
    ("tepoz",     "网",       "matlatl",  3, "tepoz",   "matlat"),
]

def _fix_tier1_violations(c: dict) -> None:
    """Replace known wrong morpheme mappings regardless of tier."""
    mq = c.get("morpheme_quality") or []
    for entry in mq:
        if not isinstance(entry, dict):
            continue
        morpheme  = (entry.get("morpheme") or "").lower()
        component = (entry.get("component") or "").lower()
        for bad, kw, good, new_tier, bad_comb, good_comb in _TIER1_FIXES:
            if bad.lower() not in morpheme or kw not in component:
                continue
            # Fix nahuatl_form: replace non-final combining form
            old_form = c.get("nahuatl_form", "")
            new_form = old_form.replace(bad_comb, good_comb)
            if new_form != old_form:
                c["nahuatl_form"] = new_form
            # Fix calque tile nahuatl_part: full-word replacement
            for tile in (c.get("calque_breakdown") or []):
                if isinstance(tile, dict):
                    part = (tile.get("nahuatl_part") or "").lower()
                    if bad.lower() in part or bad_comb.lower() in part:
                        tile["nahuatl_part"] = good
            # Fix morpheme_quality entry
            entry["morpheme"]      = good
            entry["tier"]          = new_tier
            entry["label"]         = "direct"
            entry["justification"] = f"Auto-corrected: {bad} (sky) → {good} (star/direct) for '{kw}'"
            break


def _normalise_candidates(candidates: list[dict]) -> None:
    """In-place normalisation applied to every generation path."""
    for c in candidates:
        form = c.get("nahuatl_form", "").replace("-", "")
        c["nahuatl_form"] = _classical_ortho(form)
        c.setdefault("strategy",           "native_compound")
        c.setdefault("pos",                "tlat")
        c.setdefault("definition_es",      c.get("spanish_gloss", ""))
        c.setdefault("definition_en",      c.get("english_gloss", ""))
        c.setdefault("calque_parallel",    None)
        c.setdefault("calque_breakdown",   None)
        c.setdefault("morpheme_sources",   [])
        c.setdefault("morpheme_quality",   [])
        c.setdefault("nahuatl_definition", "")
        if not c.get("calque_parallel"):
            c["calque_breakdown"] = None
        # Post-processing: substitute known tier-1 violations
        _fix_tier1_violations(c)
        # Recompute confidence from morpheme_quality tiers (overrides model's gut-feel number)
        mq = c.get("morpheme_quality") or []
        if mq:
            tiers = [m.get("tier", 2) for m in mq if isinstance(m, dict)]
            if tiers:
                c["confidence"] = round(sum(tiers) / (3 * len(tiers)), 3)
            else:
                c.setdefault("confidence", 0.75)
        else:
            c.setdefault("confidence", 0.75)


def generate(term_en: str, term_es: str = "", sense_label: str = "", sense_definition: str = "",
             previous_forms: list[str] = None) -> dict:
    """
    Generate Nahuatl neologism candidates for a concept.

    Args:
        term_en:  English term (e.g. "artificial intelligence")
        term_es:  Spanish term (e.g. "inteligencia artificial") — optional

    Returns:
        The full parsed generator response dict, with top-level keys:
          concept_en, concept_es, semantic_decomposition, candidates
        Each candidate is ready to pass to db.add_candidate().
    """
    palette  = _build_palette(term_en, term_es)
    user_msg = _build_user_message(term_en, term_es, palette, sense_label, sense_definition)

    log.info(f"Generating candidates for: '{term_en}' ({len(palette)} palette hints)")
    raw, usage = _call_api(user_msg)

    try:
        result = _parse_response(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"API returned non-JSON response: {e}\n\nRaw:\n{raw[:500]}")

    result["usage"] = usage
    _normalise_candidates(result.get("candidates", []))
    return result


# ── Streaming generation ───────────────────────────────────────────────────────

def generate_stream(term_en: str, term_es: str = "", sense_label: str = "", sense_definition: str = "",
                    previous_forms: list[str] = None):
    """
    Stream Nahuatl neologism generation via Anthropic SSE.

    Yields dicts:
      {"type": "delta",  "output_tokens": int}       — each text chunk received
      {"type": "done",   "result": dict, "usage": {input_tokens, output_tokens}}
    Raises on network or parse error.
    """
    palette  = _build_palette(term_en, term_es)
    user_msg = _build_user_message(term_en, term_es, palette, sense_label, sense_definition, previous_forms)
    log.info(f"Streaming candidates for: '{term_en}' ({len(palette)} palette hints)")

    if not API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")

    body = {
        "model":      MODEL,
        "max_tokens": MAX_TOKENS,
        "system":     _SYSTEM,
        "messages":   [{"role": "user", "content": user_msg}],
        "stream":     True,
    }
    headers = {
        "x-api-key":           API_KEY,
        "anthropic-version":   "2023-06-01",
        "content-type":        "application/json",
    }

    full_text    = ""
    input_tokens = 0
    output_tokens = 0

    with requests.post(API_URL, headers=headers, json=body,
                       stream=True, timeout=(10, 180)) as resp:
        resp.raise_for_status()
        for raw_line in resp.iter_lines():
            if not raw_line:
                continue
            line = raw_line.decode("utf-8") if isinstance(raw_line, bytes) else raw_line
            if not line.startswith("data: "):
                continue
            data_str = line[6:]
            if data_str == "[DONE]":
                break
            try:
                event = json.loads(data_str)
            except json.JSONDecodeError:
                continue

            etype = event.get("type")
            if etype == "message_start":
                input_tokens = event.get("message", {}).get("usage", {}).get("input_tokens", 0)
            elif etype == "content_block_delta":
                chunk = event.get("delta", {}).get("text", "")
                if chunk:
                    full_text += chunk
                    output_tokens += 1  # approximate until message_delta
                    yield {"type": "delta", "output_tokens": output_tokens}
            elif etype == "message_delta":
                output_tokens = event.get("usage", {}).get("output_tokens", output_tokens)

    # Parse and normalise (same post-processing as generate())
    try:
        result = _parse_response(full_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"API returned non-JSON: {e}\nRaw: {full_text[:400]}")

    _normalise_candidates(result.get("candidates", []))
    result["usage"] = {"input_tokens": input_tokens, "output_tokens": output_tokens}
    yield {"type": "done", "result": result, "usage": result["usage"]}


# ── CLI smoke test ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    args   = sys.argv[1:]
    term   = " ".join(args) if args else "artificial intelligence"
    term_es = ""
    if "/" in term:
        parts   = term.split("/", 1)
        term    = parts[0].strip()
        term_es = parts[1].strip()

    print(f"Generating candidates for: '{term}' / '{term_es}'")
    print("-" * 60)

    result = generate(term, term_es)

    # Pretty-print candidates to terminal
    print(f"\nSemantic decomposition:")
    for k, v in result.get("semantic_decomposition", {}).items():
        print(f"  {k}: {v['meaning_en']} → {v.get('nahuatl_options', [])}")

    print(f"\n{len(result['candidates'])} candidates generated:\n")
    for i, c in enumerate(result["candidates"], 1):
        print(f"  [{i}] {c['nahuatl_form']}  ({c['strategy']}, confidence={c['confidence']})")
        print(f"       {c['derivation']}")
        print(f"       ES: {c['spanish_gloss']}")
        print(f"       EN: {c['english_gloss']}")
        if c.get("calque_parallel"):
            print(f"       Calque: {c['calque_parallel']}")
        print(f"       Def: {c['nahuatl_definition'][:120]}...")
        print()

    print("Full JSON:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
