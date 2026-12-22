export RS=${RS:-1600,900} CAMP="{'az':101,'el':9,'lens':28,'dist':0.86,'off':(0.12,0.00,-0.160)}"
python3 cel5_pose.py eg.blend /tmp/v5 2>&1 | grep -E "rror:|line [0-9]+, in|pose done"
