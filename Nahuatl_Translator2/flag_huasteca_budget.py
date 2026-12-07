"""
Read budget sheet, print all doc rows, then apply red fill to col A
for confirmed Huasteca Nahuatl books.
"""
import json
import gspread
import google.oauth2.credentials

TOKEN_PATH = '/storage/self/primary/PY_Projects/Financial_Analysis_App/python/token.json'
SHEET_ID   = '1PqCYOaT_qPcuvRh9C_hYSxKv_-4WHD7KmRNiXLt_uhw'

with open(TOKEN_PATH) as f:
    tok = json.load(f)
user_creds = google.oauth2.credentials.Credentials(
    token=tok['token'],
    refresh_token=tok['refresh_token'],
    token_uri=tok['token_uri'],
    client_id=tok['client_id'],
    client_secret=tok['client_secret'],
    scopes=tok.get('scopes'),
)
gc = gspread.authorize(user_creds)
sh = gc.open_by_key(SHEET_ID)
ws = sh.get_worksheet(0)
sheet_id = ws._properties['sheetId']

# Read col A to verify actual row positions
col_a = ws.col_values(1)
print("Current col A contents:")
for i, val in enumerate(col_a, start=1):
    print(f"  row {i}: {val!r}")

# --- Determination: which rows are Huasteca Nahuatl ---
# Map: row number (1-based) -> (book label, reason)
HUASTECA_ROWS = {
    2:  ('Cenyahtoc Cintli Tonacayo',          'Eduardo de la Cruz Cruz — Ixhuatlán de Madero, Veracruz'),
    3:  ('Atliaca 2020 + Chicontepec/Xaltipan', 'Chicontepec = Huasteca core (IDIEZ territory); Atliaca = Guerrero dialect, also included'),
    6:  ('Malintzin — Nava 2013',               'Rafael Nava Vite — Huejutla, Hidalgo (Huasteca Hidalguense)'),
    12: ('Nahuatl Tequitl — Crispin',           'Crispín Martínez Rosas — Huasteca Nahuatl prose fiction (confirmed in project plan)'),
}

# Red fill color (soft red, easy to read)
RED_FILL = {'red': 1.0, 'green': 0.6, 'blue': 0.6}

requests = []
for row_1based, (label, reason) in HUASTECA_ROWS.items():
    row_0based = row_1based - 1
    requests.append({
        'repeatCell': {
            'range': {
                'sheetId': sheet_id,
                'startRowIndex': row_0based,
                'endRowIndex':   row_0based + 1,
                'startColumnIndex': 0,
                'endColumnIndex':   1,
            },
            'cell': {
                'userEnteredFormat': {
                    'backgroundColor': RED_FILL,
                }
            },
            'fields': 'userEnteredFormat.backgroundColor',
        }
    })
    print(f"  → Red fill on row {row_1based}: {label}")
    print(f"       Reason: {reason}")

sh.batch_update({'requests': requests})
print(f"\nDone — {len(HUASTECA_ROWS)} rows flagged red in col A.")
print("\nNOT flagged (uncertain or not Huasteca):")
print("  Row 4  — Nahui Tonatiuh (Bueno Nava 2015)         — dialect region uncertain")
print("  Row 5  — Tototatahhuan (De la Cruz 2015)          — author origin uncertain")
print("  Row 7  — Tlaoxticah (Xochitiotzin 2020)           — author origin uncertain")
print("  Row 8  — Citlalmachiyotl (Burkhart 2017)          — Burkhart = colonial/classical Nahuatl")
print("  Row 9  — Tlahtolcozcatl (Nava Cuahutle 2015)      — author origin uncertain")
print("  Row 10 — Chalchihuicozcatl (Zapoteco 2014)        — author origin uncertain")
print("  Row 11 — Tlitzonpitentzin (Zapoteco 2019)         — author origin uncertain")
