export AZ=58 EL=19 CT="(.05,-.27,1.44)" DI=2.12
python3 render8.py $@ 2>&1 | grep -E "Error|line " ; python3 ink8.py fr $@
