# Q3 offline proposal: fixed-seed ground overlay. Requires local Pillow only.
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
import math,random
r=random.Random(128);W,H=1200,1820;S=70;P=lambda x,y:(round(W/2+x*S),round(H/2-y*S)); canvas=Image.new('RGBA',(W,H));
def layer(c,m):
 global canvas
 z=Image.new('RGBA',(W,H),c);z.putalpha(m);canvas=Image.alpha_composite(canvas,z)
def oval(g,x,y,rx,ry,alpha):
 a,b=P(x-rx,y+ry);c,d=P(x+rx,y-ry);g.ellipse((a,b,c,d),fill=alpha)
m=Image.new('L',(W,H));g=ImageDraw.Draw(m)
for x,y,rx,ry in [(-.3,2,3.2,7),(0,-4,3.6,5),(1,7,2.6,3.8)]:oval(g,x,y,rx,ry,31)
layer((204,157,112),m.filter(ImageFilter.GaussianBlur(68)));m=Image.new('L',(W,H));g=ImageDraw.Draw(m)
for x,y,L in [(-5.4,6.4,1.8),(3.8,6.65,1.6),(-4,-5.6,1.4),(3.4,-5.4,1.1),(5.0,9.7,1.4)]:
 for i in range(65):oval(g,x+r.gauss(0,L/2),y+r.gauss(0,.28),r.uniform(.045,.12),r.uniform(.015,.065),r.randint(14,39))
layer((104,76,52),m.filter(ImageFilter.GaussianBlur(1)));m=Image.new('L',(W,H));g=ImageDraw.Draw(m)
for track in (0,1):
 for i in range(16 if track==0 else 10):
  if i in (5,12,13):continue
  u=i/16; x=4.42+.72*track-1.66*u; y=9.88-1.32*u+.15*track;dv=r.uniform(.06,.12);dx,dy=.52*dv,-dv;v=[P(x-dx,y-dy),P(x+dx,y+dy),P(x+dx-.052,y+dy-.031),P(x-dx-.052,y-dy-.031)];g.polygon(v,fill=round((1-.55*u)*(145 if track==0 else 92)))
layer((98,69,39),m.filter(ImageFilter.GaussianBlur(.9)));m=Image.new('L',(W,H));g=ImageDraw.Draw(m)
# Broken soft leaf shadows reaching inward from west rather than dark circular floor stamps
for X,Y,ang,l in [(-7.3,3.4,-.72,4.75),(-7.55,2.6,-.16,2.0),(-7.5,7.1,-.35,1.9)]:
 Q=lambda t:(X+l*t*math.cos(ang),Y+l*t*math.sin(ang)+.36*math.sin(t*2.8));g.line([P(*Q(j/12)) for j in range(13)],fill=50,width=2)
 for j in range(1,9):
  x,y=Q(j/10)
  for side in [-1,1]:
   th=ang+side*r.uniform(.58,1.1);le=r.uniform(.54,.95)*(1-.36*j/10);wd=le*r.uniform(.16,.25);cs,sn=math.cos(th),math.sin(th);vs=[]
   for t,u in [(0,0),(.25,.64),(.55,1),(.83,.61),(1,0),(.7,-.6),(.35,-.80)]:vs.append(P(x+cs*le*t-sn*wd*u,y+sn*le*t+cs*wd*u));
   g.polygon(vs,fill=r.randint(69,103))
layer((49,63,50),m.filter(ImageFilter.GaussianBlur(4.8)))

out_dir = Path(__file__).resolve().parent / 'proposal-output'
if out_dir.resolve() != out_dir:
    raise SystemExit('Refusing redirected tools/proposal-output')
out_dir.mkdir(exist_ok=True)
output = out_dir / 'soil-overlay.png'
with output.open('xb') as handle:
    canvas.save(handle, format='PNG')
print(output)
