cd /home/claude/yt/b3d/clean; export GOLD=1
MARKS=1 python3 redraw48.py i1m.png i1a.png; python3 redraw48.py Character_gold_refined.png i1b.png
python3 ../props_steel.py /home/claude/repo/renders/base/dg.png /home/claude/repo/renders/base/dg /tmp/dg_steel.png
cd .. && python3 layout.py '{"src":"clean/i1m.png","alpha":"clean/i1a.png","s":0.47,"head":[892,170],"fitw":412,"ty":218,"margin":67,"fx":920,"fy":365,"bg":"blue","shc":"0.02,0.06,0.16","grad":"0.78,0.85,0.95","env":{"STACK":1,"LINEH":0.93}}' clean/base48.png >/dev/null && LFS=62 python3 tagarrow.py clean/base48.png clean/Thumbnail_v48.png 244 651 "20 MUSCLES" 391 634 620 718 845 640
