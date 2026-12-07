"""Add original PDF Drive URLs to column I of the budget sheet."""
import json
import gspread
import google.oauth2.credentials

TOKEN_PATH = '/storage/self/primary/PY_Projects/Financial_Analysis_App/python/token.json'
SHEET_ID   = '1PqCYOaT_qPcuvRh9C_hYSxKv_-4WHD7KmRNiXLt_uhw'

PDF = 'https://drive.google.com/file/d/{}/view'

# Row (1-based) -> Drive PDF file ID(s)
# IDs sourced from: transcribe_all_docs.py DOCS list,
#                   transcribe_eduardo_to_sheet.py, inspect_docs.py (Crispin)
ROW_PDFS = {
    1:  ['PDF original'],
    2:  [PDF.format('1WKOPvuEO2qh9M5q5bWWC2YL-VEbD6xtw')],           # Eduardo 2017
    3:  [PDF.format('1-j9K85h8uC8Gw1kHbCn0lWI1dfbMwIvg'),             # Atliaca 2020
         PDF.format('1xPHUd7nV6ISfWg0wVWAb4kwItlZ6dePs')],             # Chicontepec 2016
    4:  [PDF.format('1GezP71T5y2A3Cn1i9-P6p_GBlwIIaL4r')],            # Nahui Tonatiuh
    5:  [PDF.format('11U7Rz6lz8s5yJn1OxVkRQ68p_9BCV7b8')],            # Tototatahhuan
    6:  [PDF.format('1yb1R7-GCDJTzyD4UAGoo2zZaYkI41ubg')],             # Malintzin
    7:  [PDF.format('1u74R_e83Npqq46BuzNomeUTGbc9DAn6a')],             # Tlaoxticah
    8:  [PDF.format('1AwlEPx3XKihwyW9K2QeHGQH28L9d9s8n')],            # Citlalmachiyotl
    9:  [PDF.format('1vXIQcYCzXs_O4zvjXNAqrLoiBxbz0kLM')],            # Tlahtolcozcatl
    10: [PDF.format('1P6-Ll8kvU8hb-_ixPCMCJ4XWHP-6ztjo')],            # Chalchihuicozcatl
    11: [PDF.format('16lpKYeb-H-Sk1xRQjlr8CJHb1IDRsVS5')],            # Tlitzonpitentzin
    12: [PDF.format('1d64U8NF-AKugpaVwUB8T2EyYxdg3rCza')],            # Crispin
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

for row, urls in ROW_PDFS.items():
    cell_value = '\n'.join(urls)
    ws.update([[cell_value]], f'I{row}')
    print(f"  I{row}: {cell_value[:90]}{'...' if len(cell_value) > 90 else ''}")

# Auto-resize col I
sheet_id = ws._properties['sheetId']
sh.batch_update({'requests': [{
    'autoResizeDimensions': {
        'dimensions': {'sheetId': sheet_id, 'dimension': 'COLUMNS',
                       'startIndex': 8, 'endIndex': 9},
    }
}]})

print(f"\nDone — PDF URLs written to I1:I{max(ROW_PDFS)} and column auto-resized.")
