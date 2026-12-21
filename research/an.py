from data import *; import re,collections
for c in dict.fromkeys(r['ch'] for r in rows):
    s=[r for r in rows if r['ch']==c]; print(c,len(s),s[0]['med'],max(r['views'] for r in s), 'top share',round(max(r['views'] for r in s)/sum(r['views'] for r in s),2), 'hits>=3x',sum(r['x']>=3 for r in s))
print(len(rows),len({r['id'] for r in rows}))
def tab(n,f,R=rows):
    d=collections.defaultdict(list)
    for r in R: d[f(r)].append(r)
    print('\n##',n)
    for k,v in sorted(d.items(),key=lambda k:-median(r['x'] for r in k[1])): print(f"{str(k):28} n={len(v):3} ch={len({r['ch'] for r in v})} med={median(r['x'] for r in v):.2f} hit3={sum(r['x']>=3 for r in v)} flop.5={sum(r['x']<=.5 for r in v)}")
tab('topic',lambda r:r['topic'])
P={'wrong/stop/mistake':r"wrong|\bstop (doing|eating)|mistake|don't do|just (ego|bicep)|problem with|decorative",'lazy/boring/easy':r'laz|boring|easy way','what happens/does':r'what .*(happens|does|do to)|here\'s what','how to':r'^how (to|i)\b','why':r'^why','number':r'\d','secret/truth/real':r'secret|truth|\breal\b','ONLY/caps word':r'\b(ONLY|THESE|FAST|WORSE|EVERYTHING|FOREVER|FINALLY|NEVER|WAY|WRONG)\b','belly fat':'belly fat','parenthetical':r'\(','named exercise':r'push-?ups?|pull-?up|plank|squat|hang|burpee|handstand|sit-up'}
for k,p in P.items():
    fl=0 if 'caps' in k else re.I
    a=[r for r in rows if re.search(p,r['title'],fl)]; b=[r for r in rows if r not in a]
    print(f"{k:22} n={len(a):3} med={median(r['x'] for r in a):.2f} vs {median(r['x'] for r in b):.2f} hit3={sum(r['x']>=3 for r in a)/len(a):.0%} vs {sum(r['x']>=3 for r in b)/len(b):.0%}")
tab('split',lambda r:r['split'],[r for r in rows if r['ch'] in('Captain Workout','Bro Pump','Gorilla Bum')])
for c in('Captain Workout','Bro Pump','Gorilla Bum'): tab('split '+c,lambda r:r['split'],[r for r in rows if r['ch']==c])
def w(r): n=len(r['title'].split()); return '<=6' if n<=6 else '7-9' if n<=9 else '10+'
tab('title words',w)
print('\nTOP');[print(r['x'],r['views'],r['ch'],r['title']) for r in sorted(rows,key=lambda r:-r['x'])[:22]]
