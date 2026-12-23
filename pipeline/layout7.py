import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
fp=subprocess.run("fc-list | grep -i anton | head -1 | cut -d: -f1",shell=True,capture_output=True,text=True).stdout.strip()
T=[cv2.cvtColor(cv2.imread(f'v7_{k}.png')[:,190:1310],cv2.COLOR_BGR2RGB) for k in ('front','34','side','back')]; s=cv2.resize(np.hstack(T),None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA); h,w=s.shape[:2]
im=Image.new('RGB',(w,h+230),'#f1eee9'); im.paste(Image.fromarray(s),(0,90)); d=ImageDraw.Draw(im); F=ImageFont.truetype(fp,46); cw=w//4
for i,t in enumerate(('FRONT','3/4','SIDE','BACK')): d.text((cw*i+cw*.42,24),t,font=F,fill='#17100e',anchor='mt')
x=60
for n,c in (('SKIN','#dcb193'),('SHADOW','#94665f'),('BLACK','#141117'),('HAIR','#141419'),('HAIR SHINE','#6a7386'),('SHORTS','#1b1c23'),('EYES','#ffffff'),('MUSCLE RED','#cf2f2c'),('LINE','#150d0d')):
    d.rectangle((x,h+128,x+62,h+190),fill=c,outline='#17100e',width=4); d.text((x+76,h+159),f'{n}  {c}',font=ImageFont.truetype(fp,22),fill='#17100e',anchor='lm'); x+=(w-90)//9
im.save('Model_v7_turnaround.png'); im.resize((1500,int(im.height*1500/im.width))).save('/tmp/f.png')
