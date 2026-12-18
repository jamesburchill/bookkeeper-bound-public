# Bookkeeper Bound · Optional cloud AI

Use this only if you want to modify your own copy. Opening this guide changes nothing. The standard app works without a model. You can also [use local Ollama](CONFIGURATION.md) without making these changes.

Copy the following instructions into your coding assistant in a clean source checkout. Keep production data, mail, backups and credentials outside the assistant’s reach.

---

## Prompt for my coding assistant

Help me add an optional cloud AI provider to my copy of Bookkeeper Bound. Read AGENTS.md, README.md, CONFIGURATION.md, SECURITY.md, PRIVACY.md and the relevant code. Start with a read-only assessment. Use synthetic examples throughout.

Ask which provider, model and processing region I intend to use. Check its current official documentation for authentication, cost, retention, training use, deletion controls and supported inputs. Identify uncertainties and any third-party data I may lack permission to share. Show a realistic redacted request, its destination, expected monthly cost at my volume and a local alternative. Wait for my approval before editing.

## Receipt boundaries

Trace `product.extract` and the `workspace.suggest` call. A receipt can include names, tax numbers, payment details, addresses and purchases. Extract PDF text locally. Offer a redacted preview containing only the lines needed for the requested fields. Exclude the original PDF, images, filenames, email envelopes, account details, notes and prior records. Treat full-image submission as a separate, disabled permission requiring its own preview and consent. Encoding an image is not redaction.

Return only field suggestions supported by the receipt. Never overwrite confirmed values, guess a currency from a dollar sign, auto-approve an expense or change who receives a workbook. Keep mail verification, totals, tax checks, approval and export local.

## Acceptance example

Use a synthetic receipt for Pine Studio with CAD 42.50 and a fake payment identifier. Prove the identifier is absent from the outbound payload, the record stays in Review and the workbook excludes it until approval. Test an ambiguous dollar amount, a contradictory response, a PDF, an image with upload disabled, duplicate intake and a provider outage.

## Implementation and consent

1. Work on a separate local branch. Preserve my existing data, local model selection and no-model workflow. Keep fresh installations, examples and Docker defaults free of cloud inference. Installing a library or setting a key must never activate cloud processing.
2. Require a deliberate cloud selection and explicit consent before any outbound request. Start with a per-record preview and confirmation. Keep automatic inbox and folder processing local. Never switch providers or fall back to cloud automatically.
3. Use an approved HTTPS endpoint and a narrowly scoped credential from a local secret store. Do not request credentials in chat. Exclude keys, raw inputs and provider replies from logs, source control, error reports and backups. Treat content and model responses as untrusted data. Validate the response schema locally.
4. Bound request size, time, retries and spend. Show failures without silently uploading again. On failure preserve the local workflow and offer manual review. Keep the integration independent of external email delivery.
5. Run the existing suite and new tests with a fake provider. Prove zero cloud requests in default, local, disabled, cancelled and failed-local-model cases. Show the exact synthetic request captured by the fake. Ask separately before any live request, billable test, real-data transfer or deployment.
6. Document how to turn cloud processing off, clear pending requests, revoke the credential, restore the previous version and verify local operation with network calls blocked or mocked. Explain what the provider might retain after disabling it. Leave cloud mode off at handoff.
