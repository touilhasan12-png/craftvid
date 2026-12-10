import os,sys,math
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','tools'))
from bblib import Model,Cube,animation_from_channels
import texture as tex
NAME='guardian'; FPS=24; DURATION=10.0; FRAMES=240
def F(key): return Cube.flat_uv(*tex.slot_uv(key))
def add(m,b,n,o,s,p,key,rot=(0,0,0)): m.cube(b,Cube(n,o,s,p,rot,F(key)))
def build_model():
 m=Model(NAME)
 for n,o,p in [('root',[0,0,0],None),('hips',[0,20,0],'root'),('torso',[0,20,0],'hips'),('head',[0,32,0],'torso'),('arm_r',[-5,31,0],'torso'),('arm_l',[5,31,0],'torso'),('staff',[5,31,0],'arm_l'),('leg_r',[-2,20,0],'hips'),('leg_l',[2,20,0],'hips'),('cape',[0,31,2],'torso'),('orb',[0,40,6],'root')]: m.bone(n,o,p)
 add(m,'torso','body',[0,20,0],[8,12,4],[-4,20,-2],'armor'); add(m,'torso','chest',[0,27,-2],[9,5,1],[-4.5,25,-3],'armor_light'); add(m,'torso','gem',[0,27,-3],[2,2,1],[-1,26,-3.6],'crystal')
 add(m,'hips','belt',[0,20,0],[9,2,5],[-4.5,19,-2.5],'leather')
 add(m,'head','head',[0,32,0],[8,8,8],[-4,32,-4],'skin'); add(m,'head','hair',[0,32,0],[8.6,3,8.6],[-4.3,37.2,-4.3],'hair'); add(m,'head','crown',[0,40,0],[9,1.5,9],[-4.5,40,-4.5],'gold'); add(m,'head','crown_gem',[0,41,0],[2,3,2],[-1,41,-1],'crystal_hi')
 for side,x in [('r',-5),('l',5)]: add(m,'arm_'+side,'arm_'+side,[x,31,0],[4,12,4],[x-2,19,-2],'skin'); add(m,'arm_'+side,'pauldron_'+side,[x,31,0],[5,3,5],[x-2.5,29,-2.5],'armor_light')
 add(m,'staff','rod',[5,31,0],[1.5,26,1.5],[4.25,14,-.75],'wood'); add(m,'staff','staff_gem',[5,41,0],[4,4,4],[3,39,-2],'crystal'); add(m,'staff','ring',[5,39,0],[5,1,5],[2.5,38.5,-2.5],'gold')
 for side,x in [('r',-2),('l',2)]: add(m,'leg_'+side,'leg_'+side,[x,20,0],[4,20,4],[x-2,0,-2],'cloth'); add(m,'leg_'+side,'boot_'+side,[x,2,0],[4.6,3,5],[x-2.3,0,-2.5],'leather')
 add(m,'cape','cape',[0,31,2],[9,16,1],[-4.5,15,2],'cloth_dark'); add(m,'orb','orb',[0,40,6],[4,4,4],[-2,38,4],'crystal_hi')
 return m
def build_world(m):
 m.bone('world',[0,0,0]); m.bone('crystals',[0,0,0],'world')
 for x in range(-2,3):
  for z in range(-2,3): add(m,'world',f'ground_{x}_{z}',[x*16,-1,z*16],[16,1,16],[x*16-8,-1,z*16-8],'grass' if (x+z)%2==0 else 'grass_dark')
 add(m,'world','dais',[0,0,0],[22,2,22],[-11,-.5,-11],'stone'); add(m,'world','rim',[0,-1,0],[26,1,26],[-13,-1.5,-13],'gold')
 for i,(x,z) in enumerate([(-30,-24),(30,-26),(-32,24),(32,24)]):
  add(m,'world',f'trunk{i}',[x,0,z],[5,22,5],[x-2.5,0,z-2.5],'wood')
  for j,(y,s) in enumerate([(18,16),(24,12),(29,8)]): add(m,'world',f'leaf{i}_{j}',[x,y,z],[s,6,s],[x-s/2,y,z-s/2],'leaf' if j%2==0 else 'leaf_dark')
 for i,(x,z,h,r) in enumerate([(-17,-14,12,10),(18,-12,15,-12),(-16,19,10,8),(20,18,13,-8)]): add(m,'crystals',f'crystal{i}',[x,0,z],[4,h,4],[x-2,0,z-2],'crystal',(0,0,r))
ANIM={
 'root':{'position':[(0,[0,-5,0]),(1.2,[0,0,0]),(3,[0,1,0]),(4,[0,0,0]),(5,[0,1,0]),(6,[0,0,0]),(10,[0,-5,0])],'rotation':[(0,[0,-20,0]),(2,[0,0,0]),(8,[0,15,0]),(10,[0,-20,0])]},
 'torso':{'rotation':[(0,[12,0,0]),(2,[0,0,0]),(4,[2,-5,0]),(6,[0,0,0]),(7,[-10,0,0]),(10,[12,0,0])]},
 'head':{'rotation':[(0,[18,0,0]),(1,[0,-18,0]),(2,[0,18,0]),(3,[0,0,0]),(7,[-15,0,0]),(10,[18,0,0])]},
 'arm_r':{'rotation':[(0,[45,0,10]),(2,[-90,0,18]),(3,[20,0,4]),(4,[-20,0,4]),(5,[20,0,4]),(6,[0,0,0]),(7,[-40,0,20]),(10,[45,0,10])]},
 'arm_l':{'rotation':[(0,[40,0,-10]),(3,[-20,0,-4]),(4,[20,0,-4]),(5,[-20,0,-4]),(6,[0,0,0]),(7,[-155,0,-10]),(8,[-145,0,-8]),(10,[40,0,-10])]},
 'leg_r':{'rotation':[(0,[-30,0,0]),(2,[0,0,0]),(3,[-25,0,0]),(4,[25,0,0]),(5,[-25,0,0]),(6,[0,0,0]),(10,[-30,0,0])]},
 'leg_l':{'rotation':[(0,[-30,0,0]),(2,[0,0,0]),(3,[25,0,0]),(4,[-25,0,0]),(5,[25,0,0]),(6,[0,0,0]),(10,[-30,0,0])]},
 'cape':{'rotation':[(0,[0,0,0]),(3,[8,0,0]),(4,[2,0,0]),(5,[8,0,0]),(7,[18,0,0]),(10,[0,0,0])]},
 'orb':{'rotation':[(0,[0,0,0]),(10,[0,720,0])],'position':[(0,[0,0,0]),(2,[5,4,0]),(5,[-5,6,2]),(7,[0,10,-4]),(10,[0,0,0])]},
 'crystals':{'rotation':[(0,[0,0,0]),(10,[0,180,0])]}, 'world':{'rotation':[(0,[0,0,0]),(10,[0,0,0])]}, 'hips':{'rotation':[(0,[0,0,0]),(10,[0,0,0])]}, 'staff':{'rotation':[(0,[0,0,0]),(10,[0,0,0])]}}
CAMERA=[(0,[46,40,72],[0,20,0],42),(2,[28,30,58],[0,22,0],40),(4,[-34,28,56],[0,20,0],42),(6,[-18,35,48],[0,24,0],38),(8,[24,36,56],[0,23,0],40),(10,[46,40,72],[0,20,0],42)]
def build():
 m=build_model(); build_world(m); _,b=tex.build_and_write(os.path.join('out',NAME,'atlas.png')); m.set_texture_b64(b); m.add_animation(animation_from_channels('showcase',DURATION,ANIM)); return m
if __name__=='__main__': build().write('out/guardian/guardian.bbmodel')
