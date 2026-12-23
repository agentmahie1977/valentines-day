# python overlay.py stills_dir out_dir : labels, key points and sources on top of the 3D pictures
import json,sys
from PIL import Image,ImageDraw,ImageFont
D,O=sys.argv[1:3];F=lambda z,b=1:ImageFont.truetype(__file__.rsplit('/',1)[0]+'/../video/fonts/AH-%s.ttf'%('Bold' if b else 'Regular'),z)
AI='WOAH Terrestrial Manual, Ch. 3.3.4';BI='WOAH Terrestrial Manual, Ch. 1.1.4';US='USDA VIRPRO0096.06';FA='FAO 2002/22'
# scene: title, key points (approved wording), sources, labels {anchor:(text,dx,dy)} offsets in px at 1920x1080
T={1:('Your sample arrives',['Haemagglutination (HA) test','US texts write "hemagglutination"','What? Why? Stored how?'],'',{}),
2:('What the HA test shows',['Virus links red cells = haemagglutination','Tested here: fluid from inoculated eggs, not the swab itself'],f'{AI}; {FA}, s10; Wilson 2017; Miller & Torchetti 2014',{'virus':('virus particle',-60,-270),'cell':('chicken red cell',-60,-170)}),
3:('Buffer: PBS',['PBS: the diluent','Isotonic, pH 7.0-7.4 (WOAH)','Store: 4-25 °C after autoclaving (USDA)'],f'{AI}; {US}; {FA}; Tran 2024',{'red cell keeps its shape':('red cell keeps its shape',-140,-330)}),
4:("Red blood cells and Alsever's",["Alsever's: anticoagulant, refrigerate","Blood in Alsever's: up to 2 weeks at 4 °C (USDA)",'Washed cells: USDA up to 1 week, FAO 1-2 days, both at 4 °C',"Follow your lab's validated procedure",'Pink fluid = discard'],f'{AI}; {US}; {FA}, s8 and App. 3',{'ok':('tick',0,0),'bad':('cross',0,0),'pink fluid = haemolysis':('haemolysis: discard',190,-60),'settled red cells':('settled red cells',-330,60)}),
5:('Controls',['Positive: always clumps','Negative: never clumps','Cell control: buffer + cells','Diluted positive control: 4 °C (USDA)'],f'{FA}, s10; {AI}; {US}',{'Positive':('Positive: film',0,-60),'Negative':('Negative: button',0,-60),'Cells only':('Cells only: button',0,-60)}),
6:('Plates',['V-bottom or U-bottom','Button = negative','Film = positive','Cover while cells settle'],f'{AI}; {FA}, s10; {US}',{'film: clumped':('film = clumped',-120,210),'button: not clumped':('button = not clumped',-120,230)}),
7:('Pipettes and tips',['Keep it upright','Same volume in every tip','Never by mouth',"Storage: follow the manufacturer's instructions"],f'{FA}, s2; {BI}',{'same volume in every tip':('same volume in every tip',-120,250),'multichannel pipette':('multichannel pipette',40,-190),'tips':('tips',-10,130)}),
8:('Centrifuge and refrigerator',['Centrifuge: pellets the cells','Refrigerator: 4 ± 2 °C',"Care: follow the manufacturer's instructions"],US,{'PBS':('PBS',130,-60),'buffy coat':('buffy coat',130,-20),'red cell pellet':('red cell pellet',130,40),'centrifuge':('centrifuge',-40,-150)}),
9:('Personal protective equipment',['Coat, closed shoes, gloves, glasses','Mask or respirator: by risk assessment','Possible HPAI virus isolation: respirator + Class II or III cabinet (WOAH, minimum)'],f'{BI}; Ch. 3.3.4 App.; CDC MMWR 2012;61(1); Alexander 2000; Drehoff 2024',{k:(k,-300,y) for k,y in(('safety glasses',-40),('long-sleeved coat',-20),('disposable gloves',30),('closed-toe footwear',-20))}),
10:('Waste',['Decontaminate before disposal','Nothing infectious down the sink','Sharps: labelled, puncture-resistant'],f'{BI}; CDC MMWR 2012;61(1)',{'autoclave':('autoclave',-40,-140),'labelled waste container':('closed, labelled waste',0,-190),'sharps container':('sharps container',30,-110)}),
11:('Our kit',['Positive: confirm with a further test, e.g. HI','Negative: does not exclude virus','Next: rapid HA, full HA'],f'{FA}, s10; {AI}; Miller & Torchetti 2014',{})}
def wrap(d,t,f,w):
    L=[];l=''
    for q in t.split(' '):
        n=(l+' '+q).strip()
        if d.textlength(n,font=f)>w and l:L.append(l);l=q
        else:l=n
    return L+[l]
def draw(n,W=1920,H=1080):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);ti,bu,src,lab=T[n];A=json.load(open(f'{D}/s{n}.json'))
    X=1395;w=470;f=F(31);h=112
    B=[wrap(d,b,f,w-80) for b in bu];S=wrap(d,'Sources: '+src,F(20,0),w-50) if src else [];h+=sum(len(b)*40+16 for b in B)+len(S)*26+(20 if S else 0);y=60
    d.rounded_rectangle([X,y,X+w,y+h],22,fill=(6,20,27,205),outline=(120,200,210,120),width=2);z=40
    while d.textlength(ti,font=F(z))>w-50:z-=1
    d.text((X+26,y+48),ti,font=F(z),fill=(140,225,235),anchor='lm');y+=92
    for b in B:
        d.ellipse([X+26,y+13,X+38,y+25],fill=(245,185,65))
        for l in b:d.text((X+54,y+19),l,font=f,fill='white',anchor='lm');y+=40
        y+=16
    y+=8
    for l in S:d.text((X+26,y+10),l,font=F(20,0),fill=(185,205,212),anchor='lm');y+=26
    for k,(t,dx,dy) in lab.items():
        px,py=A[k][0]*W,A[k][1]*H
        if t in('tick','cross'):
            c=(38,150,90) if t=='tick' else (200,45,50);d.ellipse([px-38,py-38,px+38,py+38],fill=c,outline='white',width=4)
            for q in([[(px-17,py+1),(px-4,py+15),(px+18,py-13)]] if t=='tick' else [[(px-14,py-14),(px+14,py+14)],[(px+14,py-14),(px-14,py+14)]]):d.line(q,fill='white',width=8,joint='curve')
            continue
        g=F(32);tw=d.textlength(t,font=g)+34;cx,cy=px+dx,py+dy;cx=max(tw/2+20,min(cx,1375-tw/2));cy=max(45,min(cy,H-45))
        if dx or abs(dy)>80:
            ex=max(cx-tw/2,min(px,cx+tw/2));ey=cy if ex!=px else (cy+28 if py>cy else cy-28);d.line([(ex,ey),(px,py)],fill=(255,255,255,235),width=3);d.ellipse([px-7,py-7,px+7,py+7],fill='white')
        d.rounded_rectangle([cx-tw/2,cy-29,cx+tw/2,cy+29],14,fill=(6,16,22,215),outline=(255,255,255,190),width=2);d.text((cx,cy),t,font=g,fill='white',anchor='mm')
    if n in(2,5,8):d.text((24,H-26),'Schematic, not to scale',font=F(22,0),fill=(255,255,255,210),anchor='lm')
    return im
if __name__=='__main__':
    for n in T:
        b=Image.open(f'{D}/s{n}.png').convert('RGBA').resize((1920,1080),Image.LANCZOS);Image.alpha_composite(b,draw(n)).convert('RGB').save(f'{O}/scene_{n:02d}.jpg',quality=93)
