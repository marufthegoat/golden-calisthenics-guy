# full-body gold model with the leaner calisthenics build (Dec 24): bash stand_gold2.sh view [prefix]
source goldfore.env; P=${2:-s3}
HS=$(grep -o "rh \$1_\$v \$v \$BY \"[^\"]*\"" views_top.sh | sed 's/^rh \$1_\$v \$v \$BY "//; s/"$//')
V=$1; TL=None; [ $V = back ] && TL=2.2   # only the back view needs the lower traps lifted; elsewhere it makes a hump
BY=0.55; [ $V = back ] && BY=-0.55
SETS=$(grep -o "RIM=None.*\$4};" rawhead.sh | sed "s/\$4};//; s/(0.75,\$3,0.35)/(0.75,$BY,0.35)/")
PAL=$(echo "$PAL" | sed "s/(0.75,0.55,0.35)/(0.75,$BY,0.35)/g")
FIX=${FIX:-"SAVEB='/home/claude/yt/b3d/rig/rest6b.blend';PECFLAT=(1.262,0.35);PROP=(0.14,0.180,0.165,1.08,0.90,0.18,1.0);OBLG=(0.128,0.02,-0.001,0.95,1.20);ARMX=(0.30,1.0,0.24,0.40);HIDEP=HIDEP+['abdominal part of left pec','abdominal part of right pec'];UPPER=2.30;DELTF=1.15;TRAPF=1.05;LATF=1.15;TRAPUP=0.60;HANDSPLIT=1;PECF=1.40;LEGF=1.35;GLUTE=(-0.03,0.90,0.13);TRAPLOW=$TL;INFLATE=0.0086;SHORTS=dict(fit=1,top=0.974,bot=0.665,zc=0.835,hipb=-0.045,off=0.006,wbo=0.0015,flare=0.0,lift=0.04,cols=['#0b0b0d','#131418','#131418','#191a1f']);ARMX=(0.34,1.0,0.24,0.40);"}
python3 -c "
import sys;sys.argv=['x','--','${P}_$V.png','$V'];$SETS$HS};RES=(1700,3400);${PAL}$FIX
exec(open('render.py').read())" 2>&1 | grep -E "rror|Trace|line [0-9]|npass"
