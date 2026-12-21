import cv2,json,numpy as np
from collections import Counter
ids=json.load(open('m2_back_ids.json')); a=cv2.imread('m2_back_id.png').astype(int)
key=(a[...,2]//8)+((a[...,1]//8)<<5)+((a[...,0]//8)<<10)
c=Counter(key[250:330,700:780].ravel().tolist()); print([(ids[k-1] if 0<k<=len(ids) else k,n) for k,n in c.most_common(6)])
