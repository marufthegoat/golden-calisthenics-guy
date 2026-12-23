for v in ${V:-front 34 side back}; do python3 cel7_draw.py $v v7_$v.png || exit 1; done
