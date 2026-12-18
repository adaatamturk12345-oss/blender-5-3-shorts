"""Read-only trend collector. Python 3.11+, standard library, JSON on stdout."""
import argparse
import datetime as dt
import email.utils
import json
import re
import statistics
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

UA = "ShortsTrendStudy/1.0 (https://github.com/adaatamturk12345-oss/blender-5-3-shorts)"
WIKI = "https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/"
RSS = "https://trends.google.com/trending/rss?geo="
NICHE = re.compile(
    r"\b(?:earthquake|volcan\w*|eruption|asteroid|comet|meteor\w*|eclipse|spacecraft|"
    r"astronom\w*|solstice|orbit|galaxy|planet|lunar|moon|solar|physics|rocket|"
    r"flood\w*|tsunami|hurricane|cyclone|glacier|storm|avalanche|tornado|landslide|"
    r"disaster|sinking|shipwreck|collapse|bridge|tunnel|railway|ocean|submarine|"
    r"pyramid\w*|archaeolog\w*|ancient|battle|siege|expedition|aviation|"
    r"aircraft|engine\w*|invention|airlines flight|titanic|dinosaur\w*|fossil\w*|"
    r"extinction|earth|gravity|nasa|discovery|history|world war|meteorite|shipbuilding|volcanoes|supernova|black hole|blizzard|flying|tsunamis|airship|wreck|steam|tornadoes|glaciers|satellite|skyscraper|spaceflight|railroad|aerospace|astronaut|cosmic|mount everest|extraterrestrial|floods|hurricanes|drought|meteor shower|volcano|geology|superconductivity|submersible|erupt\w*)\b",re.I)
GERMAN = re.compile(
    r"\b\w*(?:erdbeben|vulkan|ausbruch|hochwasser|flut|sturm|lawine|einsturz|"
    r"finsternis|sonnenwende|mond|weltall|raumfahrt|rakete|sternschuppen|"
    r"flugzeug|luftfahrt|brücke|eisenbahn|schiff|untergang|ozean|gletscher|"
    r"technik|maschine|motor|erfindung|geschichte|entdeckung|archäologie|"
    r"weltkrieg|schlacht|forschung|wissenschaft|physik|kernkraft|sonne|erde)\w*\b",re.I)


def relevant(name):
    return bool(NICHE.search(name) or GERMAN.search(name))


EXCLUDE = re.compile(r"\b(?:film|series|episode|game|album|song|season|fictional|novel|football|wrestling|miss earth|earth-\d+|movie|manga|anime|betting|casino|lottery)\b",re.I)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent":UA})
    with urllib.request.urlopen(req,timeout=15) as response:
        data = response.read(4_000_001)
        if len(data)>4_000_000:
            raise ValueError("Response too large")
        return data


def wiki(day,base=WIKI):
    url=base+day.strftime("%Y/%m/%d")
    item=json.loads(get(url))["items"][0]
    if tuple(int(item[k]) for k in ("year","month","day"))!=(day.year,day.month,day.day):
        raise ValueError("Wrong day")
    result={r["article"].replace("_"," "):int(r["views"]) for r in item["articles"]}
    if not result:
        raise ValueError("Empty ranking")
    return result


def google(xml,now):
    rows=[]
    for entry in ET.fromstring(xml).findall("./channel/item"):
        try:
            when=email.utils.parsedate_to_datetime(entry.findtext("pubDate",""))
            if not dt.timedelta(0)<=now-when<=dt.timedelta(hours=48):
                continue
        except (ValueError,TypeError,OverflowError):
            continue
        title=entry.findtext("title","").strip()
        if not title or not relevant(title) or EXCLUDE.search(title):
            continue
        rows.append(dict(topic=title,published=when.isoformat(),
                         approx_traffic=entry.findtext("{*}approx_traffic"),
                         niche=relevant(title)))
    return rows


def rank(days,searches,limit):
    if not days:
        return {"rising":[],"watch_only":[]}
    dates=sorted(days,reverse=True)
    latest=dates[0]
    names={s["topic"].casefold() for s in searches}
    result=[]
    for name,views in days[latest].items():
        match=name.casefold() in names
        if not relevant(name) or EXCLUDE.search(name) or name.startswith(("Special:","Wikipedia:","List of ")):
            continue
        history=[days[d][name] for d in dates[1:] if name in days[d]]
        baseline=statistics.median(history) if len(history)>=2 else None
        ratio=round(views/baseline,2) if baseline else None
        result.append(dict(topic=name,views=views,observations=len(history),
                           median=baseline,ratio=ratio,google_exact_match=match))
    # Do not assign zero views to articles absent from a truncated chart.
    rising=[x for x in result if x["ratio"] is not None and x["ratio"]>=1.25]
    watch=[x for x in result if x not in rising]
    rising.sort(key=lambda r:(r["google_exact_match"],r["ratio"],r["views"]),reverse=True)
    watch.sort(key=lambda r:(r["google_exact_match"],r["views"]),reverse=True)
    return {"rising":rising[:limit],"watch_only":watch[:limit]}


def collect(now,geo,limit):
    project="de" if geo in {"DE","AT","CH"} else "en"
    base=WIKI.replace("en.wikipedia",project+".wikipedia")
    days,errors={},[]
    searches=[]
    jobs=[now.date()-dt.timedelta(days=i) for i in range(1,6)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results={d:pool.submit(wiki,d,base) for d in jobs}
        try:
            searches=google(get(RSS+geo),now)
            if not searches:
                errors.append("No eligible Google entries in the last 48 hours")
        except Exception as e:
            errors.append("Google: "+str(e))
        for day,future in results.items():
            try:
                days[day]=future.result()
            except Exception as e:
                errors.append(str(day)+": "+str(e))
    if days and (now.date()-max(days)).days>2:
        errors.append("Latest available Wikipedia table is stale")
        days.clear()
    return dict(utc=now.isoformat(),google_source=RSS+geo,google=searches,
                market=geo,wiki_language=project,wiki_sources=[base+d.strftime("%Y/%m/%d") for d in sorted(days,reverse=True)],
                wikipedia=rank(days,searches,limit),warnings=errors)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geo",default="US",type=str.upper)
    parser.add_argument("--limit",type=int,default=12)
    args=parser.parse_args()
    if not re.fullmatch("[A-Z]{2}",args.geo) or not 1<=args.limit<=100:
        parser.error("Expected a two-letter country and 1–100 results")
    print(json.dumps(collect(dt.datetime.now(dt.timezone.utc),args.geo,args.limit),indent=2))
