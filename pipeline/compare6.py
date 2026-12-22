# v5 (left) against v6 (right), then the same close-ups from both
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
fp=subprocess.run("fc-list | grep -i anton | head -1 | cut -d: -f1",shell=True,capture_output=True,text=True).stdout.strip(); F=lambda n:ImageFont.truetype(fp,n)
L={(n,k):cv2.cvtColor(cv2.imread(f'{n}_{k}.png'),cv2.COLOR_BGR2RGB) for n in('v5','v6') for k in('front','34','side','back')}
hw=1800; sh=lambda n:(lambda s:cv2.resize(s,(hw,int(hw*s.shape[0]/s.shape[1])),interpolation=cv2.INTER_AREA))(np.hstack([L[n,k][:,190:1310] for k in('front','34','side','back')]))
a,b=sh('v5'),sh('v6'); h=a.shape[0]; im=Image.new('RGB',(2*hw+40,h+110),'#f1eee9'); d=ImageDraw.Draw(im)
for i,(s,t) in enumerate(((a,'V5'),(b,'V6'))): im.paste(Image.fromarray(s),(i*(hw+40),110)); d.text((i*(hw+40)+hw/2,22),t,font=F(64),fill='#17100e',anchor='mt')
d.rectangle((hw+17,20,hw+22,h+90),fill='#17100e'); im.save('Model_v5_vs_v6.png')
C=[('front',440,40,620),('front',440,780,620),('34',400,1900,900),('back',440,560,620)]; w=700
im=Image.new('RGB',(4*w+3*20+130,2*w+20),'#f1eee9'); d=ImageDraw.Draw(im)
for r,n in enumerate(('v5','v6')):
    d.text((65,r*(w+20)+w/2),n.upper(),font=F(72),fill='#17100e',anchor='mm')
    for j,(k,x,y,z) in enumerate(C): im.paste(Image.fromarray(cv2.resize(L[n,k][y:y+z,x:x+z],(w,w),interpolation=cv2.INTER_AREA)),(130+j*(w+20),r*(w+20)))
im.save('Model_v5_vs_v6_closeups.png')
