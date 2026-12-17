#!/usr/bin/env python3
"""Join the LyngSat 7W directory with official YouTube channels.

For each directory channel: find its official YouTube channel, keep the id only when the
name matches exactly or the channel is verified, read the avatar and whether it is live now.
Output: tools/directory.json (used to generate channels.js).
"""
import concurrent.futures, json, re, unicodedata, urllib.parse, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
AR = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ـ": ""})

def get(u, timeout=15):
    r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
    return urllib.request.urlopen(r, timeout=timeout).read().decode("utf-8", "ignore")

def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower().translate(AR)
    s = re.sub(r"[^\w\u0621-\u064a ]+", " ", s)
    s = re.sub(r"\b(tv|channel|hd|قناة|القناة)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()

CATS = [
    ("أخبار", r"news|اخبار|أخبار|الاخبار|24|العربية|الجزيرة|سكاي|إكسترا|اكسترا|صدى|الحدث|الغد"),
    ("رياضة", r"sport|رياض|ملاعب|beIN|بين"),
    ("دينية", r"quran|قرآن|قران|sunna|سنة|دين|اسلام|إسلام|فتوى|azhar|الأزهر|الازهر|church|كنيسة|مجد|holy"),
    ("أطفال", r"kids|اطفال|أطفال|cartoon|كرتون|tom|سبيستون|spacetoon|طيور"),
    ("أفلام", r"cinema|سينما|movie|film|افلام|أفلام|روتانا سينما|mbc 2|mbc max|mbc action"),
    ("دراما", r"drama|دراما|مسلسل|حكايات|روتانا خليجية|one|on drama"),
    ("وثائقية", r"document|وثائق|ناشيونال|geo|nat geo|discovery|dawn"),
    ("موسيقى", r"music|موسيق|طرب|روتانا موسيقى|mazzika|مزيكا|fm|radio|راديو"),
    ("منوعات", r"variety|منوع|ترفيه|life|حياة|dmc|on e|cbc|sada|maspero|ماسبيرو"),
]
def categorize(name):
    low = name.lower()
    for cat, pat in CATS:
        if re.search(pat, low):
            return cat
    return "عام"

def search(name):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(name) + "&sp=EgIQAg%253D%253D"
    html = get(url)
    out = []
    for m in re.finditer(r'"channelRenderer":\{"channelId":"(UC[\w-]{22})".{0,600}?"title":\{"simpleText":"(.*?)"\}(.{0,400})', html):
        out.append({"id": m.group(1), "title": m.group(2), "verified": "CHECK_CIRCLE" in m.group(3)})
    return out

def pick(name, cands):
    n = norm(name)
    if not n:
        return None
    for c in cands:
        if norm(c["title"]) == n:
            return c
    for c in cands:
        if c["verified"] and n and (n in norm(c["title"]) or norm(c["title"]) in n):
            return c
    return None

def channel_info(cid):
    """live state + avatar from the official channel /live page."""
    try:
        html = get(f"https://www.youtube.com/channel/{cid}/live")
    except Exception:
        return {"live": "unknown", "avatar": ""}
    live = "live" if ('"hlsManifestUrl"' in html or '"isLive":true' in html) else "offline"
    av = re.search(r'"avatar":\{"thumbnails":\[\{"url":"(https://yt3[^"]+)"', html)
    return {"live": live, "avatar": av.group(1) if av else ""}

def main():
    d = json.load(open("tools/nilesat_directory.json", encoding="utf-8"))
    seen, uniq = set(), []
    for c in d:
        k = (norm(c["name"]), c["freq"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(c)
    print("unique channels", len(uniq))
    def work(c):
        try:
            cand = pick(c["name"], search(c["name"]))
        except Exception:
            cand = None
        c["ytch"] = cand["id"] if cand else ""
        c["ytTitle"] = cand["title"] if cand else ""
        if cand:
            c.update(channel_info(cand["id"]))
        else:
            c["live"] = "none"
            c["avatar"] = ""
        c["cat"] = categorize(c["name"])
        return c
    out = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        for i, c in enumerate(ex.map(work, uniq)):
            out.append(c)
            if i % 50 == 0:
                print("...", i, flush=True)
    json.dump(out, open("tools/directory.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    matched = [c for c in out if c["ytch"]]
    print("matched official", len(matched), "live now", sum(1 for c in out if c["live"] == "live"))

if __name__ == "__main__":
    main()
