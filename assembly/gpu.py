from timeline import *
import sys,os,time,subprocess,cv2

import moderngl as gl
ctx=gl.create_standalone_context(require=430,**({'backend':'egl'} if os.getenv('K07_EGL')=='1' else {}))
W=int(os.getenv('W',1080));H=W*16//9
vs="""#version 430
in vec3 pos,normal;
in float mat,id;
uniform mat3 R;uniform float spin;
uniform vec3 center;
uniform float span;
uniform sampler2D transforms;
out vec3 N;
out vec3 bar;out float buildZ;
flat out float M,A;
void main(){
 vec4 d=texelFetch(transforms,ivec2(int(id),0),0);
 buildZ=pos.z;vec3 q=pos;vec3 nn=normal;
 if(int(id)==TURB){
 float a=spin;mat2 k=mat2(cos(a),sin(a),-sin(a),cos(a));
 q.xz=k*(q.xz-vec2(0,66.34))+vec2(0,66.34);nn.xz=k*nn.xz;
 }
 vec3 v=R*(q+d.xyz-center);
 gl_Position=vec4(v.xy*vec2(3.5555556,2.)/span,v.z/150.,1.);
 N=R*nn;M=mat;A=d.w;
 bar=vec3(gl_VertexID%3==0,gl_VertexID%3==1,gl_VertexID%3==2);
}"""
fs="""#version 430
in vec3 N,bar;in float buildZ;
flat in float M,A;
uniform float wire,paint,hot;
out vec4 color;
void main(){
 if (A<.24 && fract(buildZ*.13) > A/.24) discard;vec3 n=normalize(N);if(n.z>0)n=-n;
 vec3 r=reflect(vec3(0,0,1),n);
 float key=max(0.,dot(n,normalize(vec3(-.55,.85,-.55))));
 float rim=pow(1.-abs(n.z),3.);
 float light=pow(max(0.,dot(r,normalize(vec3(-.65,.9,-.6)))),12.);
 float strip=smoothstep(.93,.99,dot(normalize(r.xz+vec2(.0001)),normalize(vec2(1.,.16))))*(.65+.35*r.y);
 float edge=pow(max(0.,dot(n,normalize(vec3(-1.,.4,.45)))),4.);
 int m=int(M);
 bool steel=m==2||m==3||m==16||m==19||m==21||m==23;
 bool dark=m==0||m==5||m==8||m==17||m==22;
 bool bronze=m==4||m==18||m==20;
 vec3 base=steel?vec3(.33,.36,.39):dark?vec3(.045,.06,.075):bronze?vec3(.32,.205,.125):vec3(.132,.173,.205);
 vec3 c=mix(vec3(.58,.63,.66)*(dark?.56:1.),base,paint)*(.38+.78*key+.12*n.y);
 c+=(vec3(.68,.85,1.)*(rim*.42+strip*.67+edge*1.14)+vec3(1.,.95,.85)*light*.54)*(.32+.68*paint)*(dark?.42:1.);
 if(m==26||m==29)c=mix(c,vec3(.64,.16,.06),paint);
 if(m==41||m==42||m==30||m==28)c=mix(c,m==42?vec3(1,.98,.68):m==30?vec3(.96,.19,.025):vec3(1.,.46,.065),hot);
 if(m==34||m==35||m==39||m==11||m==33||m==37)c=mix(c,vec3(.8,1.,.69),paint*.88);
 vec3 e=smoothstep(vec3(0),fwidth(bar)*.82,bar);
 float line=1.-min(e.x,min(e.y,e.z));
 c=mix(c,vec3(.052,.088,.117)+line*vec3(.29,.58,.7),wire);
 c=mix(vec3(.09,.14,.17)+line*vec3(.53,.77,.91),c,smoothstep(.1,.78,A));
 c+=vec3(.55,.205,.025)*smoothstep(.66,.88,A)*(1.-smoothstep(.88,1.,A));
 color=vec4(c,1.);
}"""
prog=ctx.program(vertex_shader=vs.replace("TURB",str(int(np.where(g==9)[0][0]))),fragment_shader=fs)
post=ctx.program(vertex_shader="""#version 430
out vec2 uv;
void main(){uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(uv*2.-1.,0.,1.);}""",fragment_shader="""#version 430
in vec2 uv;
uniform sampler2D col,dep;
uniform float span,backlight;
out vec4 color;
void main(){
 vec2 px=1./vec2(textureSize(col,0));vec2 p=uv/px;
 vec3 bg=vec3(.043,.06,.079)+vec3(.085,.105,.12)*max(0.,1.-length((uv-.5)*vec2(1.35,1.7)));
 bg+=vec3(.39,.44,.45)*backlight*(1.-.57*length((uv-.5)*vec2(1.,1.4)));vec2 grid=abs(fract((uv-.5)*vec2(12.,21.333)+.5)-.5);
 bg+=.021*(1.-smoothstep(.0,.012,min(grid.x,grid.y)));
 float d=texture(dep,uv).x;vec3 c=texture(col,uv).rgb;
 if(d>.999)c=bg;
 else{
 float ao=0.;vec2 dir=vec2(.77,.64);
 for(int i=0;i<12;i++){
 dir=mat2(-.737,.676,-.676,-.737)*dir;
 float radius=1.6+float(i*i)*.23;
 float h=(d-texture(dep,uv+dir*px*radius).x)*300./span/px.y;
 ao+=smoothstep(.45,3.,h/radius)*(1.-smoothstep(18.,140.,h));
 }
 c*=max(.36,1.-ao*.083);
 }
 color=vec4(c,1.);
}""")
tex=ctx.texture((W,H),4);depth=ctx.depth_texture((W,H));depth.compare_func=''
f=ctx.framebuffer([tex],depth);out=ctx.simple_framebuffer((W,H),components=4)
quad=ctx.vertex_array(post,[])
trans=ctx.texture((len(parts),1),4,dtype='f4');prog['transforms']=2
post['col']=0;post['dep']=1
data=np.memmap(P/'hull.bin',dtype='f',mode='r').reshape(-1,8)
# Sort by insertion time so invisible parts are never submitted.
ix=np.argsort(T);ends=np.cumsum([a[-1]*3 for a in parts]);offset=np.r_[0,ends[:-1]]
buf=ctx.buffer(reserve=data.nbytes);count=0;ns=[]
for i in ix:
 buf.write(data[offset[i]:ends[i]],offset=count*32);count+=ends[i]-offset[i];ns.append(count)
vao=ctx.vertex_array(prog,[(buf,'3f 3f 1f 1f','pos','normal','mat','id')])
def frame(t):
 j,u,v=shot(t);x,y,z,span,az,el=v
 az,el=np.radians([az,el]);ca,ce=np.cos([az,el]);sa,se=np.sin([az,el])
 R=np.array([[ca,sa,0],[-sa*se,ca*se,ce],[-sa*ce,ca*ce,-se]])
 d,a=motion(t);prog["spin"]=float(4.71*(1-smooth((t-31)/2.65)))
 trans.write(np.column_stack([d,a]).astype('f').tobytes());trans.use(2)
 prog['R'].write(R.T.astype('f').tobytes());prog['center']=(x,y,z)
 prog['span']=post['span']=float(span);post['backlight']=float(smooth((t-32.8)/1.2)-smooth((t-41.4)/.6)+.54*smooth((t-45.4)/.58))
 prog['wire']=float(smooth((t-41.85)/.38)-smooth((t-43.4)/.53))
 prog['paint']=float(.26+.74*smooth((t-31.6)/.6)-smooth((t-42)/.4)+smooth((t-45.4)/.58))
 prog['hot']=float(smooth((t-31.75)/.38)-smooth((t-41.85)/.4)+smooth((t-45.58)/.25))
 f.use();ctx.enable(gl.DEPTH_TEST);f.clear()
 n=np.searchsorted(T[ix],t,side='right')
 if n:vao.render(vertices=int(ns[n-1]))
 out.use();ctx.disable(gl.DEPTH_TEST);tex.use(0);depth.use(1);quad.render(vertices=3)
 return cv2.cvtColor(np.frombuffer(out.read(components=4),np.uint8).reshape(H,W,4)[::-1],cv2.COLOR_RGBA2BGR)
if __name__=='__main__':
 start=time.time()
 if len(sys.argv)==1:
  images=[]
  for t in [3.7,7.8,10.8,13.8,17.8,20.8,24.8,27.8,30.8,33.5,37.8,47]:
   im=frame(t);images.append(cv2.resize(im,(234,416),interpolation=cv2.INTER_AREA))
  cv2.imwrite('check.jpg',np.vstack([np.hstack(images[i:i+4]) for i in range(0,12,4)]))
 elif sys.argv[1:] in (['video'],['nvenc']):
  if W!=1080: raise ValueError('Unset W for video')
  encoder='h264_nvenc -preset p5 -rc constqp -qp 12' if sys.argv[1]=='nvenc' else 'libx264 -preset fast -crf 17'
  proc=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -c:v {encoder} -pix_fmt yuv420p build.mp4'.split(),stdin=subprocess.PIPE)
  for i in range(2880):
   proc.stdin.write(frame(i/60).tobytes())
   if i%120==0:print(i,round(time.time()-start,2),flush=True)
  proc.stdin.close();assert proc.wait()==0
 else: raise SystemExit('Usage: python gpu.py [video|nvenc]')
 print(time.time()-start)
