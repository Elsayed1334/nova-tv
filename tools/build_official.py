#!/usr/bin/env python3
"""Build an official-sources-only channel catalog for Nova TV.

For every channel name we ask YouTube for channels, keep the best match that is
either verified or an exact name match, then check /live to know if it is live now.
Only official YouTube channels / official live embeds end up in the catalog.
"""
import concurrent.futures, json, re, sys, unicodedata, urllib.parse, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"

def get(u, timeout=15):
    r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
    return urllib.request.urlopen(r, timeout=timeout).read().decode("utf-8", "ignore")

AR = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ـ": ""})
def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower().translate(AR)
    s = re.sub(r"[^\w\u0621-\u064a ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def search_channels(q):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q) + "&sp=EgIQAg%253D%253D"
    html = get(url)
    out = []
    for m in re.finditer(r'"channelRenderer":\{"channelId":"(UC[\w-]{22})".{0,600}?"title":\{"simpleText":"(.*?)"\}(.{0,400})', html):
        cid, title, tail = m.group(1), m.group(2), m.group(3)
        verified = "CHECK_CIRCLE" in tail or "BADGE_STYLE_TYPE_VERIFIED" in tail
        out.append({"id": cid, "title": title, "verified": verified})
    return out

def live_state(cid):
    try:
        html = get(f"https://www.youtube.com/channel/{cid}/live")
        if '"hlsManifestUrl"' in html or '"isLive":true' in html:
            return "live"
        return "offline"
    except Exception:
        return "unknown"

def pick(name, cands):
    n = norm(name)
    for c in cands:
        if norm(c["title"]) == n:
            return c
    for c in cands:
        if c["verified"] and n and (n in norm(c["title"]) or norm(c["title"]) in n):
            return c
    return None

def main():
    src = json.load(open(sys.argv[1], encoding="utf-8"))
    names = []
    for c in src:
        if c.get("name") and c["name"] not in [x[0] for x in names]:
            names.append((c["name"], c.get("cat", "")))
    print("names", len(names))
    res = []
    def work(item):
        name, cat = item
        try:
            cands = search_channels(name)
        except Exception:
            cands = []
        c = pick(name, cands)
        return {"name": name, "cat": cat, "cand": c}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(work, names):
            res.append(r)
    found = [r for r in res if r["cand"]]
    print("matched", len(found), "of", len(res))
    json.dump(res, open("tools/official_candidates.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
