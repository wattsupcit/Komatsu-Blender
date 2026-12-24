import numpy as np, wave
SR=44100; T=37.30; N=int(SR*T); out=np.zeros(N); rng=np.random.default_rng(7)
def put(t,x,g=1.0):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; out[i:i+len(x)]+=x*g
def env(n,a=0.005,d=0.2):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def lp(x,k):  # one-pole lowpass
    y=np.empty_like(x); acc=0.0
    for i in range(len(x)): acc+=k*(x[i]-acc); y[i]=acc
    return y
def lpf(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/np.sqrt(1+(f/fc)**4); return np.fft.irfft(X,len(x))
def hpf(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=(f/fc)**2/np.sqrt(1+(f/fc)**4); return np.fft.irfft(X,len(x))
def thud(f0=70,d=0.22,n=0.35):
    L=int(SR*0.5); t=np.arange(L)/SR; s=np.sin(2*np.pi*(f0*t+ (f0*0.6)*0.08*(1-np.exp(-t/0.08))))*np.exp(-t/d)
    return s+lpf(rng.standard_normal(L),900)*np.exp(-t/0.05)*n
def clack(f0=900,d=0.035):
    L=int(SR*0.15); t=np.arange(L)/SR; return (np.sin(2*np.pi*f0*t)+0.6*np.sin(2*np.pi*f0*2.31*t))*np.exp(-t/d)+hpf(rng.standard_normal(L),2500)*np.exp(-t/0.008)*0.5
def whoosh(dur=0.3,f0=500,f1=2500,peak=0.6):
    L=int(SR*dur); t=np.arange(L)/L; x=rng.standard_normal(L); X=np.fft.rfft(x); f=np.fft.rfftfreq(L,1/SR); fc=(f0+f1)/2
    X*=np.exp(-((np.log(f+1)-np.log(fc))**2)/0.5); x=np.fft.irfft(X,L); e=np.exp(-((t-peak)**2)/0.045); return x/np.abs(x).max()*e
def pop(f0=520):
    L=int(SR*0.09); t=np.arange(L)/SR; return np.sin(2*np.pi*(f0*t+900*t*t))*np.exp(-t/0.02)
def ding(f0=1320,d=0.5):
    L=int(SR*1.0); t=np.arange(L)/SR; return (np.sin(2*np.pi*f0*t)+0.5*np.sin(2*np.pi*f0*2.01*t)+0.25*np.sin(2*np.pi*f0*3.02*t))*np.exp(-t/d)*np.minimum(1,t/0.002)
def crack(d=0.12):
    L=int(SR*0.4); t=np.arange(L)/SR; x=hpf(rng.standard_normal(L),700)*np.exp(-t/d); x[:int(SR*0.004)]*=3; return x
def crash(d=0.9):
    L=int(SR*2.2); t=np.arange(L)/SR; x=lpf(rng.standard_normal(L),2200)*np.exp(-t/d)+np.sin(2*np.pi*48*t)*np.exp(-t/0.5)*1.5
    for k in range(9): 
        i=int(rng.uniform(0.05,1.2)*SR); th=thud(rng.uniform(50,110),0.15,0.6); x[i:i+len(th)]+=th[:max(0,len(x)-i)]*rng.uniform(0.4,1)
    return x
def rumble(dur,rise=0.3,fall=0.4):
    L=int(SR*dur); t=np.arange(L)/SR; x=lpf(rng.standard_normal(L),90)*6+lpf(rng.standard_normal(L),300)*1.2
    x*=(1+0.5*np.sin(2*np.pi*7*t)); e=np.minimum(1,t/rise)*np.minimum(1,(dur-t)/fall); return x/np.abs(x).max()*e
def creak(f0=180,dur=0.22):
    L=int(SR*dur); t=np.arange(L)/SR; f=f0*(1+0.5*t/dur); ph=2*np.pi*np.cumsum(f)/SR; x=np.sign(np.sin(ph))*0.5+np.sin(ph*2.7)*0.3
    return lpf(x,1800)*np.sin(np.pi*t/dur)**2*(1+0.6*np.sin(2*np.pi*35*t))
def noise_bed(dur,fc0,fc1,fade=0.5):
    L=int(SR*dur); t=np.arange(L)/SR; x=hpf(lpf(rng.standard_normal(L),fc1),fc0); e=np.minimum(1,t/fade)*np.minimum(1,(dur-t)/fade); return x/np.abs(x).max()*e
def boing():
    L=int(SR*0.5); t=np.arange(L)/SR; f=220+500*t/0.5+60*np.sin(2*np.pi*14*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.2)
def step(): 
    L=int(SR*0.08); t=np.arange(L)/SR; return lpf(rng.standard_normal(L),700)*np.exp(-t/0.015)*2+np.sin(2*np.pi*110*t)*np.exp(-t/0.03)
def swish(): return whoosh(0.3,900,5000,0.5)
st={1: 0, 2: 85, 3: 168, 4: 262, 5: 347, 6: 440, 7: 528, 8: 578, 9: 670, 10: 806, 11: 860, 12: 1002}
def at(s,f): return (st[s]+f)/30
# S1
put(at(1,0)-0.02,whoosh(0.3,300,1500,0.85),0.5); put(at(1,8),thud(60,0.25),0.9); put(at(1,8),clack(520,0.05),0.6); put(at(1,11.5),clack(600),0.3); put(at(1,15),clack(650),0.2)
put(at(1,14),swish(),0.35); put(at(1,21),whoosh(0.45,700,3000,0.4),0.45); put(at(1,35),thud(110,0.1),0.5); put(at(1,35),clack(1100),0.5); put(at(1,41),clack(1300),0.25); put(at(1,36),swish(),0.55)
for k,f in enumerate(range(47,88,6)): put(at(1,f),creak(150+20*(k%3),0.2),0.22); 
for f in (50,62,74,86): put(at(1,f),ding(2100+200*(f%3),0.3),0.10)
put(at(1,22),pop(600),0.3)
# S2
put(at(2,20),rumble(1.45,0.25,0.45),0.75)
for f in range(24,54,8): put(at(2,f+6),step(),0.5)
for f in range(22,58,6): put(at(2,f),clack(400+rng.uniform(0,300),0.03),0.14); put(at(2,f+2),ding(1900+rng.uniform(0,500),0.2),0.05)
put(at(2,23),pop(700),0.35); put(at(2,60),swish(),0.55); put(at(2,58),pop(450),0.25)
# S3
put(at(3,6),pop(620),0.3); put(at(3,36),pop(700),0.3); put(at(3,56),swish(),0.55)
for k in range(3): put(at(3,68+k*6),ding(1568*(1.122**(k*2)),0.6),0.22)
# S4
put(at(4,4),pop(500),0.25); put(at(4,22),pop(640),0.3); put(at(4,34),swish(),0.55); put(at(4,56),whoosh(0.26,300,1400,0.9),0.5)
put(at(4,63),thud(48,0.35,0.8),1.0); put(at(4,63),crack(0.08),0.35); put(at(4,65.5),clack(300,0.05),0.4); put(at(4,72),ding(660,0.25),0.12)
# S5
for i,f0 in enumerate((8,26,44)):
    put(at(5,f0),whoosh(0.3,300,1500,0.9),0.45); put(at(5,f0+9),thud(62+6*i,0.22),0.85); put(at(5,f0+9),clack(500+60*i,0.05),0.55); put(at(5,f0+12.5),clack(620,0.03),0.25); put(at(5,f0+10),step(),0.3)
put(at(5,68),swish(),0.55)
for f in (78,82,87,92,97): put(at(5,f),creak(120+rng.uniform(0,60),0.2),0.4)
put(at(5,46),pop(680),0.25)
# S6
for f in range(0,36,8): put(at(6,f+3),step(),0.55)
for f in range(38,44,3): put(at(6,f),pop(380+f*4),0.22)
put(at(6,40),swish(),0.5); put(at(6,46),pop(720),0.35)
for f in (56,66,76): put(at(6,f),pop(420),0.14)
# S7
put(at(7,4),rumble(1.9,0.5,0.1),0.95); put(at(7,12),crack(0.15),0.45)
for f in range(8,56,5): put(at(7,f),clack(350+rng.uniform(0,400),0.03),0.18); put(at(7,f+2),ding(1800+rng.uniform(0,700),0.2),0.06)
put(at(7,10),pop(760),0.35)
for f in range(10,55,8): put(at(7,f+6),step(),0.45)
# S8
put(at(8,-2),rumble(3.35,0.1,0.3),0.95)
put(at(8,22),crack(0.12),0.5); put(at(8,34),crack(0.14),0.55); put(at(8,52),crack(0.3),0.95); put(at(8,52),thud(45,0.4,0.5),0.8)
put(at(8,60),whoosh(0.7,150,900,0.8),0.6); put(at(8,78),crash(0.8),1.0)
for f in range(62,90,5): put(at(8,f),step(),0.5)
put(at(8,54),pop(800),0.3)
# S9
put(at(9,-2),rumble(4.4,0.1,1.6),0.7)
for k,f in enumerate(range(0,126,6)): put(at(9,f),creak(130+25*(k%4),0.2),0.3*max(0.25,1-f/150)); 
for f in range(4,120,9): put(at(9,f),ding(2000+rng.uniform(0,600),0.25),0.07)
put(at(9,58),swish(),0.55)
for k,f in enumerate(range(68,132,8)): put(at(9,f),whoosh(0.3,120,500,0.5),0.5*max(0.3,1-(f-68)/90))
# S10
put(at(10,0),whoosh(1.2,400,1500,0.3),0.2); put(at(10,20),ding(1046,0.8),0.2); put(at(10,23),ding(1318,0.8),0.2); put(at(10,26),ding(1568,0.9),0.22)
for i in range(4): put(at(10,14+i*5),pop(500+60*i),0.2)
# S11
put(at(11,0),noise_bed(3.75,300,1600,0.4),0.3); put(at(11,0),noise_bed(3.7,3000,9000,0.4),0.13)
for k in range(5): put(at(11,4+k*13),whoosh(0.5,400,1800,0.5),0.3)
put(at(11,30),creak(90,0.4),0.5); put(at(11,43),crack(0.25),1.0); put(at(11,44),creak(70,0.5),0.5); put(at(11,50),whoosh(0.4,200,900,0.8),0.5); put(at(11,61),crash(0.5),0.7)
put(at(11,68),swish(),0.5); put(at(11,110),boing(),0.5); put(at(11,117),whoosh(0.25,1500,6000,0.4),0.25); put(at(11,124),ding(1760,0.7),0.16)
# S12
put(at(12,4),swish(),0.3); put(at(12,16),ding(1318,0.6),0.22); put(at(12,17),pop(640),0.3); put(at(12,19),ding(1760,0.7),0.2); put(at(12,44),swish(),0.55)
for k,f in enumerate(range(52,104,7)): put(at(12,f),creak(110+15*k,0.22),0.25)
put(at(12,62),whoosh(1.3,250,1300,0.9),0.4)
out=np.tanh(out*0.9)
w=wave.open('sfx2.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out/ max(1,np.abs(out).max())*0.95*32767).astype('<i2').tobytes()); w.close()
print('sfx ok', np.abs(out).max())
