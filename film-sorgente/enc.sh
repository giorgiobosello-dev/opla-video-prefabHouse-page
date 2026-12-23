set -e
U="unsharp=5:5:0.55:3:3:0.2,noise=c0s=7:c0f=t+u,vignette=PI/7"
( ffmpeg -v error -y -i loop.mp4 -an -vf "crop=1344:756,scale=1920:1080:flags=lanczos,$U" -c:v libx264 -preset slow -crf 25 -maxrate 5200k -bufsize 9000k -profile:v high -pix_fmt yuv420p -g 60 -movflags +faststart spot-1080.mp4 ) &
( ffmpeg -v error -y -i loop.mp4 -an -vf "crop=1344:756,scale=1280:720:flags=lanczos,$U" -c:v libx264 -preset slow -crf 26 -maxrate 2600k -bufsize 5000k -profile:v high -pix_fmt yuv420p -g 60 -movflags +faststart spot-720.mp4 ) &
wait
# verticale
G="eq=saturation=0.90:contrast=1.03:brightness=0.008:gamma=1.03,colorbalance=rm=-0.035:bm=0.03:rh=-0.02:bh=0.025"
ffmpeg -v error -y -i a.mp4 -i b.mp4 -i c.mp4 -i d.mp4 -filter_complex "[0]crop=432:768:'468-20*t':0,settb=AVTB[a];[1]crop=432:768:'120+560*(0.5-0.5*cos(3.14159*min(1,max(0,(t-0.6)/5.0))))':0,settb=AVTB[b];[2]crop=432:768:'470+8*t':0,settb=AVTB[c];[3]crop=432:768:'410-4*t':0,settb=AVTB[d];[a][b]xfade=fade:duration=0.9:offset=4.05[x];[x][c]xfade=fade:duration=0.8:offset=9.50[y];[y][d]xfade=fade:duration=1.0:offset=12.05,format=yuv420p,$G[o]" -map "[o]" -r 30 -c:v libx264 -crf 9 -preset veryfast seqm.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 seqm.mp4); F=1.5; O=$(python3 -c "print(round($D-2*$F,3))")
ffmpeg -v error -y -i seqm.mp4 -filter_complex "[0]split[p][q];[p]trim=start=$F,setpts=PTS-STARTPTS,settb=AVTB[m];[q]trim=0:$F,setpts=PTS-STARTPTS,settb=AVTB[h];[m][h]xfade=fade:duration=$F:offset=$O,scale=720:1280:flags=lanczos,$U,format=yuv420p[o]" -map "[o]" -r 30 -c:v libx264 -preset slow -crf 26 -maxrate 2600k -bufsize 5000k -g 60 -movflags +faststart spot-m.mp4
