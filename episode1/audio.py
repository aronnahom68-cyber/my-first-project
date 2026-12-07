import json, wave
import numpy as np
SR=44100
TL=json.load(open('events.json'))
DUR=TL['duration']; N=int(SR*DUR)
rng=np.random.default_rng(42)
mix=np.zeros((N,2))

def place(sig,t0,gl=1.0,gr=1.0):
    i=int(t0*SR)
    if i>=N: return
    if i<0: sig=sig[-i:]; i=0
    j=min(N,i+len(sig)); s=sig[:j-i]
    mix[i:j,0]+=s*gl; mix[i:j,1]+=s*gr

def tt(d): return np.arange(int(d*SR))/SR
def fbp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR)
    m=np.ones_like(f)
    if lo: m*=1/(1+(lo/np.maximum(f,1))**4)
    if hi: m*=1/(1+(f/hi)**4)
    return np.fft.irfft(X*m,len(x))
def noise(d): return rng.standard_normal(int(d*SR))
def adsr_exp(d,k): t=tt(d); return np.exp(-t*k)

def kick(g=1.0):
    t=tt(0.4); f=45+80*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)*g
def snare(g=1.0):
    t=tt(0.25); n=fbp(noise(0.25),1500,9000)*np.exp(-t*22)
    tone=np.sin(2*np.pi*190*t)*np.exp(-t*30)*0.5
    return (n*0.9+tone)*g
def hat(g=1.0):
    t=tt(0.05); return fbp(noise(0.05),6000,None)*np.exp(-t*90)*g
def thump(P):
    d=0.5+0.15*P; t=tt(d); f=40+90*np.exp(-t*20); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*(7-0.5*P))
def crack(P):
    d=0.25; t=tt(d); return (fbp(noise(d),800,7000)*np.exp(-t*(40-3*P)))
def boom(d=2.4):
    t=tt(d); f=30+50*np.exp(-t*3); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*1.6)+fbp(noise(d),40,500)*np.exp(-t*2.5)*0.8
def whoosh(dur):
    d=dur+0.25; t=tt(d); n=fbp(noise(d),500,5000)
    env=np.where(t<dur,(t/dur)**2.2,np.exp(-(t-dur)*14)); return n*env
def saw(f,t): return 2*((f*t)%1.0)-1
def pad(freqs,d,g=1.0):
    t=tt(d); s=0
    for f in freqs:
        s=s+0.6*saw(f*1.003,t)+0.6*saw(f*0.997,t)+np.sin(2*np.pi*f*t)
    s=fbp(s,None,1800)*g/len(freqs)
    a=np.minimum(1,t/1.2)*np.minimum(1,(d-t)/0.8); return s*a

def inten(t):
    # overall energy curve
    k=[(0,.25),(2.9,.35),(3.5,.9),(4.7,.55),(9,.75),(12,.7),(12.4,.3),(14.5,.35),(16.0,1.0),(17.4,1.0),(18.0,.35),(19,.25),(20,.2)]
    return np.interp(t,[a for a,_ in k],[b for _,b in k])

# --- pad bed (A minor), follows the energy curve
tg=np.arange(N)/SR
bed=np.zeros(N)
for (t0,d,fr) in [(0,4,[110,164.8,220]),(4,4,[110,164.8,220,261.6]),(8,4,[87.3,130.8,174.6,261.6]),(12,4,[110,164.8,220]),(16,4,[110,164.8,261.6,329.6])]:
    s=pad(fr,d+1.2,1.0); i=int(t0*SR); j=min(N,i+len(s)); bed[i:j]+=s[:j-i]
mix[:,0]+=bed*inten(tg)*0.30; mix[:,1]+=bed*inten(tg)*0.30

# --- drums
def beats(t0,t1,step): 
    x=t0
    while x<t1-1e-6: yield x; x+=step
for b in beats(3.0,12.0,0.5): place(kick(0.85),b)
for b in beats(3.5,12.0,1.0): place(snare(0.45),b,0.9,1.0)
for b in beats(5.25,12.0,0.5): place(hat(0.25),b,1.0,0.8)
for b in beats(12.4,14.5,1.0): place(kick(0.5),b)          # heartbeat while they power up
for b in beats(14.5,16.0,0.5): place(kick(0.6),b)
for b in beats(15.0,16.0,0.25): place(hat(0.22),b)
for b in beats(16.1,17.4,0.25): place(kick(1.0),b)
for b in beats(16.225,17.4,0.5): place(snare(0.55),b)
for b in beats(16.1,17.4,0.125): place(hat(0.2),b)

# --- arp
notes=[220,261.6,329.6,392,440,392,329.6,261.6]
def arp(t0,t1,step,g):
    k=0
    for b in beats(t0,t1,step):
        f=notes[k%len(notes)]*(2 if k%16>=8 else 1); k+=1
        d=0.22; t=tt(d); s=fbp(saw(f,t)+0.5*saw(f*2.005,t),None,3500)*np.exp(-t*14)
        place(s*g,b,0.8+0.2*(k%2),1.0-0.2*(k%2))
arp(4.7,12.0,0.25,0.10); arp(16.1,17.4,0.125,0.12); arp(14.5,16.0,0.25,0.06)

# --- impacts synced to the visuals
for e in TL['impacts']:
    P=e['p']; g=0.35+0.12*P
    place(thump(P)*g*1.1,e['t']); place(crack(P)*g*0.9,e['t'])
    if P>=4: place(boom()*0.55,e['t']-0.02)
    if e.get('expl'): place(fbp(noise(2.0),100,9000)*np.exp(-tt(2.0)*2.2)*0.55,e['t'])
# --- whooshes
for t0,d in TL['whooshes']:
    s=whoosh(d)*0.55; place(s,t0-0.02,0.9,1.0)
# --- riser into the final clash (cut just before the hit)
d=1.6; t=tt(d); f=180*np.exp(t*2.7); ph=2*np.pi*np.cumsum(f)/SR
ris=(np.sin(ph)*0.5+fbp(noise(d),1500,9000)*0.6)*(np.exp(t*2.2)-1)/(np.exp(d*2.2)-1)
ris[-int(0.07*SR):]*=np.linspace(1,0,int(0.07*SR)); place(ris*0.6,14.45)
# --- title sting + ending
place(boom(3.0)*0.35,0.4); place(whoosh(1.2)*0.4,0.9)
place(boom(2.5)*0.30,18.7)

# --- light reverb on a copy, mixed in
irn=int(0.9*SR); ir=rng.standard_normal(irn)*np.exp(-np.arange(irn)/SR*4.5)
ir=fbp(ir,200,6000); ir/=np.abs(ir).sum()**0.5*8
wet=np.stack([np.fft.irfft(np.fft.rfft(mix[:,c],N+irn)*np.fft.rfft(ir,N+irn))[:N] for c in range(2)],1)
mix=mix*0.85+wet*0.6
# fades + master
fade=np.minimum(1,tg/0.25)*np.minimum(1,(DUR-tg)/0.6); mix*=fade[:,None]
mix=np.tanh(mix*1.1)/np.tanh(1.1); mix*=0.89/np.abs(mix).max()
pcm=(mix*32767).astype('<i2')
with wave.open('soundtrack.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok',N/SR,'s  peak',np.abs(mix).max())
