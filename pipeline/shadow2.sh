sh2(){ # out view extra HR
python3 -c "
import sys;sys.argv=['x','--','$1.png','$2'];BONE=None;RIM=None;INFLATE=0.0065;PROP=(0.11,0.09,0.22,1.08,0.90,0.09,1.01);UPPER=2.4;ABS=0.15;LEGF=0.6;$3
BONE=MUS;exec(open('render.py').read())" 2>&1 | grep -E "proportions|rror|abort"
if [ "$2" = front ]; then SMALLA=4000 LW=2 python3 lines2.py $1 $1L.png 0.03 box480:720:700:1060 40,40,43 9 $4; else SMALLA=4000 LW=2 python3 lines2.py $1 $1L.png 0.1 none 40,40,43 9 $4; fi
}
