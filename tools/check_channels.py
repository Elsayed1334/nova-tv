#!/usr/bin/env python3
"""Nova TV channel health check.

Checks every channel source and writes tools/report.json + tools/report.md.
  * m3u8 sources: HTTP status, content-type and presence of #EXTM3U / #EXTINF
  * youtube video ids: embed page reachable and video not removed
  * youtube channel ids: official live_stream embed -> is the channel live now
Run:  python3 tools/check_channels.py [--channels channels.json] [--json out.json]
Exit code 1 when any channel is dead (useful in CI).
"""
import argparse, concurrent.futures, json, re, sys, time, urllib.request, urllib.error

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
TIMEOUT = 12

def fetch(url, headers=None, method="GET"):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept": "*/*", **(headers or {})})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        body = r.read(60000)
        return r.status, r.headers.get("content-type", ""), body

def check_m3u8(url):
    try:
        st, ct, body = fetch(url)
        txt = body.decode("utf-8", "ignore")
        if st != 200:
            return "dead", f"HTTP {st}"
        if "#EXTM3U" not in txt:
            return "dead", f"not a playlist ({ct or 'no content-type'})"
        # master playlist -> follow first variant to prove a stream exists
        if "#EXT-X-STREAM-INF" in txt:
            nxt = [l.strip() for l in txt.splitlines() if l.strip() and not l.startswith("#")]
            if not nxt:
                return "dead", "master playlist without variants"
            base = url.rsplit("/", 1)[0] + "/"
            child = nxt[0] if nxt[0].startswith("http") else base + nxt[0]
            st2, _, body2 = fetch(child)
            if st2 != 200 or b"#EXTM3U" not in body2:
                return "dead", f"variant HTTP {st2}"
        return "ok", "stream ok"
    except urllib.error.HTTPError as e:
        return "dead", f"HTTP {e.code}"
    except Exception as e:
        return "dead", type(e).__name__

def check_yt_video(vid):
    try:
        st, _, body = fetch(f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json")
        if st == 200:
            return "ok", "video ok"
        return "dead", f"oembed {st}"
    except urllib.error.HTTPError as e:
        return "dead", f"oembed {e.code}"
    except Exception as e:
        return "dead", type(e).__name__

def check_yt_channel(cid):
    try:
        st, _, body = fetch(f"https://www.youtube.com/channel/{cid}/live")
        txt = body.decode("utf-8", "ignore")
        if st != 200:
            return "dead", f"HTTP {st}"
        if '"hlsManifestUrl"' in txt or '"isLive":true' in txt:
            return "ok", "live now"
        return "offline", "channel reachable, not live now"
    except Exception as e:
        return "dead", type(e).__name__

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--channels", default="channels.json")
    ap.add_argument("--json", default="tools/report.json")
    ap.add_argument("--md", default="tools/report.md")
    a = ap.parse_args()
    chans = json.load(open(a.channels, encoding="utf-8"))
    def work(c):
        if c.get("ytch"):
            return c, check_yt_channel(c["ytch"])
        if c.get("yt"):
            return c, check_yt_video(c["yt"])
        if c.get("url"):
            return c, check_m3u8(c["url"])
        return c, ("dead", "no source")
    out, t0 = [], time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=48) as ex:
        for c, (state, why) in ex.map(work, chans):
            out.append({"name": c.get("name"), "cat": c.get("cat"), "source": c.get("ytch") or c.get("yt") or c.get("url"), "state": state, "why": why})
    dead = [o for o in out if o["state"] == "dead"]
    offline = [o for o in out if o["state"] == "offline"]
    ok = [o for o in out if o["state"] == "ok"]
    json.dump(out, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(a.md, "w", encoding="utf-8") as f:
        f.write(f"# تقرير فحص قنوات Nova TV\n\n- إجمالي: {len(out)}\n- شغالة: {len(ok)}\n- مش شغالة: {len(dead)}\n- قناة رسمية مش بتبث دلوقتي: {len(offline)}\n- مدة الفحص: {time.time()-t0:.0f} ثانية\n\n## مش شغالة\n\n")
        for o in dead:
            f.write(f"- {o['name']} ({o['cat']}) — {o['why']}\n")
    print(f"total {len(out)} ok {len(ok)} dead {len(dead)} offline {len(offline)} in {time.time()-t0:.0f}s")
    return 1 if dead else 0

if __name__ == "__main__":
    sys.exit(main())
