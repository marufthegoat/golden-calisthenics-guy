import re, json, time
from svgpathtools import parse_path
s=open('svgsrc/m.svg').read()
d=re.search(r'id="path5636"',s)
blk=s[s.rfind('<path',0,d.start()):s.find('/>',d.start())]
dd=re.search(r'\sd="([^"]*)"',blk).group(1)
t=time.time(); p=parse_path(dd); print('parsed',len(p),time.time()-t)
subs=p.continuous_subpaths(); print('subpaths',len(subs))
out=[]
for sp in subs:
    x0,x1,y0,y1=sp.bbox()
    out.append([x0,x1,y0,y1,sp.d()])
json.dump(out,open('subs.json','w'))
body=re.search(r'id="path7675"',s); bb=s[s.rfind('<path',0,body.start()):s.find('/>',body.start())]
bp=parse_path(re.search(r'\sd="([^"]*)"',bb).group(1)); print('body bbox',bp.bbox())
open('body_d.txt','w').write(bp.d())
