# clay previews with the dumbbell sketched on: python3 look3.py out.png COLS   (/tmp/shots.txt: [(pose,pos,look,lens),...])
import sys,os,json,subprocess,cv2,numpy as np
A=eval(open('/tmp/shots.txt').read()); I=[]
for i,(p,a,b,l) in enumerate(A):
    r=subprocess.run(['python3','shoot.py','q%d'%i,p,str({'az':0,'el':0,'pos':a,'look':b,'lens':l,'res':(768,432)})],env=dict(os.environ,QUICK='1',CLAY='1'),capture_output=True,text=True)
    if not os.path.exists('q%d_pts.json'%i): print(r.stderr[-600:])
    im=cv2.imread('q%d.png'%i); J=json.load(open('q%d_pts.json'%i)); G=J['_grip']; s=1 if J['_near']>0 else -1
    for d in(60,120): cv2.polylines(im,[np.int32(G[str(s*d)]['82'])],1,(0,0,255),2); cv2.polylines(im,[np.int32(G[str(-s*d)]['82'])],1,(200,120,0),1)
    for n,c in(('Llo',(0,200,0)),('Lhand',(0,200,200))): cv2.circle(im,tuple(np.int32(J[n])),5,c,-1)
    cv2.putText(im,str(i),(8,30),0,1,(0,0,255),2); I.append(im)
n=int(sys.argv[2]); I+=[I[0]*0]*(-len(I)%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
