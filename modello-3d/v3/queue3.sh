cd /home/claude/work/v3; sleep 30; while pgrep -f "queue.sh|texs.py|pv.py" >/dev/null; do sleep 10; done
mkdir -p enter51; for i in $(seq 0 25); do a=$(printf %03d $i); b=$(printf %03d $((i*2))); [ -f enter51/e$b.png ] || cp enter/e$a.png enter51/e$b.png; done
python3 enter.py -- E=51 od=/home/claude/work/v3/enter51 w=1120 h=630 spp=13 thr=.14; echo FINE3
python3 film2.py
