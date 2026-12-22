# posr NAME "POSEDICT" "CAMDICT"
posr(){
HS=$(grep -o "rh \$1_\$v \$v \$BY \"[^\"]*\"" views_top.sh | sed 's/^rh \$1_\$v \$v \$BY "//; s/"$//')
SETS=$(grep -o "RIM=None.*\$4};" rawhead.sh | sed "s/\$4};//; s/(0.75,\$3,0.35)/(0.75,0.55,0.35)/")
python3 -c "
exec(open('poses.py').read());import sys;sys.argv=['x','--','$1.png','front'];$SETS$HS};POSE=$2;CAM=$3;RES=(3200,1800);SAVEB='$1.blend';${PAL}
exec(open('render.py').read())" 2>&1 | grep -E "anat|joints|bench|forearm parts|eye|headbb|shorts|islands|hands|wrist|posed|rror|Trace|line [0-9]" | tail -12
python3 tonefix.py $1 ${TONEFIX:-11}
CMIN=${CMIN:-220} LGROUP=1 CREASEC=${LC:-3,14,26} CREASEX=0 SMALLA=4000 LW=4 python3 lines2.py $1 $1L.png 0.05 abs ${LC:-3,14,26} 9 0
python3 hairlines.py $1 $1L.png $1_final.png
python3 eyeglow.py $1 $1_final.png ${EYEGLOW:-1.0}
}
