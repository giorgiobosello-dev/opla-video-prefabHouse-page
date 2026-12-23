set -e
# taglio: s d zoomcrop slow
mk(){ ffmpeg -v error -y -ss $2 -t $3 -i src.mp4 -an -vf "$4,scale=1344:768:flags=lanczos,minterpolate=fps=$5:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,setpts=N/30/TB,fps=30" -c:v libx264 -crf 10 -preset veryfast $1.mp4; }
mk a 0.05 3.42 "crop=iw*0.76:ih*0.76:iw*0.10:0" 44 &
mk b 3.58 4.30 "null" 44 &
wait
mk c 8.10 2.75 "null" 40 &
mk d 10.96 4.08 "null" 44 &
wait
