"""Build-time adult-content filter for Nova TV.

Every import (any new playlist, any manual addition) must pass its channel list
through `clean()` before it is written into app.js. The same keyword/host rules
also run in the page at load time (see the ADULT_RE guard in app.js), so even a
bad import cannot render on the public site.

Usage:  python3 filter_adult.py <channels.json>     # rewrites the file in place
"""
import json
import re

KEYWORDS = [
    'xxx', 'adult', 'porn', 'porno', 'erotic', 'erotik', 'nsfw', '18+', '+18',
    'playboy', 'brazzers', 'hustler', 'penthouse', 'dorcel', 'evil angel',
    'reality kings', 'private tv', 'blue hustler', 'redlight', 'red light',
    'milf', 'hentai', 'nude', 'naked', 'sexy', 'sex tv', 'live sex', 'camgirl',
    'onlyfans', 'bikini', 'lingerie', 'striptease', 'explicit', 'hardcore',
    'sextury', 'daring tv', 'xy plus', 'bluebird', 'vivid',
    'سكس', 'إباحي', 'اباحي', 'عاري', 'عارية', 'جنسي', 'للکبار', 'للكبار',
]
ADULT_HOSTS = [
    'xxx', 'adult', 'porn', 'sex', 'erotic', 'brazzers', 'hustler',
    'penthouse', 'dorcel', 'playboy', 'vivid', 'redlight',
]

_NAME_RE = re.compile('|'.join(re.escape(k) for k in KEYWORDS), re.I)
_HOST_RE = re.compile('|'.join(re.escape(k) for k in ADULT_HOSTS), re.I)


def is_adult(ch):
    blob = ' '.join([ch.get('name', ''), ch.get('desc', ''), ch.get('cat', ''), ch.get('alt', '')])
    if _NAME_RE.search(blob):
        return True
    return bool(_HOST_RE.search(ch.get('url', '') or ''))


def clean(channels):
    kept, dropped = [], []
    for c in channels:
        (dropped if is_adult(c) else kept).append(c)
    return kept, dropped


if __name__ == '__main__':
    import sys
    src = sys.argv[1]
    data = json.load(open(src))
    kept, dropped = clean(data)
    print('checked %d, removed %d' % (len(data), len(dropped)))
    for d in dropped:
        print('  removed:', d.get('cat'), '|', d.get('name'))
    json.dump(kept, open(src, 'w'), ensure_ascii=False)
