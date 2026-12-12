"""
lookup.py — Certainty gate for the Nahuatl Neologism Creator.

Checks a query term against all known dictionaries in priority order:
  1. IDIEZ (dictionary_idiez.json)        — 6,345 EN→NAH entries
  2. Sullivan (normalized_sullivan_enriched.json) — 9,782 NAH→NAH, some ES glosses
  3. Local vocab mirror (Nahuatl_Notlahtolxitlauhacayotl.txt)
  4. Ratified entries in the neologisms DB

Returns a LookupResult dict. If any source has a match, generation is skipped.
"""

import json
import re
from pathlib import Path
from dataclasses import dataclass, asdict

# ── Paths ──────────────────────────────────────────────────────────────────────

_BASE = Path(__file__).parent.parent  # Macehualtlahtol/

IDIEZ_PATH    = _BASE / "Nahuatl_Translator2/dictionaries/dictionary_idiez.json"
SULLIVAN_PATH = _BASE / "Nahuatl_Translator2/dictionaries/normalized_sullivan_enriched.json"
VOCAB_PATH    = _BASE / "Huehuei_Tlahtolli/sources/Nahuatl_Notlahtolxitlauhacayotl.txt"


# ── Data structures ────────────────────────────────────────────────────────────

@dataclass
class LookupMatch:
    nahuatl: str
    source: str          # 'IDIEZ' | 'Sullivan' | 'Vocab' | 'DB'
    gloss_es: str = None
    gloss_en: str = None
    derivation: str = None
    nahuatl_definition: str = None
    status: str = "attested"  # 'attested' | 'ratified_CDN'

@dataclass
class LookupResult:
    query: str
    lang: str            # 'en' | 'es'
    found: bool
    match: LookupMatch | None
    checked: list        # list of {"source": str, "entries_checked": int}
    action: str          # 'return_existing' | 'proceed_to_generation'

    def to_dict(self) -> dict:
        d = asdict(self)
        return d


# ── Lazy-loaded dictionaries ───────────────────────────────────────────────────

_idiez: dict    | None = None
_sullivan: dict | None = None
_vocab: list    | None = None  # list of (nahuatl_form, line_text) tuples


def _load_idiez() -> dict:
    global _idiez
    if _idiez is None:
        with open(IDIEZ_PATH, encoding="utf-8") as f:
            _idiez = json.load(f)
    return _idiez


def _load_sullivan() -> dict:
    global _sullivan
    if _sullivan is None:
        with open(SULLIVAN_PATH, encoding="utf-8") as f:
            _sullivan = json.load(f)
    return _sullivan


def _load_vocab() -> list[tuple[str, str]]:
    """Parse the vocab .txt mirror into (headword, full_line) pairs."""
    global _vocab
    if _vocab is None:
        entries = []
        if VOCAB_PATH.exists():
            for line in VOCAB_PATH.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line.startswith("*"):
                    continue
                # "* headword: gloss" or "* headword: gloss [CDN] — De: ..."
                body = line.lstrip("* ").strip()
                headword = body.split(":")[0].strip().lower()
                entries.append((headword, body))
        _vocab = entries
    return _vocab


# ── Core lookup ────────────────────────────────────────────────────────────────

def lookup(query: str, lang: str = "en") -> LookupResult:
    """
    Check all sources for an existing Nahuatl word covering the query concept.

    Args:
        query: the concept to look up (e.g. "artificial intelligence")
        lang:  'en' (default) or 'es'
    """
    q = query.strip().lower()
    checked = []

    # 1 — IDIEZ (EN→NAH)
    idiez = _load_idiez()
    checked.append({"source": "IDIEZ", "entries_checked": len(idiez)})
    if lang == "en":
        match = _search_idiez_en(q, idiez)
    else:
        match = _search_idiez_es(q, idiez)
    if match:
        return _found(query, lang, match, checked)

    # 2 — Sullivan (NAH→NAH, with some ES glosses)
    sullivan = _load_sullivan()
    checked.append({"source": "Sullivan", "entries_checked": len(sullivan)})
    match = _search_sullivan(q, lang, sullivan)
    if match:
        return _found(query, lang, match, checked)

    # 3 — Local vocab mirror
    vocab = _load_vocab()
    checked.append({"source": "Vocab", "entries_checked": len(vocab)})
    match = _search_vocab(q, lang, vocab)
    if match:
        return _found(query, lang, match, checked)

    # 4 — Ratified DB entries
    from db import export_dictionary
    db_entries = export_dictionary()
    checked.append({"source": "DB", "entries_checked": len(db_entries)})
    match = _search_db(q, lang, db_entries)
    if match:
        return _found(query, lang, match, checked)

    return LookupResult(
        query=query, lang=lang, found=False, match=None,
        checked=checked, action="proceed_to_generation",
    )


# ── Per-source search helpers ──────────────────────────────────────────────────

def _extract_nah(entry) -> str:
    """Pull the best Nahuatl headword from an IDIEZ entry dict or list."""
    if isinstance(entry, list):
        # Pick highest-scoring entry
        best = max(entry, key=lambda e: e.get("score", 0) if isinstance(e, dict) else 0)
        return best.get("nah", "") if isinstance(best, dict) else str(best)
    if isinstance(entry, dict):
        return entry.get("nah", "")
    return str(entry)


def _search_idiez_en(q: str, idiez: dict) -> LookupMatch | None:
    """
    IDIEZ is keyed by English term → list of {nah, cat, score, def} dicts.
    Try exact match first, then substring.
    """
    if q in idiez:
        nah = _extract_nah(idiez[q])
        entries = idiez[q] if isinstance(idiez[q], list) else [idiez[q]]
        defn = entries[0].get("def", "") if entries and isinstance(entries[0], dict) else ""
        return LookupMatch(nahuatl=nah, source="IDIEZ", gloss_en=q,
                           nahuatl_definition=defn if defn else None)

    # Substring: only match meaningful multi-word IDIEZ keys against multi-word query.
    # Require the IDIEZ key to have >= 2 words each >= 3 chars (filters garbage keys like " in").
    if " " in q:
        q_words = q.split()
        for key, val in idiez.items():
            key_words = [w for w in key.strip().split() if len(w) >= 3]
            if len(key_words) < 2:
                continue
            key_clean = " ".join(key_words)
            if q in key_clean or key_clean in q:
                nah = _extract_nah(val)
                return LookupMatch(nahuatl=nah, source="IDIEZ", gloss_en=key.strip())
    return None


def _search_idiez_es(q: str, idiez: dict) -> LookupMatch | None:
    """Scan IDIEZ values for a Spanish gloss match (slower — iterates all entries)."""
    for en_key, val in idiez.items():
        entries = val if isinstance(val, list) else [val]
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            defn = entry.get("def", "").lower()
            if q in defn:
                return LookupMatch(
                    nahuatl=entry.get("nah", ""),
                    source="IDIEZ", gloss_en=en_key, gloss_es=q,
                )
    return None


def _search_sullivan(q: str, lang: str, sullivan: dict) -> LookupMatch | None:
    """Sullivan keys are NAH headwords; definitions may have 'es' glosses."""
    for nah_key, entry in sullivan.items():
        if isinstance(entry, dict):
            es = str(entry.get("es", "")).lower()
        else:
            es = ""
        if lang == "es" and es and (q in es or es in q):
            return LookupMatch(nahuatl=nah_key, source="Sullivan", gloss_es=es)
        # EN lookup against Sullivan es gloss too (best effort)
        if lang == "en" and es and q in es:
            return LookupMatch(nahuatl=nah_key, source="Sullivan", gloss_es=es)
    return None


def _search_vocab(q: str, lang: str, vocab: list) -> LookupMatch | None:
    """
    Vocab lines: "headword: spanish_gloss; english_gloss [CDN] — De: ..."
    Search the gloss fields for the query.
    """
    for headword, line in vocab:
        parts = line.split(":", 1)
        if len(parts) < 2:
            continue
        nah_headword = parts[0].strip()
        gloss_raw = parts[1].strip()
        gloss_clean = re.split(r'\[CDN\]|—', gloss_raw)[0].strip().lower()
        gloss_parts = [g.strip().lower() for g in gloss_clean.split(";")]

        def _derivation():
            m = re.search(r'De:\s*(.+)', line)
            return "De: " + m.group(1) if m else None

        # Match: query equals the Nahuatl headword itself
        if q == headword or q == nah_headword.lower():
            return LookupMatch(
                nahuatl=nah_headword, source="Vocab",
                gloss_es=gloss_parts[0] if gloss_parts else None,
                gloss_en=gloss_parts[1] if len(gloss_parts) > 1 else None,
                derivation=_derivation(), status="attested",
            )

        # Match: query appears in a gloss field
        for g in gloss_parts:
            if q == g or (len(q) > 3 and q in g):
                return LookupMatch(
                    nahuatl=nah_headword, source="Vocab",
                    gloss_es=gloss_parts[0] if gloss_parts else None,
                    gloss_en=gloss_parts[1] if len(gloss_parts) > 1 else None,
                    derivation=_derivation(), status="attested",
                )
    return None


def _search_db(q: str, lang: str, db_entries: list) -> LookupMatch | None:
    for entry in db_entries:
        en = entry.get("english", "").lower()
        es = entry.get("spanish", "").lower()
        target = en if lang == "en" else es
        if q == target or (len(q) > 3 and q in target):
            return LookupMatch(
                nahuatl=entry["nahuatl"],
                source="DB (ratified CDN)",
                gloss_en=entry.get("english"),
                gloss_es=entry.get("spanish"),
                derivation=entry.get("derivation"),
                status="ratified_CDN",
            )
    return None


def _found(query, lang, match, checked) -> LookupResult:
    return LookupResult(
        query=query, lang=lang, found=True, match=match,
        checked=checked, action="return_existing — do not generate",
    )


# ── CLI smoke test ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    args = sys.argv[1:]
    if args and args[-1] in ("en", "es"):
        lang = args.pop()
    else:
        lang = "en"
    term = " ".join(args) if args else "web"
    result = lookup(term, lang)
    import json as _json
    print(_json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
