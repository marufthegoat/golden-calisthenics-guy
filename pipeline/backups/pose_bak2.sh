# posr NAME "POSEDICT" "CAMDICT"
posr(){
HS=$(grep -o "rh \$1_\$v \$v \$BY \"[^\"]*\"" views_top.sh | sed 's/^rh \$1_\$v \$v \$BY "//; s/"$//')
SETS=$(grep -o "RIM=None.*\$4};" rawhead.sh | sed "s/\$4};//; s/(0.75,\$3,0.35)/(0.75,0.55,0.35)/")
python3 -c "
exec(open('poses.py').read());import sys;sys.argv=['x','--','$1.png','front'];$SETS$HS};POSE=$2;CAM=$3;RES=(1600,1600);${PAL}
exec(open('render.py').read())" 2>&1 | grep -E "islands|hands|wrist|posed|rror|Trace|line [0-9]" | head -8
[ -n "$TONEFIX" ] && python3 tonefix.py $1 $TONEFIX
LGROUP=1 SMALLA=4000 LW=2 python3 lines2.py $1 $1L.png 0.1 none 40,40,43 9 0
python3 hairlines.py $1 $1L.png $1_final.png
}
