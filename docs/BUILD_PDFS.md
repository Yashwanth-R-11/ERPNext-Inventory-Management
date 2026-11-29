# Rebuild personalized PDFs
1. Fill data/team.csv with actual names, SRNs and officer roles.
2. Capture real ERPNext images listed in DEMO_AND_EVIDENCE.md as PNGs in screenshots.
3. Install Python 3 if necessary. From the project folder run:
   `python -m pip install -r requirements-docs.txt`
   `python scripts/build_pdfs.py`
4. PDFs use the final three characters of each SRN in their filenames. Inspect both PDFs. A missing screenshot remains a clearly labelled blank slot; it is never replaced by an invented screenshot.
5. Copy report content into the faculty template when provided. Use one screenshot per page, light theme, caption and explanation. Remove obsolete PENDING PDFs before uploading final deliverables.
6. Rebuilding is documentation generation only and does not change ERPNext.
