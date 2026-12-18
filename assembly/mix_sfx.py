from timeline import *
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
unit=P.parent/'film/audio'
r,wet=wavfile.read(unit/'K07_Typhoon_60.wav')
wet=wet.astype(float)/32768
sound=np.zeros((57*r,2))
def layer(st,a,pan=0):
 k=int(st*r);n=min(len(a),len(sound)-k)
 if n<=0:return
 sound[k:k+n]+=a[:n,None]*np.sqrt([1-pan,1+pan])
def wave(d):return np.arange(round(d*r))/r
def noise(t,lo,hi):
 v=sosfilt(butter(2,[lo,hi],fs=r,btype='bandpass',output='sos'),rng.normal(size=len(t)))
 return v/np.std(v)
def hit(st,gain,pan=0):
 t=wave(1.45)
 a=np.sin(2*np.pi*(46*t-1.4*np.exp(-t*72)))*np.exp(-t*6)*.72
 a+=noise(t,85,310)*np.exp(-t*9)*.36+noise(t,1600,8900)*np.exp(-t*49)*.21
 for f in (272,503,791,1131):a+=.083*np.sin(t*6.283*f)*np.exp(-t*9)
 layer(st,a*gain*np.minimum(t*900,1),pan)
def sweep(st,d,gain):
 t=wave(d)
 a=(noise(t,140,1300)*.56+noise(t,2100,7200)*.065+np.sin(6.283*(58*t+39*t*t/d))*.5)*np.sin(np.pi*t/d)**3
 layer(st,a*gain)
for st,src,d in [(0,14,3),(51,24,6)]:
 t=wave(d)
 a=wet[src*r:(src+d)*r];sound[st*r:(st+d)*r]+=a*.83*np.minimum(1,np.minimum(t/.08,(d-t)/.28))[:,None]
t=wave(57)
for side in (-.83,.83):
 layer(0,noise(t,44,147)*.029*np.sin(np.pi*t/57)**.35,side)
for i,t in enumerate(T):
 if i%2==0:hit(3+t+.81,.062,np.clip(C[i,0]/25,-.8,.8))
for t in [3+b for b in beats]+[35.05,43.83,46.9,48.8,52.25]:
 sweep(t-.63,.85,.095);hit(t,.45)
sweep(37.6,2.7,.13);sweep(41.4,2.65,.16);sweep(33.6,1.9,.14)
for d,gain in [(.093,.12),(.18,.095),(.317,.066)]:
 n=int(d*r);sound[n:]+=sound[:-n,::-1]*gain
sound*=np.minimum(1,(57-wave(57))/.48)[:,None]
wavfile.write('mix_sfx.wav',r,(np.tanh(sound*1.55)*30700).astype('int16'))
