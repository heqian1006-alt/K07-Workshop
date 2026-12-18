"""BREAKWATER | location effects only. Run with the workstation Python, NumPy and SciPy."""
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
from pathlib import Path
work=Path(__file__).resolve().parents[1]/'audio'
work.mkdir(exist_ok=True,parents=True)
F=48000;N=30*F
rng=np.random.default_rng(4070)
mix=np.zeros((N,2),float);wet=mix.copy()
pi=np.pi
def sec(length):return np.arange(int(F*length))/F
def filt(s,lo,hi,order=3):
    return signal.sosfilt(signal.butter(order,[lo,hi],btype='bandpass',fs=F,output='sos'),s)
def noise(t,lo,hi):
    s=filt(rng.normal(size=len(t)),lo,hi)
    return s/max(.000001,s.std())
def osc(p):return np.sin(2*pi*p)
def tone(t,hz):return osc(np.cumsum(np.broadcast_to(hz,len(t)))/F)
def smooth(x):
    a=np.clip(x,0,1);return a*a*(3-2*a)
def env(t,a=.02,r=.1):return smooth(t/a)*smooth((t[-1]-t)/r)
def add(start,s,vol,pan=0,rv=.28):
    n=int(start*F)
    if n<0:s=s[-n:];n=0
    k=min(len(s),N-n)
    if k<=0:return
    r=s[:k,None]*vol*np.sqrt((1+np.array([-pan,pan]))*.5)
    mix[n:n+k]+=r;wet[n:n+k]+=r*rv
def thunder(at,gain):
    t=sec(6)
    s=noise(t,26,95)+.39*noise(t,90,209)+.078*noise(t,360,850)
    s*=np.exp(-t*.79)*(.73+.23*osc(.63*t)+.09*osc(1.41*t))*env(t,.041,.13)
    add(at,s,gain,-.11,.7)
    for j in range(7):
        t=sec(.88);s=noise(t,48,181)+.26*noise(t,170,680)
        add(at+rng.uniform(0,1.4),s*np.exp(-6*t)*env(t,.006,.12),gain*.38,rng.uniform(-.78,.78),.51)
def impact(at,gain,pitch=44,tail=2.6):
    t=sec(tail)
    p=pitch*t-.094*43*np.exp(-t/.094)
    s=osc(p)+.38*osc(1.976*p)+.27*osc(p*3.13)+.18*noise(t,45,135)
    s=np.tanh(s*1.44)*np.exp(-4.06*t/tail)+.39*noise(t,83,880)*np.exp(-27*t)
    add(at,s*env(t,.003,.18),gain,.035,.34)
def latch(at,gain,pan,pitch=1):
    t=sec(1.86)
    ring=sum(osc(f*t*pitch)*np.exp(-t*d)*a for f,d,a in [(139,4,.66),(202,7.1,.46),(389,8,.39),(513,3,.15),(832,8,.24),(1283,4.6,.103),(2747,3.61,.046)])
    s=ring+noise(t,186,3400)*np.exp(-44*t)+.32*noise(t,2200,7600)*np.exp(-24*t)
    add(at,s*env(t,.001,.15),gain,pan,.69)
def pressure(at,l,gain,pan):
    t=sec(l)
    s=noise(t,550,2600)*.61+noise(t,2600,7500)*.27+noise(t,138,559)*.51+.087*tone(t,722-310*t/l)
    add(at,s*np.exp(-1.84*t/l)*env(t,.024,l*.54),gain,pan,.37)
def hydraulic(at,l,gain,pan,dir=1):
    t=sec(l);r=smooth(t/(l*.34))*smooth((l-t)/(l*.29))
    f=67+dir*31*r+1.9*osc(4*t)+.26*osc(11*t)
    p=np.cumsum(f)/F
    s=osc(p)+.56*osc(2*p)+.32*osc(4.85*p)+.16*osc(8.01*p)+.084*osc(10*p)
    grind=noise(t,99,390)*.52+noise(t,391,1752)*.21
    add(at,(s*.29+grind*.93)*(.74+.19*osc(p*.22)+.07*osc(p*.55))*r,gain,pan,.47)
    latch(at+.019,gain*.86,pan,1.13);pressure(at+l-.25,1.26,gain*.59,pan)
# rain in three frequency bands, close impacts, rolling street runoff
for ch in [-1,1]:
    t=sec(30)
    a=.84+.22*osc(t*.25+ch*.08)+.14*osc(t*.57)
    rain=noise(t,2400,10600)*.0104+noise(t,440,3150)*.015+noise(t,131,680)*.016
    wind=noise(t,40,159)*(.032+.007*osc(.38*t))+.012*noise(t,190,310)*(.7+.33*osc(.168*t))
    add(0,rain*a+wind,.86,ch,.017)
    for j in range(635):
        t=sec(.052)
        add(rng.uniform(0,30),noise(t,1280,5500)*env(t,.0007,.049)*np.exp(-90*t),rng.uniform(.002,.024),ch*.88,.019)
    for start in [.21,3.56,8.4,12.8,17.1,19.52,27.04]:
        t=sec(3.32)
        add(start,env(t,.46,2.7)*(.34*noise(t,756,4883)+noise(t,107,882)),.025 if start!=22.46 else .046,ch*.89,.24)

# Street contacts. Air releases lag the mechanical lock.
for i,when in enumerate([5.035,7.668,10.146,13.015,16.014,18.142,21.442]):
    pan=[-.44,.42,.16,-.24,.21,.18,-.25][i]
    gain=[.58,.45,.31,.27,.23,.47,.082][i]
    impact(when+.025,gain,34+rng.uniform(-3,6),2.48)
    impact(when+.15,gain*.48,58+rng.uniform(-5,6),1.41)
    for off in [-.063,.016,.089,.18,.292]:
        latch(when+off,gain*rng.uniform(.16,.42),pan,rng.uniform(.46,.91))
    hydraulic(when-(1.6 if i==5 else 2.41),1.54 if i==5 else 2.29,.109 if i in (0,5) else .065,-pan,1 if i%2 else -1)
    pressure(when+.227,1.47,.066,pan)
    for ch in [-1,1]:
        t=sec(1.91)
        sheet=.14*noise(t,49,130)+.077*noise(t,171,882)+.045*noise(t,920,4211)+.019*noise(t,3840,9000)
        add(when-.047+ch*.038,sheet*env(t,.21,1.67),gain*1.51,ch*.83,.41)
# Receding and arriving load transients before the collision.
for a,amp in [(.512,.174),(2.202,.237),(3.585,.146),(4.864,.121)]:
    impact(a,amp,41,1.8);latch(a+.05,.071,-.42,.59)
for i in range(112):
    a=3.282+rng.triangular(0,.75,2.85)
    u=sec(rng.uniform(.104,.63))
    body=.77*noise(u,118,886)+.47*noise(u,1703,4906)
    add(a,body*env(u,.003,u[-1]*.74)*np.exp(-u*11),rng.uniform(.013,.064),rng.uniform(-.91,.19),.32)
    if i%7==0:latch(a,.031,-.36,rng.uniform(.57,1.8))
for k in [-1,1]:
    u=sec(1.84)
    add(5.4+k*.051,(noise(u,65,223)*.71+noise(u,518,2261)*.38)*env(u,.545,1.27),.067,k*.7,.15)
# Racking steel and scraping ballast, passing camera on the right
for ch in [-1,1]:
    t=sec(3.29);w=.68+.14*osc(1.37*t)+.09*osc(5.23*t)+.07*noise(t,1,8)
    s=.073*noise(t,38,139)+.062*noise(t,149,670)+.041*noise(t,770,2810)+.015*noise(t,3400,6620)
    add(10.33,s*w*env(t,.34,.71),1.27,.29+ch*.62,.38)
    for _ in range(65):
        a=rng.uniform(10.53,13.26)
        latch(a,rng.uniform(.006,.066),rng.uniform(-.46,.89),rng.uniform(.41,2.46))
    for delay in [0,1.24,1.91,2.25]:
        t=sec(rng.uniform(.41,1.46))
        s=tone(t,202+rng.uniform(-68,33)+113*np.exp(-3.9*t)+12*noise(t,3,11))
        s=np.tanh(s*1.62)+.27*noise(t,715,2587)
        add(10.52+delay,s*env(t,.15,.34),.042,.57*ch,.55)
for tm in [1.72,9.32,17.71,27.44]:thunder(tm,.071)
for ch in [-1,1]:
    for a,d in [(0,4.9),(7.5,4.85),(18.6,3.58)]:
        t=sec(d)
        sw=env(t,.71,1.14)
        add(a,(noise(t,310,1020)*.65+noise(t,1290,7750)*.32)*sw,.024,ch*.88,.041)
        for n in range(79):
            delay=rng.uniform(.05,d-.16)
            tone0=rng.uniform(300,2200)
            tt=sec(.121)
            drip=osc(tt*tone0*(1+.31*np.exp(-tt*56)))*np.exp(-tt*58)+noise(tt,812,4300)*np.exp(-tt*82)
            add(a+delay,drip*env(tt,.00042,.049),rng.uniform(.006,.025),ch*.92,.037)
# Distinct pump reversals, short steel chatter and chassis strain as the lens closes in.
for start,length,pan in [(1.04,3.68,-.26),(6.12,3.4,.39),(13.04,4.95,-.36),(26.55,3.45,.19)]:
    t=sec(length)
    torque=env(t,.67,1.14)*(.76+.19*osc(1.3*t)+.096*osc(3.7*t))
    rumble=noise(t,52,117)+.28*noise(t,109,420)+.19*noise(t,417,823)
    add(start,rumble*torque,.055,pan,.12)
    for off in [.16,.214,1.42,1.6,2.46,2.57]:
        latch(start+off,.032,pan,rng.uniform(.45,.76))
    pressure(start+.29,1.18,.061,pan)

# The close pylon crosses the lens, occluding the image and noise field.
for j,t0 in enumerate([13.473,14.979,16.026,17.118]):
    a=sec(.54)
    sw=noise(a,84,441)*.079+noise(a,600,2600)*.021
    for k in [-1,1]:
        add(t0-.17+k*.044,sw*env(a,.161,.363),.71 if j==1 else .49,k*.75,.27)
# Air break, falling wind and turbulence without a tonal score
tt=sec(30);dry=1-.92*(smooth((tt-21.69)/.28)-smooth((tt-25.21)/.22))
mix*=dry[:,None];wet*=dry[:,None]
for ch in (-1,1):
    t=sec(3.67);wind=noise(t,31,124)+.41*noise(t,137,621)+.195*noise(t,792,3800)
    add(21.78,wind*env(t,.76,.27)*(.23+.66*smooth((t-.92)/2.21)+.13*osc(.88*t)),.119,.79*ch,.083)
    t=sec(1.17)
    add(24.22,noise(t,71,384)*env(t,1,.12),.21,.62*ch,.034)
    for _ in range(92):
        off=rng.uniform(25.39,29.74)
        t=sec(.37)
        sand=noise(t,220,1200)+.29*noise(t,1870,6100)
        add(off,sand*np.exp(-t*19)*env(t,.002,.1),rng.uniform(.009,.068)*(30-off)/3.4,rng.uniform(-.92,.92),.44)
impact(25.35,.78,33.8,3.24);impact(25.6,.42,53.2,1.67);thunder(25.39,.21)
for a in [25.34,25.41,25.53,25.65,26.1,26.48,27.47,29.39]:
    latch(a,rng.uniform(.083,.219),rng.uniform(-.5,.5),rng.uniform(.32,.84))
hydraulic(26.01,1.96,.117,-.16)
pressure(27.51,1.42,.071,.57)
# The centre span buckles under the approaching foot before the ground impact.
for ch in [-1,1]:
    t=sec(1.72)
    crack=(noise(t,57,231)*.111+noise(t,318,1290)*.051+noise(t,2100,5060)*.029)*env(t,.039,1.54)
    add(4.45+.047*ch,crack,1,ch*.65,.48)
for off in [0,.046,.115,.162,.283,.615,1.38]:
    latch(4.454+off,.128/(1+off),rng.uniform(-.73,.26),rng.uniform(.51,1.45))
impact(4.64,.21,51,1.9)
# A scored, slipping keel. Stretch the resonant partials out of harmonic alignment.
# All resonances are gated by the friction envelope rather than by musical time.
for x,d,k in [(10.518,1.29,1),(11.43,.73,1.52),(12.09,1.43,.87)]:
    t=sec(d)
    a=noise(t,3,24)
    b=.9+np.tanh(a)*.2
    v=(93+31*np.exp(-4*t)+11*np.sin(5.7*t)+1.2*a)*k
    rub=sum(amp*tone(t,v*partial+5*noise(t,4,47)) for amp,partial in [(1,1),(.56,1.811),(.31,3.163),(.25,4.38),(.074,7.614),(.091,11.261)])
    rub*=env(t,.16,.25)*b*(.5+.5*smooth((noise(t,1.7,8)*.32)+.5))
    add(x,rub,.107,.46,.41)
    for j in range(8):
        t=sec(.212)
        rag=noise(t,2400,10400)+.23*noise(t,504,2400)
        add(x+rng.uniform(0,d),rag*env(t,.002,.097)*np.exp(-t*33),rng.uniform(.018,.052),rng.uniform(.12,.92),.28)
for x in [5.043,7.663,12.75,18.07,25.36]:
    for i in range(14):
        pan=rng.uniform(-.94,.94)
        t=sec(.42)
        k=rng.uniform(.43,1.55)
        grit=noise(t,520,3460)*np.exp(-t*87)+.79*noise(t,1900,9140)*np.exp(-t*54)
        knot=(osc(721*t*k)+osc(1153*t*k)*.48)*np.exp(-t*17)
        add(x+rng.uniform(.087,1.35),env(t,.00073,.08)*(grit+.24*knot),rng.uniform(.021,.058),pan,.38)
# Long non-tonal animal breath in the distance, underneath the keel.
t=sec(2.29)
v=34+13*env(t,.52,1.21)+2.1*osc(3.76*t)+filt(rng.normal(size=len(t)),1,19)*62
phase=np.cumsum(v)/F
breath=noise(t,68,520)*(.4+.21*osc(phase))+noise(t,480,1250)*.083
bellow=np.tanh(osc(phase)*1.4+osc(phase*2.1)*.5+osc(phase*3.66)*.16+breath)
add(10.69,bellow*env(t,.6,1.1),.068,-.6,.61)
# Offshore. Each wave breaks in a different part of the stereo image.
for ch in (-1,1):
    for j,(at,vol,l) in enumerate([(25.32,.165,3.85),(25.59,.078,3.77),(26.54,.037,3.7),(28.19,.059,1.95),(28.93,.153,2.1)]):
        t=sec(l);r=env(t,.09+j*.02,l*.61)
        w0=noise(t,39,157)+.67*noise(t,150,532)
        w1=.41*noise(t,520,2940)+.13*noise(t,3600,8560)
        swell=.6+.27*osc(1.3*t+ch*.31)+.21*osc(.78*t-.16*j)
        add(at+.032*ch,(w0*np.exp(-t*1.14)+w1*swell)*r,vol,ch*.69,.15)
    t=sec(5);add(25.23,(noise(t,90,368)+.24*noise(t,468,3700))*env(t,.52,1.1),.052,ch*.83,.1)
    t=sec(4);add(25.53,noise(t,180,480)*(.07+.51*np.maximum(0,osc(t*11.6+.012*osc(t*2.4)))**6)*env(t,1.47,.82),.022,ch*.69,.34)
hydraulic(27.47,1.41,.094,.44)
impact(29.257,.32,44.1,1.74)
pressure(29.15,.9,.088,.4)
# Limited air transmission through the glazed concourse.
tt=sec(30);pane=smooth((tt-13.015)/.16)*(1-smooth((tt-17.835)/.165))
for i in range(2):
    mix[:,i]+=pane*(filt(mix[:,i],20,1600,2)*.61-.75*mix[:,i])
    t=sec(4.65)
    wash=noise(t,2070,6216)*.012+noise(t,720,1600)*.012
    add(13.14,wash*env(t,.27,.49),.55,2*i-1,.06)
# harbour reflections: early quay echo and diffuse tails
for ch in [0,1]:
    t=sec(3.41)
    ir=filt(rng.normal(size=len(t)),184,3750)*np.exp(-2.23*t)*smooth((t-.075)/.11)
    ir*=.67/np.sqrt(ir@ir)
    for a,g in [(.087,.32),(.136,.19),(.321,.16),(.664,.087)]:ir[int((a+.011*ch)*F)]+=g
    mix[:,ch]+=signal.fftconvolve(wet[:,ch]+.21*wet[:,1-ch],ir)[:N]
    mix[:,ch]=filt(mix[:,ch],27,15900,2)
mix*=env(sec(30),.36,1.12)[:,None]
mix=.933*np.tanh(mix*.174/mix.std())
write(work/'K07_Typhoon_60.wav',F,(mix*32767).astype('<i2'))
print('30s stereo, peak',round(np.abs(mix).max(),3),'RMS',round(mix.std(),4))
