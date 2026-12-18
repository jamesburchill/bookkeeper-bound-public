# Limits

The model receives PNG or JPEG images normalized to PNG, rendered PDF pages with up to 6,000 characters of extracted text, or receipt text. Use one transaction per file. Keep photos below 28 megapixels and PDFs to 12 pages. Split long or dense scans. Review every field, especially currency, dates, subtotal, tax, discounts, shipping and payment status. A review flag can identify conflicting amounts or weak currency evidence. A missing flag does not guarantee correctness. Amounts support up to four decimal places. Check currency precision before export.

Export produces an XLSX file of approved entries. At the first scheduler check with eligible records for the previous calendar month, the app queues one workbook link. This uses the expense date. It does not resend for late approvals. For a corrected export use /expenses.xlsx?month=YYYY-MM after unlocking. ATTACH_WORKBOOK=yes attaches the monthly snapshot to the owner's email instead of relying on the link alone. Leave it off unless the recipient accepts irrevocable copies. This edition does not manage bookkeeper invitations or deliver to a list.

One operator per instance. The dashboard shows the latest 500 entries and 25 outbox items. This is a local tool without high availability, a managed mailbox, automatic migrations or guaranteed delivery. Large batches, hostile inputs and public internet deployment are outside the tested scope.

Manual mode recognizes labelled text and text PDFs. It cannot interpret photos or image-only PDFs. You can fill the fields yourself. Older rows retain their original fields and new spreadsheet columns may be blank. Model results can vary or contain confident mistakes. Validate important details with the source. For context and provider limits see [AI.md](AI.md).
