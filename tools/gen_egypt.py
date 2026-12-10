# -*- coding: utf-8 -*-
import json,io,re
s=io.open('app.js',encoding='utf-8').read()
i=s.find('var L=['); j=s.find('];',i)
CH=json.loads(s[i+len('var L='):j+1])
TYPE={'إكسترا نيوز':'أخبار','الغد':'أخبار','القاهرة والناس':'منوعات','القاهرة والناس ٢':'منوعات','وطن':'منوعات','الحياة':'منوعات','المحور':'منوعات','ماسبيرو زمان':'منوعات','ماسبيرو دراما':'دراما','MBC مصر':'منوعات','MBC ١ مصر':'منوعات','MBC مصر ٢':'منوعات','MBC مصر دراما':'دراما','ATV سات':'دينية','روتانا سينما مصر':'أفلام'}
EG=re.compile(r'مصر|ماسبيرو|القاهرة والناس|إكسترا نيوز|^ATV سات$')
items=[]
for c in CH:
    if c['cat'] in ('مصرية','مصرية بث رسمي') or EG.search(c['name']):
        items.append({'name':c['name'],'url':c.get('url') or '','yt':c.get('yt') or '','ytch':c.get('ytch') or '','ic':c.get('ic','📺'),'desc':c.get('desc',''),'type':TYPE.get(c['name'],'منوعات'),'warn':1 if c.get('warn') else 0})
ORDER=['أخبار','دراما','منوعات','دينية','قرآن','أطفال','رياضة','أفلام','موسيقى']
items.sort(key=lambda x:(ORDER.index(x['type']) if x['type'] in ORDER else 99, x['name']))
data=json.dumps(items,ensure_ascii=False)
tpl=io.open('tools/egypt.tpl.html',encoding='utf-8').read()
io.open('egypt.html','w',encoding='utf-8').write(tpl.replace('__DATA__',data))
from collections import Counter
print('egypt.html:',len(items),'channels',Counter(c['type'] for c in items).most_common())
