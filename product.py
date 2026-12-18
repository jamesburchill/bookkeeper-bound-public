"""Receipt intake, review, Excel export and monthly delivery."""

import io, json, re, os
from intelligence import TEXT, FLAG, choices, obj, mode
from threading import Lock
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from flask import request, send_file
from openpyxl import Workbook
from workspace import ZONE, URL, check, db, now, queue, record, ref, suggest

WATCH = {".eml"}
FIELDS = [
    "merchant",
    "date",
    "currency",
    "total",
    "tax",
    "category",
    "reference",
    "notes",
    "subtotal",
    "document_type",
    "payment_status",
    "due_date",
    "purchase_order",
    "tax_breakdown",
    "discount",
    "shipping",
    "amount_paid",
    "balance_due",
    "currency_basis",
    "currency_evidence",
    "evidence",
]


MONEY = (
    "total",
    "tax",
    "subtotal",
    "discount",
    "shipping",
    "amount_paid",
    "balance_due",
)
PDF_LOCK = Lock()
SCHEMA = obj(
    **{
        k: TEXT
        for k in FIELDS
        if k
        not in {
            "category",
            "notes",
            "currency_basis",
            "document_type",
            "payment_status",
        }
    },
    document_type=choices("invoice", "receipt", "credit_note", "other"),
    payment_status=choices("paid", "unpaid", "unknown"),
    currency_basis=choices("explicit", "inferred", "ambiguous", "unidentified"),
    needs_review=FLAG,
)
TASK = """Read the whole document visually and extract one transaction. Merchant is the vendor.
Transcribe document-level amounts as decimal strings such as 7.91 without symbols.
Distinguish total from subtotal, tax, payments and outstanding balance. Capture tax labels, rates
and amounts in tax_breakdown. Keep the purchase order separate from the receipt or invoice reference.
Record the issue date and due date separately in ISO format. Never assume an invoice is paid.
Include an exact short quote for the total in evidence. Use the transaction currency, ignoring conversions.
Quote the printed currency clues in currency_evidence. An explicit ISO code or unique symbol is strongest.
Infer only from a local merchant address AND matching local tax evidence. A dollar sign by itself is
ambiguous: leave currency empty. Flag multiple documents, conflicts and unreadable values for review."""


def png(image):
    buf = io.BytesIO()
    image.thumbnail((1800, 1800))
    image.convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


def pictures(data, ext):
    try:
        if ext == "pdf":
            import pypdfium2 as pdf

            with PDF_LOCK, pdf.PdfDocument(data) as doc:
                check(1 <= len(doc) <= 12, "Limit PDFs to twelve pages.")
                pages = []
                for n in range(len(doc)):
                    page = doc[n]
                    bitmap = page.render(scale=min(2, 1500 / max(page.get_size())))
                    pages.append(png(bitmap.to_pil()))
                    bitmap.close()
                    page.close()
                return pages
        from PIL import Image, ImageOps

        with Image.open(io.BytesIO(data), formats=("PNG", "JPEG")) as photo:
            check(photo.width * photo.height <= 28000000, "Resize the photo.")
            return [png(ImageOps.exif_transpose(photo))]
    except Exception:
        raise ValueError(
            "Could not render document. Use 1–12 PDF pages or a PNG/JPEG up to 28 MP."
        ) from None


def valid(data):
    try:
        date.fromisoformat(data["date"])
        return bool(
            re.fullmatch(r"\d{4}-\d\d-\d\d", data["date"])
            and data["merchant"]
            and re.fullmatch(r"[A-Z]{3}", data["currency"])
            and all(
                re.fullmatch(r"-?\d{1,12}(?:\.\d{1,4})?", data[k])
                for k in MONEY
                if data.get(k) or k == "total"
            )
        )
    except (ValueError, TypeError):
        return False


def extract(text, image):
    if mode() != "off":
        ai = suggest(TASK, text, image or [], schema=SCHEMA)
        out = {k: ai.get(k, "").strip()[:240] for k in FIELDS}
        out["currency"] = out["currency"].upper()
        clues = out["currency_evidence"] or out["evidence"]
        basis = out["currency_basis"]
        if (
            basis in {"ambiguous", "unidentified"}
            or (
                basis == "inferred"
                and (len(clues.strip()) < 8 or not re.search(r"[A-Za-z]", clues))
            )
            or (
                basis == "explicit"
                and "$" in clues
                and not re.search(r"[A-Za-z]{1,3}\s*\$|\b[A-Z]{3}\b", clues)
            )
        ):
            out["currency"] = ""
        if (
            image is None
            and "$" in text
            and out["currency"]
            and out["currency"] not in text.upper()
            and basis == "explicit"
            and not re.search(r"(?:US|CA|C|AU|NZ)\$", text)
        ):
            out["currency"] = ""
        flags = []
        for k in MONEY:
            amount = out[k].replace(",", "")
            if amount and not re.fullmatch(r"-?\d{1,12}(?:\.\d{1,4})?", amount):
                flags.append("Check " + k)
                amount = ""
            out[k] = amount
        dates = re.findall(r"\b\d{4}-\d\d-\d\d\b", text)
        if dates and out["date"] not in dates:
            out["date"] = dates[0] if len(dates) == 1 else ""
            flags.append("Check printed date")
        if not out["currency"]:
            flags.append("Confirm currency")
            if "$" in clues:
                out["currency_basis"] = "ambiguous"
        if ai.get("needs_review"):
            flags.append("Check against source")
        if all(out[k] for k in ("subtotal", "tax", "total")) and not (
            out["discount"] or out["shipping"]
        ):
            if Decimal(out["subtotal"]) + Decimal(out["tax"]) != Decimal(out["total"]):
                flags.append("Subtotal and tax differ from total")
        out["notes"] = " · ".join(flags)
        return out
    out = {}
    for k in FIELDS:
        m = re.search(r"(?im)^" + k + r"[ \t]*[:=][ \t]*(.+)$", text)
        out[k] = m[1].strip()[:160] if m else ""
    for k, pattern in [
        (
            "total",
            r"(?im)^(?:grand )?total\s*[: ]*\s*(?:[A-Z]{3})?\s*\$?(-?[\d,]+\.\d{2})\b",
        ),
        ("date", r"\b(\d{4}-\d\d-\d\d)\b"),
        ("currency", r"\b(CAD|USD|EUR|GBP|AUD|NZD|JPY)\b"),
    ]:
        m = re.search(pattern, text)
        if m and (not out[k] or k == "total"):
            out[k] = m[1].replace(",", "")
    out["currency"] = out["currency"].upper()
    return out


def add(c, b, name):
    ext = Path(name).suffix.lower()[1:]
    check(
        ext in ("txt", "pdf", "png", "jpeg", "jpg"),
        "Choose a text, PDF, PNG or JPEG receipt.",
    )
    text = ""
    if ext == "txt":
        check(len(b) < 100000, "Limit plain text to 100 KB.")
        text = b.decode()
    if ext == "pdf":
        from pypdf import PdfReader

        try:
            reader = PdfReader(io.BytesIO(b))
            text = "\n".join(page.extract_text() or "" for page in reader.pages[:12])[
                :40000
            ]
        except Exception:
            raise ValueError("Unreadable PDF. Use a plain text export.") from None
    image = pictures(b, ext) if ext != "txt" and mode() != "off" else None
    data = extract(text[:6000] if image else text, image)
    c.execute(
        "insert into items values(?,?,?,?,?,?,?,?)",
        (
            ref(),
            data["merchant"] or "Unidentified receipt",
            "Review",
            data["date"],
            text[:40000],
            b,
            ext,
            json.dumps(data),
        ),
    )


def demo(c):
    for i, (m, t, g) in enumerate(
        [
            ("Pine & Finch", "38.42", "Office"),
            ("Harbour Rail", "124.60", "Travel"),
            ("Studio Paper", "56.19", "Supplies"),
            ("Juniper Press", "211.00", "Printing"),
        ]
    ):
        add(
            c,
            f"Merchant: {m}\nDate: {now().astimezone(ZONE).date() - timedelta(days=i)}\nTotal: {t}\nCurrency: CAD\nCategory: {g}".encode(),
            "note.txt",
        )
        if i:
            c.execute("update items set state='Approved' where title=?", (m,))


def metrics(rows):
    return [
        ("Documents", len(rows)),
        ("For review", sum(r["state"] == "Review" for r in rows)),
        ("Approved", sum(r["state"] == "Approved" for r in rows)),
    ]


def action(c, op, f):
    check(op == "approve", "Unknown action.")
    data = {k: f.get(k, "").strip()[:160] for k in FIELDS}
    data["currency"] = data["currency"].upper()
    check(
        valid(data),
        "Check merchant, ISO date, three-letter currency and decimal amounts.",
    )
    record(c, f["id"])
    c.execute(
        "update items set title=?,state='Approved',due=?,extra=? where id=?",
        (data["merchant"], data["date"], json.dumps(data), f["id"]),
    )
    return "Saved for export."


def export(c, month):
    w = Workbook()
    s = w.active
    s.title = "Expenses"
    s.append([x.replace("_", " ").title() for x in FIELDS])
    for r in c.execute(
        "select extra from items where state='Approved' and due like ? order by due",
        (month + "%",),
    ):
        data = json.loads(r[0])
        vals = []
        for k in FIELDS:
            v = data.get(k, "")
            if k in MONEY and v:
                v = Decimal(v)
            elif v.startswith(("=", "+", "-", "@")):
                v = "'" + v
            vals.append(v)
        s.append(vals)
    s.freeze_panes = "A2"
    s.auto_filter.ref = s.dimensions
    for col in "ABCDEFGHIJKLMNOPQRSTU":
        s.column_dimensions[col].width = 23
    buf = io.BytesIO()
    w.save(buf)
    return buf.getvalue()


def routes(app):
    @app.get("/expenses.xlsx")
    def sheet():
        month = request.args.get("month", "")
        if month and not re.fullmatch(r"\d{4}-\d\d", month):
            return "Invalid month", 400
        with db() as c:
            return send_file(
                io.BytesIO(export(c, month)),
                download_name="expenses.xlsx",
                as_attachment=True,
            )


def tick(c):
    today = now().astimezone(ZONE).date()
    month = (today.replace(day=1) - timedelta(days=1)).isoformat()[:7]
    if c.execute("select 1 from mail where id=?", ("month-" + month,)).fetchone():
        return
    if c.execute(
        "select 1 from items where state='Approved' and due like ?", (month + "%",)
    ).fetchone():
        attach = os.getenv("ATTACH_WORKBOOK") == "yes"
        queue(
            c,
            "month-" + month,
            "Expenses for " + month,
            "From the computer running your workspace, sign in and download your workbook at "
            + URL
            + "/expenses.xlsx?month="
            + month,
            export(c, month) if attach else None,
            "expenses.xlsx" if attach else None,
        )
