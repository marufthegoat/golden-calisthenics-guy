source goldfore.env
HS=$(grep -o "rh \$1_\$v \$v \$BY \"[^\"]*\"" views_top.sh | sed 's/^rh \$1_\$v \$v \$BY "//; s/"$//')
SETS=$(grep -o "RIM=None.*\$4};" rawhead.sh | sed "s/\$4};//; s/(0.75,\$3,0.35)/(0.75,0.55,0.35)/")
python3 -c "
exec(open('poses.py').read());import sys,os;sys.argv=['x','--','scout.png','front'];$SETS$HS};POSE=${POSEN:-KW3};CAM={'az':80,'el':10,'lens':20,'tgt':'HeadMerged','rad':0.5,'off':(0.25,-0.17,-0.26)};RES=(960,540);${PAL}
$FOREPAL
CAMS=$1
exec(open('render.py').read())" 2>&1 | grep -E "rror|Trace|line [0-9]|CAMDBG" | tail
