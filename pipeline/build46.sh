cd /home/claude/yt/b3d/clean; export GOLD=1
MARKS=1 python3 redraw46.py f1m.png f1a.png; python3 redraw46.py Character_gold_oldshade.png f1b.png
python3 ../props_steel.py /home/claude/repo/renders/base/dg.png /home/claude/repo/renders/base/dg /tmp/dg_steel.png
cd .. && python3 layout.py '{"src":"clean/f1m.png","alpha":"clean/f1a.png","s":0.47,"head":[892,170],"fitw":412,"ty":218,"margin":67,"fx":920,"fy":365,"bg":"blue","shc":"0.02,0.06,0.16","grad":"0.78,0.85,0.95","env":{"STACK":1,"LINEH":0.93}}' clean/base46.png >/dev/null && LFS=62 python3 tagarrow.py clean/base46.png clean/Thumbnail_v46.png 244 651 "20 MUSCLES" 391 634 620 718 845 640
