# Amoxtli — Project Plan

**Created:** 2026-12-04
**Last updated:** 2026-12-04
**Status:** Active

---

## Overview

A space dedicated to sourcing, archiving, and organizing Mesoamerican books and codices (amoxtli = "book/codex" in Nahuatl). Focus is on finding open-access digitizations of primary sources, compiling them into clean PDFs, and storing them in Google Drive for research use.

---

## Checkpoint — 2026-12-04

### Work completed this session

- Researched open-access sources for the Codex Badianus (*Libellus de Medicinalibus Indorum Herbis*, 1552 Aztec herbal manuscript).
- Identified Internet Archive (`archive.org/details/codex-badiano`) as the best free source — 135 individual JPEG pages, no pre-compiled PDF available.
- Clarified copyright status: original 1552 work is public domain; Internet Archive scan is CC BY-NC-ND 4.0 (INAH license); Wellcome Collection images are CC BY 4.0 (more permissive).
- Wrote zero-dependency Python PDF builder (`build_codex_pdf.py`) that:
  - Downloads all 135 pages from Internet Archive via `urllib`
  - Parses JPEG dimensions and colorspace from raw binary (SOF marker scan)
  - Embeds JPEG bytes directly into PDF via `/DCTDecode` (no re-encoding, lossless)
  - Writes valid PDF/1.4 with correct cross-reference table
- Downloaded all 135 pages successfully (pages 35 and 123 are absent from the archive — not a local issue).
- Compiled `Codex_Badianus.pdf` — 37.8 MB, 135 pages, ~1100×1500 px resolution.
- Uploaded PDF to Google Drive folder `1fCeHRwedNlUJ0lcV60MHDVpgLumprcpt` using OAuth user credentials (service account upload failed — service accounts have no personal Drive quota).
- Deleted all local files: PDF, 135 JPEGs, build script, and `Codex_Badianus/` folder.

### Current state

- `Codex_Badianus.pdf` is live on Google Drive (ID: `15NySoiCIK0-sL6KluwkQ93mmpVthu5wo`).
- The build pipeline (`build_codex_pdf.py`) works end-to-end for any Internet Archive image-only collection.
- Local storage is clean — nothing left on device.

### Next steps

1. Identify next Mesoamerican codex to acquire (e.g., Codex Mendoza, Florentine Codex, Codex Borgia, Codex Vindobonensis).
2. Check if target codices are available on Internet Archive, Wikimedia Commons, or Wellcome Collection.
3. Reuse `build_codex_pdf.py` pipeline (adapt filenames/URLs per source).
4. Consider adding a master index sheet to the Drive folder listing all codices, their sources, and Drive IDs.

### Notes

- Service account (`ws-financial-analysis@qwen-project-492821.iam.gserviceaccount.com`) cannot upload to personal My Drive — use OAuth token (`token.json`) for Drive uploads. The token already has `drive` scope.
- Pages 35 and 123 of the Codex Badianus are missing from the Internet Archive digitization — this is a source gap, not a script error.
- The `build_codex_pdf.py` approach (pure Python, no deps) is the right solution for this Termux environment since `img2pdf`, `fpdf2`, and `Pillow` all fail to install due to missing compiled wheels for aarch64/Python 3.13.
