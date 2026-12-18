# Bookkeeper Bound architecture

The command line initializes a private SQLite file. Waitress serves a Flask UI on loopback. A session cookie and per-session form token guard edits. The web form and optional directory scanner feed the same intake function. SHA-256 digests suppress identical imports. Product-specific processing writes source bytes and structured fields transactionally. A background thread updates the heartbeat, evaluates time-based work and drains the outbox. Delivery is independent of the database transaction. Ambiguous provider outcomes require operator review.

The model receives PNG or JPEG images normalized to PNG, rendered PDF pages with up to 6,000 characters of extracted text, or receipt text. Use one transaction per file. Keep photos below 28 megapixels and PDFs to 12 pages. Split long or dense scans. Review every field, especially currency, dates, subtotal, tax, discounts, shipping and payment status. A review flag can identify conflicting amounts or weak currency evidence. A missing flag does not guarantee correctness. Amounts support up to four decimal places. Check currency precision before export.

Export produces an XLSX file of approved entries. At the first scheduler check with eligible records for the previous calendar month, the app queues one workbook link. This uses the expense date. It does not resend for late approvals. For a corrected export use /expenses.xlsx?month=YYYY-MM after unlocking. ATTACH_WORKBOOK=yes attaches the monthly snapshot to the owner's email instead of relying on the link alone. Leave it off unless the recipient accepts irrevocable copies. This edition does not manage bookkeeper invitations or deliver to a list.

The optional postmark_inbound.py listener on loopback port 28471 authenticates Postmark, checks the envelope recipient and signed To and From, then atomically hands raw mail to the private scanner directory. The existing scanner repeats signature validation and suppresses duplicate imports. The receiver runs separately from the UI.

## Interpretation

A vision model reads receipt photos, invoices and scanned PDFs. It separates the amount charged, tax, payments and outstanding balance. You check the evidence before exporting approved expenses to Excel. The provider adapter in intelligence.py validates structured response shapes. Local requests use Ollama and cloud requests require explicit consent. The database layout is unchanged. AI metadata lives in each record’s extra JSON. Review [provider boundaries](AI.md) before changing hosts.
