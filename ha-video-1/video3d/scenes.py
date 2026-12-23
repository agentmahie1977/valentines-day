# python scenes.py -- outdir W H samples scene[,scene...]
import sys,time,json;sys.path.insert(0,__file__.rsplit('/',1)[0])
import lib;from lib import *
def tset(*a):
    with grab() as g:tube(*a)
    return g
def put(fn,loc,rot=0,k=1,*a,**kw):
    with grab() as g:fn(*a,**kw)
    return g.put(loc,(0,0,rot),k)
def s1():
    lab();put(coolbox,(-.3,0,0),.18)
    box(17,2.2,.15,P('lab'),(1,8,4.2),.03);box(17,2.2,.15,P('lab'),(1,8,.6),.03)
    put(bottle,(-4.6,8,4.35),0,.85,'PBS');put(centrifuge,(4.4,7.9,4.35),0,.62);put(pip1,(.6,8,4.35),0,.5);put(sharps,(-1.7,8,4.35),0,.95);put(autoclave,(7,8,.75),0,.8);put(wastebin,(-4.8,8,.75))
    camera((-1.2,-11.5,3.8),(0,1,1.75),46,(0,-1.2,1),1.1);return {'closed transport box':(1.9,-1,1.9)}
def s2():
    "clump: every bridge is one virus touching two cells; cells never touch each other (checked below)"
    from mathutils import Euler
    microlight();k=.25;gap=4.04*k*.96
    def pts(c,r,s=1):
        e=Euler(r).to_matrix();o=[]
        for i in range(700):z=1-2*(i+.5)/700;a=i*2.39996;q=math.sqrt(1-z*z);o.append(Vector(c)+e@Vector((3*q*math.cos(a)*s,1.56*q*math.sin(a)*s,.72*z*s)))
        return o
    def near(A,B):return min(((p-q).length,p,q) for p in A[::2] for q in B[::2])
    from mathutils.kdtree import KDTree
    def close(A,B):
        t=KDTree(len(B));[t.insert(p,i) for i,p in enumerate(B)];t.balance();return min(((p-t.find(p)[0]).length,tuple(p),tuple(t.find(p)[0])) for p in A)
    X=[((-2.6,0,1.5),(1.15,.35,.2),None),((3.4,.3,1.9),(1.2,-.5,-.2),0),((.6,.1,-2.6),(1.05,.1,.9),0),((-6.4,1.2,-1.9),(1.2,.8,.3),0),((6.6,1.0,-1.9),(1.1,-.8,.2),1),((.9,1.4,5.2),(1.3,.15,.1),1)]
    Q=[];V=[]
    for c,r,par in X:
        A=pts(c,r)
        if par is not None:
            for _ in range(12):
                d,p,q=close(A,Q[par]);p,q=Vector(p),Vector(q);u=(p-q)
                if u.length<1e-3 or d<.05:u=Vector(c)-Vector(X[par][0]);
                m=u.normalized()*(gap-d);A=[a+m for a in A];c=tuple(Vector(c)+m)
            d,p,q=close(A,Q[par]);V.append((Vector(p)+Vector(q))/2)
        Q.append(A);redcell(c,r)
    D=[round(close(Q[i],Q[j])[0],2) for i in range(6) for j in range(i)];print('CELL GAPS',D,'virus width',round(4.04*k,2));assert min(D)>.1
    for c in((-8,16,6),(9,18,-3),(10,20,7)):redcell(c,(1,c[0],.4),1.5)
    for i,p in enumerate(V):v=virus(i,190);v.location=p;v.scale=(k,)*3;v.rotation_euler=(i,i*2,i*.5)
    camera((0,-14,1.6),(0,0,.6),42,(0,-.3,.6),.9,back=1.45,dx=.5);return {'virus':tuple(V[0]),'cell':(-3.6,-.6,1.9)}
def s3():
    lab();put(bottle,(-1.6,0,0),.1,1.25,'PBS',sub='pH 7.0-7.4')
    lathe([(0,0),(1.25,0),(1.25,2.9),(1.3,2.95)],P('plas'),(2.1,.3,0),r=.15);lathe([(0,.06),(1.2,.06),(1.2,2.3),(0,2.3)],P('clear'),(2.1,.3,0),r=.1)
    redcell((2.1,-.1,1.25),(1.05,.25,.2),.27);camera((0,-10,2.6),(.2,0,1.6),46,(0,-.6,1.5),2);return {'PBS, the diluent':(-1.6,-1,3.3),'red cell keeps its shape':(2.6,-.5,1.35)}
def s4():
    lab();put(rack,(0,0,0),0,1,2,2.0)
    with grab() as g:tube([(0,.85,'cells'),(.85,2.1,'clear')])
    g.put((-1,0,.3),k=1.15)
    with grab() as g:tube([(0,.85,'cells'),(.85,2.1,'pink')])
    g.put((1,0,.3),k=1.15)
    put(bottle,(-4.2,2.2,0),.2,1,"Alsever's",'alsev','blue',.3);put(tipbox,(4.6,3,0),-.3);camera((0,-8.5,2.5),(0,0,1.75),46,(0,-.3,1.7),1.6);return {'ok':(-1,-.4,3.75),'bad':(1,-.4,3.75),'settled red cells':(-1.2,-.4,.75),'pink fluid = haemolysis':(1.25,-.4,1.95),"Alsever's":(-4.2,1.4,2.6)}
def s5():
    lab()
    for i,m in enumerate(['pos','neg','neg']):put(well,((i-1)*3,0,.28),0,1.15,'V',m,2200 if m=='pos' else 1500,i+1);lathe([(0,0),(.55,0),(.55,.12),(.22,.3),(.17,.36)],P('steel'),((i-1)*3,0,0),r=.03)
    camera((0,-11,4.4),(0,0,1.75),46,(0,-.3,1.2),2.4,dx=.75,back=1.5);return {'Positive':(-3,0,4),'Negative':(0,0,4),'Cells only':(3,0,4)}
def s6():
    lab();put(plate,(0,-.4,0),.2,1.1,lambda r,c:'pos' if c<[7,4,9,2,6,3,8,5][r] else 'neg')
    with grab() as g:lid()
    g.put((.4,3.6,2.3),(.75,0,.2),1.1);camera((0,-5.6,10.6),(0,.35,.7),44,(0,-.4,.7),3,dx=.25,back=1.42);return {'film: clumped':(-1.8,-1.15,.75),'button: not clumped':(2.7,-.15,.75),'lid':(3.6,-1.4,2.75)}
def s7():
    lab();put(plate,(0,0,0),0,1,lambda r,c:None);
    with grab() as g:pip8(.62)
    g.put((0,.26,.95));put(tipbox,(-4.7,.2,0),.3,1.0);put(pip1,(-4.4,2.8,0),0,.9);lathe([(0,0),(.7,0),(.7,.12),(.09,.2),(.09,3.9)],P('steel'),(-4.4,3.35,0),r=.04)
    camera((-1.5,-9.8,4.4),(0,0,2.35),40,(0,0,1.7),2.2,dx=-.5,back=1.36);return {'multichannel pipette':(1.9,0,3.0),'same volume in every tip':(-1.85,.2,1.35),'tips':(-4.7,.2,1.0),'single':(-4.4,2.5,3.6)}
def s8():
    lab();put(centrifuge,(-3.0,2.2,0),.25)
    with grab() as g:tube([(0,.95,'cells'),(.95,1.08,'buffy'),(1.08,2.15,'clear')])
    g.put((1.1,-1.6,.25),k=1.3);lathe([(0,0),(.7,0),(.7,.25),(.3,.4),(.3,.55)],P('steel'),(1.1,-1.6,0),r=.05)
    camera((0,-10.5,3.2),(.1,0,1.75),46,(1.1,-1.6,1.6),2.2,dx=-.4,back=1.42);return {'PBS':(1.4,-1.9,2.5),'buffy coat':(1.45,-1.9,1.55),'red cell pellet':(1.4,-1.9,1.1),'centrifuge':(-3.3,.2,2.3)}
def s9():
    lab();figure(mask=False);put(lambda:[box(5.2,2.6,7.0,P('lab'),(0,1,0),.12),box(4.5,.2,2.9,mat('hood',(.5,.62,.68),.35,emit=.15),(0,-.32,1.7),.04),box(4.6,.06,1.6,P('plas'),(0,-.5,3.0),.03),box(4.6,1,.12,P('steel'),(0,-.6,1.6),.03),text('BIOSAFETY CABINET',.3,P('ink'),(0,-.335,5.6)),box(4.4,.05,.12,mat('uv',(.7,.9,1),emit=3),(0,-.45,4.65),.02)],(4.6,4,0),-.25)
    camera((0,-15.5,4.6),(1.3,0,3.75),50,(0,-.5,4.5),2,back=1.42,dx=.1);return {'safety glasses':(-.35,-.5,7.0),'long-sleeved coat':(-1.3,-.3,4.3),'disposable gloves':(-1.4,-.5,2.6),'closed-toe footwear':(-.6,-.6,.3)}
def s10():
    lab();put(autoclave,(-3.0,1.4,0),.25,1.1);put(wastebin,(.35,0,0),.05);put(sharps,(2.9,-.5,0),-.12);put(sprayb,(4.7,-.3,0),0,1.05);A={'autoclave':(-3,-.3,3.3),'labelled waste container':(.35,-.9,2.4),'sharps container':(2.9,-1.2,2.1),'disinfectant':(4.7,-.6,1.9)};camera((.3,-11.5,3.6),(.4,0,1.7),44,(.6,-.8,1.4),2.2,dx=.35,back=1.62);return A
def s11():
    lab();put(centrifuge,(-3.6,3.2,0),.3,.95);put(bottle,(-3.9,-.6,0),.1,.95,'PBS');put(rack,(-1.6,.2,0),.1,.85,2,1.0)
    for x,l in((-.42,'clear'),(.42,'clear')):
        with grab() as g:tube([(0,.85,'cells'),(.85,2.0,l)])
        g.put((-1.6+x,.2+x*.1,.2),k=.9)
    put(plate,(1.5,-1.1,0),.2,.6,lambda r,c:'pos' if c<6 else 'neg');put(pip1,(1.0,2.0,0),0,.9);lathe([(0,0),(.7,0),(.7,.12),(.09,.2),(.09,3.9)],P('steel'),(1.0,2.55,0),r=.04);put(fridge,(4.3,4.6,0),-.25,.9,2.2)
    with grab() as g:put(bottle,(-.6,0,1.66),0,.5,"Alsever's",'alsev','blue',.28);put(bottle,(.6,0,3.36),0,.45,'control','clear','redp',.3)
    g.put((4.3,4.6,0),(0,0,-.25),.9);camera((0,-12.5,4.6),(.6,0,2.1),42,(0,-.4,1.2),2.4,dx=.45,back=1.42);return {}
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];out,W,H,S=a[0],int(a[1]),int(a[2]),int(a[3])
    for n in a[4].split(','):
        t=time.time();lib.reset();globals()['sc']=lib.sc
        A=globals()['s'+n]();setup(W,H,S);b=time.time()-t;json.dump(project(A),open(f'{out}/s{n}.json','w'));lib.sc.render.filepath=f'{out}/s{n}.png';bpy.ops.render.render(write_still=True);print('DONE',n,'build',round(b,1),'total',round(time.time()-t,1),flush=True)
