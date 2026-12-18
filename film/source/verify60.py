"""Check every cut for blackouts, repeated images, resolution and duration."""
import subprocess as sp,json
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parent.parent
cuts=[1,337,463,633,783,1081,1309,1435,1495,1519,1585,1801]
def inspect_clip(path,n):
    r=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(path)]))
    v=next(st for st in r['streams'] if st['codec_type']=='video')
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(720,1280,'60/1',n), (path,v)
    aa=[st for st in r['streams'] if st['codec_type']=='audio']
    if n==1800:assert aa and abs(float(aa[0]['duration'])-30)<.05
    raw=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vf','scale=72:128,format=gray','-f','rawvideo','-'])
    f=np.frombuffer(raw,dtype='uint8').reshape(-1,128,72).astype('float32')
    assert len(f)==n
    l=f.mean(axis=(1,2));d=np.abs(np.diff(f,axis=0)).mean(axis=(1,2))
    print(path.name, n, 'range %.1f - %.1f'%(l.min(),l.max()),'dark',np.where(l<5)[0][:24]+1,'still',np.where(d<.29)[0][:15]+2,'jumps', np.where(d>47)[0][:22]+2)
if __name__=='__main__':
    import sys
    for arg in sys.argv[1:]:
        if arg=='final': inspect_clip(out/'K07_Victoria_60_Final.mp4',1800)
        else:
            i=int(arg)
            inspect_clip(out/('cine%02d.mp4'%i),cuts[i]-cuts[i-1])
