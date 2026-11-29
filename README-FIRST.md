# Nova Electronics Hub - ERPNext EBS mini project
Course UE24CS343AB8 | Aug-Dec 2026 | Real ERPNext, local classroom demo

## What this is
A packaged ERPNext Docker deployment, realistic dataset, optional standard-document loader, no-code workflow guide, acceptance checks, database diagram, Part A report draft and six-page Part B brochure. This is not a reimplementation of ERPNext. ERPNext itself is downloaded as container images on first start; the ZIP is not an offline ERPNext installer.

**Status:** code/data/static checks completed; ERPNext containers could not be run in the preparation environment. Part A deliberately labels missing real screenshots. It is not submission-ready until you perform the laptop checks below. Team details and the faculty's report template were not supplied.

## Windows first run
1. Install Docker Desktop from https://docs.docker.com/desktop/setup/install/windows-install/ and use its WSL 2 / Linux-container backend. Restart if requested. Open Docker Desktop and wait until its engine is running.
2. Suggested laptop budget (not a vendor minimum): 16 GB RAM, 4 CPU cores and 20 GB free disk. Give Docker about 6 GB RAM if your configuration exposes resource controls. Internet is needed for the first multi-GB image download. An 8 GB laptop may struggle.
3. Extract the ENTIRE ZIP to a simple folder, for example `C:\EBS\ERPNext_EBS_Project`. Do not launch from inside the ZIP. Avoid a OneDrive-synced folder.
4. Double-click `START.cmd`. Wait for image downloads and site creation. If blocked, read `docs/TROUBLESHOOTING.md`.
5. Open http://localhost:8080 . Username `Administrator`, password `admin`.
6. Finish the first-run setup wizard. Enter your own email/name, language English, country India, currency INR, company **Nova Electronics Hub**, abbreviation **NEH**. Set fiscal year to include November 2026 (1 April 2026 - 31 March 2027 if asked). Skip optional/sample data and pick the standard chart of accounts. Do not choose a pre-existing different company.
7. Edit `data/team.csv` in Notepad: replace REPLACE_WITH_SRN with your SRN. Add all other members on separate rows (maximum four). Format: name,srn,role. Quote a value if it contains a comma. The loader stops until real SRNs are entered.
8. The assignment asks for workflows without programming. The fully manual route is `docs/MANUAL_WORKFLOWS.md`. For faster preparation of the dedicated demo, double-click `LOAD-DEMO.cmd`: it uses standard ERPNext documents, custom fields and mapping methods, with no custom business application. Disclose this automation if used; use the manual route if your faculty disallows scripted preparation.
9. Double-click `VERIFY-DEMO.cmd`. Check `outputs/verification.json`: `passed` must be true. This is verification of YOUR running instance, not a claim already made by this package.
10. In ERPNext use search to open Dashboard, then **EBS Executive Overview**. Open Sales Register, Purchase Register and Stock Balance for your company and 1-10 November 2026. Refresh dashboard charts if needed.
11. Follow `docs/DEMO_AND_EVIDENCE.md`, save real screenshots in `screenshots`, and rebuild the report using `docs/BUILD_PDFS.md`. Add faculty cover/template requirements before submission.
12. Run `BACKUP.cmd` before your presentation. Use `STOP.cmd` to stop without deleting data; use START again to resume.

## What is seeded
- Company, 10 customers, 5 suppliers, 10 stock items, 2 warehouses, 4 item groups, 5 brands, customer/supplier groups; standard accounts and UOM.
- 10 Purchase Orders, 10 Purchase Receipts, 10 Purchase Invoices and 10 supplier payments.
- 10 Sales Orders, 10 Delivery Notes, 10 Sales Invoices and 10 customer payments.
- Two customer payments are intentionally 50%, illustrating outstanding receivables. The other eight sales cycles are fully settled. All ten purchase cycles are fully settled.
- One INR 500,000 capital contribution; four live number cards and two bar charts.
- Every configured core master and transaction has an EBS Team field. Transaction reference EBS-01-PO etc. supports repeat-safe loading.

## Demo assumptions
Fictional businesses; INR; one operating warehouse; perpetual stock accounting from ERPNext defaults; no tax/GST configuration; cash settlement for instructional simplicity; no serial/batch tracking. This is not an Indian statutory accounting implementation. No live payments, email or external integrations are configured. Amounts in the report are expected dataset results until verified.

The compose file is adapted from the official frappe/frappe_docker `pwd.yml`, retrieved 17 November 2026 (India time), pinned to ERPNext image v16.55.0. Browser access binds only to 127.0.0.1:8080. Demo credentials must not be used on a public server. Data persists in Docker volumes; never run `docker compose down -v` unless you intentionally want to erase the entire demo.

## Other operating systems
With Docker Engine/Desktop and Compose v2 installed: `bash run.sh start`, complete browser setup and team CSV, then `bash run.sh load` and `bash run.sh verify`. This bundle targets x86-64 laptops. ARM/Mac users should consult https://github.com/frappe/frappe_docker/blob/main/docs/01-getting-started/03-arm64.md before running the image.

## Submission files
- `docs/EBS24CS-P01_PENDING_ERPNext.pdf`: report draft with honest screenshot slots.
- `docs/EBS24CS-P02_PENDING_AsterFlow.pdf`: six-page fictional brochure; student officers update from team.csv when rebuilt.
- Names contain PENDING until you enter SRNs and rebuild. Faculty's exact report template still needs to be applied.
- `docs/SCHEMA.png`, `docs/schema.dot`, `docs/schema.sql`: conceptual relationship diagram, editable source and explanatory SQL model.
- No actual screenshots, completed installation results or faculty approval have been fabricated.
