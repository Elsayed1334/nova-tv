#!/usr/bin/env python3
"""Periodic Nova TV check: is each official channel live right now?

Reads channels.json, checks every channel that has an official YouTube channel id,
updates the "lv" field (live / offline) and writes tools/live-report.md with the counts
and any channel that changed since the previous run.
Exit code 0 always (a CI run must not fail just because a channel is offline).
"""
import concurrent.futures, json, os, re, sys, time, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"

def innertube_key():
    """YouTube's public web client key, read at runtime (env override allowed).

    No key is stored in this repository.
    """
    key = os.environ.get("YT_API_KEY", "").strip()
    if key:
        return key
    global _KEY_CACHE
    if _KEY_CACHE:
        return _KEY_CACHE
    try:
        r = urllib.request.Request("https://www.youtube.com/", headers={"User-Agent": UA})
        html = urllib.request.urlopen(r, timeout=20).read().decode("utf-8", "ignore")
        m = re.search(r'"INNERTUBE_API_KEY":"([\w-]+)"', html)
        _KEY_CACHE = m.group(1) if m else ""
    except Exception:
        _KEY_CACHE = ""
    return _KEY_CACHE

_KEY_CACHE = ""

def player(vid, embed=False):
    if not innertube_key():
        return "", False
    client = "WEB_EMBEDDED_PLAYER" if embed else "WEB"
    body = json.dumps({"context": {"client": {"clientName": client, "clientVersion": "2.20240101.00.00", "hl": "ar", "gl": "EG"}}, "videoId": vid}).encode()
    req = urllib.request.Request("https://www.youtube.com/youtubei/v1/player?key=" + innertube_key(), data=body,
                                 headers={"User-Agent": UA, "Content-Type": "application/json"})
    try:
        d = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
    except Exception:
        return "", False
    st = d.get("playabilityStatus", {}).get("status")
    vd = d.get("videoDetails", {})
    live = bool(vd.get("isLive")) and bool(d.get("streamingData", {}).get("hlsManifestUrl"))
    return st, live

def live_state(cid):
    """(state, current live video id, embeddable) using YouTube's own player status."""
    try:
        r = urllib.request.Request(f"https://www.youtube.com/channel/{cid}/live",
                                   headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
        html = urllib.request.urlopen(r, timeout=20).read().decode("utf-8", "ignore")
    except Exception:
        return "unknown", "", False
    m = re.search(r'"videoId":"([\w-]{11})"', html)
    if not m:
        return "offline", "", False
    vid = m.group(1)
    try:
        st, live = player(vid)
    except Exception:
        return "unknown", "", False
    if not live:
        return "offline", "", False
    try:
        est, elive = player(vid, embed=True)
    except Exception:
        est, elive = "", False
    return "live", vid, bool(elive and est == "OK")

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "channels.json"
    ch = json.load(open(path, encoding="utf-8"))
    before = {c["n"]: c.get("lv") for c in ch}
    with_official = [c for c in ch if c.get("y")]
    def work(c):
        st, vid, emb = live_state(c["y"])
        c["lv"] = st
        c["vid"] = vid if st == "live" else ""
        c["emb"] = bool(emb)
        return c
    t0 = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        list(ex.map(work, with_official))
    for c in ch:
        if not c.get("y"):
            c["lv"] = "none"
            c["vid"] = ""
    json.dump(ch, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    live = [c for c in ch if c["lv"] == "live"]
    changed = [c for c in ch if c.get("y") and before.get(c["n"]) in ("live", "offline") and before[c["n"]] != c["lv"]]
    with open("tools/live-report.md", "w", encoding="utf-8") as f:
        f.write(f"# فحص بث Nova TV\n\n- وقت الفحص: {time.strftime('%Y-%m-%d %H:%M')} UTC\n- إجمالي القنوات: {len(ch)}\n- ليها بث رسمي: {len(with_official)}\n- بتبث دلوقتي: {len(live)}\n- اتغيرت حالتها من آخر فحص: {len(changed)}\n\n")
        if changed:
            f.write("## اللي اتغيّر\n\n")
            for c in changed:
                f.write(f"- {c['n']}: {before[c['n']]} → {c['lv']}\n")
        f.write("\n## بتبث دلوقتي\n\n")
        for c in sorted(live, key=lambda x: x["n"]):
            f.write(f"- {c['n']} ({c['c']}) — {c['f']} {c['p']}\n")
    print(f"live {len(live)} / official {len(with_official)} in {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
