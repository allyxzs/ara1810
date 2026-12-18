import json
import os
import re
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from layover_planner.core import band_for, check, chart_svg, demo  # noqa: E402
from layover_planner.server import make_server  # noqa: E402
from layover_planner.web import DICIONARIOS, PAGE  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestLayover(unittest.TestCase):
    def test_demo_buffers_and_bands(self):
        r = demo()
        self.assertEqual([c["bufferMinutes"] for c in r["connections"]],
                         [70, -10, 100, 35, 300])
        self.assertEqual([c["band"] for c in r["connections"]],
                         ["ok", "risky", "comfortable", "ok", "comfortable"])
        self.assertEqual(r["summary"]["risky"], 1)
        self.assertEqual(r["summary"]["avgBufferMinutes"], 99)
        self.assertEqual(r["summary"]["tightestId"], "C2")

    def test_overnight_layover(self):
        c = demo()["connections"][4]
        self.assertTrue(c["overnight"])
        self.assertEqual(c["layoverMinutes"], 400)
        self.assertEqual(c["requiredMinutes"], 100)

    def test_allowances_stack(self):
        r = check({"minConnectMinutes": 60, "connections": [{
            "id": "X", "airport": "Test", "arrive": "10:00", "depart": "13:00",
            "terminalChange": True, "international": True,
            "separateTicket": True, "checkedBag": True}]})
        c = r["connections"][0]
        self.assertEqual(c["requiredMinutes"], 60 + 20 + 35 + 30)
        self.assertEqual(c["bufferMinutes"], 180 - 145)
        self.assertIn("recheck_bags", c["recommendations"])

    def test_bands(self):
        self.assertEqual(band_for(90), "comfortable")
        self.assertEqual(band_for(30), "ok")
        self.assertEqual(band_for(0), "tight")
        self.assertEqual(band_for(-1), "risky")

    def test_errors(self):
        with self.assertRaises(ValueError):
            check({"connections": []})
        with self.assertRaises(ValueError):
            check({"connections": [{"id": "A", "airport": "X",
                                    "arrive": "25:00", "depart": "10:00"}]})
        with self.assertRaises(ValueError):
            check({"minConnectMinutes": 5, "connections": [
                {"id": "A", "airport": "X", "arrive": "09:00", "depart": "10:00"}]})

    def test_chart_deterministic(self):
        self.assertEqual(chart_svg(), chart_svg())
        self.assertIn("-10m", chart_svg())
        self.assertIn("Madrid MAD", chart_svg())

    def test_example_file(self):
        with open(os.path.join(ROOT, "exemplo/conexoes.json"), encoding="utf-8") as f:
            self.assertEqual(check(json.load(f))["summary"]["count"], 5)

    def test_trilingual_page(self):
        keys = sorted(DICIONARIOS["en"])
        self.assertEqual(sorted(DICIONARIOS["pt"]), keys)
        self.assertEqual(sorted(DICIONARIOS["es"]), keys)
        for lang in ("en", "pt", "es"):
            for k, v in DICIONARIOS[lang].items():
                self.assertTrue(v.strip(), f"{lang}.{k} empty")
        m = re.search(r'<script id="i18n-data" type="application/json">(.*?)</script>',
                      PAGE, re.S)
        self.assertIsNotNone(m)
        data = json.loads(m.group(1))
        self.assertEqual(sorted(data), ["en", "es", "pt"])
        self.assertEqual(sorted(data["pt"]), sorted(data["en"]))
        for needle in ('data-lang="en"', 'data-lang="pt"', 'data-lang="es"',
                       'localStorage.getItem("ara1810-lang") || "en"',
                       'localStorage.setItem("ara1810-lang"', '<html lang="en">'):
            self.assertIn(needle, PAGE)
        self.assertIsNone(re.search(r"https?://(?!127\.0\.0\.1)", PAGE))

    def test_readmes(self):
        for f in ("README.md", "README.pt-BR.md", "README.es.md"):
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for link in ("README.md", "README.pt-BR.md", "README.es.md",
                         "assets/demo.gif", "127.0.0.1:18100"):
                self.assertIn(link, txt, f)

    def test_server_health_and_demo(self):
        server = make_server(0)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health") as r:
                self.assertEqual(json.load(r),
                                 {"ok": True, "agente": "ara1810", "porta": 18100})
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/demo") as r:
                self.assertEqual(json.load(r)["summary"]["count"], 5)
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/check",
                data=json.dumps({"connections": [
                    {"id": "A", "airport": "X", "arrive": "09:00",
                     "depart": "11:00"}]}).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertEqual(json.load(r)["connections"][0]["bufferMinutes"], 75)
        finally:
            server.shutdown()


if __name__ == "__main__":
    unittest.main()
