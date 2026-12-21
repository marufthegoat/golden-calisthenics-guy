import cv2,json,numpy as np,sys
for f in sys.argv[1:]:
  ids=json.load(open(f+'_ids.json')); a=cv2.imread(f+'_id.png').astype(int)
  key=(a[...,2]//8)+((a[...,1]//8)<<5)+((a[...,0]//8)<<10); img=cv2.imread(f+'.png').astype(float).mean(2)
  H=np.isin(key,[i+1 for i,n in enumerate(ids) if n=='HeadMerged']); C=np.isin(key,[i+1 for i,n in enumerate(ids) if 'pectoralis' in str(n).lower() or 'deltoid' in str(n).lower()])
  N=np.isin(key,[i+1 for i,n in enumerate(ids) if 'sternocleido' in str(n).lower() or n=='NeckFill'])
  print(f,'head',round(img[H].mean(),1),'p90',round(np.percentile(img[H],90),1),'| neck',round(img[N].mean(),1),'| chest+delt',round(img[C].mean(),1),'p90',round(np.percentile(img[C],90),1))
