"""Film and optical response, plus a second layer of fine ballistic spray.
Coordinates are from the shot's 3D projection and K-07's actual rear boot, 60 Hz.
The bulk of the surf, rainfall, fog, and motion blur come from the Cycles negatives.
"""
from pathlib import Path
import cv2,json,numpy as np
from functools import lru_cache
cv2.setNumThreads(3)
W,H=720,1280
w,h=W//3,H//3
x,y=np.meshgrid(np.linspace(-1,1,w,dtype=np.float32),np.linspace(-1,1,h,dtype=np.float32))
vignette=np.clip((x*x+.87*y*y)*.063,0,.156)
def bell(a):return np.exp(-a*a)
def edge(f,a,b):
    t=np.clip((f-a)/(b-a),0,1)
    return t*t*(3-2*t)
@lru_cache(1)
def wet():
    cams=json.loads((Path(__file__).parent/'sea_camera.json').read_text())
    M,F=np.array(list(cams.values())).transpose(1,0,2,3)
    rng=np.random.default_rng(8348)
    streams=[]
    # Water leaves the toe and both side flanges in temporally coherent strands.
    for k in range(81):
        side=(-1)**k
        p=np.array([side*rng.uniform(2.1,4.8),rng.uniform(-11,2.2),-5.1,1.])
        if k%3==1:p[0],p[1]=rng.uniform(-4.2,4.2),rng.uniform(-12.1,-9.84)
        n=460
        i0=rng.integers(1658,1695)
        start=rng.uniform(i0,rng.uniform(max(i0+12,1712),1732),n)
        pts=np.column_stack([p[a]+rng.normal(0,.12,n) for a in range(3)]+[np.ones(n)])
        ind=np.floor(start).astype(int)-1519
        foot0=F[ind];foot1=F[ind+1]
        pos0=np.einsum('ijk,ik->ij',foot0,pts)[:,:3]
        dP=np.einsum('ijk,ik->ij',foot1-foot0,pts)[:,:3]
        pos0+=dP*(start%1)[:,None]
        v=60*dP*np.array([.82,.73,.125])
        v+=rng.normal([side*rng.uniform(.14,1.2),rng.uniform(-2,1),-4.91],[.93,1.37,2.36],(n,3))
        weight=rng.uniform(.11,.92,n)*rng.uniform(.09,.59)
        flow=np.random.default_rng(142+k)
        weight*=np.clip(.41+1.1*np.sin(start*.267+flow.uniform(1,8)),.028,1.)*flow.uniform(.48,1.76)
        weight*=1-edge(start,1703+flow.uniform(-7,15),1727)
        v[:,0]+=.79*np.cos(start*.19+2.504*k)
        v[:,1]-=2.28*np.cos(start*.18+1.71*k)
        good=pos0[:,2]>10.11
        streams.append(np.column_stack([start,pos0,v,weight])[good])
    # Individual needle crests and drops on the near side of the displacement wave.
    for cx,cy,at,amp in [(-10,-9,1519,1.),(11,11,1523,.7),(11,-31,1734,.89)]:
        for i in range(74):
            theta=rng.uniform(-2.84,-.18)
            axis=np.array([np.cos(theta),np.sin(theta),0])
            n=240
            t=at+rng.uniform(0,14)+rng.uniform(-1.5,8,n)
            pt=np.array([cx,cy,10.27])+axis*rng.uniform(5.8,10.3)
            pts=rng.normal(pt,[.43,.52,.06],(n,3))
            v=rng.normal(axis*rng.uniform(4.1,15.3)+[0,0,rng.uniform(3.6,14.63)*amp],[.93,1.19,1.63],(n,3))
            weight=rng.uniform(.09,.54,n)*rng.uniform(.12,.63)
            streams.append(np.column_stack([t,pts,v,weight]))
    # Two fast pressure fans break up into individual filaments after impact.
    for cx,cy,side,at in [(-10,-9,-1,1519),(11,11,1,1523)]:
        for ray in range(84):
            phi=rng.uniform(.31,2.13)
            axis=np.array([side*np.cos(phi),-np.sin(phi),0])
            n=490
            speed=rng.uniform(9,23)
            vz=rng.uniform(11,34)*(.87+.19*np.cos(5*phi))
            birth=at+rng.uniform(-1,6)
            lam=rng.uniform(0,1,n)
            t=birth+lam*rng.uniform(6,16)+rng.normal(0,1.21,n)
            p0=np.array([cx,cy,10.35])+axis*rng.uniform(6.5,8.2)
            pts=rng.normal(p0,[.35,.41,.24],(n,3))
            v=rng.normal(axis*speed+[0,0,vz],[1.56,1.85,2.16],(n,3))
            v*=np.column_stack([1-.35*lam,1-.32*lam,1-.72*lam])
            weight=rng.uniform(.08,.39,n)*rng.uniform(.44,1.05)
            streams.append(np.column_stack([t,pts,v,weight]))
    drops=np.vstack(streams).astype(np.float32)
    return M.astype(np.float32),drops
def spray(f):
    matrix,P=wet()
    frame=matrix[f-1519]
    dt=(f-P[:,0])/60.
    z=P[:,3]+P[:,6]*dt-4.905*dt**2
    ok=(dt>0)&(dt<2.4)&(z>10.08)
    d=dt[ok,None];p=P[ok,:]
    pts=p[:,1:4]+p[:,4:7]*d
    pts[:,2]=z[ok]
    # Aerodynamic drag progressively slows and atomises the high-pressure curtain.
    jets=(p[:,0]<1551)&(p[:,6]>10)
    tau=d[jets]
    if jets.any():
        pts[jets,:2]-=p[jets,4:6]*(tau-(1.-np.exp(-tau*1.65))/1.65)
        pts[jets,2:3]-=p[jets,6:7]*(tau-(1.-np.exp(-tau*1.35))/1.35)
    # Decay and feather particles within the surface instead of popping them off.
    amount=p[:,7]*np.clip((pts[:,2]-10.08)*1.65,0,1)*np.clip(1.23-.49*d[:,0],0,1)
    amount[jets]*=np.exp(-1.38*tau[:,0]**1.5)
    q=(pts@frame[:,:3].T)+frame[:,3]
    u=((q[:,0]/q[:,3]+1)*W*.5).astype(int)
    v=((1-q[:,1]/q[:,3])*H*.5).astype(int)
    # Short shutter smears, biased by the vertical component of velocity.
    steps=np.sign(9.81*d[:,0]-p[:,6]).astype(int)
    ok=(u>=1)&(v>=1)&(u<W-1)&(v<H-2)
    idx=v[ok]*W+u[ok]
    im=np.bincount(idx,amount[ok],minlength=W*H)
    im+=np.bincount(idx+steps[ok]*W,.51*amount[ok],minlength=W*H)
    im=cv2.GaussianBlur(im.astype('f').reshape(H,W),(5,5),.65)
    if 1519<=f<1640:
        fine=cv2.resize(im,(180,320),interpolation=cv2.INTER_AREA)
        fog=cv2.GaussianBlur(fine,(0,0),3.91)
        fine=cv2.GaussianBlur(fine,(0,0),.78)
        amount=edge(f,1522,1542)*(1-edge(f,1594,1637))
        veil=(np.clip(fine,0,.66)*.91+np.clip(fog,0,.36)*2.21*amount)
        im+=cv2.resize(veil,(W,H))
    return 1-np.exp(-1.01*im)
@lru_cache(1)
def water_field():
    rng=np.random.default_rng(552)
    return rng.normal(0,1,(8,430,150)).astype('f')
def apron(im,j):
    # Modulate the reflection lobes on the wet foreground. Compress the ripples towards the vanishing line.
    start=1028;f=j-1081
    yy,xx=np.mgrid[start:H,0:W].astype('f');d=(yy-start)/(H-start)
    store=water_field()
    phase=(f*.036)%8
    mix=.5-.5*np.cos(np.pi*(phase%1))
    tex=store[int(phase)]*(1-mix)+store[(1+int(phase))%8]*mix
    u=xx*.109+31*edge(f,0,124)+.42*f
    v=430.-244/(d+.45)+.7*f
    def wave(r,m,t):
        return cv2.remap(tex,(u*r+t).astype('f'),(v*m).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    warp=wave(.33,.24,0)+.67*wave(1.2,.57,16)+.33*wave(1.73,1.25,47)
    mask=edge(d,.02,.37)
    sx=xx+np.clip(warp,-2.4,2.4)*mask*(3.6+7*d)
    sy=yy+wave(.76,.3,-7)*mask*(.26+1.21*d)
    result=cv2.remap(im,sx.astype('f'),sy.astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype('f')
    hilite=np.clip((result[:,:,1]-67)/159,0,1)
    result*=1-(mask*hilite*np.clip(.19+.165*warp,.041,.62))[:,:,None]
    new=im.copy();new[start:]=np.clip(result,0,255).astype('uint8')
    return new
@lru_cache(1)
def greenery():
    import zipfile
    return zipfile.ZipFile(Path(__file__).resolve().parents[1]/'palm.zip')
def foreground(im,j):
    rgba=cv2.imdecode(np.frombuffer(greenery().read('m_%04d.png'%j),'u1'),cv2.IMREAD_UNCHANGED)
    ph,pw=rgba.shape[:2]
    front=rgba[:,:,:3].astype('f')
    m=rgba[:,:,3:4].astype('f')*(1/255)
    bg=im[-ph:,:pw].astype('f')
    halo=cv2.GaussianBlur(bg,(0,0),8)
    # Thin rain backscatter between the tree and the lens. Preserve hot sparks in front.
    m*=.91-np.clip((bg[:,:,2:3]-193)/62,0.,1.)*.41
    front=np.minimum(front*.57,54)+np.array([10,7,5],np.float32)+.084*halo
    result=im.copy()
    layer=cv2.GaussianBlur(m*(front-bg),(3,3),.64)
    result[-ph:,:pw]=np.clip(bg+layer,0,255).astype('uint8')
    return result
def lens(im,j):
    if 633<=j<=782:im=foreground(im,j)
    if 1081<=j<=1308:im=apron(im,j)
    # Derive all blooms from the moving in-frame sources. No stock overlays.
    lo=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)*(1/255)
    lum=cv2.cvtColor(lo,cv2.COLOR_BGR2GRAY)
    hi=lo*np.clip((lum-.54)*2.9,0.,1.)[:,:,None]
    spill=cv2.GaussianBlur(hi,(0,0),2.26)*.148
    spill+=cv2.GaussianBlur(hi,(0,0),8.7)*.126
    if 783<=j<=1080:spill*=.32
    if j>=1309:spill*=.52
    if j<=632:
        lift=.7*bell((j-382)/31)+.27*bell((j-342)/22)
        spill+=np.array([.050,.026,.016],np.float32)*lift*(1-lum[:,:,None])
    if 1081<=j<=1308:
        spill*=.69
    if 633<=j<=782:
        # Sodium light is bounced off a cloud of displaced water beneath the hull.
        spill[:,:,2]*=1.24
        spill[:,:,1]*=1.09
    gain=1-vignette
    if 783<=j<=1080:gain=1-vignette*.71
    if j>=1309:gain=1-vignette*.87
    gain=(gain[:,:,None]-spill).astype('f')
    img=im*cv2.resize(gain,(W,H))+cv2.resize(spill,(W,H))*255
    if 1519<=j<=1800:
        veil=spray(j)
        img+=(np.array([241,221,195],np.float32)-img)*veil[:,:,None]
    # A very light achromatic dither, reduced in the shadow toe.
    grain=np.empty((H,W),np.float32)
    cv2.setRNGSeed(21317+j)
    cv2.randn(grain,0.,1.37)
    grain*=cv2.resize(.52+1.36*np.sqrt(np.maximum(0,lum*(1-lum))),(W,H))
    img+=(grain+.5)[:,:,None]
    return np.clip(img,0,255).astype(np.uint8)
