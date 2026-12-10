"""Stdlib software cube renderer with hierarchy, perspective, nearest texture and z-buffer."""
import os,sys,math,importlib.util
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(ROOT,'tools')); import texture
W,H=720,1280
def load(p):
 s=importlib.util.spec_from_file_location('scene_render',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def I(): return [1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
def mul(a,b): return [sum(a[r*4+k]*b[k*4+c] for k in range(4)) for r in range(4) for c in range(4)]
def T(x,y,z): m=I(); m[3]=x;m[7]=y;m[11]=z;return m
def RX(a): c=math.cos(a);s=math.sin(a);return [1,0,0,0,0,c,-s,0,0,s,c,0,0,0,0,1]
def RY(a): c=math.cos(a);s=math.sin(a);return [c,0,s,0,0,1,0,0,-s,0,c,0,0,0,0,1]
def RZ(a): c=math.cos(a);s=math.sin(a);return [c,-s,0,0,s,c,0,0,0,0,1,0,0,0,0,1]
def apply(m,p,w=1): x,y,z=p;return (m[0]*x+m[1]*y+m[2]*z+m[3]*w,m[4]*x+m[5]*y+m[6]*z+m[7]*w,m[8]*x+m[9]*y+m[10]*z+m[11]*w)
def BM(o,r,p):
 q=[math.radians(x) for x in r]; return mul(mul(mul(mul(mul(T(o[0]+p[0],o[1]+p[1],o[2]+p[2]),RZ(q[2])),RY(q[1])),RX(q[0])),T(-o[0],-o[1],-o[2]))
def smooth(x): return x*x*(3-2*x)
def sample(keys,t):
 if not keys:return [0,0,0]
 if t<=keys[0][0]:return keys[0][1]
 if t>=keys[-1][0]:return keys[-1][1]
 for (a,u),(b,v) in zip(keys,keys[1:]):
  if a<=t<=b:
   q=smooth((t-a)/(b-a));return [u[i]+(v[i]-u[i])*q for i in range(3)]
def cam(keys,t):
 if t>=keys[-1][0]:return keys[-1][1:]
 for a,b in zip(keys,keys[1:]):
  if a[0]<=t<=b[0]:
   q=smooth((t-a[0])/(b[0]-a[0])); return ([a[1][i]+(b[1][i]-a[1][i])*q for i in range(3)],[a[2][i]+(b[2][i]-a[2][i])*q for i in range(3)],a[3]+(b[3]-a[3])*q)
 return keys[0][1:]
def basis(eye,target):
 norm=lambda v: tuple(x/(math.sqrt(sum(q*q for q in v)) or 1) for x in v); sub=lambda a,b:tuple(a[i]-b[i] for i in range(3)); cross=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
 f=norm(sub(target,eye)); r=norm(cross(f,(0,1,0))); u=cross(r,f); return r,u,f
def proj(p,eye,bas,fov):
 d=[p[i]-eye[i] for i in range(3)]; r,u,f=bas; x=sum(d[i]*r[i] for i in range(3)); y=sum(d[i]*u[i] for i in range(3)); z=sum(d[i]*f[i] for i in range(3))
 if z<=1:return None
 s=(H/2)/math.tan(math.radians(fov)/2);return (W/2+x*s/z,H/2-y*s/z,z)
FACES=[((0,1,2,3),(0,0,-1),'north'),((4,7,6,5),(0,0,1),'south'),((0,4,5,1),(-1,0,0),'west'),((3,2,6,7),(1,0,0),'east'),((1,5,6,2),(0,1,0),'up'),((0,3,7,4),(0,-1,0),'down')]
def tri(P,UV,shade,pix,zbuf,atlas):
 x0,y0,z0=P[0];x1,y1,z1=P[1];x2,y2,z2=P[2]; area=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
 if abs(area)<1e-5:return
 xa=max(0,int(min(x0,x1,x2)));xb=min(W-1,int(max(x0,x1,x2))+1);ya=max(0,int(min(y0,y1,y2)));yb=min(H-1,int(max(y0,y1,y2))+1)
 for y in range(ya,yb+1):
  for x in range(xa,xb+1):
   a=((x1-x)*(y2-y)-(x2-x)*(y1-y))/area;b=((x2-x)*(y0-y)-(x0-x)*(y2-y))/area;c=1-a-b
   if a<0 or b<0 or c<0:continue
   iz=a/z0+b/z1+c/z2; z=1/iz
   if z>=zbuf[y][x]:continue
   u=(a*UV[0][0]/z0+b*UV[1][0]/z1+c*UV[2][0]/z2)*z;v=(a*UV[0][1]/z0+b*UV[1][1]/z1+c*UV[2][1]/z2)*z; col=atlas[int(v)%64][int(u)%64]
   zbuf[y][x]=z;pix[y][x]=tuple(min(255,int(col[i]*shade)) for i in range(3))+(255,)
def main():
 os.chdir(ROOT); mod=load(sys.argv[1] if len(sys.argv)>1 else 'scenes/guardian.py'); model=mod.build(); atlas,_,_=texture.read_png_rgba('out/'+mod.NAME+'/atlas.png'); os.makedirs('out/frames',exist_ok=True);os.makedirs('out/shots',exist_ok=True)
 tree={n:(b.origin,b.parent) for n,b in model.bones.items()}
 for fi in range(mod.FRAMES):
  t=fi/mod.FPS; pose={n:(sample(mod.ANIM.get(n,{}).get('rotation',[]),t),sample(mod.ANIM.get(n,{}).get('position',[]),t)) for n in tree}; cache={}
  def get(n):
   if n not in cache:
    o,p=tree[n]; local=BM(o,*pose[n]); cache[n]=local if p is None else mul(get(p),local)
   return cache[n]
  eye,target,fov=cam(mod.CAMERA,t); bas=basis(eye,target); pix=[]
  for y in range(H):
   q=y/(H-1); c=tuple(int(25+(100-25)*q) for _ in range(3));pix.append([c+(255,)]*W)
  zb=[[1e9]*W for _ in range(H)]
  for bn,b in model.bones.items():
   M=get(bn)
   for cube in b.cubes:
    V=[(cube.frm[0],cube.frm[1],cube.frm[2]),(cube.frm[0],cube.to[1],cube.frm[2]),(cube.to[0],cube.to[1],cube.frm[2]),(cube.to[0],cube.frm[1],cube.frm[2]),(cube.frm[0],cube.frm[1],cube.to[2]),(cube.frm[0],cube.to[1],cube.to[2]),(cube.to[0],cube.to[1],cube.to[2]),(cube.to[0],cube.frm[1],cube.to[2])]
    for ids,n,fn in FACES:
     P=[proj(apply(M,V[i]),eye,bas,fov) for i in ids]
     if None in P:continue
     uv=cube.uv.get(fn,[0,0,1,1]); U=[(uv[0],uv[1]),(uv[0],uv[1]+uv[3]),(uv[0]+uv[2],uv[1]+uv[3]),(uv[0]+uv[2],uv[1])]; nn=apply(M,n,0); sh=.4+.6*max(0,sum(nn[i]*(-.4,.8,.35)[i] for i in range(3))/(math.sqrt(sum(x*x for x in nn)) or 1))
     tri([P[0],P[1],P[2]],[U[0],U[1],U[2]],sh,pix,zb,atlas);tri([P[0],P[2],P[3]],[U[0],U[2],U[3]],sh,pix,zb,atlas)
  path=f'out/frames/{fi:04d}.png';texture.write_png(path,pix,W,H)
  if fi in (0,60,120,180,239): texture.write_png(f'out/shots/shot_{fi:04d}.png',pix,W,H)
  if fi%24==0:print('[render]',fi,'/',mod.FRAMES)
 return 0
if __name__=='__main__':raise SystemExit(main())
