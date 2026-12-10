import os,json,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors=[]
def err(x): errors.append(x)
def walk(nodes,bones,refs):
 for n in nodes:
  if isinstance(n,str): refs.append(n)
  else: bones.add(n.get('name')); walk(n.get('children',[]),bones,refs)
def check(p):
 d=json.load(open(p,encoding='utf8')); res=d.get('resolution',{}); W=res.get('width',0); H=res.get('height',0)
 if d.get('meta',{}).get('format_version')!='4.5': err(p+': bad format_version')
 if d.get('meta',{}).get('model_format')!='java_block': err(p+': bad model_format')
 tex=d.get('textures',[])
 if not tex or not tex[0].get('source','').startswith('data:image/png;base64,'): err(p+': texture not embedded')
 seen={}
 for e in d.get('elements',[]):
  u=e.get('uuid')
  if u in seen: err(p+': duplicate uuid '+u)
  seen[u]=e.get('name')
  fr=e.get('from'); to=e.get('to')
  if any(to[i]-fr[i]<=0 for i in range(3)): err(p+': non-positive dimension '+e.get('name',''))
  for fn,fa in e.get('faces',{}).items():
   uv=fa.get('uv',[0,0,0,0]); x,y,w,h=uv
   if w<=0 or h<=0 or x<0 or y<0 or x+w>W or y+h>H: err(p+': bad uv '+str(uv)+' '+e.get('name','')+'/'+fn)
 bones=set(); refs=[]; walk(d.get('outliner',[]),bones,refs)
 if set(seen)-set(refs): err(p+': orphan cubes')
 for a in d.get('animations',[]):
  if a.get('length',0)<10: err(p+': animation shorter than 10s')
  for an in a.get('animators',{}).values():
   if an.get('name') not in bones: err(p+': channel without bone '+str(an.get('name')))
 print('[validate]',p,len(seen),'elements',len(bones),'bones')
def main():
 os.chdir(ROOT); found=0
 for r,_,fs in os.walk('out'):
  for f in fs:
   if f.endswith('.bbmodel'): found+=1; check(os.path.join(r,f))
 if not found: err('no bbmodel found')
 if errors:
  print('\n'.join('ERROR '+e for e in errors)); return 1
 print('OK'); return 0
if __name__=='__main__': raise SystemExit(main())
