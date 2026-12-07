"""Add Google Sheets URLs to column H of the budget sheet (one per book row)."""
import json
import gspread
import google.oauth2.credentials

TOKEN_PATH = '/storage/self/primary/PY_Projects/Financial_Analysis_App/python/token.json'
SHEET_ID   = '1PqCYOaT_qPcuvRh9C_hYSxKv_-4WHD7KmRNiXLt_uhw'

BASE = 'https://docs.google.com/spreadsheets/d/{}/edit'

# Row (1-based) -> URL(s) derived from create_budget_sheet.py SHEETS dict
ROW_URLS = {
    1:  ['URL(s) hoja en Drive'],  # header
    2:  [BASE.format('1zNNZW51_9n0W4NLYa1p47jVdJjDDhsyhKxRQXtuRXFw')],   # Eduardo
    3:  [BASE.format('1P1NxPuD8O1_IDuVl8BxlPKbFljtqoungtzYi2hnu1DE'),     # Atliaca
         BASE.format('1R4b5L1uo71DQwRM9cyJotjYB0zfqfiB2zXyLoMxVung')],    # Chicontepec
    4:  [BASE.format('1UM-NifHxT28xBTB2wrZS4_58NIb_CwxtvIS4dzLxIoU')],    # Nahui Tonatiuh
    5:  [BASE.format('1Mmp8cfu6ouI4X-BThLYH6-5jfBHNNKBO4BF6GnWjQQs')],    # Tototatahhuan
    6:  [BASE.format('1Fzz73E_ZU-_fVWR-ENu0LyPUUalZcyegmAFqS2gn0v4')],    # Malintzin
    7:  [BASE.format('1-l2nJGVtqcMvoC2N3zPmTOYVvyt1fl9FoQFhVBFfwJY')],    # Tlaoxticah
    8:  [BASE.format('1sHeSOYmnKHylzSVHGY_yIpDxDT4eNbgEnECVW9L6gN0')],    # Citlalmachiyotl
    9:  [BASE.format('1bYhi-PWwPWZMmvu2CEMH6M5i2zSZdtAy5Nesaa1u2Ak')],    # Tlahtolcozcatl
    10: [BASE.format('19cxytMQaJ3gyu6TE7Sy4Pm4wgNgAvWev-TM0hGP76U0')],    # Chalchihuicozcatl
    11: [BASE.format('1hldntKDXyNa_UcS6bkxiKdkOhcwFcnebwRWFGw7XkQg')],    # Tlitzonpitentzin
    12: [BASE.format('12ebNz0hxWwoXEpDcXITuRN1q9Q2dlVXwiaJd2YQWUP4')],    # Crispin
}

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

for row, urls in ROW_URLS.items():
    cell_value = '\n'.join(urls)
    ws.update([[cell_value]], f'H{row}')
    print(f"  H{row}: {cell_value[:80]}{'...' if len(cell_value) > 80 else ''}")

# Auto-resize col H
sheet_id = ws._properties['sheetId']
sh.batch_update({'requests': [{
    'autoResizeDimensions': {
        'dimensions': {'sheetId': sheet_id, 'dimension': 'COLUMNS',
                       'startIndex': 7, 'endIndex': 8},
    }
}]})

print(f"\nDone — URLs written to H1:H{max(ROW_URLS)} and column auto-resized.")
