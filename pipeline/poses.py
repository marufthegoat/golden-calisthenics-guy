def M(d):  # mirror left-side spec to right
    out=dict(d)
    for k,v in d.items():
        if k.startswith('L'):
            out['R'+k[1:]]=[(a,(-g if a in 'yz' else g)) for a,g in v]
    return out
P1=M({'_fist':'LR','Lclav':[('y',-10)],'Lup':[('z',90),('y',-85)],'Llo':[('x',-92)],'Lhand':[('x',-10)],'Lth':[('y',-5)],'chest':[('x',-4)],'head':[('x',6)]})
P2={'_fist':'LR','spine':[('z',12)],'chest':[('z',14),('x',8)],'head':[('x',12),('z',-14)],
 'Lup':[('z',25),('x',-38),('y',6)],'Llo':[('x',-128)],'Lhand':[('x',-8)],
 'Rup':[('z',-25),('x',-28),('y',-4)],'Rlo':[('x',-140)],'Rhand':[('x',-8)],
 'Lth':[('x',-24),('y',-6)],'Lsn':[('x',20)],'Rth':[('x',16),('y',8)],'Rsn':[('x',22)],'Rft':[('x',-10)]}
P3={'_fist':'LR','spine':[('x',18)],'chest':[('x',6),('z',-8)],'head':[('x',-12)],
 'Lth':[('x',-62)],'Lsn':[('x',72)],'Lft':[('x',-15)],'Rth':[('x',24)],'Rsn':[('x',48)],'Rft':[('x',25)],
 'Rup':[('x',-50),('y',6)],'Rlo':[('x',-95)],'Lup':[('x',48),('y',-16)],'Llo':[('x',-62)]}
P4={'_fist':'LR','spine':[('z',-14)],'chest':[('z',-18),('x',4)],'head':[('x',8),('z',12)],
 'Rclav':[('x',-10)],'Rup':[('x',-70),('z',16)],'Rlo':[('x',-2)],'Rhand':[('x',-6)],
 'Lup':[('z',25),('x',-40),('y',4)],'Llo':[('x',-130)],
 'Lth':[('x',-22),('y',-8)],'Lsn':[('x',25)],'Rth':[('x',18),('y',6)],'Rsn':[('x',20)]}
P5={'_fist':'LR','spine':[('x',26)],'chest':[('x',4)],'head':[('x',-20)],
 'Lth':[('x',-92),('y',-16)],'Lsn':[('x',100)],'Lft':[('x',-10)],'Rth':[('x',-92),('y',16)],'Rsn':[('x',100)],'Rft':[('x',-10)],
 'Lup':[('x',-108),('y',-6)],'Llo':[('x',-6)],'Rup':[('x',-108),('y',6)],'Rlo':[('x',-6)]}

WC={'_fist':'L','_db':'L','Lup':[('x',-8),('y',-4)],'Llo':[('x',-62)],'Lhand':[('x',-58)],'chest':[('x',4)],'head':[('x',10),('z',10)]}

WC2={'_fist':'L','_db':'L','Lup':[('x',-22),('y',-6)],'Llo':[('x',-108)],'Lhand':[('x',-50)],'chest':[('x',4)],'head':[('x',14),('z',8)]}

KW=M({'_fist':'LR','_bar':1,'_twL':-110,'_twR':110,'_rollL':-70,'_rollR':70,'spine':[('x',34)],'chest':[('x',8)],'neck':[('x',-26)],'head':[('x',-40),('z',50)],
 'Lup':[('x',-74),('y',4)],'Llo':[('x',-52)],'Lhand':[('x',-28)],
 'Lth':[('x',-4),('y',-3)],'Lsn':[('x',92)],'Lft':[('x',40)]})

KW3=M({'_fist':'LR','_bar':1,'_twL':-110,'_twR':110,'_rollL':-70,'_rollR':70,'spine':[('x',34)],'chest':[('x',8)],'neck':[('x',-6)],'head':[('x',2),('z',30)],
 'Lup':[('x',-74),('y',4)],'Llo':[('x',-52)],'Lhand':[('x',-28)],
 'Lth':[('x',-4),('y',-3)],'Lsn':[('x',92)],'Lft':[('x',40)]})

P7=M({'_fist':'LR','Lup':[('z',6),('x',-14)],'Llo':[('x',-82)],'Lhand':[('x',-22)],'head':[('x',10)],'Lth':[('y',-4)]})      # palms up wrist curl

# thumbnail: left arm up in front of the lens, body turned away behind it
TH1={'_fist':'LR','spine':[('z',-8),('x',-4)],'chest':[('z',-14),('x',-4)],'neck':[('z',8)],'head':[('z',16),('x',6)],'Lclav':[('z',-8)],'Lup':[('x',-78),('z',-4)],'Llo':[('x',-88)],'Lhand':[('x',-14)],'_twL':0,'Rup':[('x',14),('y',14)],'Rlo':[('x',-62)],'Lth':[('x',-10),('y',-6)],'Rth':[('x',12),('y',8)]}
TH2=dict(TH1,Lup=[('x',-62),('z',10)],Llo=[('x',-108)],_twL=-85)
TH3={'_fist':'LR','spine':[('z',-16)],'chest':[('z',-22),('x',2)],'neck':[('z',14)],'head':[('z',22),('x',4)],'Lclav':[('z',-12)],'Lup':[('x',-74),('z',6)],'Llo':[('x',-22)],'Lhand':[('x',-10)],'_twL':-60,'Rup':[('x',30),('y',16)],'Rlo':[('x',-95)],'Lth':[('x',-14),('y',-6)],'Rth':[('x',14),('y',8)]}
TH4=dict(TH3,Llo=[('x',-34)],Lup=[('x',-70),('z',4)],Lhand=[('x',4)],_twL=-95)
TH5=dict(TH3,Llo=[('x',-48)],Lup=[('x',-62),('z',0)],Lhand=[('x',6)],_twL=-30)

TW=float(__import__('os').environ.get('TW','0'))
# split thumbnail: forearm straight up beside the face
SK={'_fist':'LR','spine':[('x',4)],'chest':[('z',14),('x',4)],'neck':[('x',4)],'head':[('x',6),('z',4)],'Lup':[('x',-66),('y',-6)],'Llo':[('x',-108)],'Lhand':[('x',-2)],'_twL':TW,'Rup':[('y',8),('x',6)],'Rlo':[('x',-14)]}
BG=dict(SK,spine=[('x',-3)],chest=[('z',14),('x',-3)],neck=[('x',0)],head=[('x',2),('z',2)])
# close-up curl for the forearm thumbnail: upper arm forward, forearm rising across the frame, face behind it looking at the weight
CU={'_fist':'LR','spine':[('x',5)],'chest':[('x',6),('z',10)],'neck':[('x',6)],'head':[('x',12),('z',16)],'Lclav':[('x',-2)],'Lup':[('x',-52),('y',-6)],'Llo':[('x',-78)],'Lhand':[('x',-10)],'_twL':0,'Rup':[('y',10)],'Rlo':[('x',-18)]}
CU2=dict(CU,Llo=[('x',-100)],Lup=[('x',-40),('y',-8)])
CU3=dict(CU,Lup=[('x',-66),('y',-4)],Llo=[('x',-70)],head=[('x',4),('z',24)])
def CV(up,lo,tw,hx=10,hz=24,ha=-10,uy=0): return dict(CU,Lup=[('x',up),('y',uy)],Llo=[('x',lo)],Lhand=[('x',ha)],_twL=tw,chest=[('x',8),('z',4)],head=[('x',hx),('z',hz)])
# punch variants for the chained forearm: same punch, arm a little more across the lens so the forearm is the big shape
def PU(up=-62,lo=-48,ha=6,tw=-30,cl=-12,hz=22,hx=4,uz=0,ch=-22): return dict(TH3,Llo=[('x',lo)],Lup=[('x',up),('z',uz)],Lhand=[('x',ha)],_twL=tw,Lclav=[('z',cl)],head=[('z',hz),('x',hx)],chest=[('z',ch),('x',2)])
