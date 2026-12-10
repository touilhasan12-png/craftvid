"""64x64 pixel-art atlas and PNG reader/writer, stdlib only."""
import zlib, struct, base64, os
W=H=64; TILE=8
PALETTE={"skin":(214,166,122),"skin_dark":(166,124,88),"hair":(58,44,38),"armor":(92,112,140),"armor_light":(128,150,180),"armor_dark":(56,70,94),"cloth":(168,56,72),"cloth_dark":(118,34,48),"crystal":(96,224,232),"crystal_hi":(186,248,252),"gold":(226,178,66),"leather":(96,66,44),"grass":(94,158,70),"grass_dark":(68,120,52),"dirt":(122,88,60),"stone":(124,124,128),"stone_dark":(92,92,98),"wood":(110,78,48),"leaf":(58,126,58),"leaf_dark":(40,96,44),"flame":(248,176,52),"eye":(32,40,58),"white":(238,238,240)}
SLOTS=list(PALETTE)
def chunk(tag,data): return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
def png_bytes(pixels,w=W,h=H):
 raw=bytearray()
 for row in pixels:
  raw.append(0)
  for p in row: raw.extend(bytes(p))
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(bytes(raw),9))+chunk(b"IEND",b"")
def write_png(path,pixels,w=W,h=H):
 data=png_bytes(pixels,w,h); os.makedirs(os.path.dirname(path) or ".",exist_ok=True); open(path,"wb").write(data); return data
def slot_uv(key):
 i=SLOTS.index(key); return [(i%8)*8,(i//8)*8,8,8]
def noise(x,y,s):
 n=(x*374761393+y*668265263+s*362437)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&1023)/1023
def shade(c,f): return tuple(max(0,min(255,int(v*f))) for v in c)
def build_atlas():
 px=[[(0,0,0,0) for _ in range(W)] for _ in range(H)]
 for i,key in enumerate(SLOTS):
  base=PALETTE[key]; ox=(i%8)*8; oy=(i//8)*8
  for y in range(8):
   for x in range(8):
    c=shade(base,.72 if x in (0,7) or y in (0,7) else 1.18-y/7*.38+(noise(ox+x,oy+y,i)-.5)*.1); px[oy+y][ox+x]=c+(255,)
  if key in ("crystal","crystal_hi"):
   for d in range(1,7): px[oy+d][ox+d]=PALETTE["crystal_hi"]+(255,)
 return px
def build_and_write(path):
 data=write_png(path,build_atlas()); return data,base64.b64encode(data).decode()
def read_png_rgba(path):
 data=open(path,"rb").read(); pos=8; ID=b""; w=h=0
 while pos<len(data):
  n=struct.unpack(">I",data[pos:pos+4])[0]; tag=data[pos+4:pos+8]; body=data[pos+8:pos+8+n]; pos+=12+n
  if tag==b"IHDR": w,h=struct.unpack(">II",body[:8])
  elif tag==b"IDAT": ID+=body
  elif tag==b"IEND": break
 raw=zlib.decompress(ID); stride=w*4; out=[]; prev=bytearray(stride); p=0
 for _ in range(h):
  ft=raw[p]; p+=1; line=bytearray(raw[p:p+stride]); p+=stride
  for i in range(stride):
   a=line[i-4] if i>=4 else 0; b=prev[i]; c=prev[i-4] if i>=4 else 0
   if ft==1: line[i]=(line[i]+a)&255
   elif ft==2: line[i]=(line[i]+b)&255
   elif ft==3: line[i]=(line[i]+((a+b)//2))&255
   elif ft==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); line[i]=(line[i]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
  prev=line; out.append([tuple(line[i*4:i*4+4]) for i in range(w)])
 return out,w,h
if __name__=="__main__": build_and_write("out/atlas.png")
