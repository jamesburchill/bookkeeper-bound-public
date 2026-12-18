"""Receipt intake, review, Excel export and monthly delivery."""

import io, json, re, os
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
]


def valid(data):
    try:
        date.fromisoformat(data["date"])
        return bool(
            re.fullmatch(r"\d{4}-\d\d-\d\d", data["date"])
            and data["merchant"]
            and re.fullmatch(r"[A-Z]{3}", data["currency"])
            and all(
                re.fullmatch(r"-?\d{1,12}(?:\.\d{1,2})?", data[k])
                for k in ["total", "tax"]
                if data[k] or k == "total"
            )
        )
    except (ValueError, TypeError):
        return False


def extract(text, image):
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
    ai = suggest(
        "Transcribe the supplier, receipt date, printed currency code, final total and sales tax into JSON keys merchant, date, currency, total, tax, category, reference. ISO dates and decimal strings. Leave missing facts blank. A dollar sign alone does not identify a currency.",
        text,
        image,
    )
    for k in FIELDS:
        if not out[k] and isinstance(ai.get(k), (str, int, float)):
            out[k] = str(ai[k])[:160]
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
            text = "\n".join(page.extract_text() or "" for page in reader.pages[:10])[
                :40000
            ]
        except Exception:
            raise ValueError("Unreadable PDF. Use a plain text export.") from None
    image = b if ext in ("jpg", "png", "jpeg") else None
    data = extract(text, image)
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
    s.append([x.title() for x in FIELDS])
    for r in c.execute(
        "select extra from items where state='Approved' and due like ? order by due",
        (month + "%",),
    ):
        data = json.loads(r[0])
        vals = []
        for k in FIELDS:
            v = data[k]
            if k in ("total", "tax") and v:
                v = Decimal(v)
            elif v.startswith(("=", "+", "-", "@")):
                v = "'" + v
            vals.append(v)
        s.append(vals)
    s.freeze_panes = "A2"
    s.auto_filter.ref = s.dimensions
    for col in "ABCDEFGH":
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
