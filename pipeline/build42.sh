source goldfore.env; sed -i "s/SAVEB=\"\$1.blend\"/SAVEB='\$1.blend'/" pose_wide.sh; source pose_wide.sh
CAMW="{'az':103,'el':8,'lens':20,'tgt':'HeadMerged','rad':0.283,'off':(0.15,-0.31,-0.215)}"
P0="$PAL"
posr eg KW3 "$CAMW"
export PAL="$P0 ${FOREPAL%);}"; PAL="${PAL},anat=1);HANDS3D.update(cut=9,hidemed=9);"
posr er KW3 "$CAMW"
