"""K-07 • Victoria. Grade each cut once, then losslessly join picture and mux location effects.
Run with ordinary Python, numpy, scipy, FFmpeg and FFprobe. Optional args = roll numbers.
"""
from pathlib import Path
import subprocess as sp,sys,json
import numpy as np
from scipy.interpolate import PchipInterpolator
from verify60 import inspect_clip,cuts
out=Path(__file__).resolve().parents[1]
def negative(i):return out/('cine%02d.mp4'%i)
def work(i):return out/('print60_%02d.mp4'%i)
# Reference luma percentiles measured at one tenth resolution per cut, in display code values.
guide=np.array([[1,13,28,56,160,213,242],[0,9,22,50,148,205,229],[2,11,25,50,163,214,238],
                [4,33,75,123,209,232,240],[0,5,23,76,210,234,242],[0,3,14,36,148,217,236],
                [1,11,28,65,178,220,236],[1,6,15,31,154,229,245],[0,6,21,48,175,230,244],
                [0,4,15,46,193,232,240],[2,10,23,66,170,215,235]])
# Hold a single transfer function over the shot so the light from the explosion never pumps.
def family(i):
    return [1,2,3] if i<4 else [7,8,9,10,11] if i>=7 else [i]
def make_lut(i,src):
    ids=family(i)
    a=b''.join(sp.check_output(['ffmpeg','-v','error','-i',negative(ii).name,'-vf','scale=72:128:flags=area:in_color_matrix=bt709:in_range=limited:out_range=full,format=rgb24','-f','rawvideo','-'],cwd=out) for ii in ids)
    luma=np.array([.2126,.7152,.0722])
    y=np.frombuffer(a,'uint8').reshape(-1,3)@luma
    measured=np.percentile(y,[5,25,50,75,95,99,99.8])
    shot=ids[0]
    mix=[.57,.66,.65,.42,.47,.49,.34,.53,.33,.30,.34][shot-1]
    target=measured*(1-mix)+mix*guide[shot-1]
    if shot==1:target=np.maximum(target,measured*.71+np.array([2,3,3,1,0,0,0]))
    if shot==7:target=measured*.74+np.array([2,13,35,75,149,195,221])*.26
    # Bound the exposure change around the toe. Never expand compression noise near black.
    target=np.clip(target,.47*measured,measured*1.6+2)
    xx,yy=[0.],[0.]
    for v,r in zip(measured,target):
        if v-xx[-1]>=5 and v<249:
            xx.append(v);yy.append(max(yy[-1]+.3,min(r,249)))
    x=np.array(xx+[255.])
    yp=np.array(yy+[255.])
    curve=PchipInterpolator(x,yp)
    print('Transfer',i,np.round(x,1),np.round(yp,1),flush=True)
    N=49
    rgb=np.indices((N,N,N)).reshape(3,-1)[::-1].T*255./(N-1)
    y=(rgb@luma)[:,None]
    gain=(curve(y)+.7)/(y+.7)
    tone=rgb*gain
    # Cold rain/shaded steel, slightly warmer midtones on the grounded hull. Preserve white speculars.
    bias=np.array([[1.015,1.,.98],[1.05,.97,1.01],[1.045,.94,1.035],[1.065,1.005,.924],
                   [1.03,1.01,.95],[.94,1.01,1.034],[1.006,1.01,1.033],[1.01,1.03,1.07],
                   [.97,1.02,1.10],[1.018,1.,1.015],[1.013,1.,1.02]])[shot-1]
    tone*=1+(bias-1)*np.clip((238-y)/120,0,1)
    sat=[.89,.96,1,.94,.96,.87,.92,.91,.95,.95,.96][shot-1]
    tone=tone*sat+(tone@luma)[:,None]*(1-sat)
    if shot==1:
        # Reduce purple spill on graphite without washing out sodium reflections.
        amt=np.clip((np.minimum(tone[:,0],tone[:,2])-tone[:,1]-4)/50,0,1)[:,None]
        tone=tone*(1-.42*amt)+amt*(tone@luma)[:,None]*.43
    if i==4:
        # Suppress magenta spill under the bilge while protecting the cooler gills and amber sparks.
        key=np.clip((np.minimum(tone[:,0],tone[:,2])-tone[:,1]-12)/53,0,1)[:,None]
        tone=tone*(1-.68*key)+key*(tone@luma)[:,None]*.47
    k=193 if shot==7 else 201 if shot==6 else 222
    well=255-k
    tone=np.minimum(tone,k)+well*(1-np.exp(-np.maximum(tone-k,0)/well))
    dest=out/('timing60_%02d.cube'%i)
    np.savetxt(dest,np.clip(tone/255,0,1),header='LUT_3D_SIZE '+str(N),comments='',fmt='%.6f')
    return dest
def grade(i):
    src=negative(i)
    dst=work(i)
    n=cuts[i]-cuts[i-1]
    assert src.is_file(), 'Missing camera roll '+src.name
    deps=[negative(n0)for n0 in family(i)]+[Path(__file__),out/'source/visor_finish.py',out/'source/weather_pass.py']
    if i==4:deps.append(out/'palm.zip')
    if i>=10:deps.append(out/'source/sea_camera.json')
    if i==5:deps.extend([out/'source/visor_finish.py',out/'source/lamp_track.json'])
    if dst.is_file() and dst.stat().st_mtime>max(f.stat().st_mtime for f in deps):
        inspect_clip(dst,n);return
    inspect_clip(src,n)
    lut=make_lut(i,src)
    vf=('scale=in_color_matrix=bt709:in_range=limited:out_range=full,format=gbrp16le,lut3d=file='+lut.name+
        ':interp=tetrahedral,scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p,unsharp=5:5:0.065:3:3:0')
    tmp=out/('conform%02d.mp4'%i)
    from visor_finish import expose
    expose(src,tmp,vf,cuts[i-1],cuts[i])
    inspect_clip(tmp,n)
    tmp.replace(dst)
def mux():
    (out/'cuts60.txt').write_text(''.join("file '"+work(i).name+"'\n" for i in range(1,12)),encoding='utf8')
    tmp=out/'K07_Victoria60_mux.mp4'
    sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','0','-i','cuts60.txt','-i','audio/K07_Typhoon_60.wav','-map','0:v','-map','1:a','-c:v','copy','-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000','-c:a','aac','-b:a','288k','-ar','48000','-t','30','-video_track_timescale','60000','-movflags','+faststart','-metadata','title=K-07 | Victoria • Night Crossing',tmp.name],cwd=out,check=True)
    inspect_clip(tmp,1800)
    tmp.replace(out/'K07_Victoria_60_Final.mp4')
if __name__=='__main__':
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(1,12)):grade(i)
    if len(sys.argv)==1:mux()
