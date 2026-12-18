import numpy as np,json,math
from pathlib import Path
P=Path(__file__).parent
parts,mats=json.loads((P/'parts.json').read_text(encoding='utf8'))
beats=[0,4,8,11,14,18,21,25,28,31,34,42,48]
names=['重足底盘','膝踝传动','股部装甲','腰腹骨架','胸甲合拢','背翼装配','肩臂装配','机械手指','头盔成形','反应堆点火','全机分解与复位','线框 · 白模 · 涂装']
en=['KEEL','ACTUATION','FEMUR','SPINE','CUIRASS','DORSAL','GAUNTLET','DIGITS','BRIDGE','IGNITION','EXPLODED VIEW','SURFACE']
files=['LEGS/sole','LEGS/shin','LEGS/femur','CHEST/abdomen','CHEST/breast','AFT/wings','ARMS/bracers','ARMS/digits','HeadReview/helmet','CHEST/rotor']
def stage(n,p,*args):
 k=n if n.split('|')[-1] in ('Torso','Spine','Bridge','Turbine') or ('.' in n and '/' not in n) else p
 if '.Keel' in k:return 0
 if '.Shin' in k:return 1
 if '.Thigh' in k:return 2
 if 'Spine' in k:return 3
 if 'Bridge' in k:return 8
 if 'Turbine' in k:return 9
 if 'Torso' in k:return 5 if 'D7' in n else 4
 if any(a in n for a in ['Thumb','Finger','Grip','Knuckle','Palm','Metacarpal','Dorsal flute']):return 7
 return 6
g=np.array([stage(*a) for a in parts])
C=np.array([(np.array(a)+b)/2 for n,p,a,b,l in parts])
rng=np.random.default_rng(70)
T=np.zeros(len(g))
D=np.zeros_like(C)
E=np.zeros_like(C)
for i,(n,p,a,b,l) in enumerate(parts):
 x,y,z=C[i];s=g[i];left=np.sign(x) if abs(x)>.4 else 0
 core=n in ('BW|Torso','BW|Spine','BW|Bridge') or ('.' in n and '/' not in n)
 h=(z-[0,6,25,42,56,56,44,41,72,62][s])/[11,27,27,20,22,28,32,9,9,9][s]
 q=np.clip(h*.61+rng.random()*.39,0,1)
 if s==6:q=.75*(1-h)+rng.random()*.25
 if s==7:q=rng.random()*.25+(.55 if 'Finger' in n or 'Thumb' in n else 0)
 if core or s==9:q=0
 T[i]=beats[s]+max(0,q)*(beats[s+1]-beats[s]-1.02)
 D[i]=np.array([left*(3 if s in [7,8] else 8),np.sign(y)*5,4 if s!=7 else -3])*(.8+rng.random()*.6)
 if s==9:D[i]=[0,-14,0]
 E[i]=np.array([left*[6,6,5,3,5,9,13,13,3,0][s],np.sign(y)*6,[-12,-6,-2,2,6,10,6,5,16,6][s]])*(.75+rng.random()*.65)
 if s==9:E[i]=[0,-21,6]
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def motion(t):
 a=smooth((t-T)/.92)
 e=smooth((t-35)/2.2)-smooth((t-39)/1.85)
 return (1-a[:,None])*D+E*e,a
# centre, vertical span, azimuth, elevation
shots=[
 ((-14,-1,4,43,-49,25),(-14,-1,5,36,-13,13)),
 ((-10,0,13,37,-76,6),(-10,0,21,44,-25,11)),
 ((0,0,34,65,23,6),(0,0,38,68,-9,1)),
 ((0,0,49,39,-38,12),(0,0,52,43,9,3)),
 ((0,0,60,64,35,15),(0,0,63,60,-9,-8)),
 ((0,4,66,78,146,24),(0,4,66,81,206,5)),
 ((-14,0,64,46,-72,13),(-15,-2,56,51,-18,0)),
 ((-18,-6,45,23,-53,-15),(-18,-6,45,21,-12,-6)),
 ((0,-4,76,22,48,8),(0,-4,76,21,-12,-6)),
 ((0,-8,66.3,19,-36,11),(0,-8,66.3,23,0,0)),
 ((0,0,41,116,-8,3),(0,0,41,116,360,1)),
 ((0,0,41,116,14,4),(0,0,41,116,-19,-5))]
def shot(t):
 j=int(np.searchsorted(beats[1:-1],t,side='right'));u=(t-beats[j])/(beats[j+1]-beats[j])
 a,b=map(np.array,shots[j]);v=a+(b-a)*(.4*u+.6*smooth(u))
 if j==10:v[3]+=51*(smooth((t-34.6)/2.2)-smooth((t-39)/2.15));v[5]+=15*math.sin(u*math.pi)
 return j,u,v
