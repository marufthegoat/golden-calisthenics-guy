# usage: colr NAME VIEW "MUSLIST" "BACKCOL" "RIM" "LINEC" "CREASEC"
colr(){
python3 - "$1" "$2" "$3" "$4" "$5" "$8" <<'PY'
import sys,re
name,view,mus,back,rim=sys.argv[1:6]
s=open('rawhead.sh').read()
s=s.replace("MUS=['#000000','#040405','#08080a','#0e0f11','#16171a','#22242a','#363940']","MUS="+mus)
s=s.replace("'#16181d')","'"+back+"')",1)
s=s.replace("RIM=None","RIM="+("None" if rim=="None" else "'"+rim+"'"))
s=s.replace("rh(){","rhc(){")
if len(sys.argv)>6 and sys.argv[6]=='weak': s=s.replace('INFLATE=0.0065','INFLATE=0.0025').replace('UPPER=2.4','UPPER=1.3')
open('rawcolor.sh','w').write(s)
PY
source rawcolor.sh
case $2 in back) BY=-0.55;; *) BY=0.55;; esac
HS=$(grep -o "rh \$1_\$v \$v \$BY \"[^\"]*\"" views_top.sh | sed 's/^rh \$1_\$v \$v \$BY "//; s/"$//')
rhc $1 $2 $BY "$HS"
if [ $2 = front ]; then CR="0.03 box480:720:700:1060"; else CR="0.1 none"; fi
[ -n "$TONEFIX" ] && python3 tonefix.py $1 $TONEFIX
env ${LGR} CREASEC=$7 CREASEX=600 SMALLA=4000 LW=2 python3 lines2.py $1 $1L.png $CR $6 9 0
python3 hairlines.py $1 $1L.png $1_final.png
}
