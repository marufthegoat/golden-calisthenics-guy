# full-body gold model, standing, toon + id + normal passes: bash stand_gold.sh view  -> st_<view>.png, _id, _n
source goldfore.env
HS=$(grep -o "rh \$1_\$v \$v \$BY \"[^\"]*\"" views_top.sh | sed 's/^rh \$1_\$v \$v \$BY "//; s/"$//')
V=$1; BY=0.55; [ $V = back ] && BY=-0.55
SETS=$(grep -o "RIM=None.*\$4};" rawhead.sh | sed "s/\$4};//; s/(0.75,\$3,0.35)/(0.75,$BY,0.35)/")
PAL=$(echo "$PAL" | sed "s/(0.75,0.55,0.35)/(0.75,$BY,0.35)/g")
python3 -c "
import sys;sys.argv=['x','--','st_$V.png','$V'];$SETS$HS};RES=(1700,3400);${PAL}
exec(open('render.py').read())" 2>&1 | grep -E "rror|Trace|line [0-9]|render |pass"
