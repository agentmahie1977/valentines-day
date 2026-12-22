"""Read the approved script, speak each sentence, write timeline.json, guide.wav and captions.srt.
Usage: timeline.py [path/to/piper-voice.onnx]   (no argument: use the recordings in narration/, else espeak-ng)"""
import json,os,re,subprocess,sys,wave
PIPER=None
if len(sys.argv)>1:
    from piper_tts import PiperVoice,SynthesisConfig
    PIPER=PiperVoice.load(sys.argv[1]); CFG=SynthesisConfig(length_scale=1.12,noise_scale=0.5)
RATE='158'; GAP=0.32; LEAD=0.9; TAIL=1.3; SR=22050
REVEAL={1:[1,1,2,3],2:[1,5],3:[2,3,5],4:[2,5,6,7,8],5:[1,2,3,5],6:[1,4,5,6,7,8],7:[4,3,6,7],8:[1,2,4],9:[0,2,6],10:[0,1,2],11:[6,3,4,7]}
SAY=[('WOAH','Whoa'),("Alsever's",'Allsevers'),('H5N1','H 5 N 1'),('PBS','P B S'),('USDA','U S D A'),('FAO','F A O'),('PPE','P P E'),(' HI.',' H I.'),('HA test','H A test')]
if PIPER: SAY=[('WOAH','[[dˈʌbəljuː ˈəʊ ˈeɪ ˈeɪtʃ]]'),('FAO','[[ˈɛf ˈeɪ ˈəʊ]]'),('Newcastle','[[nˈuːkˌasəl]]'),('sialic','[[saɪˈælɪk]]'),('H5N1','H 5 N 1'),('HA test','[[ˈeɪtʃ ˈeɪ]] test'),(' HI.',' [[ˈeɪtʃ ˈaɪ]].')]
s=open('../2_script.md').read(); scenes=[]; t=0; pcm=b''; srt=[]
def sil(d): return b'\0\0'*int(d*SR)
for x in re.split(r'(?m)^## (?=Scene)',s)[1:]:
    n=int(re.match(r'Scene (\d+)',x).group(1)); title=re.match(r'Scene \d+\. (.*?) \(',x).group(1)
    nar=re.search(r'\*\*NARRATION\*\*.*?\n\n(.*?)\n\n\*\*ON-SCREEN',x,re.S).group(1).strip(); nar=re.sub(r'\s*\[N2\]','',nar)
    items=re.findall(r'(?m)^- (.*?)\s*$',x.split('**ON-SCREEN TEXT**')[1].split('**FACTS**')[0])
    src=[i for i in items if i.startswith('Source')]; items=[i for i in items if not i.startswith('Source')]
    assert len(items)==len(REVEAL[n]),(n,items)
    st=t; pcm+=sil(LEAD); t+=LEAD; S=[]
    for q in re.split(r'(?<=[.?])\s+(?=[A-Z])',nar):
        say=q
        for a,b in SAY: say=say.replace(a,b)
        f=f'narration/{len(srt):02d}.wav'  # checked recordings; replace these files to change the voice
        if os.path.exists(f) and not PIPER: pass
        elif PIPER:
            with wave.open(f,'wb') as o: PIPER.synthesize_wav(say,o,syn_config=CFG)
        else: subprocess.run(['espeak-ng','-v','en-gb-x-rp','-s',RATE,'-w',f,say],check=True)
        w=wave.open(f); assert w.getframerate()==SR; d=w.readframes(w.getnframes()); L=len(d)/2/SR
        S.append({'t':round(t-st,3),'d':round(L,3),'text':q}); srt.append((t,t+L,q)); pcm+=d+sil(GAP); t+=len(d)/2/SR+int(GAP*SR)/SR
    pcm+=sil(TAIL); t=len(pcm)/2/SR
    scenes.append({'n':n,'title':title,'start':round(st,3),'dur':round(t-st,3),'sent':S,'items':[{'text':i,'s':r} for i,r in zip(items,REVEAL[n])],'src':src[0] if src else ''})
w=wave.open('build/guide.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm); w.close()
f=lambda v:f"{int(v//3600):02d}:{int(v%3600//60):02d}:{int(v%60):02d},{int(v%1*1000):03d}"
open('captions.srt','w').write('\n'.join(f"{i}\n{f(a)} --> {f(b+.2)}\n{q}\n" for i,(a,b,q) in enumerate(srt,1)))
json.dump({'dur':t,'scenes':scenes},open('timeline.json','w'),indent=1)
print(t/60,[ (z['n'],z['dur']) for z in scenes]); print(sum(len(q.split()) for _,_,q in srt),'words')
