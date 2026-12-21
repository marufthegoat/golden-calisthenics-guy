import re,json,datetime
import data
from statistics import median
src=open('data.py').read()
rows=[r for r in data.rows if r['age']>=14]
for c in {r['ch'] for r in rows}:
    m=median(r['views'] for r in rows if r['ch']==c)
    for r in rows:
        if r['ch']==c: r['x']=round(r['views']/m,2); r['med']=m
def age(a): return f"{a//7} weeks" if a<30 else "1 year+" if a>=365 else f"{a//30} months" if a>=60 else "1 month"
out=[dict(id=r['id'],channel=r['ch'],title=r['title'].replace(' / ',' | '),views=r['views'],score=r['x'],age=age(r['age']),length=r['len'],topic=r['topic'],split_thumb={'Y':'yes','N':'no','?':'not checked'}[r['split']],url='https://www.youtube.com/watch?v='+r['id']) for r in rows]
E='''NPPRJdfrl5U|Yellow Dude|Why you're not losing fat in the areas you want|4400|1 year+
4r5jO5pohbs|Yellow Dude|Get 6-pack abs faster with this simple morning routine|3800|1 year+
_TRnh2ecFsg|Yellow Dude|Quit gym, do calisthenics|3400|1 year+
1KJrELeqq_o|Yellow Dude|Your shoulders need these exercises|3000|1 year+
euMOF0Vwliw|Yellow Dude|Everything you need to know before training calisthenics (at home no weights)|2700|2 years
LR43Ltdl354|Yellow Dude|I did dead hang for 30 days…here's what happened|2600|1 year+
c_iIzKRZ6rA|Yellow Dude|Your grip needs these exercises|2400|1 year+
Uc9hQGqV-DU|Yellow Dude|How to start calisthenics when you're miserable|2400|1 year+
-ensdxFTLGk|Yellow Dude|What happens when you do 100 burpees every day for a month|2400|1 year+
IwCyFcL6Tqg|Yellow Dude|What you REALLY need for home calisthenics (no bar needed)|2300|1 year+
rCaaWX-V62E|Yellow Dude|Your core needs these exercises|2300|1 year+
W7LSURI1zmU|Yellow Dude|3 cardio workouts that don't kill your calisthenics gains|2100|1 year+
K23pTcf0VV4|Yellow Dude|I'll prove you can do handstand push-ups|1900|1 year+
0giOagHj2WM|Yellow Dude|I trained abs for 90 days using only calisthenics, here's what worked|1800|1 year+
glAa9ntJHvE|Yellow Dude|Can 30 minutes a day really change your body|1700|1 year+
PuOJd-v1-H0|Captain Workout|Why Training Your Neck Changes Everything (Neck Workout Explained)|4600|1 year+
QU8mTR5iPLM|Captain Workout|Calisthenics vs Gym: Which Is More Effective?|4100|1 year+
HLMoLbcpiew|Captain Workout|The #1 Method To Lose Belly Fat (NO CARDIO)|3500|1 year+
KfDnMpuSYic|Captain Workout|Want BIGGER forearms? DO THESE (5 Best Forearms Exercises)|3100|1 year+
Ad42rxoFmrY|Captain Workout|I Took Creatine For 365 Days... Here is What Happened.|2800|1 year+
Pj2f5x_ipEg|Captain Workout|Want a Sharper Jawline? Start Here|2000|1 year+
zfA8sF2_QM8|Captain Workout|How to Do Push Ups (STOP These 5 Mistakes!)|1600|1 year+
TaW-98B31AE|Captain Workout|STOP Doing Planks Like This (10 Worst Mistakes)|1500|1 year+
x-Hd8w_yFH0|Captain Workout|How I solved Skinny-Fat (Easily)|1400|7 months
Z4jCQ_RVruY|Gorilla Bum|It's Boring, But It DESTROY Visceral Belly Fat In 14 Days|2400|8 days'''
ex=[dict(zip(['id','channel','title'],l.split('|')[:3]),views=int(l.split('|')[3])*1000,age=l.split('|')[4],url='https://www.youtube.com/watch?v='+l.split('|')[0]) for l in E.split('\n')]
assert not {e['id'] for e in ex}&{o['id'] for o in out}
code=open('build.py').read()
json.dump({'rows':out,'meta':[{'label':'data.py','value':src,'type':'code','lang':'python'}]},open('videos.json','w'))
json.dump({'rows':ex,'meta':[{'label':'Input','value':'YouTube channel pages sorted by Popular'}]},open('extra.json','w'))
print(len(out),len(ex),{c:(sum(o['channel']==c for o in out),next(r['med'] for r in rows if r['ch']==c)) for c in {o['channel'] for o in out}})
