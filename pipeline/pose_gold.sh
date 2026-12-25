# posed gold model passes: bash pose_gold.sh name POSE "CAMDICT"
source goldfore.env
HS=$(grep -o "rh \$1_\$v \$v \$BY \"[^\"]*\"" views_top.sh | sed 's/^rh \$1_\$v \$v \$BY "//; s/"$//')
SETS=$(grep -o "RIM=None.*\$4};" rawhead.sh | sed "s/\$4};//; s/(0.75,\$3,0.35)/(0.75,0.55,0.35)/")
python3 -c "
exec(open('poses.py').read());import sys;sys.argv=['x','--','$1.png','front'];$SETS$HS};POSE=$2;CAM=$3;RES=(2200,2600);${PAL}
exec(open('render.py').read())" 2>&1 | grep -E "rror|Trace|line [0-9]|npass"
