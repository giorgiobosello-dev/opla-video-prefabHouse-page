cd /home/claude/work/v3
while pgrep -f "bash queue.sh" >/dev/null; do sleep 5; done
for x in "montagna giorno" "montagna notte" "giardino giorno"; do set -- $x; python3 amb.py -- setting=$1 mood=$2 w=1440 h=810 spp=30 thr=.07 out=out/$1-$2.png 2>&1 | grep -E "^T |rror:"; done; echo FINE5
