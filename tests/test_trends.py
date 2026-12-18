import unittest
from unittest.mock import patch
import trends


class Trends(unittest.TestCase):
    def test_missing_is_unknown(self):
        data={3:{"Solar eclipse":88},2:{},1:{"Solar eclipse":12}}
        self.assertIsNone(trends.rank(data,[],3)["watch_only"][0]["ratio"])

    def test_relative_change(self):
        data={d:{"Solar eclipse":v} for d,v in [(1,120),(2,80),(3,150)]}
        self.assertEqual(trends.rank(data,[],3)["rising"][0]["ratio"],1.5)

    def test_false_match(self):
        data={1:{"Earth-828":900,"Miss Earth":800,"Moon (film)":700,"Actor":600}}
        self.assertFalse(trends.rank(data,[{"topic":"Actor"}],3)["watch_only"])

    def test_feed_dates(self):
        xml=b"<rss><channel><item><title>Solar eclipse</title><pubDate>Thu, 17 Dec 2026 12:00:00 GMT</pubDate></item></channel></rss>"
        now=trends.dt.datetime(2026,12,18,tzinfo=trends.dt.timezone.utc)
        self.assertEqual(len(trends.google(xml,now)),1)
        self.assertFalse(trends.google(xml,now+trends.dt.timedelta(days=3)))

    def test_outage(self):
        with patch.object(trends,"get",side_effect=OSError("offline")):
            r=trends.collect(trends.dt.datetime.now(trends.dt.timezone.utc),"US",3)
            self.assertEqual(len(r["warnings"]),6)
            self.assertFalse(r["wikipedia"]["rising"])
