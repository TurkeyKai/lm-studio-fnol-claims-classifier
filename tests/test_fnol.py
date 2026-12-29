"""Unit tests for fnol_classifier."""

from __future__ import annotations

import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from fnol_classifier import FNOLNote, classify_fnol_batch, classify_fnol_note, demo_fnol_batch, generate_html_report


class _MockHTTPResponse:
    def __init__(self, payload: dict) -> None:
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> "_MockHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class TestFNOLClassifier(unittest.TestCase):
    def test_offline_classifier_maps_all_five_reserving_lines_accurately(self) -> None:
        res = classify_fnol_batch(demo_fnol_batch(), use_lm_studio=False)
        lines = [c.reserving_line for c in res]
        self.assertEqual(lines, ["AUTO_PD", "AUTO_BI", "PROP_WATER", "PROP_FIRE", "COMM_LIAB"])

    def test_severity_tiering_catastrophic_large_attritional(self) -> None:
        res = classify_fnol_batch(demo_fnol_batch(), use_lm_studio=False)
        self.assertEqual(res[0].severity_band, "ATTRITIONAL")
        self.assertEqual(res[1].severity_band, "LARGE")
        self.assertEqual(res[3].severity_band, "CATASTROPHIC")

    def test_lm_studio_live_json_mock_and_offline_fallback(self) -> None:
        note = demo_fnol_batch()[2]
        llm_json = json.dumps({"line": "PROP_WATER", "rationale": "Burst pipe basement water intrusion."})
        mock_resp = _MockHTTPResponse({"choices": [{"message": {"content": llm_json}}]})
        with patch("urllib.request.urlopen", return_value=mock_resp):
            c = classify_fnol_note(note, use_lm_studio=True)
        self.assertEqual(c.mode, "lm_studio_live")
        self.assertEqual(c.reserving_line, "PROP_WATER")

        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            fb = classify_fnol_note(note, use_lm_studio=True)
        self.assertEqual(fb.mode, "offline_fallback")
        self.assertEqual(fb.reserving_line, "PROP_WATER")

    def test_invalid_llm_label_falls_back_safely(self) -> None:
        note = demo_fnol_batch()[0]
        bad_json = json.dumps({"line": "INVENTED_LINE", "rationale": "Hallucinated."})
        mock_resp = _MockHTTPResponse({"choices": [{"message": {"content": bad_json}}]})
        with patch("urllib.request.urlopen", return_value=mock_resp):
            c = classify_fnol_note(note, use_lm_studio=True)
        self.assertEqual(c.mode, "offline_fallback")
        self.assertEqual(c.reserving_line, "AUTO_PD")

    def test_empty_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            classify_fnol_batch([])
        with self.assertRaises(ValueError):
            classify_fnol_note(FNOLNote("X", "   "))

    def test_warm_svg_html_report_generation(self) -> None:
        items = classify_fnol_batch(demo_fnol_batch(), use_lm_studio=False)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "fnol.html"
            doc = generate_html_report(items, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("FNOL Claims Classifier", doc)


if __name__ == "__main__":
    unittest.main()
