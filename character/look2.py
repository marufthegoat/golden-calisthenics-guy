# fast clay check: python3 look2.py out.png "[(pose,pos,look,lens),...]"
import sys,os
A=eval(open('/tmp/shots.txt').read()); import subprocess,cv2,numpy as np; I=[]
for i,(p,a,b,l) in enumerate(A): subprocess.run(['python3','shoot.py','q%d'%i,p,str({'az':0,'el':0,'pos':a,'look':b,'lens':l,'res':(640,640)})],env=dict(os.environ,QUICK='1',CLAY='1'),capture_output=True); I.append(cv2.imread('q%d.png'%i))
n=int(sys.argv[2]); I+=[I[0]*0]*(-len(I)%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
