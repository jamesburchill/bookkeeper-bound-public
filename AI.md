# Bookkeeper Bound inference guide

## 1.0.0-rc.4 · Resuming the original AI logic

This release resumes the preliminary logic developed for Bookkeeper Bound before the public editions. The first public releases emphasized a model-free demonstration. In a normal workspace, AI once again performs the interpretation. A vision model reads receipt photos, invoices and scanned PDFs. It separates the amount charged, tax, payments and outstanding balance. You check the evidence before exporting approved expenses to Excel.

Local inference is the default. You can select a compatible cloud model without changing the code or choose a limited manual mode. The synthetic demo remains model-free.

## First local run

Use the [native installation](INSTALL.md) and complete the offline demo separately. Install [Ollama](https://ollama.com/) on the same computer and start it. Select local weights that fit your machine and licence requirements. The example model supports structured JSON and vision. Downloading weights needs internet access and disk space.

```sh
ollama pull qwen3.5:latest
ollama list
```

In a clean terminal, from the project root with dependencies installed, choose an unused directory. Keep the workspace key private.

```sh
export DATA_DIR="$HOME/.local/share/bookkeeper-bound-ai"
export AI_PROVIDER=local
export OLLAMA_MODEL=qwen3.5:latest
.venv/bin/python app.py init
.venv/bin/python app.py serve
```

Open the printed loopback address. Unlock and look for “AI · local”. To restart, repeat the exports and serve command only. The model runs when you import material. The app uses Ollama on 127.0.0.1:11434. Verify the daemon uses local weights and disable remote inference in the daemon if required. The application rejects model names containing cloud. OLLAMA_THINK defaults to no, which requests think=false. Set OLLAMA_THINK=yes to omit the override for models that need their own default.

The model receives PNG or JPEG images normalized to PNG, rendered PDF pages with up to 6,000 characters of extracted text, or receipt text. Use one transaction per file. Keep photos below 28 megapixels and PDFs to 12 pages. Split long or dense scans. Review every field, especially currency, dates, subtotal, tax, discounts, shipping and payment status. A review flag can identify conflicting amounts or weak currency evidence. A missing flag does not guarantee correctness. Amounts support up to four decimal places. Check currency precision before export.

## Check with synthetic data

Photograph a synthetic receipt showing Paper Store, 2031-03-08, reference PS-4, subtotal CAD 40.00, HST 5.20 and total paid CAD 45.20. Repeat with a scan-only PDF. Check the extracted figures and reference, then verify that Excel excludes unapproved entries. Try a second receipt with just a dollar sign and no local clues. Expect a currency review.

## Choose a cloud provider

For an AI request the serialized text limit is 32,000 characters. Actual context limits depend on the model. Use a trusted HTTPS endpoint implementing [Chat Completions](https://platform.openai.com/docs/api-reference/chat/create), bearer authentication and strict JSON Schema responses. Image and PDF analysis also requires support for inline PNG image_url data. Providers with a different API need a compatible gateway. Check retention, jurisdiction, authorization and cost before enabling uploads. The provider can receive receipt text, rendered document pages and images, which can contain financial and identifying information. The service can process watched files automatically. Disconnect INBOX during trials.

Stop the app, use a separate non-demo workspace, and inject AI_API_KEY into the process environment with your secret manager. Never paste a credential into a prompt, tracked file or command history. Replace the placeholders before starting.

```sh
unset INBOX SEND_MAIL
export AI_PROVIDER=cloud
export AI_CHAT_URL='https://provider.example/v1/chat/completions'
export AI_MODEL='your-compatible-model'
export AI_ALLOW_UPLOAD=yes
.venv/bin/python app.py serve
```

Confirm “AI · cloud” and repeat the synthetic check. A cloud account can incur charges. The endpoint is supplied by you. Redirects are disabled. The app never falls back to another provider. An invalid or incomplete response can stop an import. Check the review folder before retrying. A provider may silently truncate input. Split large sources and check every result.

## Switch back or work manually

Stop the service. Remove any persistent cloud injection and restart in the same workspace after running

```sh
unset AI_API_KEY AI_CHAT_URL AI_MODEL AI_ALLOW_UPLOAD
export AI_PROVIDER=local
```

Set AI_PROVIDER=off for manual mode. The supplied Compose demo sets off because its loopback belongs to the container. Use the native path for inference. A database initialized with demo stays in manual mode and refuses cloud operation. Create a separate workspace for AI. Switching providers affects future imports. It does not reprocess existing records or erase provider copies.

Manual mode recognizes labelled text and text PDFs. It cannot interpret photos or image-only PDFs. You can fill the fields yourself. Older rows retain their original fields and new spreadsheet columns may be blank.
