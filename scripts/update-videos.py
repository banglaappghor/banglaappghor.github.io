#!/usr/bin/env python3
"""Pull latest 2 videos per channel from public YouTube RSS into data.json."""
import json, sys, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

CHANNELS = [
    ("Arif Ullah", "UCvOdrfsqC54HcuPvZ-Gmxow", "#0b7a55", "assets/safe-mosque.webp"),
    ("ভৌতিক জগৎ", "UCr5MEu58iHKpjS2RKnIglUg", "#2b2350", "assets/safe-night.webp"),
    ("সেরা পণ্য বিডি", "UCdP32609iTuDAsnbGgianPQ", "#e86a10", "assets/safe-gadgets.webp"),
    ("সোজা হিসাব", "UCv4defice4p2QuOF384-fUQ", "#1463b8", "assets/safe-city.webp"),
    ("Bangla Sur Studio BD", "UC3kr4p7y4jmvOOixpmDXqYg", "#0e8a7a", "assets/safe-city-b.webp"),
    ("AI GHAZAL Studio", "UCA199Ah6sznaAurMmI9TVoA", "#9a6b00", "assets/safe-mosque-b.webp"),
]
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}

def fetch(cid):
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + cid
    req = urllib.request.Request(url, headers={"User-Agent": "bangla-appghor/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    out = []
    for e in root.findall("a:entry", NS)[:2]:
        vid = e.findtext("yt:videoId", "", NS)
        title = e.findtext("a:title", "", NS)
        thumb = e.find("media:group/media:thumbnail", NS)
        img = thumb.get("url") if thumb is not None else ""
        if vid and title:
            out.append({"id": vid, "title": title, "img": img})
    return out

def main():
    with open("data.json", encoding="utf-8") as f:
        data = json.load(f)
    per_channel, failures = [], []
    for name, cid, color, fallback_img in CHANNELS:
        try:
            vids = fetch(cid)
        except Exception as ex:
            failures.append(f"{name}: {ex}")
            vids = []
        if not vids:
            # keep previous entries for this channel rather than dropping it
            vids = [{"id": v["id"], "title": v["title"], "img": v.get("img", "")}
                    for v in data.get("videos", []) if v.get("ch") == name][:2]
        per_channel.append([
            {"ch": name, "color": color, "id": v["id"],
             "img": v["img"] or fallback_img, "title": v["title"]} for v in vids
        ])
    videos = []
    for i in range(2):
        for lst in per_channel:
            if i < len(lst):
                videos.append(lst[i])
    if len(videos) < 6:
        print("Too few videos fetched, leaving data.json unchanged:", failures, file=sys.stderr)
        return 1
    data["videos"] = videos
    dhaka = datetime.now(timezone.utc) + timedelta(hours=6)
    data["videos_updated"] = dhaka.strftime("%Y-%m-%d")
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"Updated {len(videos)} videos; failures: {failures or 'none'}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
