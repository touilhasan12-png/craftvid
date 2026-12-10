import os, sys, importlib.util
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SC=os.path.join(ROOT,'scenes'); sys.path.insert(0,os.path.join(ROOT,'tools'))
def load(p):
 s=importlib.util.spec_from_file_location('scene_'+os.path.basename(p)[:-3],p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def main():
 os.chdir(ROOT); os.makedirs('out',exist_ok=True)
 for f in sorted(x for x in os.listdir(SC) if x.endswith('.py') and not x.startswith('_')):
  m=load(os.path.join(SC,f)); name=getattr(m,'NAME',f[:-3]); model=m.build(); out=os.path.join('out',name); os.makedirs(out,exist_ok=True); model.write(os.path.join(out,name+'.bbmodel')); print('[build]',name,len(model.all_cubes()),'cubes')
 return 0
if __name__=='__main__': raise SystemExit(main())
