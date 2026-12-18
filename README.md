# Bookkeeper Bound

Turn receipts into an Excel workbook you have checked.

A self-hosted, single-owner edition for people who want to run the software themselves. The app uses Python and SQLite. No hosted account, subscription or model is required for the sample workflow.

![Expense ledger with four synthetic records](website/desktop.png)

## 1.0.0-rc.4 · Resuming the original AI logic

This release resumes the preliminary logic developed for Bookkeeper Bound before the public editions. The first public releases emphasized a model-free demonstration. In a normal workspace, AI once again performs the interpretation. A vision model reads receipt photos, invoices and scanned PDFs. It separates the amount charged, tax, payments and outstanding balance. You check the evidence before exporting approved expenses to Excel.

Local inference is the default. You can select a compatible cloud model without changing the code or choose a limited manual mode. The synthetic demo remains model-free.

**[Start local AI or configure cloud inference](AI.md)** · [Cloud setup prompt](AI-CLOUD-ENABLEMENT-PROMPT.md)

## Check your installation and choose email options

Mail starts in local preview. No model, account, public endpoint or mail token is needed for the demo. You can enable outbound delivery, inbound signed email or both independently.

[Acceptance test](ACCEPTANCE-TEST.md) · [Postmark setup](POSTMARK-SETUP.md) · [Mail setup prompt](AI-POSTMARK-ENABLEMENT-PROMPT.md) · [Inbound email](INBOUND-EMAIL.md)

Your installation assistant is separate from the running app. A hosted assistant may receive what you share with it. Use synthetic records and keep real data and keys outside its workspace. Optional email delivery is a separate choice.

## Install with your AI assistant

Open this folder in your coding assistant. Give it [the setup prompt](AI-SETUP-PROMPT.md) and review its plan. Keep the generated key out of chat.

## Local installation and offline demo

Use Python 3.13, pip, an IANA time-zone database and a current browser on macOS or Linux. Python packages require internet access on first installation or a prepared wheel directory. Use a new folder outside any live service. Run these commands from the repository root in a new terminal with no integration settings.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -q
export DATA_DIR="$HOME/.local/share/bookkeeper-bound-demo"
.venv/bin/python app.py init
.venv/bin/python app.py demo
.venv/bin/python app.py serve
```

Save the generated workspace key in a password manager. Keep the terminal private. Open http://127.0.0.1:28371/ and unlock with that key. Expect four synthetic records. Stop with Ctrl+C. To resume, export the same DATA_DIR and run serve only. Use a new empty DATA_DIR for real work and omit demo. Set up the owner key yourself in a trusted terminal. An assistant must never capture that output for your real account. The app refuses external mail from demo databases. Do not reuse a commercial database.

### Verify the workflow

Open Pine & Finch, compare the original with the proposed amount and approve it. Export Excel. The workbook should now contain four expense rows plus a header. Change an amount and export again to verify the correction.

## Your first input

Upload a receipt photo or PDF, paste a transaction or import a signed message. Open the original alongside the proposed fields.

```text
Merchant: Juniper Press
Date: 2026-10-12
Currency: CAD
Total: 51.40
```

The model receives PNG or JPEG images normalized to PNG, rendered PDF pages with up to 6,000 characters of extracted text, or receipt text. Use one transaction per file. Keep photos below 28 megapixels and PDFs to 12 pages. Split long or dense scans. Review every field, especially currency, dates, subtotal, tax, discounts, shipping and payment status. A review flag can identify conflicting amounts or weak currency evidence. A missing flag does not guarantee correctness. Amounts support up to four decimal places. Check currency precision before export.

Export produces an XLSX file of approved entries. At the first scheduler check with eligible records for the previous calendar month, the app queues one workbook link. This uses the expense date. It does not resend for late approvals. For a corrected export use /expenses.xlsx?month=YYYY-MM after unlocking. ATTACH_WORKBOOK=yes attaches the monthly snapshot to the owner's email instead of relying on the link alone. Leave it off unless the recipient accepts irrevocable copies. This edition does not manage bookkeeper invitations or deliver to a list.

## Operating costs and limits

Use your own machine and storage. Optional costs include cloud inference, hosting, backups, mail routing, Postmark messages and model hardware or electricity. The local preview sends nothing. The app runs only while the process and computer are awake. It has no public network hardening or multi-user administration. Keep separate users in isolated operating-system accounts and separate workspaces.

## Operator guide

- [Install and Docker](INSTALL.md) · [Configuration](CONFIGURATION.md) · [Architecture](ARCHITECTURE.md)
- [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Known limits](LIMITATIONS.md)
- [Backup and recovery](BACKUP-RESTORE.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Support](SUPPORT.md)
- [Customize with an agent](AI-CUSTOMIZATION-PROMPT.md) · [Upgrade with an agent](AI-UPGRADE-PROMPT.md)
- [Contributing](CONTRIBUTING.md) · [Change log](CHANGELOG.md) · [Notices](NOTICE.md)

Original software is provided under [Apache 2.0](LICENSE). Third-party components retain their own terms. The project name identifies the original distribution. Use your own branding for forks.
