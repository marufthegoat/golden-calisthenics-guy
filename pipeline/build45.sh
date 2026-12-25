cd /home/claude/yt/b3d/clean; export GOLD=1
MARKS=1 python3 redraw44.py e1m.png e1a.png; python3 redraw44.py Character_gold_clean.png e1b.png
cd .. && python3 layout.py '{"src":"clean/e1m.png","alpha":"clean/e1a.png","s":0.47,"head":[892,170],"fitw":412,"ty":218,"margin":67,"fx":920,"fy":365,"bg":"blue","shc":"0.02,0.06,0.16","grad":"0.78,0.85,0.95","env":{"STACK":1,"LINEH":0.93}}' clean/base45.png >/dev/null && LFS=62 python3 tagarrow.py clean/base45.png clean/Thumbnail_v45.png 244 651 "20 MUSCLES" 391 634 620 718 845 640
