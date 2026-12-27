import numpy as np, json, wave
SR=44100; d=json.load(open('events.json')); DUR=d['dur']; END=13.2; N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(5)
def add(sig,t,g=1.0,pan=0.0):
    i=int(t*SR)
    if i>=N or i<0: return
    s=sig[:N-i]*g; L[i:i+len(s)]+=s*(1-pan); R[i:i+len(s)]+=s*(1+pan)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def osc(f,dur,kind='saw',a=0.005,r=0.2,det=0):
    n=int(dur*SR); t=np.arange(n)/SR; out=0
    for dd in ([0] if not det else [-det,0,det]):
        ph=(f*(1+dd))*t
        out=out+(2*(ph%1)-1 if kind=='saw' else np.sin(2*np.pi*ph))
    return out/ (3 if det else 1)*env(n,a,r)
def lp(x,k=8): return np.convolve(x,np.ones(k)/k,'same')
def tom(f0=80,dec=0.25):
    n=int(0.5*SR);t=np.arange(n)/SR;f=f0*(1+1.5*np.exp(-t*25));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/dec)
def kick(): return tom(48,0.22)
def noise(dur,r): n=int(dur*SR); return rng.uniform(-1,1,n)*env(n,0.001,r)
def nf(m): return 440*2**((m-69)/12)
beat=0.5
# mass drums 0-8
for b in range(16):
    t=b*beat
    add(kick(),t,1.0)
    if b%2==1: add(lp(noise(0.2,0.06),3),t,0.45)
    add(tom(110,0.18),t+0.25,0.35,-0.3)
    if b%4==3: add(tom(90,0.2),t+0.375,0.35,0.3)
    for h in (0,0.25): add(np.diff(noise(0.04,0.01),prepend=0),t+h,0.12,0.4)
# minor brass stabs (D minor)
chords=[[50,57,62,65],[50,57,62,65],[46,53,58,62],[48,55,60,64]]
for bar in range(4):
    t=bar*2.0
    for m in chords[bar]: add(lp(osc(nf(m),0.35,'saw',0.01,0.18,0.006),6),t,0.10); add(lp(osc(nf(m),0.2,'saw',0.01,0.1,0.006),6),t+1.25,0.08)
# bass drone
for bar in range(4): add(osc(nf(chords[bar][0]-12),2.0,'sine',0.02,1.2),bar*2.0,0.35)
# suspense 8-10.6
for m in (50,53,57): add(osc(nf(m),2.8,'sine',0.3,2.0),8.0,0.12)
for i in range(10): add(osc(1500,0.03,'sine',0.001,0.01),8.05+i*0.26,0.15)
# groove 10.6-13.2
for b in range(6):
    t=10.6+b*beat*0.866
    add(kick(),t,0.9)
    if b%2==1: add(lp(noise(0.18,0.05),3),t,0.4)
    for m in (62,65,69): add(osc(nf(m),0.25,'saw',0.005,0.1,0.005),t+0.2,0.05)
# end
for m in (50,57,62,65,69): add(lp(osc(nf(m),2.4,'saw',0.02,1.0,0.004),5),END+0.1,0.07)
for t in np.arange(END+0.1,DUR-0.3,0.5): add(kick(),t,0.6)
# sfx
for e in d['ev']:
    t,k=e['t'],e['type']
    if k=='type': add(np.diff(noise(0.025,0.005),prepend=0),t,0.35)
    elif k=='impact': add(tom(40,0.6),t,1.3); add(noise(0.6,0.2),t,0.35); add(osc(nf(38),0.8,'saw',0.005,0.4),t,0.15)
    elif k=='hit': add(kick(),t,0.8); add(noise(0.08,0.02),t,0.25)
    elif k=='whoosh':
        n=int(0.4*SR); w=lp(rng.uniform(-1,1,n),20)*np.sin(np.pi*np.arange(n)/n); add(w*3,t-0.15,0.45)
    elif k=='riser':
        n=int(1.0*SR); tt=np.arange(n)/SR; f=200+1600*tt**2; add(np.sin(2*np.pi*np.cumsum(f)/SR)*tt*0.6+lp(rng.uniform(-1,1,n),4)*tt*0.3,t,0.25)
    elif k=='end': add(osc(nf(86),0.9,'sine',0.005,0.35),t,0.25)
M=np.stack([L,R],1); M=np.tanh(M*1.2); M/=np.max(np.abs(M))*1.1
f=int(0.3*SR); M[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open('audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M*32767).astype(np.int16).tobytes()); w.close(); print('ok')
