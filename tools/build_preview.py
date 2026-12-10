import os,sys,json,base64,importlib.util
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(ROOT,'tools'))
def load(p):
 s=importlib.util.spec_from_file_location('prev_scene',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 os.chdir(ROOT);m=load(sys.argv[1] if len(sys.argv)>1 else 'scenes/guardian.py');model=m.build().to_dict();model['textures'][0]['source']='';tex=base64.b64encode(open('out/'+m.NAME+'/atlas.png','rb').read()).decode();h=open('tools/preview_template.html',encoding='utf8').read();h=h.replace('__MODEL__',json.dumps(model)).replace('__ANIM__',json.dumps(m.ANIM)).replace('__META__',json.dumps({'duration':m.DURATION,'fps':m.FPS})).replace('__TEX__',tex);open('out/preview.html','w',encoding='utf8').write(h);print('[preview] out/preview.html')
if __name__=='__main__':main()
