# flat hair paint from the shine pass: three quiet tones, light from his right
import numpy as np,cv2
BASE,T1,T2='#0a0b0f','#151821','#282e3c'
def level(h,nr):                                                                  # h: shine pass 0..1 (streaks, broad light, partings) ; nr: how much the surface faces screen right, -1..1
    return (h[...,0]-.5)*8*.92+h[...,1]*4*np.clip(.84-.42*nr,.48,1.25)+(h[...,2]-.5)*4*1.25
CUT=(1.00,2.12)
