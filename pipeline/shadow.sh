sh_run(){ # out view extra
python3 -c "
import sys;sys.argv=['x','--','$1.png','$2'];MUS=['#000000','#08080a','#16171a','#34363d'];BONE=MUS;RIM='#3d4049';INFLATE=0.0065;$3exec(open('render.py').read())" 2>&1 | grep -E "proportions|rror|abort"
if [ "$2" = front ]; then python3 lines2.py $1 $1L.png 0.05 all 58,58,58 9 $4; else python3 lines2.py $1 $1L.png 0.1 none 58,58,58 9 $4; fi
python3 smoothface2.py $1 $1L.png $1S.png $4 $2 0,0,0
}
