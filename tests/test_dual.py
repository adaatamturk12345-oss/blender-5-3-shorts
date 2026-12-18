import json
from pathlib import Path
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from tempfile import TemporaryDirectory

import dual
import market_report
import produce
import trends
from setup_voice import ROOT


class DualTests(unittest.TestCase):
    def setUp(self):
        self.plan=json.loads((ROOT/"examples/boston-bilingual.json").read_text(encoding="utf8"))

    def test_script(self):
        dual.validate_pair(self.plan)
        del self.plan["beats"][1]["de"]
        with self.assertRaises(ValueError):
            dual.validate_pair(self.plan)

    def test_no_truncation(self):
        for fps in (15,30):
            for lens in ([12001,45013],[65000,12345]):
                frames,pads=dual.sync(lens,115,fps)
                self.assertGreaterEqual(min(pads),115*48)
                for n,pad in zip(lens,pads):
                    self.assertEqual(n+pad,frames*48000//fps)

    def test_assembly(self):
        self.plan["beats"]=self.plan["beats"][:2]
        args=SimpleNamespace(profile="draft",engine="kokoro",de_engine="openai",
                             voice=None,de_voice=None,de_wav_dir=None,bilingual=True)
        with TemporaryDirectory() as d, patch("dual.speak",side_effect=[
                (bytes(96000),200),(bytes(48000),200),
                (bytes(48000),200),(bytes(96000),200)]), patch("dual.mix") as mixer:
            root=Path(d)
            produce.prepare(self.plan,root,args)
            self.assertEqual(mixer.call_count,2)
            self.assertEqual([x["frames"] for x in self.plan["beats"]],[18,18])
            for lang in dual.LANGS:
                srt=(root/f"{lang}.srt").read_text(encoding="utf8")
                self.assertIn("00:00:01,200",srt)
                self.assertEqual((root/f"voice-{lang}.wav").stat().st_size,(root/"fx.wav").stat().st_size)
            self.assertIn("KÖNNTEST",(root/"de.srt").read_text(encoding="utf8"))

    def test_regional_feed(self):
        self.assertTrue(trends.relevant("Sonnenfinsternis"))
        self.assertFalse(trends.relevant("Popstar"))
        with patch("trends.get",side_effect=OSError("offline")):
            now=trends.dt.datetime.now(trends.dt.timezone.utc)
            for code in ("DE","AT","CH","US"):
                r=trends.collect(now,code,2)
                self.assertEqual(r["wiki_language"],"en" if code=="US" else "de")

    def test_weighted_rpm(self):
        rows=[dict(country="DE",engaged_views=n,revenue_usd=v) for n,v in [(1000,"1"),(9000,"2")]]
        rows.append(dict(country="AT",engaged_views=0,revenue_usd="0"))
        self.assertEqual(str(market_report.report(rows)["DE"][2]),"0.300")
        self.assertIsNone(market_report.report(rows)["AT"][2])
