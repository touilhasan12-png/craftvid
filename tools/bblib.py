"""Blockbench .bbmodel writer using Python stdlib only."""
import json, os, hashlib
FACES=("north","east","south","west","up","down")
def uid(seed):
 h=hashlib.sha1(seed.encode()).hexdigest(); return f"{h[:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:32]}"
class Cube:
 def __init__(self,name,origin,size,pos=None,rotation=(0,0,0),uv=None,inflate=0,bone=None):
  if any(v<=0 for v in size): raise ValueError(f"non-positive cube: {name}")
  self.name=name; self.origin=list(map(float,origin)); self.size=list(map(float,size)); self.rotation=list(map(float,rotation)); self.inflate=float(inflate); self.bone=bone
  self.frm=list(map(float,pos or [origin[0]-size[0]/2,origin[1],origin[2]-size[2]/2])); self.to=[self.frm[i]+self.size[i] for i in range(3)]
  self.uv=uv or {}; self.uuid=uid("cube:"+name+str(self.frm)+str(size))
 @staticmethod
 def flat_uv(x,y,w,h): return {f:[x,y,w,h] for f in FACES}
 def to_element(self):
  d={"name":self.name,"box_uv":False,"from":self.frm,"to":self.to,"origin":self.origin,"inflate":self.inflate,"faces":{f:{"uv":list(map(float,self.uv.get(f,[0,0,1,1]))),"texture":0} for f in FACES},"type":"cube","uuid":self.uuid}
  if any(abs(v)>1e-9 for v in self.rotation): d["rotation"]=self.rotation
  return d
class Bone:
 def __init__(self,name,origin,parent=None): self.name=name; self.origin=list(map(float,origin)); self.parent=parent; self.children=[]; self.cubes=[]; self.uuid=uid("bone:"+name)
 def node(self,model):
  return {"name":self.name,"origin":self.origin,"rotation":[0,0,0],"uuid":self.uuid,"export":True,"isOpen":True,"children":[c.uuid for c in self.cubes]+[model.bones[n].node(model) for n in self.children]}
class Model:
 def __init__(self,name,resolution=(64,64)): self.name=name; self.resolution=resolution; self.bones={}; self.roots=[]; self.texture_b64=""; self.animations=[]
 def bone(self,name,origin,parent=None):
  if name in self.bones: raise ValueError("duplicate bone "+name)
  if parent is not None and parent not in self.bones: raise ValueError("unknown parent "+parent)
  b=Bone(name,origin,parent); self.bones[name]=b
  (self.roots if parent is None else self.bones[parent].children).append(name); return b
 def cube(self,bone,cube):
  if bone not in self.bones: raise ValueError("unknown bone "+bone)
  cube.bone=bone; self.bones[bone].cubes.append(cube); return cube
 def all_cubes(self): return [c for b in self.bones.values() for c in b.cubes]
 def set_texture_b64(self,b64): self.texture_b64=b64
 def add_animation(self,a): self.animations.append(a)
 def to_dict(self):
  return {"meta":{"format_version":"4.5","model_format":"java_block","box_uv":False},"name":self.name,"model_identifier":self.name,"resolution":{"width":self.resolution[0],"height":self.resolution[1]},"elements":[c.to_element() for c in self.all_cubes()],"outliner":[self.bones[n].node(self) for n in self.roots],"textures":[{"name":"atlas.png","id":"0","particle":True,"internal":True,"saved":False,"uuid":uid("texture:atlas"),"relative_path":"./atlas.png","source":"data:image/png;base64,"+self.texture_b64}],"animations":self.animations}
 def write(self,path):
  os.makedirs(os.path.dirname(path) or ".",exist_ok=True)
  with open(path,"w",encoding="utf8") as f: json.dump(self.to_dict(),f,indent=2,ensure_ascii=False)
  return path
def animation_from_channels(name,length,channels,loop="loop"):
 animators={}
 for bone,chans in channels.items():
  frames=[]
  for channel,keys in chans.items():
   for t,v in keys: frames.append({"channel":channel,"data_points":[{"x":str(v[0]),"y":str(v[1]),"z":str(v[2])}],"uuid":uid(f"kf:{name}:{bone}:{channel}:{t}"),"time":float(t),"interpolation":"catmullrom"})
  animators[uid("bone:"+bone)]={"name":bone,"type":"bone","keyframes":frames}
 return {"uuid":uid("anim:"+name),"name":name,"loop":loop,"length":float(length),"snapping":24,"animators":animators}
