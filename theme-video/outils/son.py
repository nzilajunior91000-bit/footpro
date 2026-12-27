import numpy as np,wave
sr=48000;n=int(30.4*sr);a=np.zeros(n);g=np.random.default_rng(1)
def add(t,x):
    i=int(t*sr);x=x[:n-i];a[i:i+len(x)]+=x
def souffle(t,d=.34,v=.5):
    m=int(d*sr);x=g.standard_normal(m);X=np.fft.rfft(x);f=np.fft.rfftfreq(m,1/sr);X*=np.exp(-((np.log(f+1)-np.log(1100))**2)/.9);x=np.fft.irfft(X,m);x/=abs(x).max();add(max(0,t-.12),x*np.sin(np.pi*np.linspace(0,1,m))**2*v)
def clic(t,f0=900,v=.5):
    m=int(.09*sr);u=np.arange(m)/sr;add(t,np.sin(2*np.pi*(f0*u+900*u*u))*np.exp(-u*55)*v)
def pose(t,v=.55):
    m=int(.13*sr);x=g.standard_normal(m);X=np.fft.rfft(x);f=np.fft.rfftfreq(m,1/sr);X*=np.exp(-((np.log(f+1)-np.log(2300))**2)/1.1);x=np.fft.irfft(X,m);x/=abs(x).max();u=np.arange(m)/sr;add(t,(x*np.exp(-u*48)+.8*np.sin(2*np.pi*150*u)*np.exp(-u*60))*v)
def trait(t,d,v=.16):
    m=int(d*sr);x=g.standard_normal(m);X=np.fft.rfft(x);f=np.fft.rfftfreq(m,1/sr);X*=np.exp(-((np.log(f+1)-np.log(4200))**2)/.35);x=np.fft.irfft(X,m);x/=abs(x).max();add(t,x*np.sin(np.pi*np.linspace(0,1,m))**.5*v)
souffle(1.12,.45,.55)
for q in (-.2,.16,.42,.68,1.1):pose(max(8.56,8.55+q+.2))
for z in (12.05,14.5):pose(z+.03);clic(z+.32,420,.6);pose(z+.46,.4);pose(z+.64)
for k in range(5):pose(max(16.72,16.7+k*.11+.06),.42)
pose(21.24);pose(21.99);trait(22.15,.42)
pose(26.13)
for k in range(15):trait(26.24+k*.063,.05,.13)
pose(27.44,.8);pose(28.1)
for t in (20.9,23.6,25.05,25.55):clic(t)
u=np.arange(int(1.4*sr))/sr
for f0 in (523.25,783.99,1046.5):add(28.05,np.sin(2*np.pi*f0*u)*np.exp(-u*3.2)*.22)
a=np.clip(a,-1,1);w=wave.open('effets.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((a*32767).astype('<i2').tobytes())