# All moving shots. python shots.py -- outdir W H samples shot[,shot] [every]   (every: render only each n-th frame, 'last' = final frame)
import sys,os,time,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib;from lib import *
ez=lambda x:(lambda u:u*u*(3-2*u))(max(0,min(1,x)))
C={}
def cam(loc,to,lens,focus=None,f=2.4,back=1.42,dx=.3,push=.14,orbit=.14,rise=0,pan=(0,0,0)):
    o=camera(loc,to,lens,focus,f,.1,back,dx);o.data.shift_y=-.045;t=Vector(to)+Vector((dx,0,0));C.update(o=o,end=o.location.copy(),to=t,focus=Vector(focus or to),push=push,orbit=orbit,rise=rise,pan=Vector(pan))
def camat(k):
    e=ez(k);v=C['end']-C['to'];v=Matrix.Rotation(C['orbit']*(1-e),3,'Z')@v*(1+C['push']*(1-e))+Vector((0,0,C['rise']*(1-e)));t=C['to']+C['pan']*(1-e);o=C['o'];o.location=t+v;along(o,v);o.data.dof.focus_distance=(o.location-C['focus']-C['pan']*(1-e)).length
def put(fn,loc=(0,0,0),rot=0,k=1,*a,**kw):
    with grab() as g:fn(*a,**kw)
    return g.put(loc,(0,0,rot) if not isinstance(rot,tuple) else rot,k)
def T(layers,loc,k=1.15,cap='blue'):
    with grab() as g:tube(layers,cap)
    return g.put(loc,k=k)
def stand(loc):lathe([(0,0),(.7,0),(.7,.12),(.09,.2),(.09,3.9)],P('steel'),loc,r=.04)
def foot(loc,k=1):lathe([(0,0),(.7*k,0),(.7*k,.25*k),(.3*k,.4*k),(.3*k,.55*k)],P('steel'),loc,r=.05)
def settle(rec,k,far=False,j=3):
    "cells start mixed through the fluid and settle"
    for o,a,b,c,r in rec:e=ez(k*1.55-r*.5);o.location=a.lerp(b,e)
ALL={}
def shot(key,s0,n=40):
    def d(f):ALL[key]=(s0,n,f);return f
    return d
L=lambda text,at,dx,dy,s,fr=.1:dict(text=text,at=at,dx=dx,dy=dy,s=s,fr=fr)
KIT=[(bottle,(-4.6,8,4.35),0,.85,'PBS')]
def shelves():
    box(17,2.2,.15,P('lab'),(1,8,4.2),.03);box(17,2.2,.15,P('lab'),(1,8,.6),.03);put(bottle,(-4.6,8,4.35),0,.85,'PBS');put(centrifuge,(4.4,7.9,4.35),0,.62);put(pip1,(.6,8,4.35),0,.5);put(sharps,(-1.7,8,4.35),0,.95);put(autoclave,(7,8,.75),0,.8);put(wastebin,(-4.8,8,.75))
@shot('1a',0,48)
def _():
    lab();shelves();g=put(coolbox,(0,0,0),.18);cam((-1.2,-11.5,3.8),(0,1,1.75),46,(0,-1.2,1),1.1,1.3,.1)
    def m(k):g.location=(-.3-9*(1-ez(k*1.5)),0,0)
    return m,[]
@shot('1b',2)
def _():
    lab();put(bottle,(-3.9,.6,0),.1,1,'PBS');put(rack,(-1.7,.8,0),0,.9,2,1.0);T([(0,.85,'cells'),(.85,2.0,'clear')],(-2.15,.8,.25),.95);T([(0,.85,'cells'),(.85,2.0,'clear')],(-1.25,.8,.25),.95);put(plate,(.9,-1.0,0),.15,.62,lambda r,c:'pos' if c<6 else 'neg');put(pip1,(1.3,1.7,0),0,.9);stand((1.3,2.25,0));put(centrifuge,(4.2,3.2,0),-.2,.85)
    cam(loc=(0,-11,4.0),to=(.2,0,2.4),lens=44,focus=(0,0,1.2),f=2,back=1.52,dx=0);return None,[L('What is it?',None,330,150,2,.25),L('Why is it there?',None,700,150,2,.45),L('How is it stored?',None,1090,150,2,.7)]
@shot('2a',4,56)
def _():
    microlight();cs=[redcell(p,r) for p,r in [((-3.6,.5,2.0),(1.15,.35,.2)),((3.6,1.2,2.6),(1.2,-.5,-.2)),((.3,.2,-2.6),(1.05,.1,.9)),((7,4,-2.5),(1.1,-.8,.2)),((-7,4,-2.6),(1.2,.8,.3))]];vs=[]
    for i,(a,b) in enumerate([((-1,-6,7),(-.35,-1.0,.55)),((5,-5,-5),(2.6,-1.2,-.2)),((-8,-3,-3),(-2.6,-.8,-.65)),((2,-3,8),(.9,-.5,3.9)),((-6,-2,7),(-1.3,-.3,3.9))]):v=virus(i,190);v.scale=(.27,)*3;vs.append((v,Vector(a),Vector(b),i))
    cam((0,-14,1.6),(0,0,.6),42,(0,-.6,.6),.9,1.35,.5,.1,.1)
    def m(k):
        for v,a,b,i in vs:v.location=a.lerp(b,ez(k*1.2-i*.04));v.rotation_euler=(i+k,i*2+k*.8,i*.5)
        for i,c in enumerate(cs):c.rotation_euler.z+=.0015*(-1)**i
    return m,[L('virus with haemagglutinin spikes',lambda:vs[0][0].location,40,250,4,.55),L('chicken red cell',(-4.4,-.4,2.4),-60,-170,4,.8)]
def clump():
    "every bridge is one virus touching two cells; cells never touch (checked)"
    from mathutils import Euler;from mathutils.kdtree import KDTree
    k=.25;gap=4.04*k*.96
    def pts(c,r):
        e=Euler(r).to_matrix();o=[]
        for i in range(700):z=1-2*(i+.5)/700;a=i*2.39996;q=math.sqrt(1-z*z);o.append(Vector(c)+e@Vector((3*q*math.cos(a),1.56*q*math.sin(a),.72*z)))
        return o
    def close(A,B):
        t=KDTree(len(B));[t.insert(p,i) for i,p in enumerate(B)];t.balance();return min(((p-t.find(p)[0]).length,tuple(p),tuple(t.find(p)[0])) for p in A)
    X=[((-2.6,0,1.5),(1.15,.35,.2),None),((3.4,.3,1.9),(1.2,-.5,-.2),0),((.6,.1,-2.6),(1.05,.1,.9),0),((-6.4,1.2,-1.9),(1.2,.8,.3),0),((6.6,1.0,-1.9),(1.1,-.8,.2),1),((.9,1.4,5.2),(1.3,.15,.1),1)];Q=[];V=[];O=[]
    for c,r,par in X:
        A=pts(c,r)
        if par is not None:
            for _ in range(12):
                d,p,q=close(A,Q[par]);u=Vector(p)-Vector(q)
                if d<.05:u=Vector(c)-Vector(X[par][0])
                m=u.normalized()*(gap-d);A=[a+m for a in A];c=tuple(Vector(c)+m)
            d,p,q=close(A,Q[par]);V.append((Vector(p)+Vector(q))/2)
        Q.append(A);O.append((redcell(c,r),Vector(c)))
    D=[close(Q[i],Q[j])[0] for i in range(6) for j in range(i)];print('MIN CELL GAP',round(min(D),2));assert min(D)>.1
    W=[]
    for i,p in enumerate(V):v=virus(i,190);v.scale=(k,)*3;v.location=p;v.rotation_euler=(i,i*2,i*.5);W.append((v,p))
    return O,W
@shot('2b',5,46)
def _():
    microlight();O,W=clump();cam((0,-14,1.6),(0,0,.6),42,(0,-.3,.6),.9,1.45,.5,.08,.1);c=Vector((.3,.3,.6))
    def m(k):
        e=ez(k*1.15)
        for o,p in O+W:o.location=p+(p-c)*.55*(1-e)
    return m,[L('virus links two cells',tuple(W[0][1]),-60,-230,5,.45),L('haemagglutination',None,620,780,6,.05)]
@shot('2d',8)
def _():
    microlight();O,W=clump();p=W[1][1];W[0][0].scale=(0,0,0);q=W[0][1];v=virus(9,190,generic=True);v.scale=(.25,)*3;v.location=q;cam((p.x-1,-12,p.z+2.5),tuple(p),50,tuple(p),.7,.95,.7,.1,-.25);return None,[L('avian influenza virus',tuple(p),-190,-150,8,.05),L('Newcastle disease virus',tuple(q),230,150,8,.3),L('both can clump chicken red cells',None,660,780,8,.65)]
@shot('2e',9)
def _():
    lab();a=put(swab,(-4.0,0,.1),(0,.35,0),1.0);foot((-4.0,0,0),.6);b=put(egg,(-.6,0,0),0,1.45);d=put(plate,(3.3,.2,0),.25,.62,lambda r,c:'pos' if c<6 else 'neg')
    cam(loc=(0,-10.5,3.8),to=(0,0,1.5),lens=46,focus=(0,-.6,1.3),f=2.2,back=1.5,dx=0.35);return None,[L('your swab',(-3.7,0,3.3),0,-90,9,.0),L('inoculated eggs',(-.6,-.6,3.2),0,-90,9,.55),L('HA plate',(3.3,.2,.6),0,-230,10,.4),L('→',(-2.1,0,1.7),0,0,9,.4),L('→',(1.35,0,1.7),0,0,10,.3)]
@shot('3a',11)
def _():
    lab();g=put(bottle,(-1,0,0),.1,1.4,'PBS');put(centrifuge,(4.2,6,0),-.2,.9);cam(loc=(0,-9,2.8),to=(.1,0,1.9),lens=46,focus=(-1,-1,1.7),f=1.6,back=1.42,dx=.2)
    def m(k):g.location=(-1,2.2*(1-ez(k*1.1)),0)
    return m,[L('salts + phosphate buffer',(-.1,-1,1.1),300,120,12,.1)]
@shot('3b',13,46)
def _():
    lab();put(bottle,(-1.9,.2,0),.1,1.2,'PBS');lathe([(0,0),(1.25,0),(1.25,2.9),(1.3,2.95)],P('plas'),(1.9,.3,0),r=.15);lathe([(0,.06),(1.2,.06),(1.2,2.3),(0,2.3)],P('clear'),(1.9,.3,0),r=.1);c=redcell((1.9,-.1,1.25),(1.05,.25,.2),.27)
    cam((0,-10,2.6),(.2,0,1.6),46,(1.2,-.6,1.4),2,1.22,.1)
    def m(k):c.location=(1.9,-.1,1.55-.3*ez(k));c.rotation_euler=(1.05,.25,.2+.7*(1-ez(k)))
    return m,[L('diluent, helps regulate pH',(-1.9,-.9,2.0),-30,-430,13,.2),L('red cell: no change',(2.3,-.4,1.35),-120,250,15,.3)]
@shot('3c',16)
def _():
    lab();put(autoclave,(-3.3,1.6,0),.25,1.1);put(bottle,(.6,-.4,0),.1,1.25,'PBS');lathe([(.16,.0),(.16,3.4)],P('plas'),(3.1,0,.5),r=0);lathe([(0,3.4),(.12,3.45),(.16,3.4)],P('plas'),(3.1,0,.5),r=0);ball(.32,P('redp'),(3.1,0,.4));lathe([(0,0),(.09,0),(.09,1),(0,1)],P('redp'),(3.1,0,.5),r=.01).scale=(1,1,2.1)
    b=lathe([(.24,0),(.27,0),(.27,1),(.24,1)],mat('band',(.05,.55,.25),.4,emit=.4),(3.1,0,1.3),r=0);lathe([(0,0),(.6,0),(.6,.12),(0,.12)],P('steel'),(3.1,0,0),r=.03)
    cam(loc=(0,-10.5,3.2),to=(.1,0,1.9),lens=46,focus=(.4,-1,1.6),f=2,back=1.55,dx=0.2)
    def m(k):b.scale=(1,1,.05+1.35*ez(k*1.2-.1))
    return m,[L('autoclaved',(-3.3,-.2,3.6),0,-90,16,.35),L('4 °C',(3.4,0,1.3),110,0,16,.7),L('25 °C',(3.4,0,2.7),110,0,16,.8)]
@shot('4a',17,46)
def _():
    lab();cs=[put(chicken,p,r,k) for p,r,k in [((-4.6,.8,0),.25,.82),((-2.6,3.4,0),.1,.82),((-.4,.9,0),.3,.82)]];foot((3.0,-.8,0));t=T([(0,1.0,'cells')],(3.0,-.8,.25),1.35);cam(loc=(0,-11.5,3.6),to=(0,.5,1.8),lens=46,focus=(-.4,-.5,1.6),f=2.6,back=1.58,dx=0.2)
    def m(k):
        for i,c in enumerate(cs):c.rotation_euler.z=[.25,.1,.3][i]+.12*math.sin(k*5+i*2)*(1-ez(k))
    return m,[L('at least three SPF or antibody-negative chickens',(-2.2,1,3.6),60,-130,18,.35),L('pooled red cells',(3.0,-1.2,1.0),0,240,18,.1)]
@shot('4b',19)
def _():
    lab();put(fridge,(0,2.4,0),-.12,.95,2.1)
    with grab() as g:put(bottle,(-.75,-.2,1.66),0,.52,"Alsever's",'alsev','blue',.28);put(rack,(.75,-.1,1.66),0,.42,2,1.0);T([(0,.85,'cells'),(.85,2.0,'alsev')],(.54,-.1,1.76),.44);T([(0,.85,'cells'),(.85,2.0,'alsev')],(.96,-.1,1.76),.44)
    g.put((0,2.4,0),(0,0,-.12),.95);cam((-.6,-8.0,3.2),(-.2,1.5,2.5),48,(0,1.6,2.3),1.6,1.15,.5,.25);return None,[L("Alsever's: anticoagulant",(-.8,1.4,2.7),-150,-190,19,.35),L('4 °C',(.8,1.2,5.1),0,-60,19,.75)]
@shot('4c',20)
def _():
    lab();put(bottle,(-2.0,.5,0),.1,1.2,'PBS');foot((1.2,-.6,0));T([(0,.85,'cells'),(.85,2.1,'clear')],(1.2,-.6,.25),1.3);put(centrifuge,(4.6,5,0),-.2,.9);cam((0,-9.5,3),(0,0,1.8),46,(.6,-.8,1.6),1.8,1.3,.2);return None,[L('washed in PBS',(1.5,-.9,2.2),190,-90,20,.35)]
@shot('4d',21)
def _():
    lab();c=[put(card,(x,0,0),0,1,*a) for x,a in [(-2.95,('USDA','up to 2 weeks',"blood in Alsever's|at 4 °C",'blue')),(0,('USDA','up to 1 week','washed cells|at 4 °C','teal')),(2.95,('FAO','1-2 days','washed cells in PBS|at 4 °C','dark'))]];cam(loc=(0,-10.5,3.0),to=(0,0,1.5),lens=46,focus=(0,-.1,1.5),f=3,back=1.66,dx=0.55)
    def m(k):
        for i,q in enumerate(c):e=ez(k*2-i*.35);q.location.z=-3.4*(1-e)
    return m,[L('How long do they keep?',None,660,130,21,.2),L("follow your own lab's validated procedure",None,660,790,24,.4)]
@shot('4e',25)
def _():
    lab();put(rack,(0,0,0),0,1,2,2.0);T([(0,.85,'cells'),(.85,2.1,'clear')],(-1,0,.3));T([(0,.85,'cells'),(.85,2.1,'pink')],(1,0,.3));cam((0,-8.5,2.5),(0,0,1.75),46,(0,-.3,1.7),1.6,1.32,.1);return None,[L('tick',(-1,-.4,3.75),0,0,25,.0),L('cross',(1,-.4,3.75),0,0,25,.2),L('red or pink: discard',(1.25,-.4,2.1),200,-60,25,.3),L('settled red cells',(-1.2,-.4,.75),-280,60,25,.1)]
def wells3():
    R=[]
    for i,m in enumerate(['pos','neg','neg']):q=[];put(well,((i-1)*3,0,.28),0,1.15,'V',m,2200 if m=='pos' else 1500,i+1,q);R.append(q);foot(((i-1)*3,0,0),.62)
    return R
@shot('5a',26,60)
def _():
    lab();R=wells3();cam((0,-11,4.4),(0,0,1.75),46,(0,-.3,1.2),2.4,1.5,.75,.1)
    return (lambda k:[settle(q,k) for q in R]),[L('Positive: clumped',(-3,0,4),0,-50,27,.1),L('Negative: button',(0,0,4),0,-50,28,.1),L('Cells only: button',(3,0,4),0,-50,29,.1)]
@shot('5b',30)
def _():
    lab();put(plate,(0,-.2,0),.12,1.1,lambda r,c:('pos' if r in(1,2) else 'neg' if r in(4,5) else None) if c<12 else None);noglare();cam((0,-5.6,10.6),(0,.35,.7),44,(0,-.4,.7),3,1.32,.2);return None,[L('positive control',(-1.5,.75,.8),-150,-250,30,.25),L('negative control',(1.7,-.75,.8),-60,270,30,.4)]
@shot('5c',31)
def _():
    lab();put(fridge,(0,2.4,0),-.12,.95,2.1)
    with grab() as g:put(bottle,(-.4,-.3,1.66),0,.55,'control','clear','redp',.3,sub='diluted positive')
    g.put((0,2.4,0),(0,0,-.12),.95);cam((-.6,-8.0,3.2),(-.2,1.5,2.5),48,(-.3,1.5,2.4),1.6,1.05,.4,.25);return None,[L('diluted positive control',(-.4,1.3,3.0),0,-170,31,.3),L('4 °C (USDA)',(.8,1.2,5.0),0,-40,31,.75),L("other controls: supplier's instructions",None,640,790,32,.2)]
@shot('6a',33)
def _():
    lab();put(plate,(0,-.4,0),.2,1.1,lambda r,c:'pos' if c<6 else 'neg');noglare();cam((0,-5.6,10.6),(0,.35,.7),44,(0,-.4,.7),3,1.36,.25,.3);return None,[L('96 wells',(0,2.2,.8),0,-130,33,.3)]
@shot('6b',34,56)
def _():
    lab();a,b=[],[];put(well,(-1.8,0,.3),0,1.3,'V','neg',1500,1,a);put(well,(1.8,0,.3),0,1.3,'U','neg',1500,2,b);foot((-1.8,0,0),.62);foot((1.8,0,0),.62);cam(loc=(0,-10,4.2),to=(0,0,1.95),lens=46,focus=(0,-.4,1.2),f=2.2,back=1.62,dx=.4,push=.1)
    def m(k):settle(a,k*1.25);settle(b,k*.98)
    return m,[L('V-bottom: faster, clearer',(-1.8,0,4.3),-20,-50,34,.3),L('U-bottom: read with care',(1.8,0,4.3),20,-50,35,.75)]
@shot('6c',37)
def _():
    lab();put(well,(-1.8,0,.3),0,1.3,'V','neg',1800,1);put(well,(1.8,0,.3),0,1.3,'V','pos',2400,2);foot((-1.8,0,0),.62);foot((1.8,0,0),.62);cam(loc=(0,-9,6.2),to=(0,0,1.75),lens=46,focus=(0,-.4,1.0),f=2.2,back=1.55,dx=.4,push=.12,orbit=-.12);return None,[L('no clumping = sharp button',(-1.8,-.2,.75),-60,190,37,.1),L('clumping = diffuse film',(1.9,-.8,1.4),60,280,38,.1)]
@shot('6d',39,56)
def _():
    lab();a,b=[],[];g=[put(well,(x,0,2.6),(0,0,0),1.35,'V',m,n,i,q,liquid=False,wall='white') for x,m,n,i,q in((-2.1,'neg',2200,1,a),(2.1,'pos',2600,2,b))];light((0,-9,3),260,3,(1,.97,.94),(0,0,2.4))
    cam((0,-10.5,3.0),(0,0,2.2),46,(0,0,2.2),3,1.42,.5,.05,.05)
    def m(k):
        t=ez(k*2.2)*1.35;e=ez(k*1.9-.75)
        for q in g:q.rotation_euler=(t,0,0);q.location=(q.location.x,2.0*math.sin(t),.9+.95*ez(k*2.2))
        for o,_s,p,c,r in a:o.location=p.lerp(c,ez(e*1.3-r*.3))
    return m,[L('not clumped: tear shape',(-2.1,0,.7),0,70,39,.5),L('clumped: no streaming',(2.1,0,.7),0,70,39,.7)]
@shot('6e',40)
def _():
    lab();put(plate,(0,-.2,0),.2,1.05,lambda r,c:'pos' if c<6 else 'neg');g=put(lid,(0,-.2,3),.2,1.05);put(lambda:[put(plate,(0,0,i*.8),i*.03,1) for i in range(4)],(-1.5,8.0,0),.3,.9);noglare();cam((0,-9.0,6.4),(0,.6,.7),44,(0,-.4,.7),3,1.32,.3)
    def m(k):g.location=(0,-.2,.55+3.0*(1-ez(k*1.15)))
    return m,[L('covered while cells settle',(1.2,-2.2,.9),0,130,40,.35),L("empty plates: manufacturer's instructions",None,560,150,41,.3)]
@shot('7a',42)
def _():
    lab();put(pip1,(-.9,0,.05),0,1.0);stand((-.9,.55,0));put(tipbox,(2.2,-.4,0),-.25,1.5);cam(loc=(0,-10,3.6),to=(.2,0,2.7),lens=46,focus=(0,-.3,2),f=2,back=1.72,dx=0.5);return None,[L('micropipette',(-.6,-.3,4.6),230,-40,42,.1),L('disposable tips',(2.2,-.8,1.5),0,-170,42,.6)]
@shot('7b',43,50)
def _():
    lab();put(plate,(0,0,0),0,1,lambda r,c:None)
    with grab() as g:pip8(.62)
    e=g.put((0,.26,.95));cam((-1.5,-9.8,4.4),(0,0,2.35),40,(0,0,1.7),2.2,1.32,.1)
    def m(k):e.location=(0,.26,.62+2.4*(1-ez(k*1.2)))
    return m,[L('multichannel pipette',(1.9,0,2.7),60,-190,44,.05),L('same volume in every tip',(-1.85,.2,1.0),-60,250,45,.2)]
@shot('7c',46)
def _():
    lab();put(pip1,(-2.4,0,.05),0,1.0);stand((-2.4,.55,0))
    with grab() as g:pip1()
    g.put((4.6,-.4,.36),(0,-math.pi/2,0),.9);cam(loc=(0,-10.5,4.0),to=(.3,0,2.6),lens=46,focus=(0,-.3,1.4),f=2.4,back=1.75,dx=0.7);return None,[L('tick',(-2.4,-.2,6.3),0,-20,46,.3),L('upright in use',(-2.1,-.3,3.6),210,0,46,.4),L('cross',(1.7,-.5,1.2),0,-40,47,.3),L('not lying on the bench',(1.7,-.5,.5),0,130,47,.4),L('never pipette by mouth',None,1010,190,48,.05)]
@shot('7d',49)
def _():
    lab();put(tipbox,(-2.0,-.3,0),.2,1.5);put(tipbox,(-2.6,2.4,0),.1,1.4);put(pip1,(1.4,0,.05),0,1.0);stand((1.4,.55,0));cam(loc=(0,-10,3.6),to=(0,0,2.6),lens=46,focus=(0,-.3,2),f=2,back=1.72,dx=0.4,push=.1,orbit=-.2);return None,[L("store as the manufacturer instructs",None,560,130,49,.3)]
@shot('8a',50)
def _():
    lab();put(centrifuge,(0,0,0),.25,1.25);cam((0,-10.5,4.2),(0,0,1.7),46,(0,-1.6,1.6),2.4,1.25,.6,.2,.3);return None,[L('centrifuge: washes red cells',(-.3,-.8,3.2),0,-160,50,.3)]
@shot('8b',51,54)
def _():
    lab();put(centrifuge,(-3.0,2.2,0),.25);foot((1.1,-1.6,0));T([],(1.1,-1.6,.25),1.3)
    M_=glass('mixed',(.95,.25,.25),.1,milk=.45);z0,k0=.25,1.3;R=.30;mk=lambda m:lathe([(0,0),(R,0),(R,1),(0,1)],m,(1.1,-1.6,0),r=.0)
    cone=lathe([(0,.03),(.06,.03),(.3,.62),(0,.62)],P('cells'),(1.1,-1.6,z0),r=.01);cone.scale=(k0,)*3;p,b,mx,cl=mk(P('cells')),mk(P('buffy')),mk(M_),mk(P('clear'))
    def seg(o,a,c):o.hide_render=c-a<.012;o.location.z=z0+a*k0;o.scale=(k0,k0,max(.001,(c-a)*k0))
    cam((0,-10.5,3.2),(.1,0,1.75),46,(1.1,-1.6,1.6),2.2,1.42,-.4)
    def m(k):
        e=ez(k*1.15);pt=.62+.33*e;bt=pt+.12*e;seg(p,.62,pt);seg(b,pt,bt);seg(mx,bt,bt+(2.15-bt)*(1-e));seg(cl,bt+(2.15-bt)*(1-e),2.15)
    return m,[L('PBS',(1.4,-1.9,2.5),130,-60,51,.45),L('buffy coat',(1.45,-1.9,1.62),130,-20,51,.6),L('red cell pellet',(1.4,-1.9,1.2),130,50,51,.2)]
@shot('8c',52,46)
def _():
    lab();put(fridge,(0,2.4,0),-.12,.95,2.1)
    with grab() as g:put(bottle,(-.75,-.2,1.66),0,.52,"Alsever's",'alsev','blue',.28);put(rack,(.75,-.1,1.66),0,.42,2,1.0);T([(0,.85,'cells'),(.85,2.0,'alsev')],(.54,-.1,1.76),.44);T([(0,.85,'cells'),(.85,2.0,'alsev')],(.96,-.1,1.76),.44);put(bottle,(0,-.2,3.36),0,.5,'control','clear','redp',.3)
    g.put((0,2.4,0),(0,0,-.12),.95);cam((-.6,-9.5,3.6),(-.2,1.5,2.9),46,(0,1.6,2.6),1.8,1.2,.4,.25);return None,[L('4 °C ± 2',(.6,1.2,5.5),0,-20,52,.55),L("Alsever's solution",(-.8,1.4,2.6),-190,60,53,.1),L('red cells',(1.0,1.2,2.4),150,110,53,.45),L('diluted positive control',(0,1.3,4.2),-260,-40,53,.65)]
@shot('8d',54)
def _():
    lab();put(centrifuge,(-2.4,0,0),.2,1.0);put(fridge,(2.8,2.4,0),-.2,.85,.02);cam(loc=(0,-11.5,3.8),to=(0,0,2.3),lens=46,focus=(-1,-1,1.6),f=2.6,back=1.55,dx=0.1);return None,[L("care: manufacturer's instructions",None,560,130,54,.25)]
CAB=lambda:[box(5.2,2.6,7.0,P('lab'),(0,1,0),.12),box(4.5,.2,2.9,mat('hood',(.5,.62,.68),.35,emit=.15),(0,-.32,1.7),.04),box(4.6,.06,1.6,P('plas'),(0,-.5,3.0),.03),box(4.6,1,.12,P('steel'),(0,-.6,1.6),.03),text('BIOSAFETY CABINET',.3,P('ink'),(0,-.335,5.6)),box(4.4,.05,.12,mat('uv',(.7,.9,1),emit=3),(0,-.45,4.65),.02)]
@shot('9a',55,50)
def _():
    lab();figure();put(CAB,(4.6,4,0),-.25);cam(loc=(0,-15.5,4.6),to=(1.3,0,3.75),lens=50,focus=(0,-.5,4.5),f=2,back=1.56,dx=.1,push=.12,orbit=.35);return None,[L('long-sleeved coat or gown',(-1.3,-.3,4.3),-300,-20,55,.32),L('closed-toe footwear',(-.6,-.6,.3),-300,-20,55,.54),L('disposable gloves',(-1.4,-.5,2.6),-300,30,55,.72),L('safety glasses',(-.35,-.6,6.9),-300,-40,55,.86)]
@shot('9b',56)
def _():
    lab();box(.12,.12,7.4,P('steel'),(-1.6,.5,0),.02);box(1.2,1.2,.15,P('dark'),(-1.6,.5,0),.05);pipe([(-1.6,.5,7.3),(-1.6,0,7.3),(-1.6,-.1,7.55)],.06,P('steel'));put(lambda:figure(coat_only=True),(-1.6,0,1.2));put(wastebin,(1.9,0,0),-.1,1.35);cam(loc=(0,-15.5,4.6),to=(.5,0,3.9),lens=50,focus=(-.6,-.5,4),f=2.4,back=1.5,dx=.4);return None,[L('off when leaving the lab',(-.6,-.4,4.6),380,-120,56,.15)]
@shot('9c',57)
def _():
    lab();figure(mask=True);cam((-1.4,-7.5,6.6),(.1,0,6.3),50,(0,-.6,6.6),1.6,1.35,.35,.2,.4);return None,[L('mask or respirator: by risk assessment',(-.15,-.75,6.5),60,300,57,.25)]
@shot('9d',58)
def _():
    lab();put(CAB,(0,0,0),.12,1.0);cam((-1,-13.5,4.8),(0,0,3.6),50,(0,-.6,3.5),2.4,1.4,.8,.22,.3);return None,[L('for splashes or aerosols',(0,-.8,2.6),0,260,58,.3)]
def vs(n,s0,labs,seed):
    microlight();v=virus(seed);v.rotation_euler=(.3,.4,0);q=[virus(seed+3,190),virus(seed+4,190)]
    for o,p,s in zip(q,((-6.5,7,3.4),(6.5,9,-2.6)),(.9,1.0)):o.location=p;o.scale=(s,)*3
    cam((0,-10.5,1.4),(0,0,0),42,(0,-1.5,.2),.5,1.25,.6,.2,.2);return (lambda k:setattr(v,'rotation_euler',(.3,.4,.5*ez(k)))),labs
@shot('9e',59)
def _():
    lab();figure();cam((1.6,-7.5,6.9),(.1,0,6.5),50,(0,-.6,6.8),1.6,1.3,.45,.2,-.4);return None,[L('Newcastle disease viruses in people:',None,900,660,59,.1),L('usually transient conjunctivitis',None,900,730,59,.45),L('eyes protected',(.2,-.7,6.86),250,-190,59,.7)]
@shot('9f',60)
def _():return vs('9f',60,[L('H5N1 influenza',None,620,120,60,.05),L('people: wide range, up to severe disease and death',None,620,800,60,.35)],7)
@shot('9g',61)
def _():
    lab();figure(mask=True);put(CAB,(4.4,2.6,0),-.3);cam(loc=(-1.5,-13.5,5.2),to=(1.6,0,4.4),lens=50,focus=(0,-.5,5),f=2.2,back=1.5,dx=.3,push=.14,orbit=-.25);return None,[L('respirator',(-.2,-.75,6.5),-260,60,61,.62),L('biosafety cabinet',(4.2,1.8,5.0),-40,-190,61,.78)]
@shot('10a',62,46)
def _():
    lab();put(autoclave,(-2.6,1.4,0),.25,1.2);g=put(wastebin,(2.2,-.4,0),.05,1.05);cam((.3,-11.5,3.6),(0,0,2.0),44,(0,-.8,1.6),2.4,1.4,.5)
    def m(k):g.location=(1.7+3.5*(1-ez(k*1.2)),-.4,0)
    return m,[L('decontaminate before disposal',(1.7,-1.0,2.9),0,-150,62,.5)]
@shot('10b',63)
def _():
    lab();put(sink,(0,0,0),.15,1.1);noglare();cam((0,-8.5,8.0),(0,0,1.4),46,(0,-.2,1.2),3,1.3,.6);return None,[L('cross',(0,0,.8),0,0,63,.45),L('no infectious material',(0,-1.5,1.7),0,170,63,.5)]
@shot('10c',64)
def _():
    lab();put(sharps,(0,0,0),-.15,1.7);cam((0,-9.5,4.0),(0,0,1.9),46,(0,-1,1.8),2,1.3,.4,.2,.3);return None,[L('labelled',(-.7,-1.2,1.9),-330,60,64,.35),L('resists leaks and punctures',(.7,-1.1,3.5),60,-160,64,.6)]
@shot('10d',65,46)
def _():
    lab();c=[]
    with grab() as g:
        wastebin()
        put(lambda:[box(3.2,2.4,.16,P('steel'),(0,0,-.2),.05)]+[lathe([(0,0),(.28,0),(.28,.16),(0,.16)],P('dark'),(x,y-.0,-.62),r=.03) for x in(-1.2,1.2) for y in(-.9,.9)]+[pipe([(x,y,-.45),(x,y,-.2)],.06,P('steel'),smooth=False) for x in(-1.2,1.2) for y in(-.9,.9)]+[pipe([(1.55,-1,-.1),(1.75,-1,2.6),(1.75,1,2.6),(1.55,1,-.1)],.06,P('steel'),smooth=False)])
    e=g.put((0,0,.75),(0,0,.1),1.2);cam((0,-10.5,3.8),(0,0,1.9),46,(0,-1,1.9),2.2,1.35,.5,.05,.05)
    def m(k):e.location=(-4.5*(1-ez(k)),0,.75)
    return m,[L('labelled',(-.2,-1.1,2.4),-330,-60,65,.3),L('robust, closed container',(.6,-1,3.9),40,-120,65,.6)]
@shot('10e',66,46)
def _():
    lab();put(sprayb,(-2.2,0,0),.1,1.9);h=[];w=glass('wet',(.8,.93,.97),.35,.02);o=ball(1,w,(.9,-1.2,.0),(2.6,1.2,.04));put(lambda:h.append(clock()),(2.6,1.0,2.0),(math.pi/2,0,0),1.35);cam((0,-10.5,3.6),(0,0,1.9),46,(-.6,-.6,1.6),2.4,1.38,.5)
    return (lambda k:setattr(h[0],'rotation_euler',(0,0,-1.9*ez(k)))),[L('do not rely on alcohol alone',(-2.2,-.9,1.9),40,270,66,.25),L('right contact time',(2.6,.8,3.7),0,-60,66,.65)]
@shot('11a',67)
def _():
    lab();put(well,(-1.9,0,.3),0,1.3,'V','pos',2400,2);put(well,(1.9,0,.3),0,1.3,'V','neg',1500,1);foot((-1.9,0,0),.62);foot((1.9,0,0),.62);cam(loc=(0,-10,4.4),to=(0,0,1.95),lens=46,focus=(0,-.4,1.2),f=2.2,back=1.62,dx=.4,push=.15);return None,[L('Positive',(-1.9,0,4.3),0,-50,67,.05),L('Negative',(1.9,0,4.3),0,-50,67,.2),L('?',(0,0,2.4),0,0,67,.5)]
@shot('11b',68)
def _():
    microlight()
    for x,b in((-3.5,False),(3.5,True)):
        for i in(-1,0,1):redcell((x+(i*.15),.4,i*2.35+.3),(math.pi/2-.55,.05*i,.1*i),.82)
        for j in(-.5,.5):v=virus(5+int(j*2),190,broken=b);v.scale=(.29,)*3;v.location=(x+.1,-.55,j*2.35+.3);v.rotation_euler=(1.15,.45*(1 if j>0 else -1),0) if b else (1,j,0)
    cam((0,-14,1.2),(0,0,.2),42,(0,-.5,.2),1.2,1.42,.7,.1,.12);return None,[L('infectious particles',(-3.4,-.8,3.6),0,-70,68,.35),L('degraded particles',(3.6,-.8,3.6),0,-70,68,.65),L('both can clump cells',None,650,800,68,.7)]
@shot('11c',69)
def _():
    lab();put(well,(-2.8,0,.3),0,1.3,'V','pos',2400,2);foot((-2.8,0,0),.62);g=put(card,(2.6,0,0),-.08,1.15,'Further test','such as HI','haemagglutination|inhibition','teal');cam(loc=(0,-10,4.0),to=(0,0,1.95),lens=46,focus=(0,-.4,1.4),f=2.6,back=1.66,dx=0.3,push=.12)
    return None,[L('Positive',(-2.8,0,4.3),0,-50,69,.0),L('Avian influenza?',None,680,300,69,.2),L('Newcastle disease?',None,680,390,69,.3),L('another virus?',None,680,480,69,.45),L('bacteria?',None,680,570,69,.65),L('→',None,700,650,70,.1)]
@shot('11d',71)
def _():
    lab();put(well,(-1.9,0,.3),0,1.4,'V','neg',1900,1);foot((-1.9,0,0),.65);cam(loc=(0,-10,4.0),to=(0,0,2.1),lens=46,focus=(0,-.4,1.2),f=2.2,back=1.62,dx=1.2,push=.12,orbit=-.12);return None,[L('Negative: virus not excluded',(-1.9,0,4.5),60,-60,71,.2),L('some virulent Newcastle disease viruses',None,990,440,72,.05),L('from cormorants no longer clump chicken cells',None,985,510,72,.4)]
@shot('11e',73,48)
def _():
    lab();put(centrifuge,(-3.6,3.2,0),.3,.95);put(bottle,(-3.9,-.6,0),.1,.95,'PBS');put(rack,(-1.6,.2,0),.1,.85,2,1.0);T([(0,.85,'cells'),(.85,2.0,'clear')],(-2.02,.16,.2),.9);T([(0,.85,'cells'),(.85,2.0,'clear')],(-1.18,.24,.2),.9);put(plate,(1.5,-1.1,0),.2,.6,lambda r,c:'pos' if c<6 else 'neg');put(pip1,(.9,2.0,0),0,.9);stand((.9,2.55,0));put(fridge,(4.3,4.6,0),-.25,.9,2.2)
    with grab() as g:put(bottle,(-.6,0,1.66),0,.5,"Alsever's",'alsev','blue',.28);put(bottle,(.6,0,3.36),0,.45,'control','clear','redp',.3)
    g.put((4.3,4.6,0),(0,0,-.25),.9);cam((0,-12.5,5.2),(.6,0,2.0),42,(0,-.4,1.2),2.4,1.42,.45,.2,.3);return None,[L('Next: rapid HA test',None,400,800,74,.2),L('Then: full HA test',None,900,800,74,.6)]
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];out,W,H,S=a[0],int(a[1]),int(a[2]),int(a[3]);ev=a[5] if len(a)>5 else '1'
    for key in a[4].split(','):
        t=time.time();lib.reset();globals()['sc']=lib.sc;s0,n,f=ALL[key];mv,labs=f();setup(W,H,S);d=f'{out}/{key}';os.makedirs(d,exist_ok=True);A=[]
        for i in range(n):# anchors for every frame, so labels follow the objects
            k=i/(n-1);mv and mv(k);camat(k);A.append(project({str(j):(l['at']() if callable(l['at']) else l['at']) for j,l in enumerate(labs) if l['at'] is not None}))
        json.dump(dict(s0=s0,n=n,labels=[{**l,'at':None} for l in labs],anchors=A),open(f'{d}/a.json','w'))
        if ev=='half': # true in-between frames (25 fps) for shots with fast movement
            for i in range(n-1):
                p=f'{d}/h{i:04d}.png'
                if os.path.exists(p) and os.path.getsize(p)>9000:continue
                k=(i+.5)/(n-1);mv and mv(k);camat(k);lib.sc.render.filepath=p+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(p+'.tmp.png',p)
            print('HALF',key,round(time.time()-t,1),flush=True);continue
        for i in ([n-1] if ev=='last' else [0,n//2,n-1] if ev=='3' else range(0,n)):
            p=f'{d}/{i:04d}.png'
            if ev=='1' and os.path.exists(p) and os.path.getsize(p)>9000:continue # resume
            k=i/(n-1);mv and mv(k);camat(k);lib.sc.render.filepath=p+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(p+'.tmp.png',p)
        print('SHOT',key,round(time.time()-t,1),flush=True)
