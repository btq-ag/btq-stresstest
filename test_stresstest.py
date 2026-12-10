#!/usr/bin/env python3
"""Unit tests for btq-stresstest.py v0.6.0 Dilithium5/P2MR compatibility."""

import importlib.util
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

MODULE_PATH = Path(__file__).resolve().parent / "btq-stresstest.py"
SPEC = importlib.util.spec_from_file_location("btq_stresstest", MODULE_PATH)
btq_stresstest = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(btq_stresstest)


class ParseDilithiumAddressTests(unittest.TestCase):
    def test_parses_v060_json_p2mr_object(self):
        raw = json.dumps(
            {
                "address": "tbtq1z9z5nkt6l30usd4jr552ypywrdcldf7lk8yrkgvz9wy3qxkcxw3ns8w9t8x",
                "p2mr_id": "e4cbba37e49eb094",
                "scriptPubKey": "522028a93b2f5f8bf906d643a5144091c36e3ed4fbf639076430457122035b067467",
                "merkle_root": "28a93b2f5f8bf906d643a5144091c36e3ed4fbf639076430457122035b067467",
            }
        )
        self.assertEqual(
            btq_stresstest.parse_dilithium_address(raw),
            "tbtq1z9z5nkt6l30usd4jr552ypywrdcldf7lk8yrkgvz9wy3qxkcxw3ns8w9t8x",
        )

    def test_parses_bare_address_string(self):
        self.assertEqual(
            btq_stresstest.parse_dilithium_address("  tbtq1zexampleaddr  \n"),
            "tbtq1zexampleaddr",
        )

    def test_rejects_json_without_address(self):
        with self.assertRaises(btq_stresstest.RPCError):
            btq_stresstest.parse_dilithium_address('{"p2mr_id": "abc"}')

    def test_rejects_empty_output(self):
        with self.assertRaises(btq_stresstest.RPCError):
            btq_stresstest.parse_dilithium_address("   ")

    def test_export_addresses_prints_clean_p2mr_json_snippet(self):
        cfg = {
            "node": {"cli_path": "btq-cli", "network": "-testnet"},
            "peers": [{"name": "p", "addresses": {"standard": "tbtq1q..."}}],
            "schedule": {"amount_min": "0.001", "amount_max": "0.01"},
            "safety": {"min_balance": "0.1"},
        }
        st = btq_stresstest.StressTest(cfg, dry_run=True)
        p2mr_json = json.dumps(
            {
                "address": "tbtq1zzdwqcnt89rgz5eazlwvwpxcdjtpdle7m6yz8fsvu4ave3vcanluq29c82t",
                "p2mr_id": "57079777caa6cd07",
            }
        )
        with mock.patch.object(
            st,
            "btq_cli",
            side_effect=["tbtq1qwj6d05stqtq2d3pwt8dzlw3wd636d9qd3e5l5r", p2mr_json],
        ):
            buf = io.StringIO()
            with redirect_stdout(buf):
                st.export_addresses()
        out = buf.getvalue()
        snippet_start = out.index("{\n")
        parsed = json.loads(out[snippet_start:])
        self.assertEqual(
            parsed["addresses"]["standard"],
            "tbtq1qwj6d05stqtq2d3pwt8dzlw3wd636d9qd3e5l5r",
        )
        self.assertEqual(
            parsed["addresses"]["dilithium"],
            "tbtq1zzdwqcnt89rgz5eazlwvwpxcdjtpdle7m6yz8fsvu4ave3vcanluq29c82t",
        )


if __name__ == "__main__":
    unittest.main()
