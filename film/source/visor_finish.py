"""Optical response of the close tracking camera. No footage or frames from the reference."""
from pathlib import Path
import cv2,json,numpy as np
import subprocess as sp
from scipy.interpolate import PchipInterpolator
cv2.setNumThreads(3)
src=Path(__file__).resolve().parent
coords=json.loads((src/'lamp_track.json').read_text())
track=PchipInterpolator([int(x)for x in coords],list(coords.values()),axis=0)
# Low-res scattering field evaluated from the ray traced headlamp, plus fine halation around real highlights.
w,h=270,480
u,v=np.meshgrid((np.arange(w,dtype='f')+.5)/w,(np.arange(h,dtype='f')+.5)/h)
def glow(x,y,a,b):
    return np.exp(-(((u-x)/a)**2+((v-y)/b)**2))
def ease(t,a,b):
    q=np.clip((t-a)/(b-a),0.,1.)
    return q*q*(3.-2.*q)
def window(t,a,b,c,d):return ease(t,a,b)-ease(t,c,d)
def optics(im,frame):
    H,W=im.shape[:2]; t=(frame-1)*.5
    def win(*k):return window(t,*k)
    (x,y),(ex,ey),(sx,sy)=track(frame).astype('f')
    img=im.astype('f')*(1/255)
    def expand(f):
        return cv2.resize(f,(W,H),interpolation=cv2.INTER_LINEAR)
    low=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
    b,g,r=cv2.split(low)
    # Reflected sky along the top of the armour. The lower half falls away under the bridge.
    exposed=win(455,469,475,479)
    flare=win(481,490,493,505)
    obstruction=win(475,478,482,486)
    heat=win(407,437,453,475)
    shoulder=win(415,427,444,457)+ease(t,517,536)
    deck=win(479,484,503,514)
    # Use the glass as a colour key inside the projected eye, never in the shadow of the crossing beam.
    amber=np.clip((g-b-.066)*6.5,0,1)*np.clip((r-b-.12)*6,0,1)
    glass=glow(ex,ey,.24,.103)*amber*(1-.87*shoulder)*(1-obstruction)
    glass=cv2.GaussianBlur(glass,(0,0),1.12)
    spec=glow(ex-.153+.036*exposed,ey+.029,.038,.113)
    gold=glass*(.19+spec*1.46+.22*exposed)
    lum=.2126*r+.7152*g+.0722*b
    # Keep a rich toe and high local contrast in the shadow of the collar.
    gain=1.-.37*ease(v,.29,.77)*(1.-.63*heat)
    gain*=1.-.72*deck*ease(v,.539,.582)
    gain+=(1.-heat)*.265*ease(lum,.52,.84)*ease(v,.36,.6)
    img*=expand(gain).reshape(H,W,1)
    # Separate warm skin reflections from the yellow glass using the track.
    cool=ease(v,.39,.6)*(1.-.88*heat)
    img[:,:,0]*=expand(1.+.16*cool)
    img[:,:,2]*=expand(1.-.094*cool)
    hi=np.maximum((low-.612)*2.55,0)
    halo=cv2.GaussianBlur(hi,(0,0),3.6)*.31+cv2.GaussianBlur(hi,(0,0),13.3)*.26
    spill=np.zeros_like(low)
    def add(f,tint):
        for k,c in enumerate(tint):spill[:,:,k]+=f*c
    def gaussian(a,b):return glow(x,y,a,b)
    power=(.77+.13*np.cos((t-9)*.123)+.076*np.sin(t*.475)+.77*exposed+.56*win(497,506,516,525))
    power*=1-obstruction
    # Forward scattering. Keep the shoulder silhouette distinct in the red beat.
    clear=(1-.5*shoulder)*power
    haze=gaussian(.065,.039)*1.24+gaussian(.161,.083)*.38+gaussian(.241,.101)*.056
    fog=glow(x-.19,y-.01,.38,.07)
    if t<427:
        add(glow(.55-(t-391)*.046,.211,.258,.065)*win(387,393,399,414)*.64,(.38,1.28,.41))
        add(glow(.80-(t-391)*.03,.371,.32,.14)*win(402,413,420,431)*.85,(.19,.61,1.25))
    add((haze+fog*.44)*clear*(1-.91*glass),(.92,1.,.988))
    add(glow(x-.12,y-.058,.61,.228)*clear*.101,(1.,1.,.95))
    add(gold,(.18,1.13,.925))
    spec=glow(x,y,.034,.027)*clear
    add(spec,(1.31,1.43,1.46))
    # Wet lens bloom on the reverse side of the occlusion. The actual railing stays visible.
    if flare>.001:
        haze=glow(x+.056,y+.026,.465,.25)*1.63+glow(x+.094,y+.031,.87,.56)*.52
        occlude=1-(1.-np.clip(lum*5,0.,1.))*glow(.47,.295,1.5,.034)*.87
        occlude*=1-.70*ease(v,.505,.581)
        add(flare*haze*occlude*(1.-.34*glow(ex,ey,.264,.178)),(.857,1.02,1.))
        add(flare*glow(x+.23,y,.34,.045)*.094,(1.31,.57,.22))
    # Foreground tow-arc kick. Grade the hub by projected position.
    if heat>.0001:
        lowkick=glow(.67+.27*np.sin((t-428)*.095),.952,.545,.238)
        add(lowkick*heat*(.47+.145*np.sin(t*.45)),(.012,.121,1.17))
        add(glow(sx,sy+.039,.147,.088)*heat*.55,(.018,.087,1.19))
    if t>519:
        add(glow(1.046,.37,.243,.204)*ease(t,523,539)*2.24,(1.34,.92,.43))
    # Light scatter on the moving rain cloud, derived from the rendered brightness field.
    m=cv2.GaussianBlur(lum,(0,0),3.8)
    spill*=np.clip(.935+.45*(lum-m),.78,1.09)[:,:,None]
    spill+=halo
    curve=1.-np.exp(-spill)
    trans=expand(curve)
    img+=(1.-img)*trans
    return np.clip(img*255+.5,0,255).astype('uint8')
def expose(srcfile,dstfile,vf,first=783,end=1081):
    from weather_pass import lens
    cwd=srcfile.parent
    dec=sp.Popen(['ffmpeg','-loglevel','error','-nostdin','-i',srcfile.name,'-vf',vf+',scale=in_range=limited:in_color_matrix=bt709:out_range=full,format=bgr24','-f','rawvideo','-'],cwd=cwd,stdout=sp.PIPE)
    enc=sp.Popen(['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-framerate','60','-i','-','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-an','-c:v','libx264','-threads','6','-preset','fast','-crf','14','-g','48','-bf','3','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','60000','-movflags','+faststart',dstfile.name],cwd=cwd,stdin=sp.PIPE)
    try:
        for j in range(first,end):
            raw=dec.stdout.read(720*1280*3)
            assert len(raw)==720*1280*3,j
            im=np.frombuffer(raw,'uint8').reshape(1280,720,3)
            if 783<=j<=1080:im=optics(im,j)
            enc.stdin.write(lens(im,j).tobytes())
    finally:
        enc.stdin.close();dec.stdout.close()
        assert enc.wait()==0 and dec.wait()==0
