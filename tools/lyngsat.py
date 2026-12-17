#!/usr/bin/env python3
"""Parse LyngSat Nilesat pages into a channel directory (name, frequency, polarity, SR, FEC, country).

Source of the frequency data: LyngSat (https://www.lyngsat.com/) — not Nilesat itself.
"""
import re, urllib.request, json, sys, os

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
PAGES = {
    "Nilesat 301": "https://www.lyngsat.com/Nilesat-301.html",
    "Nilesat 201": "https://www.lyngsat.com/Nilesat-201.html",
    "Eutelsat 7 West A": "https://www.lyngsat.com/Eutelsat-7-West-A.html",
    
}

def fetch(url):
    r = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    return urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "ignore")

def parse(html, sat):
    out = []
    freq = pol = sr = fec = system = tp = None
    for row in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        m = re.search(r'href="/muxes/[^"]*"[^>]*>\s*(\d{5})&nbsp;([VH])', row)
        if m:
            freq, pol = m.group(1), m.group(2)
            t = re.search(r"tp\s*(\d+)", row)
            tp = t.group(1) if t else ""
        s = re.search(r"(DVB-S2X|DVB-S2|DVB-S)<br>\s*(\d{4,5})<br>\s*([\d/]+)", row)
        if s:
            system, sr, fec = s.group(1), s.group(2), s.group(3)
        ch = re.search(r'href="/tvchannels/([a-z]{2})/([^"]+)\.html"[^>]*>([^<]+)</a>', row)
        if ch and freq:
            country, slug, name = ch.group(1), ch.group(2), ch.group(3).strip()
            fmt = re.search(r"(MPEG-2/SD|MPEG-4/SD|MPEG-4/HD|HEVC/SD|HEVC/HD|MPEG-4/UHD)", row)
            enc = "FTA" if ("FTA" in row or "clear" in row.lower()) else ""
            out.append({
                "name": name, "sat": sat, "freq": int(freq), "pol": pol,
                "sr": int(sr) if sr else None, "fec": fec, "system": system, "tp": tp,
                "country": country, "fmt": fmt.group(1) if fmt else "", "slug": slug,
                "lyngsat": f"https://www.lyngsat.com/tvchannels/{country}/{slug}.html",
            })
    return out

def main():
    os.makedirs("tools/cache", exist_ok=True)
    all_ch = []
    for sat, url in PAGES.items():
        p = f"tools/cache/{sat.replace(' ', '-')}.html"
        html = open(p, encoding="utf-8").read() if os.path.exists(p) else fetch(url)
        if not os.path.exists(p):
            open(p, "w", encoding="utf-8").write(html)
        got = parse(html, sat)
        print(sat, len(got))
        all_ch += got
    json.dump(all_ch, open("tools/nilesat_directory.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("total", len(all_ch))

if __name__ == "__main__":
    main()
