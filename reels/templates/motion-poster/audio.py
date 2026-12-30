import numpy as np, json, wave
SR=44100; d=json.load(open('events.json')); DUR=d['dur']; N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7); B=60/144
def add(sig,t,g=1.0,pan=0.0):
    i=int(t*SR)
    if i>=N or i<0: return
    s=sig[:N-i]*g; L[i:i+len(s)]+=s*(1-pan); R[i:i+len(s)]+=s*(1+pan)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def osc(f,dur,kind='saw',a=0.005,r=0.2,det=0):
    n=int(dur*SR); t=np.arange(n)/SR; out=0
    for dd in ([0] if not det else [-det,0,det]):
        ph=(f*(1+dd))*t
        out=out+(2*(ph%1)-1 if kind=='saw' else (np.sign(np.sin(2*np.pi*ph)) if kind=='sq' else np.sin(2*np.pi*ph)))
    return out/(3 if det else 1)*env(n,a,r)
def lp(x,k=8): return np.convolve(x,np.ones(k)/k,'same')
def tom(f0=80,dec=0.25,n0=0.5):
    n=int(n0*SR);t=np.arange(n)/SR;f=f0*(1+2.5*np.exp(-t*30));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/dec)
def kick(): return tom(52,0.16)
def noise(dur,r): n=int(dur*SR); return rng.uniform(-1,1,n)*env(n,0.001,r)
def hp(x): return np.diff(x,prepend=0)
def nf(m): return 440*2**((m-69)/12)
def clap():
    s=np.zeros(int(0.25*SR))
    for o in (0,0.01,0.022): n=lp(noise(0.2,0.05),2); i=int(o*SR); s[i:i+len(n)]+=n[:len(s)-i]
    return s
END=d['ev'][-1]['t'] if False else None
pages=[0,6,10,16,22,28,33,37,43,47]
T_END=47*B
nb=int(T_END/B)
# progression (C major, festive): C G Am F
prog=[[48,55,60,64,67],[43,50,55,59,62],[45,52,57,60,64],[41,48,53,57,60]]
for b in range(nb):
    t=b*B; bar=(b//4)%4; ch=prog[bar]
    quiet = b<2
    add(kick(),t,1.0 if not quiet else 0.8)
    if b%2==1: add(clap(),t,0.5)
    add(hp(noise(0.05,0.012)),t+B/2,0.22,0.35)
    add(hp(noise(0.03,0.008)),t+B/4,0.08,-0.35); add(hp(noise(0.03,0.008)),t+3*B/4,0.08,-0.35)
    # off-beat bass
    add(lp(osc(nf(ch[0]-12),B*0.45,'saw',0.004,0.12),10),t+B/2,0.32)
    add(osc(nf(ch[0]-24),B*0.9,'sine',0.004,0.25),t,0.35)
    # pluck arp (16ths)
    for k in range(4):
        m=ch[1+(b*4+k)%4]+12
        add(lp(osc(nf(m),0.18,'sq',0.002,0.07),4),t+k*B/4,0.035,0.25 if k%2 else -0.25)
    # stab chord on bar start
    if b%4==0:
        for m in ch[1:]: add(lp(osc(nf(m),B*1.6,'saw',0.01,0.35,0.007),6),t,0.05)
# end sting
for m in (60,64,67,72,76): add(lp(osc(nf(m),2.4,'saw',0.01,0.9,0.006),5),T_END+0.12,0.07)
add(osc(nf(36),2.2,'sine',0.01,1.0),T_END+0.12,0.4)
for k in range(5): add(kick(),T_END+0.12+k*B,0.6-k*0.08)
for e in d['ev']:
    t,k=e['t'],e['type']
    if k=='impact': add(tom(42,0.45,0.9),t,1.2); add(noise(0.5,0.15),t,0.3); add(osc(nf(36),0.7,'saw',0.005,0.3),t,0.12)
    elif k=='pop': add(osc(900,0.06,'sine',0.001,0.02),t,0.25); add(hp(noise(0.04,0.01)),t,0.3)
    elif k=='whoosh':
        n=int(0.32*SR); w=lp(rng.uniform(-1,1,n),14)*np.sin(np.pi*np.arange(n)/n); add(w*3,t-0.16,0.42)
    elif k=='riser':
        n=int(0.9*SR); tt=np.arange(n)/SR; f=250+1800*(tt/0.9)**2; add(np.sin(2*np.pi*np.cumsum(f)/SR)*tt*0.5+lp(rng.uniform(-1,1,n),3)*tt*0.35,t,0.25)
    elif k=='slice':
        n=int(0.35*SR); tt=np.arange(n)/SR; f=3000*np.exp(-tt*6)+400; add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*8)+hp(noise(0.35,0.08))*0.8,t,0.5); add(tom(40,0.5,0.9),t,1.2)
    elif k=='tick': add(osc(1800,0.03,'sine',0.001,0.01),t,0.22); add(hp(noise(0.02,0.004)),t,0.2)
    elif k=='stamp': add(tom(60,0.2),t,1.0); add(hp(noise(0.1,0.03)),t,0.5); add(osc(nf(96),0.8,'sine',0.002,0.3),t+0.15,0.15)
    elif k=='firework':
        n=int(0.4*SR); tt=np.arange(n)/SR; add(np.sin(2*np.pi*np.cumsum(500+2500*tt/0.4)/SR)*0.2*tt/0.4,t-0.4,0.3)
        add(tom(35,0.4,0.8),t,0.7)
        for c in range(40): add(hp(noise(0.02,0.004)),t+0.05+rng.uniform(0,0.9),0.18*rng.uniform(.3,1),rng.uniform(-.8,.8))
    elif k=='rev':
        dur=2.9*B; n=int(dur*SR); tt=np.arange(n)/SR; f=60+260*(tt/dur)**1.5; s=lp(osc(1,dur,'sine')*0,2)
        sig=(2*((np.cumsum(f)/SR)%1)-1)*np.minimum(1,tt*4); add(lp(sig,6),t,0.22)
    elif k=='champagne':
        add(osc(600,0.08,'sine',0.001,0.03),t,0.5); add(noise(0.6,0.25)*0.6,t+0.02,0.35)
        for c in range(30): add(hp(noise(0.015,0.004)),t+0.1+rng.uniform(0,1.0),0.12)
M=np.stack([L,R],1); M=np.tanh(M*1.15); M/=np.max(np.abs(M))*1.1
f=int(0.35*SR); M[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open('audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M*32767).astype(np.int16).tobytes()); w.close(); print('ok',DUR)
