import cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont; from film6 import *
f=subprocess.check_output(['fc-match','-f','%{file}','DejaVu Sans:bold'],text=True); R='/home/claude/garcon/'
def P_(a,x,y,w): return Image.fromarray(cv2.cvtColor(cv2.resize(np.ascontiguousarray(a[y:y+int(w*.75),x:x+w]),(500,375),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB))
r=[cv2.imread(R+f'r{i}.png') for i in range(6)]; E=[P_(r[2],300,190,900),P_(r[3],150,0,1180),P_(r[0],60,70,900)]
N=[P_(image(re0+.42),60,560,1000),P_(image(mi3+.4),40,590,1040),P_(image(K8+.95),0,600,960),P_(image(br1+.5),20,430,1050),P_(image(ce6-.8),120,740,900),P_(image(de4+.9),0,400,960)]
o=Image.new('RGB',(1560,1350),'#120a3a'); d=ImageDraw.Draw(o)
for l,y in(('EUX',38),('NOUS',508)): d.text((780,y),l,font=ImageFont.truetype(f,44),fill='#ffd21a',anchor='mm')
for i,im in enumerate(E): o.paste(im,(20+i*510,75))
for i,im in enumerate(N): o.paste(im,(20+i%3*510,545+i//3*385))
o.save('Comparatif.png')
