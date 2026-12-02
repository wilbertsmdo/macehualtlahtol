#!/usr/bin/env python3
"""
Correct missing glottal-h in Notlahtolxitlauhcayotl Google Doc.
HIGH-CONFIDENCE corrections only. Highlights corrected text in yellow.

Strategy: for each (old, new) pair:
  1. Find all occurrences with doc indices
  2. Process from LAST to FIRST (so earlier indices stay valid)
  3. deleteContentRange → insertText → updateTextStyle (yellow) in one batchUpdate
"""

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/documents']
creds = Credentials.from_service_account_file(
    '/storage/self/primary/PY_Projects/Financial_Analysis_App/python/service_account.json',
    scopes=SCOPES
)
docs = build('docs', 'v1', credentials=creds)

DOC_ID = '1VVrd_fxaE_O5N_6p8OSiqTaOcYfApDSmn8zDcKQREiY'

YELLOW = {"color": {"rgbColor": {"red": 1.0, "green": 1.0, "blue": 0.0}}}

# ---------------------------------------------------------------------------
# HIGH-CONFIDENCE glottal-h corrections
# Each tuple: (old_text, new_text, reason)
# Both lowercase and capitalized forms are handled automatically.
# ---------------------------------------------------------------------------
CORRECTIONS = [
    # ilcuiloa drops the documented ih- glottal before the c-consonant cluster.
    # The correct form ihcuiloa already exists as a separate entry in the doc,
    # confirming this is an error, not a dialectal variant.
    # Ref: Andrews 2003 §; Karttunen s.v. ihcuiloa
    ('ilcuiloa', 'ihcuiloa', 'ih- glottal before c-cluster (Andrews/Karttunen)'),

    # iilpia / iillamiqui: double-i is a common vernacular cue for a glottal
    # onset before a vowel-initial syllable. Andrews writes ih- in both.
    ('iilpia', 'ihilpia', 'ih- glottal onset (double-i = vernacular glottal marker)'),
    ('iillamiqui', 'ihillamiqui', 'ih- glottal onset (double-i = vernacular glottal marker)'),

    # iixtemo / iixco: same double-i pattern for ix- (surface/face prefix)
    # when the prefix itself carries a glottal onset.
    ('iixtemo', 'ihixtemo', 'ih- glottal onset before ix- prefix'),
    ('iixco',   'ihixco',   'ih- glottal onset before ix- prefix'),
]
# ---------------------------------------------------------------------------


def fetch_chars(doc_id):
    """Return (flat_text, index_map) where index_map[i] = Google Doc index for flat_text[i]."""
    doc = docs.documents().get(documentId=doc_id).execute()
    flat, imap = [], []
    for block in doc['body']['content']:
        for elem in block.get('paragraph', {}).get('elements', []):
            run = elem.get('textRun', {})
            if run.get('content'):
                for i, ch in enumerate(run['content']):
                    flat.append(ch)
                    imap.append(elem['startIndex'] + i)
    return ''.join(flat), imap


def find_occurrences(flat, imap, search):
    """Return list of (start_doc_idx, end_doc_idx) for all occurrences of search."""
    results = []
    pos = 0
    while True:
        p = flat.find(search, pos)
        if p == -1:
            break
        start = imap[p]
        end   = imap[p + len(search) - 1] + 1
        results.append((start, end))
        pos = p + 1
    return results


def apply_one(start, end, new_text):
    """Replace [start, end) with new_text, highlighted yellow, in one batchUpdate."""
    docs.documents().batchUpdate(
        documentId=DOC_ID,
        body={'requests': [
            {'deleteContentRange': {'range': {'startIndex': start, 'endIndex': end}}},
            {'insertText': {'location': {'index': start}, 'text': new_text}},
            {'updateTextStyle': {
                'range': {'startIndex': start, 'endIndex': start + len(new_text)},
                'textStyle': {'backgroundColor': YELLOW},
                'fields': 'backgroundColor',
            }},
        ]}
    ).execute()


grand_total = 0

for old, new, reason in CORRECTIONS:
    # Handle both lowercase and capitalised form
    variants = [(old, new)]
    if old[0].islower():
        variants.append((old[0].upper() + old[1:], new[0].upper() + new[1:]))

    batch_hits = []
    flat, imap = fetch_chars(DOC_ID)

    for o, n in variants:
        hits = find_occurrences(flat, imap, o)
        for start, end in hits:
            batch_hits.append((start, end, n))

    # Process from last to first so earlier indices stay valid
    batch_hits.sort(key=lambda x: x[0], reverse=True)

    if not batch_hits:
        print(f"  — not found: '{old}'")
        continue

    for start, end, n in batch_hits:
        apply_one(start, end, n)
        grand_total += 1

    print(f"  ✓ '{old}' → '{new}' : {len(batch_hits)} correction(s)  [{reason}]")

print(f"\nDone. Total corrections applied: {grand_total}")
