run(){ # name rimhex lineBGR rimRGB glow
python3 -c "
import sys;sys.argv=['x','--','$1.png','front'];MUS=['#000000','#08080a','#16171a','#34363d'];BONE=MUS;RIM='$2';INFLATE=0.0065;$5exec(open('render.py').read())" 2>&1 | grep -E "rror|abort"
python3 lines2.py $1 $1L.png 0.05 all $3 9 345
python3 smoothface2.py $1 $1L.png $1S.png 345 front $4
}
