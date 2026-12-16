#!/usr/bin/env python3
"""After the Silence - episode renderer.
usage: build_episode.py EPISODE.json FRAMES_DIR OUT.mp4 [WORKDIR]
EPISODE.json: {"number":2,"title":"...","lines":["...", ...],"music_seed":2}
FRAMES_DIR holds k1.png..k6.png (9:16 watercolor keyframes). Needs kokoro files in ./ (see README)."""
import json, os, subprocess, sys, math, numpy as np, cv2, soundfile as sf
from collections import deque
from PIL import Image, ImageDraw, ImageFont
from skimage.morphology import skeletonize
from scipy.ndimage import distance_transform_edt
from scipy.signal import fftconvolve, butter, lfilter
HERE=os.path.dirname(os.path.abspath(__file__))
EP,FRAMES,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
WD=sys.argv[4] if len(sys.argv)>4 else '/tmp/atsw'; os.makedirs(WD,exist_ok=True)
ep=json.load(open(EP)); lines=ep['lines']; W,H=1080,1920; M=26
def sh(cmd): subprocess.run(cmd,check=True)
# ---------------- 1. narration (exact timing) ----------------
from kokoro_onnx import Kokoro
K=Kokoro(os.path.join(HERE,'kokoro-v1.0.onnx'),os.path.join(HERE,'voices-v1.0.bin')); SR=24000
def synth(speed):
    out=[]
    for t in lines:
        for a_,b_ in ep.get('pronounce',{}).items(): t=t.replace(a_,b_)
        s,_=K.create(t,voice='bm_george',speed=speed,lang='en-gb'); idx=np.where(np.abs(s)>0.012)[0]
        s=s[max(0,idx[0]-200):idx[-1]+600] if len(idx) else s; out.append(s)
    return out
speed=0.9; segs=synth(speed)
def layout(segs):
    t=0.9; win=[]
    for s,l in zip(segs,lines):
        d=len(s)/SR; win.append((t,t+d)); t+=d+(0.65 if l.rstrip().endswith(('?','.')) else 0.45)
    return win
win=layout(segs)
if win[-1][1]>56.8:
    speed=min(1.3,speed*(win[-1][1]-0.9)/(56.8-0.9)); segs=synth(speed); win=layout(segs)
T=min(60.0,math.ceil(win[-1][1]+3.2)); print('speech end',round(win[-1][1],1),'T',T,'speed',round(speed,2),flush=True)
voice=np.zeros(int(T*SR)+SR)
for s,(a,b) in zip(segs,win): i=int(a*SR); voice[i:i+len(s)]+=s[:len(voice)-i]
sf.write(f'{WD}/voice.wav',voice[:int(T*SR)],SR)
# ---------------- 2. music ----------------
def music(T,seed):
    S=44100; N=int(T*S); rng=np.random.default_rng(seed)
    progs=[[[57,60,64,67,71],[53,57,60,64],[48,55,59,64],[55,59,62,66,69]],
           [[50,57,60,64],[46,53,57,62],[53,57,60,64],[48,55,60,64,67]],
           [[52,59,62,67],[48,55,59,64],[45,52,57,60,64],[55,59,62,66]],
           [[55,59,62,66],[52,56,59,64],[57,61,64,68],[50,57,62,66]]]
    p=progs[seed%len(progs)]; cl=7.5; ch=[p[i%4] for i in range(int(math.ceil(T/cl)))]
    ch[-1]=[48,55,59,64,71] # resolve
    hz=lambda m:440*2**((m-69)/12); mus=np.zeros(N+S*10); tt=lambda L:np.arange(L)/S
    for ci,c in enumerate(ch):
        s=int(ci*cl*S); L=int((cl+2.5)*S); t=tt(L); seg=np.zeros(L)
        for m in c:
            for det in (-0.12,0,0.14):
                f=hz(m-12)*2**(det/12); seg+=np.sin(2*np.pi*f*t+rng.uniform(0,6.28))*.5+np.sin(2*np.pi*2*f*t+rng.uniform(0,6.28))*.08
        a=np.minimum(t/2.5,1)*np.minimum((L/S-t)/2.5,1); mus[s:s+L]+=seg*np.clip(a,0,1)*0.035/(len(c)/4)
    def note(m,dur=5.0,vel=1.0):
        t=tt(int(dur*S)); f=hz(m)
        x=np.sin(2*np.pi*f*t)*np.exp(-t*1.3)+.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*2.6)+.12*np.sin(2*np.pi*3*f*t)*np.exp(-t*4.5)
        return x*np.minimum(t/0.006,1)*vel
    beat=60/64
    for ci,c in enumerate(ch):
        base=ci*cl; pat=[c[1],c[2],c[3 if len(c)>3 else 2],c[2],c[-1],c[3 if len(c)>3 else 2],c[2],c[1]]
        for k,m in enumerate(pat):
            if rng.random()<.25: continue
            t0=base+k*beat+.1+rng.normal(0,.012)
            if t0<.5 or t0>T-1: continue
            x=note(m+12,vel=rng.uniform(.07,.12)); i=int(t0*S); mus[i:i+len(x)]+=x
        x=note(c[0]-12,dur=7.0,vel=.16); i=int(base*S); mus[i:i+len(x)]+=x
    mus=mus[:N]; irt=tt(int(3.2*S)); ir=rng.normal(0,1,len(irt))*np.exp(-irt*1.9); b,a=butter(2,3500/(S/2)); ir=lfilter(b,a,ir); ir/=np.abs(ir).sum()**.5*8
    m=.55*mus+.9*fftconvolve(mus,ir)[:N]; b,a=butter(2,[60/(S/2),7000/(S/2)],'band'); m=lfilter(b,a,m)
    tt_=tt(N); m*=np.minimum(tt_/3,1)*np.minimum((T-tt_)/5,1); m/=np.abs(m).max(); sf.write(f'{WD}/music.wav',(m*.8).astype(np.float32),S)
music(T,int(ep.get('music_seed',ep.get('number',1))))
# ---------------- 3. scenes ----------------
groups=np.array_split(np.arange(len(lines)),6)
starts=[0.0]+[max(win[g[0]][0]-0.5,1.0) for g in groups[1:]]
starts=[round(x,2) for x in starts]
ds=[starts[i+1]-starts[i]+0.8 for i in range(5)]+[T-starts[5]+0.8]
for i,d in enumerate(ds):
    n=int(d*30)+1; z=f"1+0.07*on/{n}" if i%2==0 else f"1.07-0.07*on/{n}"
    sh(['ffmpeg','-y','-loglevel','error','-loop','1','-i',f'{FRAMES}/k{i+1}.png','-vf',
        f"scale=1620:2880:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30,format=yuv420p",
        '-t',str(d),'-c:v','libx264','-preset','veryfast','-crf','17',f'{WD}/sc{i}.mp4'])
ins=[];
for i in range(6): ins+=['-i',f'{WD}/sc{i}.mp4']
f=[]; prev='[0:v]'
for i in range(1,6):
    f.append(f"{prev}[{i}:v]xfade=transition=fade:duration=0.8:offset={starts[i]-0.8}[x{i}]"); prev=f'[x{i}]'
f.append(f"{prev}noise=alls=5:allf=t,format=yuv420p[vout]")
f.append("[6:a]aresample=44100,volume=1.5,asplit=2[vo][sc]"); f.append("[7:a]volume=0.55[mu]")
f.append("[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=80:release=900[md]")
f.append("[vo][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout]")
sh(['ffmpeg','-y','-loglevel','error']+ins+['-i',f'{WD}/voice.wav','-i',f'{WD}/music.wav','-filter_complex',';'.join(f),'-map','[vout]','-map','[aout]','-t',str(T),'-r','30','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','160k',f'{WD}/base.mp4'])
# ---------------- 4. captions (written by a glowing pen) ----------------
FB=__import__('font_intuitive').Intuitive
def font(sz): return ImageFont.truetype(FB,sz)
EMPH={'elias','behind','becoming','breath','alone','enough','ready','begin','home','worth'}
def sn(h,w,scale,seed):
    r=np.random.default_rng(seed); n=r.random((h//scale+2,w//scale+2)).astype(np.float32); return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)[:h,:w]
def fill_tex(w,h,seed):
    n=sum(sn(h,w,s,seed+s)*a for s,a in ((26,1),(12,.8),(6,.5))); g=cv2.GaussianBlur(n,(0,0),1.1); gy,gx=np.gradient(g); shd=(-gx-gy)*5.5
    r=np.random.default_rng(seed); cr=np.zeros((h,w),np.float32)
    for _ in range(max(4,w//45)): cv2.line(cr,(int(r.integers(0,w)),int(r.integers(0,h))),(int(r.integers(0,w)),int(r.integers(0,h))),1.0,1)
    cr=cv2.GaussianBlur(cr,(0,0),0.8)*-0.16; base=np.array([250,241,222],np.float32)
    return np.clip(base[None,None,:]*(1+shd[...,None]*0.3+cr[...,None]),135,255)
def layer(m2,fill):
    mi=cv2.GaussianBlur(m2,(0,0),2.0); edge=np.clip(m2-mi,0,1); gy,gx=np.gradient(cv2.GaussianBlur(m2,(0,0),1.5)); bev=(-gx-gy)*1.3
    fl=np.clip(fill*(1-edge[...,None]*0.28+bev[...,None]*0.25),120,255)
    S=np.roll(np.roll(m2,4,axis=0),3,axis=1); S=np.clip(cv2.GaussianBlur(S,(0,0),3.6)*1.5,0,0.9); shc=np.array([14,12,40],np.float32)
    a=m2+S*(1-m2); prem=fl*m2[...,None]+shc[None,None,:]*(S*(1-m2))[...,None]; return np.dstack([prem,a*255]).clip(0,255).astype(np.uint8)
def stroke_order(mb):
    sk=skeletonize(mb>0)
    if sk.sum()==0: return np.zeros(mb.shape,np.float32)
    n,lab=cv2.connectedComponents(sk.astype(np.uint8),connectivity=8); D=np.full(mb.shape,-1.0,np.float32); comps=[]
    for c in range(1,n):
        ys,xs=np.where(lab==c); comps.append((xs.min(),c,ys,xs))
    comps.sort(key=lambda z:z[0]); off=0.0; nb=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    for _,c,ys,xs in comps:
        pts=set(zip(ys.tolist(),xs.tolist())); deg=lambda p:sum(((p[0]+a,p[1]+b) in pts) for a,b in nb)
        ends=[p for p in pts if deg(p)<=1]; start=min(ends or pts,key=lambda p:(p[1],p[0])); dist={start:0.0}; q=deque([start])
        while q:
            p=q.popleft()
            for a,b in nb:
                r=(p[0]+a,p[1]+b)
                if r in pts and r not in dist: dist[r]=dist[p]+(1.414 if a and b else 1.0); q.append(r)
        mx=max(dist.values())+1
        for p,dv in dist.items(): D[p]=off+dv
        off+=mx+3
    idx=distance_transform_edt(~(D>=0),return_distances=False,return_indices=True); T_=D[idx[0],idx[1]]; return np.clip(T_/max(off,1),0,1).astype(np.float32)
rng=np.random.default_rng(21)
def build_word(word,fs,seed,spacing=0,tilt=2.0):
    f=font(fs); adv=[f.getlength(c)+spacing for c in word]; wpx=int(sum(adv))+2*M+14; hpx=int(fs*1.9)+2*M
    mk=Image.new('L',(wpx,hpx),0); d=ImageDraw.Draw(mk); x=M+6; by=M+int(fs*1.15)
    if spacing:
        for c,a in zip(word,adv): d.text((x,by),c,font=f,fill=255,anchor='ls',stroke_width=1); x+=a
    else: d.text((x,by),word,font=f,fill=255,anchor='ls',stroke_width=1)
    mk=mk.rotate(float(rng.uniform(-tilt,tilt)),resample=Image.BICUBIC,center=(wpx/2,by)); m=np.array(mk,np.float32)/255.; mb=cv2.GaussianBlur(m,(0,0),1.0)
    Tm=stroke_order(mb>0.5); m2=np.clip((mb-0.5+(sn(hpx,wpx,5,seed)-.5)*0.5)*4.0+0.5,0,1)
    return dict(Pf=layer(m2,fill_tex(wpx,hpx,seed+3)),T=Tm,m2=m2,w=wpx,h=hpx,by=by,ox=int(rng.integers(0,150)),oy=int(rng.integers(0,150)),wlen=sum(adv))
POOL=[(sn(560,960,14,500+k)-.5,sn(560,960,14,900+k)-.5) for k in range(4)]
labels=[]
for i,t in enumerate(lines):
    last=i==len(lines)-1; base=78 if last else 58; items=[]
    for k,w in enumerate(t.split()):
        fs=int(base*1.22) if w.lower().strip('.,?!') in EMPH else base; items.append(dict(word=w,fs=fs,wlen=font(fs).getlength(w),seed=i*500+k*11))
    rows=[[]]; cur=0
    for it in items:
        w=it['wlen']+it['fs']*0.3
        if cur+w>820 and rows[-1]: rows.append([]); cur=0
        rows[-1].append(it); cur+=w
    lh=int(base*1.42); y=0; allw=[]
    for r in rows:
        tot=sum(it['wlen'] for it in r)+sum(it['fs']*0.3 for it in r[:-1]); x=-tot/2
        for it in r:
            Wd=build_word(it['word'],it['fs'],it['seed']); Wd['px']=x-M-6; Wd['py']=y+float(rng.uniform(-3,3))-Wd['by']; allw.append(Wd); x+=it['wlen']+it['fs']*0.3
        y+=lh
    wts=np.array([len(it['word']) for it in items],float)+1.5; s0,e0=win[i]; cum=np.concatenate([[0],np.cumsum(wts)])/wts.sum(); wt=[s0+(e0-s0)*c for c in cum]
    tail=[]
    if last:
        fs2=26; ty=y+16; f2=font(fs2); sp2=9; parts=["AFTER","THE","SILENCE"]; tw=[sum(f2.getlength(c)+sp2 for c in p) for p in parts]; gap=26; tot=sum(tw)+gap*2; x=-tot/2
        for p,w2 in zip(parts,tw):
            Wd=build_word(p,fs2,7000+len(tail)*13,spacing=sp2,tilt=0.5); Wd['px']=x-M-6; Wd['py']=ty-Wd['by']; tail.append(Wd); x+=w2+gap
        y=ty+fs2
    labels.append(dict(words=allw,wt=wt,s=s0,e=e0,totalh=y,last=last,tail=tail))
def ss(x,a,b): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
GLOW=np.array([255,246,216],np.float32)
def draw_word(frame,Wd,ax,ay,p,pa,t):
    h,w=Wd['h'],Wd['w']; Pf=Wd['Pf'].astype(np.float32)
    if p<1.1:
        Tm=Wd['T']; m2=Wd['m2']; paper=ss(p*1.3-Tm,0.24,0.40); glow=ss(p*1.3-Tm,0.0,0.03)*m2; gl=glow*(1-paper); halo=cv2.GaussianBlur(gl,(0,0),5)*0.55
        Qp=Pf*paper[...,None]; ga=np.clip(gl+halo*(1-m2),0,1); Qg=GLOW[None,None,:]*ga[...,None]
        Q=np.dstack([Qp[...,:3]+Qg*(1-Qp[...,3:4]/255.),np.clip(Qp[...,3]+ga*255*(1-Qp[...,3]/255.),0,255)])
    else: Q=Pf.copy()
    k=int(t*8)%4; nx,ny=POOL[k]; ox,oy=Wd['ox'],Wd['oy']; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    Q=cv2.remap(Q.astype(np.float32),xx+(nx[oy:oy+h,ox:ox+w]*3).astype(np.float32),yy+(ny[oy:oy+h,ox:ox+w]*3).astype(np.float32),cv2.INTER_LINEAR)
    x0=int(round(ax)); y0=int(round(ay)); xs=max(0,x0); ys=max(0,y0); xe=min(W,x0+w); ye=min(H,y0+h)
    if xe<=xs or ye<=ys: return
    q=Q[ys-y0:ye-y0,xs-x0:xe-x0]; A=q[...,3:4]/255.*pa; reg=frame[ys:ye,xs:xe].astype(np.float32)
    frame[ys:ye,xs:xe]=np.clip(reg*(1-A)+q[...,:3]*pa,0,255).astype(np.uint8)
def comp(frame,t):
    for Lb in labels:
        a0=Lb['s']-0.6; a1=Lb['e']+0.9
        if t<a0 or t>a1: continue
        pa=min(1,max(0,(a1-t)/0.6)); top=(1500 if Lb['last'] else 1560)-Lb['totalh']/2
        for k,Wd in enumerate(Lb['words']):
            nxt=Lb['wt'][k+1] if k+1<len(Lb['wt']) else Lb['e']; span=max(0.32,min(1.0,(nxt-Lb['wt'][k])*1.05)); p=(t-(Lb['wt'][k]-0.22))/span
            if p>0: draw_word(frame,Wd,W/2+Wd['px'],top+Wd['py'],p,pa,t)
        for k,Wd in enumerate(Lb['tail']):
            p=(t-(Lb['e']-1.7+k*0.35))/0.55
            if p>0: draw_word(frame,Wd,W/2+Wd['px'],top+Wd['py'],p,pa,t)
    return frame
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',f'{WD}/base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',f'{WD}/base.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','copy','-t',str(T),'-movflags','+faststart',OUT],stdin=subprocess.PIPE)
n=0; fsz=W*H*3; last=None; NF=int(T*30)
def emit(fr,n):
    t=n/30
    if t>T-1.2: fr=(fr.astype(np.float32)*max(0,1-(t-(T-1.2))/1.2)).astype(np.uint8)
    enc.stdin.write(fr.tobytes())
while True:
    b=dec.stdout.read(fsz)
    if len(b)<fsz: break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); fr=comp(fr,n/30); last=fr; emit(fr,n); n+=1
while n<NF: emit(last,n); n+=1
enc.stdin.close(); enc.wait(); print('done',OUT,n,'frames',flush=True)
