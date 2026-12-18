# Configure Bookkeeper Bound

Set environment variables in the launching shell. No .env loader is used. Restart the service after changes.

| Variable | Behaviour |
|---|---|
| DATA_DIR | Defaults to ~/.local/share/bookkeeper-bound. Contains desk.db. Choose an isolated, private directory. |
| PORT | 28371 by default. Keep loopback binding. |
| TIME_ZONE | America/Toronto by default. Supply an IANA name before creating records. |
| INBOX | Optional absolute path to a dedicated local folder. Never use your general downloads directory. |
| AI_PROVIDER | local by default, cloud by explicit choice, off for manual mode |
| OLLAMA_MODEL | Installed local weights, default qwen3.5:latest |
| OLLAMA_THINK | no requests think=false, yes uses the model default |
| AI_CHAT_URL and AI_MODEL | Full compatible HTTPS chat endpoint and model ID |
| AI_API_KEY and AI_ALLOW_UPLOAD | Private bearer credential and explicit yes for cloud access |
| SEND_MAIL | Only yes enables external delivery to the configured owner. |
| POSTMARK_TOKEN | Your own Postmark server token injected by a secret manager. |
| MAIL_FROM and MAIL_TO | A verified sender and a single owner recipient. |

## Intake

The inbox accepts .eml only. Supported attachments are preferred over the plain text body. Set ALLOWED_SENDER to one exact address that you control. Have a trusted delivery agent save the original, unmodified RFC 5322 bytes atomically into this directory. The verifier requires a matching single From address and aligned full-body DKIM signature and performs DNS lookups. DKIM authenticates a domain, not an individual. Restrict delivery at your mail provider as well. Do not allow arbitrary uploads to this folder. There is no hosted inbound address.

The scanner moves inputs into processed or review below the selected folder. A failed file can be inspected and resubmitted after correction. Keep each file below 6 MiB. Repeated identical inputs are suppressed. Offline form imports require no watched folder.

## Optional services

The outbox defaults to local preview. Configure a fresh non-demo database and use synthetic records to verify settings before connecting any real source. Enable external delivery only with consent. Delivery uses the Postmark HTTPS API. Links point to this computer and require unlock. Use the same computer to open them. External mail is not required. Inspect uncertain outcomes at the provider before retrying. Only enable live mail for a trusted input directory. The app polls every 30 seconds and attempts one delivery per cycle. Failed connections and rate limits back off. A stopped worker cannot deliver.

For provider setup and sample inputs see [AI.md](AI.md). Demo workspaces remain manual.

The model receives PNG or JPEG images normalized to PNG, rendered PDF pages with up to 6,000 characters of extracted text, or receipt text. Use one transaction per file. Keep photos below 28 megapixels and PDFs to 12 pages. Split long or dense scans. Review every field, especially currency, dates, subtotal, tax, discounts, shipping and payment status. A review flag can identify conflicting amounts or weak currency evidence. A missing flag does not guarantee correctness. Amounts support up to four decimal places. Check currency precision before export.

Export produces an XLSX file of approved entries. At the first scheduler check with eligible records for the previous calendar month, the app queues one workbook link. This uses the expense date. It does not resend for late approvals. For a corrected export use /expenses.xlsx?month=YYYY-MM after unlocking. ATTACH_WORKBOOK=yes attaches the monthly snapshot to the owner's email instead of relying on the link alone. Leave it off unless the recipient accepts irrevocable copies. This edition does not manage bookkeeper invitations or deliver to a list.

## Guided setup

Mail starts in local preview. No model, account, public endpoint or mail token is needed for the demo. You can enable outbound delivery, inbound signed email or both independently.

[Acceptance test](ACCEPTANCE-TEST.md) · [Postmark setup](POSTMARK-SETUP.md) · [Mail setup prompt](AI-POSTMARK-ENABLEMENT-PROMPT.md) · [Inbound email](INBOUND-EMAIL.md)
