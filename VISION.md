# Purpose

Turn receipts into an Excel workbook you have checked. The operator should be able to inspect, change and recover the workflow without depending on a hosted product account.

## 1.0.0-rc.4 · Resuming the original AI logic

This release resumes the preliminary logic developed for Bookkeeper Bound before the public editions. The first public releases emphasized a model-free demonstration. In a normal workspace, AI once again performs the interpretation. A vision model reads receipt photos, invoices and scanned PDFs. It separates the amount charged, tax, payments and outstanding balance. You check the evidence before exporting approved expenses to Excel.

Local inference is the default. You can select a compatible cloud model without changing the code or choose a limited manual mode. The synthetic demo remains model-free.
