# Configure Bookkeeper Bound

Set environment variables in the launching shell. No .env loader is used. Restart the service after changes.

| Variable | Behaviour |
|---|---|
| DATA_DIR | Defaults to ~/.local/share/bookkeeper-bound. Contains desk.db. Choose an isolated, private directory. |
| PORT | 28371 by default. Keep loopback binding. |
| TIME_ZONE | America/Toronto by default. Supply an IANA name before creating records. |
| INBOX | Optional absolute path to a dedicated local folder. Never use your general downloads directory. |
| OLLAMA_MODEL | Optional installed model name. Requests go to loopback port 11434. Leave unset for deterministic processing. |
| SEND_MAIL | Only yes enables external delivery to the configured owner. |
| POSTMARK_TOKEN | Your own Postmark server token injected by a secret manager. |
| MAIL_FROM and MAIL_TO | A verified sender and a single owner recipient. |

## Intake

The inbox accepts .eml only. Supported attachments are preferred over the plain text body. Set ALLOWED_SENDER to one exact address that you control. Have a trusted delivery agent save the original, unmodified RFC 5322 bytes atomically into this directory. The verifier requires a matching single From address and aligned full-body DKIM signature and performs DNS lookups. DKIM authenticates a domain, not an individual. Restrict delivery at your mail provider as well. Do not allow arbitrary uploads to this folder. There is no hosted inbound address.

The scanner moves inputs into processed or review below the selected folder. A failed file can be inspected and resubmitted after correction. Keep each file below 6 MiB. Repeated identical inputs are suppressed. Offline form imports require no watched folder.

## Optional services

The outbox defaults to local preview. Configure a fresh non-demo database and use synthetic records to verify settings before connecting any real source. Enable external delivery only with consent. Delivery uses the Postmark HTTPS API. Links point to this computer and require unlock. Use the same computer to open them. External mail is not required. Inspect uncertain outcomes at the provider before retrying. Only enable live mail for a trusted input directory. Use a local model that accepts the Ollama think=false setting. The app polls every 30 seconds and attempts one delivery per cycle. Failed connections and rate limits back off. A stopped worker cannot deliver.

Ollama is optional. Use locally installed weights whose licence and data handling you have checked. Use a local-only model. Confirm provider settings before passing documents to it. Model failures can block imports. Unset the variable to return to manual processing.

Import labelled text, a text PDF, a PNG or JPEG, or signed mail with up to twelve supported attachments. Plain text and the first ten PDF pages are read locally. Scanned PDFs need an external text conversion or a separate image upload. Use a vision-capable local model with images, or enter fields by hand. No amount is automatically approved. Supply ISO dates and explicit three-letter currency codes. The ledger keeps currencies separate without conversion. Review tax, decimal precision and all extracted values. Edit any approved row to correct it.

Export produces an XLSX file of approved entries. At the first scheduler check with eligible records for the previous calendar month, the app queues one workbook link. This uses the expense date. It does not resend for late approvals. For a corrected export use /expenses.xlsx?month=YYYY-MM after unlocking. ATTACH_WORKBOOK=yes attaches the monthly snapshot to the owner's email instead of relying on the link alone. Leave it off unless the recipient accepts irrevocable copies. This edition does not manage bookkeeper invitations or deliver to a list.

## Guided setup

Mail starts in local preview. No model, account, public endpoint or mail token is needed for the demo. You can enable outbound delivery, inbound signed email or both independently.

[Acceptance test](ACCEPTANCE-TEST.md) · [Postmark setup](POSTMARK-SETUP.md) · [Mail setup prompt](AI-POSTMARK-ENABLEMENT-PROMPT.md) · [Inbound email](INBOUND-EMAIL.md)
