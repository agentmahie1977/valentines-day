# compose.py frames_dir out  still shot...  -> out/<shot>.jpg (last frame with everything on)
# compose.py frames_dir out  video shot...  -> out/<shot>.mp4 (25 fps, exact narration timing)
import json,sys,os,subprocess,math
from PIL import Image,ImageDraw,ImageFont
D,O,MODE=sys.argv[1:4];HERE=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(HERE+'/../video/timeline.json'));W,H=1920,1080;FPS=25
_f={}
def F(z,b=1):
    if (z,b) not in _f:_f[z,b]=ImageFont.truetype(HERE+'/../video/fonts/AH-%s.ttf'%('Bold' if b else 'Regular'),z)
    return _f[z,b]
SENT=[(s,q,s['start']+q['t']) for s in TL['scenes'] for q in s['sent']];END=TL['dur']
ORDER=['1a','1b','2a','2b','2c','2d','2e','3a','3b','3c','4a','4b','4c','4d','4e','5a','5b','5c','6a','6b','6c','6d','6e','7a','7b','7c','7d','8a','8b','8c','8d','9a','9b','9c','9d','9e','9f','9g','10a','10b','10c','10d','10e','11a','11b','11c','11d','11e']
CLIP={'2c':dict(s0=7,n=48,labels=[dict(text='haemagglutinin (on the virus)',dx=-60,dy=-200,s=7,fr=.5),dict(text='sialic acid (on the cell)',dx=-60,dy=-190,s=7,fr=.72)],anchors=[{'0':[.2,.3],'1':[.2,.75]}]*48)}
def info(k):return CLIP[k] if k in CLIP else json.load(open(f'{D}/{k}/a.json'))
S0={k:info(k)['s0'] for k in ORDER if k in CLIP or os.path.exists(f'{D}/{k}/a.json')}
def start(k):
    i=S0[k];s,q,t=SENT[i];return s['start'] if q is s['sent'][0] else t-.25
def span(k):
    i=ORDER.index(k);return round(start(k)*FPS),(round(start(ORDER[i+1])*FPS) if i+1<len(ORDER) else round(END*FPS))
ez=lambda x:(lambda u:u*u*(3-2*u))(max(0,min(1,x)))
def wrap(t,f,w):
    L=[];l=''
    for q in t.split(' '):
        n=(l+' '+q).strip()
        if f.getlength(n)>w and l:L.append(l);l=q
        else:l=n
    return L+[l]
nb=lambda t:t.replace(' °C','\u00a0°C').replace('4 ±','4\u00a0±').replace('± 2','±\u00a02')
_c={}
def sprite(key,fn):
    if key not in _c:_c[key]=fn()
    return _c[key]
def paste(im,sp,x,y,a):
    if a<=.01:return
    if a<.99:sp=sp.copy();sp.putalpha(sp.getchannel('A').point(lambda v:int(v*a)))
    im.alpha_composite(sp,(int(max(0,x)),int(max(0,y))))
def tag(t):
    def f():
        if t in('tick','cross'):
            s=Image.new('RGBA',(84,84));d=ImageDraw.Draw(s);d.ellipse([3,3,81,81],fill=(38,150,90) if t=='tick' else (200,45,50),outline='white',width=4)
            for q in([[(25,43),(38,57),(60,29)]] if t=='tick' else [[(28,28),(56,56)],[(56,28),(28,56)]]):d.line(q,fill='white',width=8,joint='curve')
            return s
        if t=='→':
            s=Image.new('RGBA',(130,60));d=ImageDraw.Draw(s);d.line([(6,30),(100,30)],fill=(245,185,65),width=12);d.polygon([(90,4),(126,30),(90,56)],fill=(245,185,65));return s
        if t=='?':
            s=Image.new('RGBA',(200,260));ImageDraw.Draw(s).text((100,130),'?',font=F(210),fill=(245,185,65),anchor='mm');return s
        g=F(32);w=int(g.getlength(t))+36;s=Image.new('RGBA',(w,60));d=ImageDraw.Draw(s);d.rounded_rectangle([1,1,w-2,58],14,fill=(6,16,22,220),outline=(255,255,255,190),width=2);d.text((w/2,29),t,font=g,fill='white',anchor='mm');return s
    return sprite(('t',t),f)
def panel(im,sc,T,alpha,shown):
    def f():
        w=470;ft=F(30);z=38
        while F(z).getlength(sc['title'])>w-50:z-=1
        R=[]
        for it in sorted(sc['items'],key=lambda i:i['s']):
            b=wrap(nb(it['text']),ft,w-80);q=Image.new('RGBA',(w,len(b)*38+15));e=ImageDraw.Draw(q);e.ellipse([26,13,38,25],fill=(245,185,65))
            for i,l in enumerate(b):e.text((54,19+i*38),l,font=ft,fill='white',anchor='lm')
            R.append((it['s'],q))
        S=wrap(sc['src'],F(20,0),w-50) if sc.get('src') else [];sp=Image.new('RGBA',(w,len(S)*26+12)) if S else None
        for i,l in enumerate(S):ImageDraw.Draw(sp).text((26,14+i*26),l,font=F(20,0),fill=(185,205,212),anchor='lm')
        return z,R,sp
    z,R,sp=sprite(('p',sc['n']),f);a=[shown(s) for s,_ in R];h=84+sum(q.size[1]*x for x,(_,q) in zip(a,R))+(sp.size[1]+4 if sp else 4)
    bg=Image.new('RGBA',(472,int(h)+3));d=ImageDraw.Draw(bg);d.rounded_rectangle([0,0,470,int(h)],22,fill=(6,20,27,212),outline=(120,200,210,120),width=2);d.text((26,46),sc['title'],font=F(z),fill=(140,225,235),anchor='lm');paste(im,bg,1412,48,alpha);y=86
    for x,(_,q) in zip(a,R):paste(im,q,1412,48+y,max(0,x*2-1)*alpha);y+=q.size[1]*x
    if sp:paste(im,sp,1412,48+y,alpha)
def caption(t):
    def f():
        L=wrap(t,F(36,0),1680);h=len(L)*46+26;s=Image.new('RGBA',(W,h));d=ImageDraw.Draw(s);w=max(F(36,0).getlength(l) for l in L)+60;d.rounded_rectangle([W/2-w/2,0,W/2+w/2,h-1],16,fill=(4,10,14,200))
        for i,l in enumerate(L):d.text((W/2,13+23+i*46),l,font=F(36,0),fill='white',anchor='mm')
        return s
    return sprite(('c',t),f)
NOTE=lambda:sprite('note',lambda:(lambda s:(ImageDraw.Draw(s).text((4,18),'Schematic, not to scale',font=F(22,0),fill=(255,255,255,215),anchor='lm'),s)[1])(Image.new('RGBA',(300,36))))
SCH={'2','3b','5','6b','6c','6d','8b','9f','11a','11b','11c','11d'}
# label tidying after render: (shot, start of text) -> new dx, dy, and shift of the pointed-at spot (all in pixels)
FIX={('4c','washed'):(-270,-60,-60,0),('2e','your swab'):(-20,-95,120,20),('2e','→'):(0,0,-32,0),('10c','labelled'):(-330,60,-70,60),('9g','biosafety'):(0,-250,0,-120),('10e','do not'):(40,110,0,165)}
def overlay(img,k,I,fi,T,full=False,hold=0):
    "fi = position in the rendered frames; T = film time"
    z=1+.0032*hold;w,h=img.size
    if z>1.0001:cx,cy=w*.4,h*.45;img=img.transform((w,h),Image.AFFINE,(1/z,0,cx-cx/z,0,1/z,cy-cy/z),Image.BICUBIC)
    im=img.convert('RGBA');sc,_,_=SENT[I['s0']];d=ImageDraw.Draw(im,'RGBA')
    A=lambda s,fr:1 if full else ez((T-(SENT[s][2]+SENT[s][1]['d']*fr))/.45)
    for j,l in enumerate(I['labels']):
        a=A(l['s'],l['fr'])
        if a<=.01:continue
        sp=tag(nb(l['text']));tw,th=sp.size;q=I['anchors'][min(len(I['anchors'])-1,int(round(fi)))].get(str(j))
        if q is None:x,y=l['dx'],l['dy'];x=max(tw/2+16,min(x,1378-tw/2))
        else:
            fx=next((v for (a1,b1),v in FIX.items() if a1==k and l['text'].startswith(b1)),(l['dx'],l['dy'],0,0));l=dict(l,dx=fx[0],dy=fx[1]);px,py=q[0]*W+fx[2],q[1]*H+fx[3];px=W*.4+(px-W*.4)*z;py=H*.45+(py-H*.45)*z;x=max(tw/2+16,min(px+l['dx'],1378-tw/2));y=max(th/2+12,min(py+l['dy'],H-175))
            if l['text'] not in('tick','cross','→','?') and (abs(px-x)>tw/2+14 or abs(py-y)>th/2+14):
                ex=max(x-tw/2,min(px,x+tw/2));ey=y if abs(ex-px)>1 else y+(29 if py>y else -29);c=int(235*a);d.line([(ex,ey),(px,py)],fill=(255,255,255,c),width=3);d.ellipse([px-7,py-7,px+7,py+7],fill=(255,255,255,c))
        paste(im,sp,x-tw/2,y-th/2,a)
    off=next(i for i,(s,_,_) in enumerate(SENT) if s is sc);seen=max([I['s0']]+[l['s'] for l in I['labels']])
    panel(im,sc,T,1 if full else ez((T-sc['start']-.3)/.5),lambda s:(1 if off+s<=seen else 0) if full else A(off+s,0))
    if any(k==s or k[:-1]==s for s in SCH):paste(im,NOTE(),20,20 if False else H-40,1)
    if full:c=SENT[I['s0']][1]['text']
    else:
        c=None
        for s,q,t in SENT:
            if t-.05<=T<t+q['d']+.35:c=q['text']
    if c:sp=caption(c);paste(im,sp,0,H-44-sp.size[1],1)
    return im.convert('RGB')
def src(k):return D+'/2c' if k in CLIP else f'{D}/{k}'
if __name__=='__main__':
    for k in sys.argv[4:]:
        I=info(k);n=I['n']
        if MODE=='still':
            overlay(Image.open(f'{src(k)}/{n-1:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS),k,I,n-1,0,True).save(f'{O}/{k}.jpg',quality=88);continue
        a,b=span(k);N=b-a;mv=2*(n-1)
        if N<mv+5:rate=(N-5)/mv # very short shot: play the move a little faster
        else:rate=1
        HF=all(os.path.exists(f'{src(k)}/h{i:04d}.png') for i in range(n-1))
        if HF: # real in-between frames were rendered: use them instead of estimating
            t=f'{O}/seq_{k}';os.makedirs(t,exist_ok=True)
            for i in range(2*n-1):
                q=f'{t}/{i:04d}.png';os.path.lexists(q) and os.remove(q);os.symlink(os.path.abspath(f'{src(k)}/'+(f'h{i//2:04d}.png' if i%2 else f'{i//2:04d}.png')),q)
        rd=subprocess.Popen(['ffmpeg','-v','error','-framerate','25' if HF else '12.5','-i',f'{O}/seq_{k}/%04d.png' if HF else f'{src(k)}/%04d.png','-vf',('' if HF else 'minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:vsbmc=1,')+'scale=1920:1080:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);fr=[]
        while True:
            q=rd.stdout.read(W*H*3)
            if len(q)<W*H*3:break
            fr.append(q)
        last=Image.open(f'{src(k)}/{n-1:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS)
        wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-threads','2',f'{O}/{k}.mp4'],stdin=subprocess.PIPE)
        sc=k[:-1];i0=ORDER.index(k);newin=i0>0;prev=None
        if newin:
            pk=ORDER[i0-1];pi=info(pk);pa,pb=span(pk);pim=Image.open(f'{src(pk)}/{pi["n"]-1:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS);prev=overlay(pim,pk,pi,pi['n']-1,(pb-1)/FPS,False,max(0,(pb-pa-1-2*(pi['n']-1))/FPS))
        for i in range(N):
            j=i/rate;m=int(round(j));im=Image.frombuffer('RGB',(W,H),fr[m]) if m<min(len(fr),mv) else last
            im=overlay(im,k,I,min(n-1,j/2),(a+i)/FPS,False,max(0,(i-mv*rate)/FPS))
            if prev and i<9:im=Image.blend(prev,im,ez((i+1)/10)) # short cross-fade
            if k=='1a' and i<12:im=Image.blend(Image.new('RGB',(W,H)),im,(i+1)/13)
            if k==ORDER[-1] and N-i<=20:im=Image.blend(Image.new('RGB',(W,H)),im,(N-i-1)/20)
            wr.stdin.write(im.tobytes())
        wr.stdin.close();wr.wait();print('COMP',k,N,'move',mv,'hold s',round((N-mv*rate)/FPS,1),flush=True)
