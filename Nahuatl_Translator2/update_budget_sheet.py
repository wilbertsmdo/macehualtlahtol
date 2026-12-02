"""Add Crispin to the budget section with MXN $9,000."""
import json
import gspread
import google.oauth2.credentials
from googleapiclient.discovery import build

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

CRISPIN_WORDS  = 24962
CRISPIN_BUDGET = 9000

# Current totals (from existing sheet)
OLD_WORDS  = 52496
OLD_BUDGET = 82000
NEW_WORDS  = OLD_WORDS  + CRISPIN_WORDS
NEW_BUDGET = OLD_BUDGET + CRISPIN_BUDGET

# Sheet layout (1-based): header=1, 10 doc rows=2..11, TOTAL=12
# Insert new row at position 12 (before TOTAL), shifting TOTAL to 13
sheet_id = ws._properties['sheetId']

sh.batch_update({'requests': [{
    'insertDimension': {
        'range': {'sheetId': sheet_id, 'dimension': 'ROWS', 'startIndex': 11, 'endIndex': 12},
        'inheritFromBefore': True,
    }
}]})

# Write Crispin row (now row 12, 1-based)
mxn_per_word = round(CRISPIN_BUDGET / CRISPIN_WORDS, 2)
ws.update([[
    'Nahuatl Tequitl — Crispin',
    'Nahuatl Tequitl - Crispin',
    CRISPIN_WORDS,
    CRISPIN_BUDGET,
    mxn_per_word,
    'Ya pagado',
]], 'A12')

# Update TOTAL row (now row 13)
ws.update([[
    'TOTAL', '',
    NEW_WORDS,
    NEW_BUDGET,
    round(NEW_BUDGET / NEW_WORDS, 2),
    '11 docs',
]], 'A13')

# Apply bold + light blue to new total row
sh.batch_update({'requests': [{
    'repeatCell': {
        'range': {'sheetId': sheet_id, 'startRowIndex': 12, 'endRowIndex': 13},
        'cell': {'userEnteredFormat': {
            'textFormat': {'bold': True},
            'backgroundColor': {'red': 0.85, 'green': 0.92, 'blue': 0.98},
        }},
        'fields': 'userEnteredFormat(textFormat,backgroundColor)',
    }
}]})

print(f"Done. New totals: {NEW_WORDS:,} words | MXN ${NEW_BUDGET:,} | avg MXN ${NEW_BUDGET/NEW_WORDS:.2f}/word")
