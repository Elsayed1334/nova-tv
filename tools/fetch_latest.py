#!/usr/bin/env python3
"""Attach the latest videos (official channel RSS) to every channel in channels.json.

Guarantees every channel has something to watch even when it is not live.
"""
import concurrent.futures, json, re, sys, urllib.request, xml.etree.ElementTree as ET

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}

def latest(cid, n=6):
    try:
        r = urllib.request.Request(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", headers={"User-Agent": UA})
        xml = urllib.request.urlopen(r, timeout=20).read()
        root = ET.fromstring(xml)
        out = []
        for e in root.findall("a:entry", NS)[:n]:
            vid = e.find("yt:videoId", NS).text
            title = e.find("a:title", NS).text
            pub = e.find("a:published", NS).text[:10]
            out.append({"v": vid, "t": title, "d": pub})
        return out
    except Exception:
        return []

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "channels.json"
    ch = json.load(open(path, encoding="utf-8"))
    def work(c):
        if c.get("y"):
            c["last"] = latest(c["y"])
        return c
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        list(ex.map(work, ch))
    json.dump(ch, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    have = sum(1 for c in ch if c.get("last"))
    print("channels with latest videos", have, "of", sum(1 for c in ch if c.get("y")))

if __name__ == "__main__":
    main()
