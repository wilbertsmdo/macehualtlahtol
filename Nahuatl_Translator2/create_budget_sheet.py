"""
Create a translation budget summary sheet in the transcribed docs Drive folder.
Columns: Doc Name | Sheet Name | # Words | Budget (MXN) | MXN/word | Notes
"""
import json
import gspread
import google.oauth2.credentials
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials

SA_PATH   = '/storage/self/primary/PY_Projects/Financial_Analysis_App/python/service_account.json'
TOKEN_PATH = '/storage/self/primary/PY_Projects/Financial_Analysis_App/python/token.json'
FOLDER_ID = '1LW0qwgf58wUX1UhpL7K2Y_6gW5x_NAoF'

# --- Auth: SA for Sheets read, user OAuth for sheet creation + Drive move ---
SA_SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets.readonly',
]
sa_creds = Credentials.from_service_account_file(SA_PATH, scopes=SA_SCOPES)
sheets_ro = build('sheets', 'v4', credentials=sa_creds)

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
gc         = gspread.authorize(user_creds)
drive_svc  = build('drive', 'v3', credentials=user_creds)

# --- Word counts (already measured) ---
# sheet_id -> (sheet_name, word_count)
SHEETS = {
    '1zNNZW51_9n0W4NLYa1p47jVdJjDDhsyhKxRQXtuRXFw': ('Cenyahtoc Cintli Tonacayo - Eduardo',       17164),
    '1P1NxPuD8O1_IDuVl8BxlPKbFljtqoungtzYi2hnu1DE': ('Tlahtolixcopincayotl Atliaca 2020',          1999),
    '1R4b5L1uo71DQwRM9cyJotjYB0zfqfiB2zXyLoMxVung': ('Tlahtolixcopincayotl Chicontepec 2016',      1453),
    '1UM-NifHxT28xBTB2wrZS4_58NIb_CwxtvIS4dzLxIoU': ('Nahui Tonatiuh - Bueno Nava 2015',           1258),
    '1Mmp8cfu6ouI4X-BThLYH6-5jfBHNNKBO4BF6GnWjQQs': ('Tototatahhuan - De la Cruz 2015',            6005),
    '1Fzz73E_ZU-_fVWR-ENu0LyPUUalZcyegmAFqS2gn0v4': ('Malintzin - Nava 2013',                      3179),
    '1-l2nJGVtqcMvoC2N3zPmTOYVvyt1fl9FoQFhVBFfwJY': ('Tlaoxticah - Xochitiotzin 2020',             1653),
    '1sHeSOYmnKHylzSVHGY_yIpDxDT4eNbgEnECVW9L6gN0': ('Citlalmachiyotl - Burkhart 2017',            7362),
    '1bYhi-PWwPWZMmvu2CEMH6M5i2zSZdtAy5Nesaa1u2Ak': ('Tlahtolcozcatl - Nava Cuahutle 2015',        7322),
    '19cxytMQaJ3gyu6TE7Sy4Pm4wgNgAvWev-TM0hGP76U0': ('Chalchihuicozcatl - Zapoteco 2014',          2750),
    '1hldntKDXyNa_UcS6bkxiKdkOhcwFcnebwRWFGw7XkQg': ('Tlitzonpitentzin - Zapoteco 2019',           2351),
    '1IcIhyhDsRCzcKBJqL0Z2ObUWz1T1Cwyto11zMko49Gg': ('Nahuatl Tequitl - Crispin_Carlos',           24960),
    '12ebNz0hxWwoXEpDcXITuRN1q9Q2dlVXwiaJd2YQWUP4': ('Nahuatl Tequitl - Crispin',                  24962),
}

# Budget from the doc (MXN). Combined entry: Atliaca 2020 + Chicontepec 2016 = $9,000 together.
# Rows: (doc_label, sheet_names_tuple, combined_words, budget_mxn, notes)
ROWS = [
    ('Cenyahtoc Cintli Tonacayo',
     ['Cenyahtoc Cintli Tonacayo - Eduardo'],
     17164, 11000, ''),

    ('Tlahtolixcopincayotl Atliaca 2020\n+ Chicontepec/Xaltipan (combined budget)',
     ['Tlahtolixcopincayotl Atliaca 2020', 'Tlahtolixcopincayotl Chicontepec 2016'],
     1999 + 1453, 9000, 'Iglesias & Maryniak 2020 + Maryniak & Nava 2017; presupuesto combinado'),

    ('Nahui Tonatiuh',
     ['Nahui Tonatiuh - Bueno Nava 2015'],
     1258, 3000, ''),

    ('Tototatahhuan',
     ['Tototatahhuan - De la Cruz 2015'],
     6005, 7000, ''),

    ('Malintzin',
     ['Malintzin - Nava 2013'],
     3179, 12000, ''),

    ('Xochitiotzin 2020 — Tlaoxticah',
     ['Tlaoxticah - Xochitiotzin 2020'],
     1653, 6000, ''),

    ('Citlalmachiyotl',
     ['Citlalmachiyotl - Burkhart 2017'],
     7362, 7000, ''),

    ('Tlahtolcozcatl',
     ['Tlahtolcozcatl - Nava Cuahutle 2015'],
     7322, 11000, ''),

    ('Chalchihuicozcatl',
     ['Chalchihuicozcatl - Zapoteco 2014'],
     2750, 8000, ''),

    ('Zapoteco 2019 — Tlitzonpitentzin',
     ['Tlitzonpitentzin - Zapoteco 2019'],
     2351, 8000, ''),
]

# --- Build sheet rows ---
header = ['Doc (presupuesto)', 'Hoja(s) en Drive', '# Palabras', 'Presupuesto (MXN)', 'MXN / palabra', 'Notas']

data = [header]
total_words  = 0
total_budget = 0

for doc_label, sheet_names, words, budget, notes in ROWS:
    mxn_per_word = round(budget / words, 2) if words else ''
    data.append([
        doc_label,
        ' + '.join(sheet_names),
        words,
        budget,
        mxn_per_word,
        notes,
    ])
    total_words  += words
    total_budget += budget

# Total row
data.append(['TOTAL', '', total_words, total_budget,
             round(total_budget / total_words, 2) if total_words else '',
             f'{len(ROWS)} docs'])

# Separator
data.append(['', '', '', '', '', ''])

# Crispin corpus (not in budget — existing training data)
data.append(['— corpus de entrenamiento (sin presupuesto) —', '', '', '', '', ''])
for sid, (sname, wc) in SHEETS.items():
    if 'Crispin' in sname:
        data.append(['', sname, wc, '', '', 'Corpus existente — ya tiene traducción'])

# --- Create sheet ---
print("Creating spreadsheet...")
sh = gc.create('Presupuesto — Traducción Náhuatl 2026')
ws = sh.get_worksheet(0)
ws.update_title('Presupuesto')
ws.update(data, 'A1')

# Move to target folder
sh_id = sh.id
print(f"Moving to folder {FOLDER_ID}...")
drive_svc.files().update(
    fileId=sh_id,
    addParents=FOLDER_ID,
    removeParents='root',
    fields='id, parents',
).execute()

# --- Formatting ---
sheet_id = ws._properties['sheetId']
reqs = []

# Bold header row
reqs.append({'repeatCell': {
    'range': {'sheetId': sheet_id, 'startRowIndex': 0, 'endRowIndex': 1},
    'cell': {'userEnteredFormat': {
        'textFormat': {'bold': True},
        'backgroundColor': {'red': 0.2, 'green': 0.4, 'blue': 0.6},
    }},
    'fields': 'userEnteredFormat(textFormat,backgroundColor)',
}})

# Header text color white
reqs.append({'repeatCell': {
    'range': {'sheetId': sheet_id, 'startRowIndex': 0, 'endRowIndex': 1},
    'cell': {'userEnteredFormat': {'textFormat': {'foregroundColor': {'red': 1, 'green': 1, 'blue': 1}, 'bold': True}}},
    'fields': 'userEnteredFormat.textFormat',
}})

# Bold + light blue total row
total_row = len(ROWS) + 1  # 0-indexed: header=0, rows 1..N, total=N+1
reqs.append({'repeatCell': {
    'range': {'sheetId': sheet_id, 'startRowIndex': total_row, 'endRowIndex': total_row + 1},
    'cell': {'userEnteredFormat': {
        'textFormat': {'bold': True},
        'backgroundColor': {'red': 0.85, 'green': 0.92, 'blue': 0.98},
    }},
    'fields': 'userEnteredFormat(textFormat,backgroundColor)',
}})

# Number format: MXN columns (D, E = indices 3, 4)
for col in [3, 4]:
    reqs.append({'repeatCell': {
        'range': {'sheetId': sheet_id, 'startRowIndex': 1, 'endRowIndex': total_row + 1,
                  'startColumnIndex': col, 'endColumnIndex': col + 1},
        'cell': {'userEnteredFormat': {'numberFormat': {'type': 'NUMBER', 'pattern': '#,##0.00'}}},
        'fields': 'userEnteredFormat.numberFormat',
    }})

# Auto-resize all columns
reqs.append({'autoResizeDimensions': {
    'dimensions': {'sheetId': sheet_id, 'dimension': 'COLUMNS', 'startIndex': 0, 'endIndex': 6},
}})

# Freeze header row
reqs.append({'updateSheetProperties': {
    'properties': {'sheetId': sheet_id, 'gridProperties': {'frozenRowCount': 1}},
    'fields': 'gridProperties.frozenRowCount',
}})

sh.batch_update({'requests': reqs})

url = f'https://docs.google.com/spreadsheets/d/{sh_id}/edit'
print(f"\nDone! Sheet: {url}")
print(f"Total: {total_words:,} words | MXN ${total_budget:,} | avg MXN ${total_budget/total_words:.2f}/word")
