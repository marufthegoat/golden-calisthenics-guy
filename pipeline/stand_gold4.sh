# full-body gold model with the leaner calisthenics build (Dec 24): bash stand_gold2.sh view [prefix]
source goldfore.env; P=${2:-s3}
HS=$(grep -o "rh \$1_\$v \$v \$BY \"[^\"]*\"" views_top.sh | sed 's/^rh \$1_\$v \$v \$BY "//; s/"$//')
V=$1; TL=None; [ $V = back ] && TL=1.1   # only the back view needs the lower traps lifted; elsewhere it makes a hump
BY=0.55; [ $V = back ] && BY=-0.55
SETS=$(grep -o "RIM=None.*\$4};" rawhead.sh | sed "s/\$4};//; s/(0.75,\$3,0.35)/(0.75,$BY,0.35)/")
PAL=$(echo "$PAL" | sed "s/(0.75,0.55,0.35)/(0.75,$BY,0.35)/g")
FIX=${FIX:-"PECFLAT=(1.262,0.35);PROP=(0.14,0.212,0.165,1.08,0.90,0.16,1.0);OBLG=(0.128,0.02,-0.001,0.95,1.20);ARMX=(0.30,1.0,0.24,0.40);HIDEP=HIDEP+['abdominal part of left pec','abdominal part of right pec'];UPPER=1.10;DELTF=0.18;TRAPF=0.30;LATF=0.35;PECF=0.65;LEGF=0.40;GLUTE=(-0.03,0.90,0.13);TRAPLOW=$TL;INFLATE=0.0086;ARMX=(0.16,1.0,0.24,0.40);"}
python3 -c "
import sys;sys.argv=['x','--','${P}_$V.png','$V'];$SETS$HS};RES=(1700,3400);${PAL}$FIX
exec(open('render.py').read())" 2>&1 | grep -E "rror|Trace|line [0-9]|npass"
