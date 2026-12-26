cd /home/claude/yt/b3d/rig; export ARM=1.04,.95,.70,.88
P="CV(-72,-52,-14,14,22)"; C="{'az':80,'el':0,'pos':(.58,-.385,1.312),'look':(.12,-.355,1.433),'lens':23,'roll':0,'res':(2240,1260)}"
python3 shoot.py cu "$P" "$C" 2>&1 | grep -E "rror"; python3 light.py cu "$P" "$C" 2>&1 | grep rror; cd ..; SC=.75 HSC=.62 python3 anime_ink.py rig/cu rig/cu_ink.png 80 2>&1 | tail -1; python3 skin_tone.py rig/cu rig/cu_ink.png rig/cu_s.png
