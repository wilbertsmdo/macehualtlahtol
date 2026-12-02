"""
Insert APPENDIX P — Media Training & Nahuatl Film Subtitling
into the Tlamachiyotl brainstorm Google Doc.
"""

import httplib2
import google_auth_httplib2
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

SERVICE_ACCOUNT_FILE = '/storage/self/primary/PY_Projects/Financial_Analysis_App/python/service_account.json'
DOC_ID = '1VB9eKJhOUtligj2oiBiFcqVkWrWS-ghBjW66qzsokZ4'
SCOPES = ['https://www.googleapis.com/auth/documents']

creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
http = google_auth_httplib2.AuthorizedHttp(creds, http=httplib2.Http(timeout=300))
service = build('docs', 'v1', http=http)

def get_doc():
    return service.documents().get(documentId=DOC_ID).execute()

def doc_end(doc):
    return doc['body']['content'][-1]['endIndex'] - 1

# ---------------------------------------------------------------------------
# Appendix P content
# ---------------------------------------------------------------------------

APPENDIX_P_TEXT = """\
APPENDIX P — MEDIA TRAINING & NAHUATL FILM SUBTITLING

WHY THIS BELONGS IN THE CURRICULUM
Media production and Nahuatl subtitling is a natural curriculum track for Tlamachiyotl. Students learn audio-visual production skills (scripting, translation, timing, editing), generate a usable Nahuatl language corpus, and produce finished artefacts — subtitled films — that can be screened in communities and shared online. Subtitling existing films in Nahuatl is one of the most effective language revitalization interventions documented: Māori used it with Finding Nemo; Welsh secured Disney content. The goal here is to bring novelty and cultural relevance into Nahuatl-speaking communities by giving them access to popular films in their own language.

THE BULK PIPELINE
The subtitling workflow is fully automatable in Python + ffmpeg. Once verified on one film, running it on a library of 50–100 discs is a single overnight batch job.

Stage 1 — Rip: Extract video from disc using HandBrake or MakeMKV (DVD) or ffmpeg (VCD/MPEG-1 format common in Mexico).

Stage 2 — Extract or Transcribe: If the disc has a Spanish text subtitle track, extract it directly with ffmpeg. If the disc has bitmap subtitles (older DVDs), use CCExtractor or Tesseract OCR. If there is no subtitle track (common with VCDs), transcribe the Spanish audio using Whisper (OpenAI, free, runs locally on CPU).

Stage 3 — Translate: Pipe the SRT file through Nahuatl_Translator2. The SRT format separates timing lines from dialogue text; the wrapper only routes text lines through the translator and passes index numbers, timestamps, and blank lines through unchanged.

Stage 4 — Mux back: Use ffmpeg to embed the Nahuatl SRT as a subtitle track (softcoded, viewer-toggleable) or burn it directly into the video pixels (hardcoded, better for community screenings on TV/projector with no media player).

PHYSICAL MEDIA FORMAT NOTES
CDs with video content from the Mexican market are almost certainly VCD format (MPEG-1 video, 352×240, ~74 min per disc). ffmpeg reads VCD .DAT files directly. DVDs are MKV-rippable via MakeMKV and preserve all subtitle and audio streams as separate tracks. Older material may have bitmap subtitle tracks requiring OCR before translation.

WHISPER TRANSCRIPTION
Whisper (medium model) runs on CPU in Termux and handles Mexican Spanish well. Throughput on CPU is approximately 0.3–0.5× realtime, so a 90-minute film takes 3–5 hours. Run as an overnight batch. The large model improves accuracy on poor audio (older VCDs) at the cost of longer runtime. Whisper outputs SRT directly with the --output_format srt flag.

THE NAHUATL TRANSLATOR INTEGRATION
The SRT wrapper design is straightforward: iterate over SRT blocks, pass each text segment to Nahuatl_Translator2, preserve all timing and index metadata unchanged. Multi-line subtitle blocks (two lines of dialogue) must be handled carefully — each line translated separately to avoid line-break loss. The translator is the linchpin; translation quality determines subtitle quality.

STUDENT REVIEW AS CURRICULUM ACTIVITY
Machine translation produces a usable draft but film dialogue is harder than plain text: idioms, slang, lip-sync constraints, cultural references, and register variation all require human judgment. Student review and correction of machine-translated SRT files is the core curriculum activity in this track. This is not busywork — it is the same professional skill used by subtitle localization houses. Each corrected SRT file is also a high-quality timed Nahuatl text + audio alignment pair.

CORPUS AND INCOME VALUE
Corrected subtitle files are structured language data: timed dialogue segments, source (Spanish/English) aligned with Nahuatl translation, grounded in authentic spoken register. This feeds directly into Mozilla Common Voice (Nahuatl is an actively sought low-resource language) and into the AI training data income stream (ASR model training requires exactly this format). A library of 100 subtitled films represents a meaningful Nahuatl audio-visual corpus with real commercial value.

RIGHTS STRATEGY
INPI/CDI documentary archive — fastest near-term path. INPI has produced documentary films about Nahuatl communities and is likely to grant permission easily given the academy's mission alignment. Contact via CCPI-INPI Huejutla.
Mexican indie filmmakers — direct outreach. Many will say yes if asked; Nahuatl subtitles are a novelty they cannot get anywhere else and represent a new audience.
Public domain and Creative Commons — zero-barrier starting point. Internet Archive and Vimeo host CC-licensed short films.
Official licensing (Disney, Netflix content) — a 3–5 year goal, not Year 1. Welsh secured Peppa Pig and Fireman Sam through the Welsh Language Board after demonstrating demand.

CURRICULUM MODULE SKETCH (12 WEEKS)
Week 1–2: Video formats, containers, codecs (MP4, MKV, H.264, MPEG-1/VCD).
Week 3–4: SRT format, timing practice with Aegisub on short clips.
Week 5–6: Nahuatl translation methodology for screen dialogue (register, idiom, lip-sync constraints).
Week 7–8: ffmpeg — muxing, burning in, format conversion, batch scripts.
Week 9–10: Whisper transcription pipeline; QC and correction workflow.
Week 11–12: Original short film — script in Nahuatl, shoot on phone, subtitle, publish to YouTube.

TOOLS REQUIRED (ALL FREE)
Aegisub — subtitle editor with visual waveform sync. Standard in the professional localization industry.
Subtitle Edit — beginner-friendly alternative (Windows).
HandBrake / MakeMKV — disc ripping.
CCExtractor / Tesseract — bitmap subtitle OCR.
Whisper (openai-whisper) — Spanish audio transcription, SRT output.
ffmpeg — mux, burn-in, batch encode.
Nahuatl_Translator2 — Nahuatl translation (in development).

COMMUNITY SCREENING MODEL
Hardcoded (burned-in) subtitles are the right choice for community screenings on a projector or TV: no media player subtitle-track support required, works on any device. Softcoded subtitle tracks are better for YouTube uploads where viewers can toggle the subtitle language. Produce both versions from the same SRT file.

LEGAL NOTE
Community-internal screenings are low practical risk. Public distribution or YouTube posting requires rights clearance from the rights holder. Start with INPI archive and CC-licensed content; pursue indie filmmaker agreements for the broader library; treat commercial titles as a later-stage goal once the academy has an established track record and a formal cultural organization identity.
"""

# ---------------------------------------------------------------------------
# Build insert + format requests
# ---------------------------------------------------------------------------

def build_requests(si, text):
    requests = [{'insertText': {'location': {'index': si}, 'text': text}}]

    lines = text.split('\n')
    idx = si
    for line in lines:
        end = idx + len(line) + 1  # +1 for \n
        stripped = line.strip()

        if stripped == 'APPENDIX P — MEDIA TRAINING & NAHUATL FILM SUBTITLING':
            requests.append({'updateParagraphStyle': {
                'range': {'startIndex': idx, 'endIndex': idx + len(line)},
                'paragraphStyle': {
                    'namedStyleType': 'HEADING_2',
                    'spaceAbove': {'magnitude': 10, 'unit': 'PT'},
                    'spaceBelow': {'magnitude': 4, 'unit': 'PT'},
                },
                'fields': 'namedStyleType,spaceAbove,spaceBelow'
            }})
            requests.append({'updateTextStyle': {
                'range': {'startIndex': idx, 'endIndex': idx + len(line)},
                'textStyle': {'foregroundColor': {'color': {'rgbColor': {'red': 0.0, 'green': 0.0, 'blue': 0.5}}}},
                'fields': 'foregroundColor'
            }})

        elif stripped in (
            'WHY THIS BELONGS IN THE CURRICULUM',
            'THE BULK PIPELINE',
            'PHYSICAL MEDIA FORMAT NOTES',
            'WHISPER TRANSCRIPTION',
            'THE NAHUATL TRANSLATOR INTEGRATION',
            'STUDENT REVIEW AS CURRICULUM ACTIVITY',
            'CORPUS AND INCOME VALUE',
            'RIGHTS STRATEGY',
            'CURRICULUM MODULE SKETCH (12 WEEKS)',
            'TOOLS REQUIRED (ALL FREE)',
            'COMMUNITY SCREENING MODEL',
            'LEGAL NOTE',
        ):
            requests.append({'updateParagraphStyle': {
                'range': {'startIndex': idx, 'endIndex': idx + len(line)},
                'paragraphStyle': {
                    'namedStyleType': 'HEADING_3',
                    'spaceAbove': {'magnitude': 6, 'unit': 'PT'},
                    'spaceBelow': {'magnitude': 2, 'unit': 'PT'},
                },
                'fields': 'namedStyleType,spaceAbove,spaceBelow'
            }})
            requests.append({'updateTextStyle': {
                'range': {'startIndex': idx, 'endIndex': idx + len(line)},
                'textStyle': {'foregroundColor': {'color': {'rgbColor': {'red': 0.0, 'green': 0.5, 'blue': 0.5}}}},
                'fields': 'foregroundColor'
            }})

        else:
            requests.append({'updateParagraphStyle': {
                'range': {'startIndex': idx, 'endIndex': end},
                'paragraphStyle': {
                    'namedStyleType': 'NORMAL_TEXT',
                    'spaceAbove': {'magnitude': 0, 'unit': 'PT'},
                    'spaceBelow': {'magnitude': 0, 'unit': 'PT'},
                    'lineSpacing': 115,
                    'pageBreakBefore': False,
                },
                'fields': 'namedStyleType,spaceAbove,spaceBelow,lineSpacing,pageBreakBefore'
            }})

        idx = end

    return requests


# ---------------------------------------------------------------------------
# Find TOC APPENDIX O entry and insert APPENDIX P entry after it
# ---------------------------------------------------------------------------

def find_toc_o_end(doc):
    """Return the endIndex of the TOC line that contains 'APPENDIX O'."""
    for elem in doc['body']['content']:
        if 'paragraph' in elem:
            text = ''.join(
                r.get('textRun', {}).get('content', '')
                for r in elem['paragraph'].get('elements', [])
            )
            if 'APPENDIX O' in text and elem['endIndex'] < 5000:
                return elem['endIndex'] - 1  # insert after this line
    return None


def get_appendix_p_heading_id(doc):
    """Find the headingId assigned to the APPENDIX P H2 after insertion."""
    for elem in doc['body']['content']:
        if 'paragraph' in elem:
            text = ''.join(
                r.get('textRun', {}).get('content', '')
                for r in elem['paragraph'].get('elements', [])
            )
            if 'APPENDIX P' in text and 'MEDIA TRAINING' in text:
                return elem['paragraph'].get('paragraphStyle', {}).get('headingId')
    return None


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

print("Reading document...")
doc = get_doc()
end_si = doc_end(doc)
print(f"Document end index: {end_si}")

# 1. Insert appendix body at end of doc
print("Inserting APPENDIX P text...")
requests = build_requests(end_si, '\n' + APPENDIX_P_TEXT)
service.documents().batchUpdate(documentId=DOC_ID, body={'requests': requests}).execute()
print(f"Inserted {len(requests)} requests.")

# 2. Re-read to get the headingId assigned to the new H2
print("Re-reading to find APPENDIX P headingId...")
doc2 = get_doc()
hid = get_appendix_p_heading_id(doc2)
print(f"APPENDIX P headingId: {hid}")

# 3. Insert TOC entry after APPENDIX O line
toc_insert_si = find_toc_o_end(doc2)
if toc_insert_si and hid:
    toc_line = f'\nAPPENDIX P — Media Training & Nahuatl Film Subtitling'
    toc_requests = [
        {'insertText': {'location': {'index': toc_insert_si}, 'text': toc_line}},
        {'updateParagraphStyle': {
            'range': {'startIndex': toc_insert_si + 1, 'endIndex': toc_insert_si + len(toc_line)},
            'paragraphStyle': {
                'namedStyleType': 'NORMAL_TEXT',
                'spaceAbove': {'magnitude': 0, 'unit': 'PT'},
                'spaceBelow': {'magnitude': 1, 'unit': 'PT'},
                'lineSpacing': 110,
            },
            'fields': 'namedStyleType,spaceAbove,spaceBelow,lineSpacing'
        }},
        {'updateTextStyle': {
            'range': {'startIndex': toc_insert_si + 1, 'endIndex': toc_insert_si + len(toc_line)},
            'textStyle': {
                'foregroundColor': {'color': {'rgbColor': {'red': 0.0, 'green': 0.5, 'blue': 0.5}}},
                'fontSize': {'magnitude': 9, 'unit': 'PT'},
                'underline': True,
                'link': {'headingId': hid},
            },
            'fields': 'foregroundColor,fontSize,underline,link'
        }},
    ]
    service.documents().batchUpdate(documentId=DOC_ID, body={'requests': toc_requests}).execute()
    print(f"TOC entry inserted at si={toc_insert_si}, linked to headingId={hid}")
else:
    print(f"WARNING: could not insert TOC entry. toc_insert_si={toc_insert_si}, hid={hid}")

print("Done — APPENDIX P inserted and TOC updated.")
