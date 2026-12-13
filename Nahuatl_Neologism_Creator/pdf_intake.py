"""
pdf_intake.py — Extract modern technical terms from Drive periodicals.

Pipeline:
  1. List PDFs in Drive folder (FT, Economist, WSJ only)
  2. Download each → extract text (pypdf)
  3. Extract candidate terms (unigrams + bigrams/trigrams)
  4. Score: frequency × domain_weight × phrase_length_bonus
  5. Run top candidates through lookup gate
  6. Write gaps to Google Sheet in the same Drive folder

Usage:
    python3 pdf_intake.py              # full run, top 300 terms
    python3 pdf_intake.py --dry-run    # extract + score, no lookup, no sheet write
    python3 pdf_intake.py --top 100    # limit to top N terms
"""

import io
import re
import sys
import json
import time
import logging
from collections import Counter, defaultdict
from pathlib import Path

import requests as req
import pypdf
import gspread
from google.oauth2.service_account import Credentials
from google.auth.transport.requests import Request

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

# ── Config ─────────────────────────────────────────────────────────────────────

DRIVE_FOLDER_ID  = "1zqeshlbacmkwe6-VRSyNyzTzLsb64g4d"
SERVICE_ACCOUNT  = "/storage/self/primary/PY_Projects/Financial_Analysis_App/python/service_account.json"
SHEET_NAME       = "Nahuatl Neologism — Term Intake"
TOP_N            = 300

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets",
]

# PDFs to include (case-insensitive substring match on filename)
_TARGET_SOURCES = ["financial times", "ft ", "ft eu", "wsj", "wall street", "economist"]

# ── Stopwords ──────────────────────────────────────────────────────────────────

_STOP = {
    "the","a","an","and","or","but","in","on","at","to","for","of","with",
    "by","from","as","is","are","was","were","be","been","being","have","has",
    "had","do","does","did","will","would","could","should","may","might",
    "not","no","nor","so","yet","both","either","also","just","than","then",
    "that","this","these","those","its","it","he","she","they","we","you",
    "his","her","their","our","your","my","who","which","what","when","where",
    "how","all","each","every","more","most","other","some","such","only",
    "own","same","than","too","very","can","now","says","said","after","about",
    "over","new","last","first","still","one","two","three","four","five",
    "six","seven","eight","nine","ten","percent","year","years","week","month",
    "day","time","times","people","while","amid","into","amid","even","much",
    "many","well","going","make","made","says","say","told","like","get","got",
    "per","via","would","could","around","across","between","through","since",
    "within","without","under","above","below","up","down","out","off","away",
    # Too generic for neologism purposes
    "company","companies","market","markets","government","governments","party",
    "world","country","countries","business","businesses","group","groups",
    "president","minister","officials","report","reports","state","states",
    "billion","million","trillion","quarter","second","third","number","week",
    "journal","article","downloaded","zlibrary","edition","press","news",
    "street","avenue","wall","morning","evening","daily","weekly","monthly",
    "rights","reserved","copyright","subscribe","subscription","print",
    "stock","share","shares","money","board","public","capital","before",
    "there","because","against","including","https","technology","intelligence",
    "system","systems","between","while","about","their","during","under",
    "where","those","these","being","having","doing","going","making","taking",
    "economist","financial","times","global","local","national","international",
    "social","political","economic","American","European","Chinese","British",
    "policy","policies","plans","plan","deal","deals","week","month","quarter",
    "point","points","place","places","thing","things","area","areas","level",
    "levels","large","small","major","minor","recent","current","future","past",
    "another","according","already","whether","investors","investment","spending",
    "foreign","federal","general","security","economy","economic","without",
    "approach","support","although","however","through","people","american",
    "european","chinese","british","western","eastern","global","domestic",
    "private","public","percent","million","billion","trillion","increase",
    "increase","decrease","growth","decline","change","changes","become",
}

# ── Domain weights ─────────────────────────────────────────────────────────────

_DOMAIN_SEEDS = {
    "technology":    ["algorithm", "software", "hardware", "digital", "cloud", "cyber",
                      "blockchain", "crypto", "cryptocurrency", "app", "platform", "tech",
                      "network", "system", "device", "robot", "automation", "sensor",
                      "interface", "protocol", "artificial", "intelligence", "machine",
                      "learning", "neural", "quantum", "satellite", "drone", "chip",
                      "semiconductor", "broadband", "internet", "data", "database",
                      "server", "processor", "bandwidth", "encryption", "cybersecurity"],
    "finance":       ["inflation", "currency", "bond", "equity", "derivative", "hedge",
                      "portfolio", "yield", "dividend", "fiscal", "monetary", "credit",
                      "debt", "leverage", "liquidity", "arbitrage", "commodity", "tariff",
                      "subsidy", "recession", "gdp", "deficit", "surplus", "austerity",
                      "cryptocurrency", "fintech", "investment", "capital", "venture",
                      "startup", "ipo", "stock", "share", "market", "exchange"],
    "environment":   ["carbon", "emission", "climate", "renewable", "sustainability",
                      "biodiversity", "ecosystem", "deforestation", "solar", "wind",
                      "nuclear", "fossil", "greenhouse", "methane", "net zero",
                      "decarbonization", "electrification", "biofuel", "recycling"],
    "science":       ["genomic", "protein", "vaccine", "genome", "crispr", "mrna",
                      "neuroscience", "pandemic", "antibiotic", "microbiome", "stem",
                      "cell", "gene", "dna", "rna", "antibody", "clinical", "trial"],
    "politics":      ["legislature", "democracy", "referendum", "constituency",
                      "geopolitical", "sovereignty", "multilateral", "sanction",
                      "diplomacy", "parliament", "congress", "senate", "coalition",
                      "autocracy", "populism", "nationalism", "federalism", "treaty"],
    "society":       ["disinformation", "misinformation", "polarization", "inequality",
                      "gentrification", "migration", "asylum", "refugee", "universal",
                      "basic", "income", "surveillance", "privacy", "identity",
                      "diversity", "inclusion", "equity", "reparations"],
}

_DOMAIN_WEIGHT = {d: 2.0 for d in _DOMAIN_SEEDS}
_DOMAIN_WEIGHT["technology"] = 3.0  # highest priority for Nahuatl neologism gap


def _domain_score(term: str) -> float:
    t = term.lower()
    best = 1.0
    for domain, seeds in _DOMAIN_SEEDS.items():
        if any(s in t for s in seeds):
            best = max(best, _DOMAIN_WEIGHT[domain])
    return best


# ── Auth ───────────────────────────────────────────────────────────────────────

def _auth():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT, scopes=SCOPES)
    creds.refresh(Request())
    return creds


def _drive_headers(creds):
    return {"Authorization": f"Bearer {creds.token}"}


# ── Drive helpers ──────────────────────────────────────────────────────────────

def _list_pdfs(creds) -> list[dict]:
    url = "https://www.googleapis.com/drive/v3/files"
    params = {
        "q": f"'{DRIVE_FOLDER_ID}' in parents and mimeType='application/pdf'",
        "fields": "files(id,name,size)",
        "pageSize": 50,
    }
    r = req.get(url, params=params, headers=_drive_headers(creds))
    files = r.json().get("files", [])
    # Filter to target sources
    return [
        f for f in files
        if any(src in f["name"].lower() for src in _TARGET_SOURCES)
    ]


def _download_pdf(creds, file_id: str) -> bytes:
    url = f"https://www.googleapis.com/drive/v3/files/{file_id}?alt=media"
    r = req.get(url, headers=_drive_headers(creds), stream=True)
    return r.content


# ── Text extraction ────────────────────────────────────────────────────────────

def _extract_text(pdf_bytes: bytes) -> str:
    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    parts = []
    for page in reader.pages:
        t = page.extract_text() or ""
        parts.append(t)
    return "\n".join(parts)


# ── Term extraction ────────────────────────────────────────────────────────────

def _tokenize(text: str) -> list[str]:
    """Lowercase words only, strip punctuation, min 4 chars."""
    words = re.findall(r"[a-zA-Z\-']{4,}", text.lower())
    return [w.strip("-'") for w in words if w.strip("-'")]


def _proper_noun_ratio(text: str) -> dict[str, float]:
    """Return ratio of capitalized occurrences for each word (proper noun detector)."""
    cap: Counter = Counter()
    total: Counter = Counter()
    for w in re.findall(r"[A-Za-z]{4,}", text):
        lower = w.lower()
        total[lower] += 1
        if w[0].isupper():
            cap[lower] += 1
    return {w: cap[w] / total[w] for w in total if total[w] >= 3}


def _extract_terms(text: str) -> Counter:
    """Return Counter of unigrams + bigrams + trigrams, excluding proper nouns."""
    prop_ratio = _proper_noun_ratio(text)
    words = _tokenize(text)
    counts: Counter = Counter()

    for w in words:
        if (w not in _STOP and len(w) >= 7 and not w.startswith("-")
                and "http" not in w and prop_ratio.get(w, 0) < 0.75):
            counts[w] += 1

    # Bigrams — skip if both words are proper nouns
    for i in range(len(words) - 1):
        w1, w2 = words[i], words[i + 1]
        if (w1 not in _STOP and w2 not in _STOP
                and len(w1) >= 4 and len(w2) >= 4
                and "http" not in w1 and "http" not in w2
                and not (prop_ratio.get(w1, 0) > 0.75 and prop_ratio.get(w2, 0) > 0.75)):
            bigram = f"{w1} {w2}"
            counts[bigram] += 1

    # Trigrams — skip if all three words are proper nouns
    for i in range(len(words) - 2):
        w1, w2, w3 = words[i], words[i + 1], words[i + 2]
        props = sum(1 for w in [w1,w2,w3] if prop_ratio.get(w, 0) > 0.75)
        if (w1 not in _STOP and w2 not in _STOP and w3 not in _STOP
                and len(w1) >= 4 and len(w2) >= 4 and len(w3) >= 4
                and props < 2):
            trigram = f"{w1} {w2} {w3}"
            counts[trigram] += 1

    return counts


def _score(term: str, freq: int, sources: int) -> float:
    words = term.split()
    length_bonus = 1.0 + (len(words) - 1) * 0.5  # bigram +0.5, trigram +1.0
    domain = _domain_score(term)
    source_bonus = 1.0 + (sources - 1) * 0.3
    return freq * domain * length_bonus * source_bonus


def _priority_label(score: float) -> str:
    if score >= 20:
        return "HIGH"
    if score >= 8:
        return "MED"
    return "LOW"


def _detect_domain(term: str) -> str:
    """Return the best-matching domain label for a term."""
    t = term.lower()
    best, best_w = "other", 0.0
    for domain, seeds in _DOMAIN_SEEDS.items():
        if any(s in t for s in seeds):
            w = _DOMAIN_WEIGHT[domain]
            if w > best_w:
                best_w, best = w, domain
    return best


def _detect_pos(term: str) -> str:
    """Return part of speech using suffix heuristics."""
    words = term.strip().split()
    if len(words) > 1:
        return "noun phrase"
    w = words[0].lower()
    if w.endswith(("tion", "sion", "ment", "ness", "ity", "ism", "ist",
                   "ance", "ence", "ure", "ship", "hood", "dom",
                   "logy", "nomy", "graphy", "graph")):
        return "noun"
    if w.endswith(("ize", "ise", "ify", "ate")) and len(w) > 5:
        return "verb"
    if w.endswith(("ive", "ous", "ful", "less", "ary", "ory",
                   "ible", "able")) and len(w) > 5:
        return "adjective"
    if w.endswith("ly") and len(w) > 4:
        return "adverb"
    return "noun"


def _normalize_word(w: str) -> str:
    """Reduce a single word to its base/singular/infinitive form."""
    # Irregular common cases
    _irreg = {"data": "data", "media": "medium", "criteria": "criterion",
               "analyses": "analysis", "indices": "index"}
    if w in _irreg:
        return _irreg[w]
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ves") and len(w) > 4:
        return w[:-3] + "f"
    if w.endswith(("ses", "xes", "zes", "ches", "shes")) and len(w) > 5:
        return w[:-2]
    if (w.endswith("s") and not w.endswith(("ss", "us", "is", "ous", "ics"))
            and len(w) > 5):
        return w[:-1]
    return w


def _normalize(term: str) -> str:
    """Return base form: singular nouns, noun phrases normalized at head word."""
    words = term.strip().split()
    if len(words) > 1:
        # Normalize only the head (last) word
        return " ".join(words[:-1] + [_normalize_word(words[-1])])
    return _normalize_word(words[0])


# ── Sheets helper ──────────────────────────────────────────────────────────────

def _get_or_create_sheet(creds) -> gspread.Worksheet:
    gc = gspread.authorize(creds)

    # Try to open existing
    try:
        sh = gc.open(SHEET_NAME)
        log.info(f"Found existing sheet: {SHEET_NAME}")
    except gspread.SpreadsheetNotFound:
        sh = gc.create(SHEET_NAME)
        log.info(f"Created new sheet: {SHEET_NAME}")
        # Move to Drive folder
        file_id = sh.id
        drive_url = f"https://www.googleapis.com/drive/v3/files/{file_id}"
        req.patch(
            drive_url,
            params={"addParents": DRIVE_FOLDER_ID, "removeParents": "root"},
            headers={**_drive_headers(creds), "Content-Type": "application/json"},
        )

    ws = sh.sheet1
    ws.update_title("Term Intake")
    return ws


def _write_sheet(ws: gspread.Worksheet, rows: list[list]):
    headers = [["#", "Term EN", "Base Form", "POS", "Domain",
                 "Sources", "Frequency", "Score", "Priority",
                 "Lookup Status", "Nahuatl (generated)", "Notes"]]
    ws.clear()
    ws.update("A1", headers + rows, value_input_option="RAW")
    ws.format("A1:L1", {"textFormat": {"bold": True}})
    log.info(f"Written {len(rows)} rows to sheet")


# ── Main pipeline ──────────────────────────────────────────────────────────────

def run(top_n: int = TOP_N, dry_run: bool = False):
    log.info("Authenticating…")
    creds = _auth()

    log.info("Listing PDFs…")
    pdfs = _list_pdfs(creds)
    log.info(f"Found {len(pdfs)} target PDFs:")
    for p in pdfs:
        log.info(f"  {p['name']}  ({int(p['size'])//1024}KB)")

    # Aggregate term counts per source
    global_counts: Counter = Counter()
    source_map: dict[str, set] = defaultdict(set)  # term → set of source names

    for pdf in pdfs:
        source_label = _source_label(pdf["name"])
        log.info(f"Processing {source_label}…")
        try:
            pdf_bytes = _download_pdf(creds, pdf["id"])
            text = _extract_text(pdf_bytes)
            if len(text) < 5000:
                log.warning(f"  Skipping — image-based PDF ({len(text)} chars extracted)")
                continue
            counts = _extract_terms(text)
            log.info(f"  {len(text):,} chars → {len(counts):,} candidate terms")
            for term, freq in counts.items():
                global_counts[term] += freq
                source_map[term].add(source_label)
        except Exception as e:
            log.error(f"  Failed: {e}")

    log.info(f"Total unique candidates: {len(global_counts):,}")

    # Score all candidates with freq >= 3
    scored = []
    for term, freq in global_counts.items():
        if freq < 3:
            continue
        sources = source_map[term]
        s = _score(term, freq, len(sources))
        scored.append((term, freq, sources, s))

    # Deduplicate by base form — aggregate freq, keep best-scored surface form
    base_groups: dict[str, list] = defaultdict(list)
    for term, freq, sources, s in scored:
        base = _normalize(term)
        base_groups[base].append((term, freq, sources, s))

    deduped = []
    for base, variants in base_groups.items():
        total_freq = sum(v[1] for v in variants)
        all_sources: set = set()
        for v in variants:
            all_sources.update(v[2])
        best_term = max(variants, key=lambda v: v[3])[0]
        new_score = _score(best_term, total_freq, len(all_sources))
        pos    = _detect_pos(best_term)
        domain = _detect_domain(best_term)
        deduped.append((best_term, base, pos, domain, total_freq, all_sources, new_score))

    deduped.sort(key=lambda x: x[6], reverse=True)
    top = deduped[:top_n]
    log.info(f"After dedup: {len(deduped):,} unique concepts → taking top {len(top)}")

    if dry_run:
        log.info("Dry run — top 20 terms:")
        for term, base, pos, domain, freq, sources, s in top[:20]:
            print(f"  {s:6.1f}  {_priority_label(s):4}  {pos:12}  {domain:12}  {term:35}  base={base}")
        return

    # Lookup gate
    from lookup import lookup
    sheet_rows = []
    gaps = 0

    log.info("Running lookup gate…")
    for i, (term, base, pos, domain, freq, sources, s) in enumerate(top, 1):
        result = lookup(term, "en")
        status = "found" if result.found else "GAP"
        if not result.found:
            gaps += 1
        sheet_rows.append([
            i,
            term,
            base,
            pos,
            domain,
            ", ".join(sorted(sources)),
            freq,
            round(s, 1),
            _priority_label(s),
            status,
            "",  # Nahuatl (generated)
            "",  # Notes
        ])
        if i % 50 == 0:
            log.info(f"  {i}/{len(top)} checked — {gaps} gaps so far")
        time.sleep(0.05)

    log.info(f"Lookup complete: {gaps} gaps out of {len(top)} terms")

    # Always save locally first
    cache_path = Path(__file__).parent / "intake_results.json"
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(sheet_rows, f, ensure_ascii=False, indent=2)
    log.info(f"Results saved to {cache_path}")

    gap_rows = [r for r in sheet_rows if r[6] == "GAP"]
    log.info(f"Done. {len(gap_rows)} gaps out of {len(sheet_rows)} terms.")
    log.info("Next: run  python3 pdf_intake.py --write-sheet <SPREADSHEET_ID>")

    # Write to sheet if ID provided
    sheet_id = None
    if "--write-sheet" in sys.argv:
        idx = sys.argv.index("--write-sheet")
        sheet_id = sys.argv[idx + 1]

    if sheet_id:
        log.info(f"Writing to sheet {sheet_id}…")
        gc = gspread.authorize(creds)
        sh = gc.open_by_key(sheet_id)
        ws = sh.sheet1
        ws.update_title("Term Intake")
        _write_sheet(ws, sheet_rows)
        log.info(f"Sheet written: https://docs.google.com/spreadsheets/d/{sheet_id}")

    return sheet_id


def _source_label(filename: str) -> str:
    fn = filename.lower()
    if "financial times" in fn or "ft eu" in fn or fn.startswith("ft "):
        return "FT"
    if "wsj" in fn or "wall street" in fn:
        return "WSJ"
    if "economist" in fn:
        return "Economist"
    return filename[:20]


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    dry_run = "--dry-run" in sys.argv
    top_n = TOP_N
    if "--top" in sys.argv:
        idx = sys.argv.index("--top")
        top_n = int(sys.argv[idx + 1])

    run(top_n=top_n, dry_run=dry_run)
