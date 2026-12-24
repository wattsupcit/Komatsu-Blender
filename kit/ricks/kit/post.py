import json, subprocess, sys, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/claude/tower'); from words import W
R=sys.argv[1]; OUT=sys.argv[2]
T=json.load(open('/home/claude/tower/audio/timing.json')); cut={int(k):v for k,v in T['cut'].items()}; cuts=T['cuts']; total=T['total']
LEN={1:94,2:89,3:99,4:91,5:96,6:96,7:55,8:97,9:144,10:58,11:145,12:105}
def shift(t): return t-sum(c for a,c in cuts if a<t)
# caption chunks
chunks=[]; cur=[]
for w,t in W:
    if cur and (len(cur)==2 or len(' '.join(x[0] for x in cur))+len(w)>12 or cur[-1][0][-1] in '.,”'):
        chunks.append(cur); cur=[]
    cur.append((w,shift(t)))
chunks.append(cur)
caps=[(' '.join(x[0] for x in c), c[0][1]) for c in chunks]
caps=[(txt,t,(caps[i+1][1] if i+1<len(caps) else t+0.8)) for i,(txt,t) in enumerate(caps)]
F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'; font=ImageFont.truetype(F,68); font.set_variation_by_name('ExtraBold')
cache={}
def cap_img(txt):
    if txt not in cache:
        im=Image.new('RGBA',(1080,170),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((540,85),txt,font=font,fill='white',anchor='mm',stroke_width=7,stroke_fill='#1E1424')
        a=np.asarray(im).astype(np.float32); cache[txt]=(a[...,:3],a[...,3:]/255)
    return cache[txt]
# video graph: scene clips with 6-frame dissolves
ins=[]; fl=[]; lens=[]
for s in range(1,13):
    f=glob.glob(f'{R}/sc{s:02d}_*.mp4')[0]; ins+=['-i',f]; L=LEN[s]-cut[s]; lens.append(L+6)
    fl.append(f'[{s-1}:v]trim=start_frame=3:end_frame={3+L+6},setpts=PTS-STARTPTS,fps=30[c{s}]')
prev='[c1]'; off=0
for s in range(2,13):
    off+=lens[s-2]-6; fl.append(f'{prev}[c{s}]xfade=transition=fade:duration=0.2:offset={off/30:.4f}[x{s}]'); prev=f'[x{s}]'
fl.append(f"{prev}trim=start_frame=3:end_frame={3+total},setpts=PTS-STARTPTS,eq=contrast=1.06,curves=all='0/0 0.25/0.21 0.75/0.79 1/1',vignette=PI/4.8,format=rgb24[v]")
dec=subprocess.Popen(['ffmpeg','-v','error']+ins+['-filter_complex',';'.join(fl),'-map','[v]','-f','rawvideo','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','/home/claude/tower/audio/mix3.wav','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
n=0; y0=int(1920*0.70)-85
while True:
    buf=dec.stdout.read(1080*1920*3)
    if len(buf)<1080*1920*3: break
    t=n/30; fr=np.frombuffer(buf,np.uint8).reshape(1920,1080,3)
    for txt,a,b in caps:
        if a<=t<b:
            rgb,al=cap_img(txt); k=min(1.0,(t-a)*30/2+0.5)   # 2-frame pop
            fr=fr.copy(); reg=fr[y0:y0+170].astype(np.float32); fr[y0:y0+170]=(reg*(1-al)+rgb*al).astype(np.uint8); break
    enc.stdin.write(fr.tobytes()); n+=1
enc.stdin.close(); enc.wait(); print('frames',n,'expected',total, 'caps',len(caps)); print([c[0] for c in caps])
