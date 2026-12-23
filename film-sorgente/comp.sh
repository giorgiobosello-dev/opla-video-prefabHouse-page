set -e
G="eq=saturation=0.90:contrast=1.03:brightness=0.008:gamma=1.03,colorbalance=rm=-0.035:bm=0.03:rh=-0.02:bh=0.025"
ffmpeg -v error -y -i a.mp4 -i b.mp4 -i c.mp4 -i d.mp4 -filter_complex "[0]settb=AVTB[a];[1]settb=AVTB[b];[2]settb=AVTB[c];[3]settb=AVTB[d];[a][b]xfade=fade:duration=0.9:offset=4.05[x];[x][c]xfade=fade:duration=0.8:offset=9.50[y];[y][d]xfade=fade:duration=1.0:offset=12.05,format=yuv420p,$G[o]" -map "[o]" -r 30 -c:v libx264 -crf 9 -preset veryfast seq.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 seq.mp4); echo seq $D
F=1.5; O=$(python3 -c "print(round($D-2*$F,3))")
ffmpeg -v error -y -i seq.mp4 -filter_complex "[0]split[p][q];[p]trim=start=$F,setpts=PTS-STARTPTS,settb=AVTB[m];[q]trim=0:$F,setpts=PTS-STARTPTS,settb=AVTB[h];[m][h]xfade=fade:duration=$F:offset=$O,format=yuv420p[o]" -map "[o]" -r 30 -c:v libx264 -crf 9 -preset veryfast loop.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 loop.mp4
