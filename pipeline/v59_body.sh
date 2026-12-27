cd /home/claude/yt/b3d/rig; . /tmp/env.sh; P="$POSE_"; C="$CAM_"; T=${T:-pn}; export CUTARM=${CUT-.25,.835}
HALF=200 python3 shoot.py $T "$P" "$C" 2>&1 | grep rror; HALF=200 python3 light.py $T "$P" "$C" 2>&1 | grep rror; cd ..; SC=1.24 HSC=.62 python3 anime_ink.py rig/$T rig/${T}_ink.png 35 2>&1 | tail -1; python3 skin_tone.py rig/$T rig/${T}_ink.png rig/${T}_s.png
