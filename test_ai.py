"""Synthetic, offline checks for the local and hosted inference contracts."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import workspace as w
import intelligence as ai
import product as p


class Provider(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {}, clear=True))
        self.post = self.enterContext(patch("httpx.post"))
        self.schema = ai.obj(value=ai.TEXT)

    def test_local_default_no_credentials(self):
        os.environ["AI_API_KEY"] = "fake"
        self.post.return_value.json.return_value = {
            "message": {"content": '{"value":"ok"}'}
        }
        self.assertEqual(
            ai.suggest("prompt", "document", schema=self.schema), {"value": "ok"}
        )
        self.assertEqual(self.post.call_args.args[0], "http://127.0.0.1:11434/api/chat")
        self.assertFalse(self.post.call_args.kwargs["headers"])

    def test_no_silent_fallback(self):
        self.post.return_value.json.return_value = {
            "message": {"content": '{"value":3}'}
        }
        with self.assertRaises(ValueError):
            ai.suggest("test", "document", schema=self.schema)
        self.post.assert_called_once()

    def test_two_cloud_choices(self):
        os.environ.update(
            AI_PROVIDER="cloud",
            AI_API_KEY="fake",
            AI_MODEL="vision",
            AI_CHAT_URL="https://test.invalid/v1/chat/completions",
        )
        with self.assertRaises(ValueError):
            ai.suggest("test", "text", schema=self.schema)
        os.environ.update(AI_ALLOW_UPLOAD="yes", AI_CHAT_URL="http://test.invalid/")
        with self.assertRaises(ValueError):
            ai.suggest("test", "text", schema=self.schema)
        self.post.assert_not_called()
        for model in ("model-one", "model-two"):
            url = f"https://{model}.invalid/v1/chat/completions"
            os.environ.update(AI_CHAT_URL=url, AI_MODEL=model)
            self.post.return_value.json.return_value = {
                "choices": [
                    {"finish_reason": "stop", "message": {"content": '{"value":"yes"}'}}
                ]
            }
            self.assertEqual(
                ai.suggest("prompt", "text", [b"png"], schema=self.schema)["value"],
                "yes",
            )
            self.assertEqual(self.post.call_args.args[0], url)
            args = self.post.call_args.kwargs
            self.assertEqual(args["json"]["model"], model)
            self.assertFalse(args["follow_redirects"])
            self.assertIn("image_url", args["json"]["messages"][1]["content"][1])
            self.assertEqual(
                args["json"]["response_format"]["json_schema"]["schema"], self.schema
            )

    def test_cloud_refusal_never_leaks_or_falls_back(self):
        os.environ.update(
            AI_PROVIDER="cloud",
            AI_ALLOW_UPLOAD="yes",
            AI_CHAT_URL="https://provider.invalid/chat",
            AI_MODEL="example",
            AI_API_KEY="synthetic-key",
        )
        self.post.return_value.json.return_value = {
            "choices": [{"finish_reason": "length"}]
        }
        with self.assertRaises(ValueError) as error:
            ai.suggest("test", "private-message", schema=self.schema)
        self.assertNotIn("synthetic-key", str(error.exception))
        self.assertNotIn("private-message", str(error.exception))
        self.post.assert_called_once()

    def test_local_rejects_cloud_weights(self):
        os.environ["OLLAMA_MODEL"] = "example:cloud"
        with self.assertRaises(ValueError):
            ai.suggest("test", "text", schema=self.schema)
        self.post.assert_not_called()


class Logic(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {}, clear=True))
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(w, "HOME", Path(tmp)))
        w.init()
        w.load()
        self.c = self.enterContext(w.db())
        self.enterContext(
            patch("httpx.post", side_effect=AssertionError("Unexpected network call"))
        )

    def test_primary_fields_and_uncertain_currency(self):
        with patch.object(
            p,
            "suggest",
            return_value=dict(
                merchant="Paper Store",
                total="47.00",
                currency="USD",
                currency_basis="inferred",
                currency_evidence="$",
            ),
        ):
            result = p.extract("Merchant: billing address\nTotal $47.00", None)
            self.assertEqual(result["merchant"], "Paper Store")
            self.assertEqual(result["currency"], "")
            self.assertIn("currency", result["notes"])

    def test_scan_and_export(self):
        from PIL import Image
        import io
        from openpyxl import load_workbook

        stream = io.BytesIO()
        Image.new("RGB", (240, 320), "white").save(stream, format="PDF")
        fixture = dict(
            merchant="Example",
            date="2030-04-03",
            total="26.00",
            currency="CAD",
            currency_basis="explicit",
            subtotal="25.00",
            tax="1.00",
            reference="INV-7",
            due_date="2030-04-10",
            amount_paid="4.00",
            balance_due="22.00",
        )
        with patch.object(p, "suggest", return_value=fixture) as model:
            p.add(self.c, stream.getvalue(), "scan.pdf")
            self.assertTrue(model.call_args.args[2][0].startswith(b"\x89PNG"))
        r = self.c.execute("select * from items").fetchone()
        self.assertEqual(r["state"], "Review")
        p.action(self.c, "approve", dict(json.loads(r["extra"]), id=r["id"]))
        row = list(load_workbook(io.BytesIO(p.export(self.c, ""))).active.values)[1]
        self.assertIn(22, row)
        self.assertIn("INV-7", row)
