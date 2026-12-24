export AZ=46 EL=17 CT="(.03,-.28,1.405)" DI=2.28
RS=2560,1440 python3 render8.py $@ 2>&1 | grep -E "Error|line " ; python3 ink9.py still $@
