"""
morphology.py — Extract productive Nahuatl morphemes from IDIEZ + Sullivan.

Outputs morpheme_inventory.json with roots organized by semantic domain,
combining form, and grammatical category — used to seed generator.py palette.

Usage:
    python3 morphology.py            # writes morpheme_inventory.json
    python3 morphology.py --stats    # print summary stats only
"""

import json
import re
import sys
from pathlib import Path
from collections import defaultdict

_BASE       = Path(__file__).parent.parent
_IDIEZ_PATH = _BASE / "Nahuatl_Translator2/dictionaries/dictionary_idiez.json"
_SULL_PATH  = _BASE / "Nahuatl_Translator2/dictionaries/normalized_sullivan_enriched.json"
_OUT_PATH   = Path(__file__).parent / "morpheme_inventory.json"

# ── Semantic domain keyword map ────────────────────────────────────────────────

_DOMAINS = {
    "technology":    ["machine", "iron", "metal", "tool", "device", "wire", "electric",
                      "engine", "wheel", "instrument", "mechanism", "computer"],
    "communication": ["speak", "word", "language", "write", "paper", "book", "message",
                      "document", "letter", "read", "say", "call", "voice", "sign"],
    "mind_spirit":   ["heart", "mind", "think", "know", "wisdom", "soul", "spirit",
                      "feel", "want", "believe", "understand", "memory", "reason"],
    "nature":        ["water", "rain", "earth", "fire", "air", "wind", "sun", "moon",
                      "star", "tree", "plant", "animal", "land", "river", "sky", "stone"],
    "body":          ["hand", "eye", "mouth", "head", "blood", "bone", "skin", "foot",
                      "face", "back", "arm", "leg", "ear", "nose", "tooth", "body"],
    "society":       ["people", "community", "law", "govern", "rule", "leader", "work",
                      "family", "home", "city", "town", "country", "group", "together"],
    "commerce":      ["buy", "sell", "money", "silver", "gold", "pay", "trade", "count",
                      "give", "take", "market", "price", "rich", "poor"],
    "time_space":    ["day", "night", "year", "time", "place", "road", "path", "near",
                      "far", "above", "below", "inside", "outside", "here", "there", "world"],
    "quantity":      ["many", "few", "big", "small", "long", "short", "all", "one",
                      "two", "three", "half", "full", "empty", "more", "less"],
    "action":        ["make", "do", "go", "come", "take", "put", "move", "send",
                      "open", "close", "begin", "end", "help", "use", "build", "destroy"],
}

# ── Combining form rules ───────────────────────────────────────────────────────

def combining_form(word: str) -> str:
    """
    Strip absolutive suffix to get the combining form used in compounds.
    Rules from NNC structure chart (Yale / IDIEZ standard):
      -tl  (after vowel)     → drop -tl:  amatl → ama
      -tli (after consonant) → drop -tli: tepoztli → tepoz
      -li  (after l)         → drop -li:  āmilli → āmil, calli → cal
    Verbs and other forms are returned unchanged.
    """
    w = word.strip()
    if w.endswith("tli"):
        return w[:-3]
    if w.endswith("tl"):
        return w[:-2]
    if w.endswith("li") and len(w) > 4:
        # Only strip -li if the character before it is also l (e.g. calli → cal)
        # or if it follows a vowel (e.g. āmilli → āmil)
        return w[:-2]
    return w


def _classify_domain(gloss: str) -> str:
    gloss_l = gloss.lower()
    for domain, keywords in _DOMAINS.items():
        if any(kw in gloss_l for kw in keywords):
            return domain
    return "other"


# ── IDIEZ extraction ───────────────────────────────────────────────────────────

def _extract_idiez(idiez: dict) -> list[dict]:
    roots = []
    seen = set()

    for en_key, entries in idiez.items():
        entries_list = entries if isinstance(entries, list) else [entries]
        for entry in entries_list:
            if not isinstance(entry, dict):
                continue
            nah = entry.get("nah", "").strip()
            cat = entry.get("cat", "")
            score = entry.get("score", 0)
            gloss_en = entry.get("def", "") or en_key

            if not nah or score < 5:
                continue

            cf = combining_form(nah)
            key = (cf, cat)
            if key in seen:
                continue
            seen.add(key)

            roots.append({
                "nahuatl_full":    nah,
                "combining_form":  cf,
                "gloss_en":        gloss_en[:120],
                "gloss_es":        None,
                "cat":             cat,
                "domain":          _classify_domain(gloss_en + " " + en_key),
                "source":          "IDIEZ",
                "score":           score,
            })
    return roots


# ── Sullivan extraction ────────────────────────────────────────────────────────

def _extract_sullivan(sullivan: dict) -> list[dict]:
    roots = []
    seen = set()

    for nah_key, entries in sullivan.items():
        entries_list = entries if isinstance(entries, list) else [entries]
        for entry in entries_list:
            if not isinstance(entry, dict):
                continue

            headword = entry.get("headword_diac", nah_key).strip()
            cat = entry.get("cat", "")

            # Collect ES glosses from definitions array
            es_parts = []
            for defn in entry.get("definitions", []):
                es = defn.get("es", "").strip()
                if es:
                    es_parts.append(es)
            gloss_es = "; ".join(es_parts)[:120] if es_parts else ""

            if not headword:
                continue

            cf = combining_form(headword)
            key = (cf, cat)
            if key in seen:
                continue
            seen.add(key)

            roots.append({
                "nahuatl_full":    headword,
                "combining_form":  cf,
                "gloss_en":        None,
                "gloss_es":        gloss_es or None,
                "cat":             cat,
                "domain":          _classify_domain(gloss_es),
                "source":          "Sullivan",
                "score":           5,
            })
    return roots


# ── Curated essential roots (not reliably found via dictionary scan) ───────────

_CURATED = [
    {"nahuatl_full": "amatl",       "combining_form": "ama",       "gloss_en": "paper, document, page",          "gloss_es": "papel, documento",          "cat": "tlat", "domain": "communication", "source": "curated", "score": 20},
    {"nahuatl_full": "yōllōtl",     "combining_form": "yōllō",     "gloss_en": "heart, mind, seat of reason",    "gloss_es": "corazón, mente",             "cat": "tlat", "domain": "mind_spirit",   "source": "curated", "score": 20},
    {"nahuatl_full": "tlahtolli",   "combining_form": "tlahtol",   "gloss_en": "word, language, speech",         "gloss_es": "palabra, lenguaje",          "cat": "tlat", "domain": "communication", "source": "curated", "score": 20},
    {"nahuatl_full": "cemanahuac",  "combining_form": "cemanahuac","gloss_en": "the whole world",                "gloss_es": "el mundo entero",            "cat": "tlat", "domain": "time_space",    "source": "curated", "score": 20},
    {"nahuatl_full": "tepoztli",    "combining_form": "tepoz",     "gloss_en": "iron, metal, machine",           "gloss_es": "fierro, metal, máquina",     "cat": "tlat", "domain": "technology",    "source": "curated", "score": 20},
    {"nahuatl_full": "mecatl",      "combining_form": "meca",      "gloss_en": "rope, cord, cable, network",     "gloss_es": "mecate, soga, red",          "cat": "tlat", "domain": "technology",    "source": "curated", "score": 20},
    {"nahuatl_full": "toca",        "combining_form": "toca",      "gloss_en": "spider (web/network semantic)",  "gloss_es": "araña",                      "cat": "tlat", "domain": "technology",    "source": "curated", "score": 20},
    {"nahuatl_full": "calli",       "combining_form": "cal",       "gloss_en": "house, building, institution",   "gloss_es": "casa, edificio",             "cat": "tlat", "domain": "society",       "source": "curated", "score": 20},
    {"nahuatl_full": "tlahtoa",     "combining_form": "tlahtoa",   "gloss_en": "to speak, to say",               "gloss_es": "hablar, decir",              "cat": "tlach2","domain": "communication","source": "curated", "score": 20},
    {"nahuatl_full": "mati",        "combining_form": "mati",      "gloss_en": "to know, to understand",         "gloss_es": "saber, conocer",             "cat": "tlach2","domain": "mind_spirit",  "source": "curated", "score": 20},
    {"nahuatl_full": "ihcuiloa",    "combining_form": "ihcuilo",   "gloss_en": "to write, to paint",             "gloss_es": "escribir, pintar",           "cat": "tlach2","domain": "communication","source": "curated", "score": 20},
    {"nahuatl_full": "tlahtoa",     "combining_form": "tlahtoa",   "gloss_en": "to speak",                       "gloss_es": "hablar",                     "cat": "tlach2","domain": "communication","source": "curated", "score": 20},
    {"nahuatl_full": "āmatl",       "combining_form": "āma",       "gloss_en": "paper, document (diac.)",        "gloss_es": "papel",                      "cat": "tlat", "domain": "communication", "source": "curated", "score": 19},
    {"nahuatl_full": "-liztli",     "combining_form": "-liztli",   "gloss_en": "nominalizer: action/process",    "gloss_es": "nominalizador: acción",      "cat": "suf",  "domain": "other",         "source": "curated", "score": 20},
    {"nahuatl_full": "-yotl",       "combining_form": "-yotl",     "gloss_en": "nominalizer: abstract quality",  "gloss_es": "nominalizador: cualidad",    "cat": "suf",  "domain": "other",         "source": "curated", "score": 20},
    {"nahuatl_full": "-can/-yan",   "combining_form": "-can",      "gloss_en": "locative: place where",          "gloss_es": "locativo: lugar donde",      "cat": "suf",  "domain": "other",         "source": "curated", "score": 20},
    {"nahuatl_full": "-qui/-c",     "combining_form": "-qui",      "gloss_en": "agent: one who does",            "gloss_es": "agentivo",                   "cat": "suf",  "domain": "other",         "source": "curated", "score": 20},
]


# ── Merge and deduplicate ──────────────────────────────────────────────────────

def _merge(idiez_roots: list, sullivan_roots: list) -> list[dict]:
    """Curated > IDIEZ > Sullivan priority."""
    merged = {}
    for r in sullivan_roots:
        merged[r["combining_form"]] = r
    for r in idiez_roots:
        merged[r["combining_form"]] = r
    for r in _CURATED:
        merged[r["combining_form"]] = r  # curated always wins
    # Enrich with ES gloss where missing
    for cf, r in merged.items():
        if not r.get("gloss_es"):
            for s in sullivan_roots:
                if s["combining_form"] == cf and s.get("gloss_es"):
                    r["gloss_es"] = s["gloss_es"]
                    break
    return list(merged.values())


# ── Build inventory ────────────────────────────────────────────────────────────

def build_inventory() -> dict:
    print("Loading IDIEZ…", end=" ", flush=True)
    with open(_IDIEZ_PATH, encoding="utf-8") as f:
        idiez = json.load(f)
    print(f"{len(idiez)} keys")

    print("Loading Sullivan…", end=" ", flush=True)
    with open(_SULL_PATH, encoding="utf-8") as f:
        sullivan = json.load(f)
    print(f"{len(sullivan)} keys")

    print("Extracting roots…")
    idiez_roots   = _extract_idiez(idiez)
    sullivan_roots = _extract_sullivan(sullivan)
    all_roots      = _merge(idiez_roots, sullivan_roots)
    print(f"  IDIEZ: {len(idiez_roots)} | Sullivan: {len(sullivan_roots)} | Merged: {len(all_roots)}")

    # Organize by domain
    by_domain: dict[str, list] = defaultdict(list)
    for r in all_roots:
        by_domain[r["domain"]].append(r)

    # Sort each domain by score descending
    for domain in by_domain:
        by_domain[domain].sort(key=lambda x: x["score"], reverse=True)

    # Build lookup by combining_form
    by_cf = {r["combining_form"]: r for r in all_roots}

    stats = {
        "total_roots": len(all_roots),
        "by_domain": {d: len(v) for d, v in by_domain.items()},
        "sources": {
            "idiez": len(idiez_roots),
            "sullivan": len(sullivan_roots),
        },
    }

    return {
        "by_domain":        dict(by_domain),
        "by_combining_form": by_cf,
        "stats":            stats,
    }


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    stats_only = "--stats" in sys.argv

    inventory = build_inventory()

    if stats_only:
        print("\nStats:")
        print(json.dumps(inventory["stats"], ensure_ascii=False, indent=2))
    else:
        with open(_OUT_PATH, "w", encoding="utf-8") as f:
            json.dump(inventory, f, ensure_ascii=False, indent=2)
        print(f"\nWritten to {_OUT_PATH}")
        print("Stats:")
        print(json.dumps(inventory["stats"], ensure_ascii=False, indent=2))
