cd /home/claude/work/v3
while pgrep -f "bash queue.sh" >/dev/null || pgrep -f "bash queue[35].sh" >/dev/null; do sleep 8; done
[ -f out/tex_legno_scuro.png ] || python3 texs.py; [ -f out/pv.png ] || python3 pv.py; python3 film2.py; echo FINE4
