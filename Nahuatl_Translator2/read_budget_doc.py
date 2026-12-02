"""Read the full budget doc structure including tables."""
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
import json

SA_PATH = '/storage/self/primary/PY_Projects/Financial_Analysis_App/python/service_account.json'
SCOPES = [
    'https://www.googleapis.com/auth/documents.readonly',
    'https://www.googleapis.com/auth/drive.readonly',
    'https://www.googleapis.com/auth/spreadsheets.readonly',
]

DOC_ID = '1FuBDK7v4UWnaY2wC93G5KL67PhK7Dg3DNRs9bBIPZUQ'
FOLDER_ID = '1LW0qwgf58wUX1UhpL7K2Y_6gW5x_NAoF'

creds = Credentials.from_service_account_file(SA_PATH, scopes=SCOPES)
docs_svc = build('docs', 'v1', credentials=creds)
drive_svc = build('drive', 'v3', credentials=creds)
sheets_svc = build('sheets', 'v4', credentials=creds)

# --- Read full doc structure ---
print("=== BUDGET DOC (full) ===")
doc = docs_svc.documents().get(documentId=DOC_ID).execute()
body = doc.get('body', {}).get('content', [])

for elem in body:
    # Paragraphs
    if 'paragraph' in elem:
        line = ''
        for pe in elem['paragraph'].get('elements', []):
            line += pe.get('textRun', {}).get('content', '')
        if line.strip():
            print(f"[P] {line.strip()}")
    # Tables
    if 'table' in elem:
        tbl = elem['table']
        print(f"[TABLE] {tbl['rows']} rows x {tbl['columns']} cols")
        for r, row in enumerate(tbl.get('tableRows', [])):
            cells = []
            for cell in row.get('tableCells', []):
                cell_text = ''
                for cp in cell.get('content', []):
                    for pe in cp.get('paragraph', {}).get('elements', []):
                        cell_text += pe.get('textRun', {}).get('content', '')
                cells.append(cell_text.strip())
            print(f"  row {r}: {cells}")

# --- Word count per sheet (col B, skip headings) ---
print("\n=== WORD COUNTS PER SHEET ===")
results = drive_svc.files().list(
    q=f"'{FOLDER_ID}' in parents and mimeType='application/vnd.google-apps.spreadsheet' and trashed=false",
    fields='files(id, name)',
    pageSize=50,
).execute()
sheets = results.get('files', [])

for s in sheets:
    try:
        resp = sheets_svc.spreadsheets().values().get(
            spreadsheetId=s['id'],
            range='B:B',
        ).execute()
        rows = resp.get('values', [])
        # count words in non-empty, non-heading cells
        word_count = 0
        for row in rows:
            if row and row[0].strip() and row[0].strip().lower() != 'nahuatl':
                word_count += len(row[0].split())
        print(f"  {s['name']}  |  {word_count} words")
    except Exception as e:
        print(f"  {s['name']}  |  ERROR: {e}")
