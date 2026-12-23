cd /home/claude/work/v3
while pgrep -f "anim.py" >/dev/null; do sleep 5; done
S(){ [ -f out/$1-$2.png ] || python3 amb.py -- setting=$1 mood=$2 w=1440 h=810 spp=30 thr=.07 out=out/$1-$2.png 2>&1 | grep -E "^T |rror:"; }
S campagna tramonto; S campagna notte
python3 enter.py -- w=1120 h=630 spp=13 thr=.14 2>&1 | grep -E "^T |rror:"
python3 interni.py -- w=1400 h=875 spp=56 thr=.05 v=living,cucina,camera,bagno 2>&1 | grep -E "^T |rror:"
S mare tramonto; S montagna giorno; S giardino giorno; S mare notte; S montagna notte; S giardino notte; S campagna giorno; S campagna mattina; S mare giorno; S giardino tramonto; S montagna tramonto
echo FINE
