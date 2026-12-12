# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from unittest.mock import patch,MagicMock
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_rate(self):
        self.assertEqual(run(E)["lanes"][0]["rx_mbps"],8)
    def test_share(self):
        self.assertEqual(run(E)["lanes"][0]["observed_share"],0.5)
    def test_reset(self):
        d=copy.deepcopy(E);d["lanes"][0]["after_rx"]=0;self.assertFalse(run(d)["comparable"])
    def test_empty(self):
        self.assertRaises(ValueError,run,dict(E,lanes=[]))
    def test_duplicate(self):
        self.assertRaises(ValueError,run,dict(E,lanes=E["lanes"]*2))
    def test_collect(self):
        from core import collect
        with patch("core.router_auth",return_value="Basic synthetic"),patch("core.get",return_value=[{"name":"demo","rx-byte":"100","tx-byte":"20"}]):self.assertEqual(collect("https://example.test",{"mapping":[{"id":"a","interface":"demo"}]})["lanes"][0]["rx"],100)
