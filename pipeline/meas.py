import cv2,numpy as np,json,sys
def torso(b):
    i=cv2.imread(b+'_id.png').astype(int); N=[str(n).lower() for n in json.load(open(b+'_ids.json'))]; x=np.round((i[...,2]-4)/8).astype(int)+32*np.round((i[...,1]-4)/8).astype(int)+1024*np.round((np.maximum(i[...,0],4)-4)/8).astype(int); x[i.sum(2)<8]=0
    arm=np.isin(x,[k+1 for k,n in enumerate(N) if any(t in n for t in('brach','carpi','digit','pollicis','hand','radius','ulna','triceps','pronator','palmaris','anconeus','supinator'))]); fg=(x>0)&~arm
    return x,N,fg,arm
if __name__=='__main__':
    for b in sys.argv[1:]:
        x,N,fg,arm=torso(b); r=[]
        for y in range(1100,1530,40): c=np.where(fg[y])[0]; r.append(int(c.max()-c.min()))
        f=[]
        for y in range(1150,1550,50): a=np.where(arm[y,:850])[0]; f.append(int(a.max()-a.min()) if len(a) else 0)
        print(b,'torso px y1100..',r,'min',min(r),'| forearm px y1150..',f)
