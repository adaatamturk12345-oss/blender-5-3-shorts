import json
import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import produce
import topic
from setup_voice import ROOT


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.plan=json.loads((ROOT/"examples/eclipse.json").read_text(encoding="utf8"))

    def test_plans(self):
        for f in (ROOT/"examples").glob("*.json"):
            produce.validate(json.loads(f.read_text(encoding="utf8")))

    def test_invalid_design(self):
        self.plan["beats"][0]["parts"][0]["size"][2]=-1
        with self.assertRaises(ValueError):
            produce.validate(self.plan)

    def test_model(self):
        b=self.plan["beats"][0]
        b.update(scene="model",asset="../invalid")
        with self.assertRaises(ValueError):
            produce.validate(self.plan)

    def test_clock(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            with patch("produce.speak",return_value=(bytes(96000),200)):
                produce.prepare(self.plan,root,SimpleNamespace(profile="draft",engine="kokoro",voice=None))
            self.assertEqual(self.plan["beats"][0]["frames"],18)
            self.assertIn("00:00:01,000",(root/"frames/captions.srt").read_text())
            self.assertEqual((root/"voice.wav").stat().st_size,(root/"fx.wav").stat().st_size)

    def test_sources_required(self):
        with patch("topic.request",return_value=[]):
            with self.assertRaises(ValueError):
                topic.research("eclipse")

    def test_provider_clock(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            (root/"alignment.json").write_text(json.dumps({"characters":list("Hi there"),"character_start_times_seconds":[.11,.15,.2,.3,.35,.4,.45,.5]}))
            self.assertEqual(next(produce.captions("Hi there",0,1,root))[0],"00:00:00,110")

    def test_fx(self):
        for kind in ("metal","none","hit","sweep"):
            self.assertEqual(len(produce.effect(kind,6000)),12000)
