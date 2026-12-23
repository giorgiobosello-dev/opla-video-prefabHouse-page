import sys,time; sys.path.insert(0,'/home/claude/work/v3')
import amb as A; from env import *; import house as HO
reset(); h,ex=A.build('campagna','giorno'); g=G('pv'); t=g.sep(g.tc()); ln=lambda v,n:g.math('LESS_THAN',g.math('FRACT',g.math('MULTIPLY',v,n)),.04)
g.bsdf(color=g.mix(g.math('MAXIMUM',ln(t[0],6.),ln(t[1],6.)),(.006,.010,.022,1),(.10,.11,.13,1)),rough=.10,coat=1.,spec=.5); al=simple('allum',(.55,.56,.58),.35,1.)
for s in (1,-1):
    e=empty('pv',(0,0,.17),h.wings[s].roof)
    for i in range(5):
        x=.32+i*1.08; box('p',x,x+1.04,.18,1.92,.0,.035,g.m,e,.003); box('pf',x-.008,x+1.048,.172,1.928,-.01,.030,al,e,.002)
        for y in (.4,1.6): box('st',x+.1,x+.94,y,y+.04,-.05,-.01,al,e)
camera((-8.6,-7.2,5.2),(2.6,0,1.3),36); setup(1280,960,30,'/home/claude/work/v3/out/pv.png',ex,thr=.07); bpy.ops.render.render(write_still=True); print('T pv')
