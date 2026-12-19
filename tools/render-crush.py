"""Generate the original DiskButler mascot, charge and impact sequence. Run from project root."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import math as m,random,numpy as np
from pathlib import Path
S=3; W,H=540,336
out=Path('assets/crush');out.mkdir(parents=True,exist_ok=True)
navy='#0c1635'; ink='#080f2b';cyan='#47faff';milk='#f1fcff';blue='#2670fa';gold='#ffbd27'; purple='#9258ff'
def reset(w,h):
 global im,d
 im=Image.new('RGBA',(w*S,h*S));d=ImageDraw.Draw(im)
def pt(t):return tuple(round(v*S) for v in t)
def line(p,c,w=1):d.line([pt(a) for a in p],fill=c,width=round(S*w),joint='curve')
def poly(p,c,s=None,w=2):
 d.polygon([pt(a) for a in p],fill=c)
 if s:line(p+[p[0]],s,w)
def box(t,c,r=0,s=None,w=2):d.rounded_rectangle(pt(t),radius=round(S*r),fill=c,outline=s,width=round(w*S))
def el(x,y,a,b,c,s=None,w=1):d.ellipse(pt((x-a,y-b,x+a,y+b)),fill=c,outline=s,width=round(S*w))
def star(x,y,a,c):poly([(x+a*m.cos(i*m.pi/4)*(1 if i%2==0 else .24),y+a*m.sin(i*m.pi/4)*(1 if i%2==0 else .24))for i in range(8)],c)
def paste(src,x,y,angle=0,scale=1):
 if scale!=1:src=src.resize((max(1,round(src.width*scale)),max(1,round(src.height*scale))),Image.Resampling.LANCZOS)
 if angle:src=src.rotate(angle,Image.Resampling.BICUBIC,expand=True)
 im.alpha_composite(src,(round(x*S-src.width/2),round(y*S-src.height/2)))
def bolt(x,y,s,c):poly([(x+a*s,y+b*s)for a,b in [(-3,-13),(8,-13),(2,-3),(10,-3),(-6,15),(-2,3),(-10,3)]],c)
def halo(x,y,r,c):
 q=Image.new('RGBA',im.size);ctx=ImageDraw.Draw(q);ctx.ellipse(pt((x-r,y-r,x+r,y+r)),fill=c);im.alpha_composite(q.filter(ImageFilter.GaussianBlur(r*.57*S)))
def gem(x,y,r,colors):
 a,b,c=colors;poly([(x-r,y-r*.58),(x,y-r),(x+r,y-r*.58),(x,y)],a);poly([(x-r,y-r*.58),(x,y),(x,y+r),(x-r,y+r*.49)],b);poly([(x+r,y-r*.58),(x,y),(x,y+r),(x+r,y+r*.49)],c)
# Racing service bot, layered helmet, insulated cuffs and articulated rear thrusters.
reset(235,206)
for x,y in [(45,125),(62,169)]:
 box((x-30,y-15,x+30,y+18),ink,14);box((x-26,y-12,x+25,y+13),'#367bfd',12);box((x-24,y-11,x-13,y+13),cyan,5);box((x-10,y-10,x+27,y+14),'#233f98',9);line([(x-3,y-6),(x+17,y-6)],'#78bfff',3)
box((61,91,155,186),ink,29);box((66,93,151,180),'#387aff',27);box((71,100,145,176),'#c9ddff',24);box((76,96,155,156),milk,22);box((98,126,142,172),'#102254',15);bolt(119,149,1,cyan)
for x,y in [(44,146),(162,154)]:
 box((x-25,y-25,x+26,y+25),ink,17);box((x-20,y-22,x+22,y+20),'#658ff4',14);box((x-19,y-21,x+16,y+12),milk,14);box((x-15,y-16,x+12,y+6),'#3f73ed',10);line([(x-8,y-11),(x+5,y-11)],cyan,3)
line([(107,40),(92,11)],ink,9);line([(107,40),(92,11)],'#b1ddff',3);el(92,12,11,11,ink);el(92,12,8,8,cyan);el(90,9,3,3,milk)
box((44,25,209,141),ink,49);box((48,28,205,136),'#538cfc',47);box((52,29,204,130),'#bfd9ff',43);box((55,29,201,115),milk,43)
poly([(77,36),(97,30),(132,30),(119,45),(86,50)],'#a4d8ff');line([(91,39),(104,36)],milk,2)
box((78,44,205,124),'#6382cd',35);box((80,47,204,123),ink,33);box((85,51,199,116),'#133281',30);box((86,55,198,115),'#0a1c46',28)
line([(97,69),(104,63),(117,60),(155,60)],'#2c559d',3)
for x in [122,171]:
 box((x-9,69,x+9,99),'#0d527a',9);box((x-6,69,x+6,96),cyan,6);box((x-4,70,x+4,80),milk,4)
line([(140,98),(145,102),(151,102),(156,98)],cyan,2)
for i in range(3):line([(98+i*5,94),(96+i*5,99)],'#ff86a1',2)
box((29,58,77,116),ink,20);box((33,62,73,112),'#4784ff',16);box((35,63,65,107),'#bdeaff',14);box((37,67,63,105),blue,12);bolt(50,85,.88,milk)
robot=im
reset(148,132)
box((6,37,89,114),ink,18);box((9,42,82,107),'#2755cd',14);box((13,42,46,106),cyan,11);box((19,42,40,110),blue,9)
box((31,20,141,117),ink,23);box((36,25,136,113),'#eb5a16',19);box((38,28,134,102),gold,15)
for i in range(3):
 x=47+i*29;box((x,15,x+34,77),ink,12);box((x+3,19,x+31,72),'#ff8f15',10);box((x+3,19,x+30,58),'#ffd747',10);box((x+7,21,x+24,29),'#fff7bd',4)
box((33,58,102,104),ink,19);box((37,62,98,100),'#ff9016',15);box((38,63,97,92),'#ffd336',15);box((45,66,73,72),'#fffbbc',3);bolt(69,80,.8,ink)
fist=im
reset(146,154)
for x in [39,105]:box((x-18,114,x+19,143),ink,8);box((x-14,119,x+14,138),'#a878ff',5)
for x in [16,130]:box((x-15,84,x+15,115),ink,7);box((x-10,88,x+10,111),'#d578ff',5)
box((12,30,134,130),ink,20);box((16,33,130,126),'#6634bf',16);box((18,34,116,122),'#9656ed',13);box((20,36,111,115),'#b07aff',11)
box((39,14,96,42),ink,9);box((44,19,92,41),'#d7a2ff',6);box((53,25,81,37),ink,5)
box((7,29,138,54),ink,8);box((11,33,134,50),'#7940ee',6);box((12,33,114,48),'#efafff',5);line([(20,36),(94,36)],milk,3)
box((25,58,104,105),'#291347',10)
for p in [[(33,69),(54,78),(52,85),(33,78)],[(75,78),(96,69),(96,78),(77,85)]]:poly(p,'#ff4c8a');line([p[0],p[1]],'#ffa0a4',3)
line([(52,98),(58,92),(64,98),(70,92),(76,98)],milk,3);line([(122,64),(122,100)],'#4922a1',4)
monster=im
reset(174,174)
for r,c in [(79,ink),(75,'#1778b5'),(71,cyan),(66,'#122758'),(60,'#135285'),(57,'#107899')]:el(87,87,r,r,c)
line([(51,87),(77,111),(126,60)],'#05366a',20);line([(51,83),(77,107),(126,56)],milk,15)
medal=im
# The arena falls off to the exact hero panel colour along all edges.
reset(W,H);Y,X=np.mgrid[0:H*S,0:W*S]/S;A=np.zeros((H*S,W*S,3))+[12,22,53]
for x,y,r,c in [(215,154,134,[4,53,130]),(391,173,100,[66,16,112]),(247,268,74,[0,55,70])]:A+=np.exp(-((X-x)**2+(Y-y)**2)/r**2)[:,:,None]*c
im=Image.fromarray(A.astype('uint8')).convert('RGBA');d=ImageDraw.Draw(im);rng=random.Random(42)
for i in range(126):
 x,y=rng.randrange(W),rng.randrange(H);r=rng.choice([.4,.6,1.1]);el(x,y,r,r,rng.choice(['#5582de','#6cc6fd','#4850a1']))
for i in range(-8,10):line([(270+24*i,232),(270+80*i,340)],'#224886',.75)
for y in [236,244,255,272,298,330]:line([(0,y),(540,y)],'#20477b',.8)
for x,y,r in [(166,257,112),(386,262,83)]:
 for k,c,b in [(1,'#4f73cf',1),(.92,'#448bf1',2),(.72,'#173971',7),(.69,'#40c1ec',1)]:el(x,y,r*k,r*.23*k,None,c,b)
 for a in range(0,360,60):d.arc(pt((x-r,y-r*.23,x+r,y+r*.23)),a,a+18,cyan,3*S)
for x,y,r in [(72,120,6),(322,53,7),(454,100,10),(336,239,4),(100,277,5),(414,68,3)]:star(x,y,r,cyan if x<400 else '#f5cbff')
world=im.copy();mask=Image.fromarray((np.minimum.reduce([X/72,(W-X)/46,Y/28,(H-Y)/50,np.ones_like(X)]).clip(0,1)*255).astype('uint8'))
chips=[('#e9baff','#a05fff','#6934be'),('#fff9b2','#ffbf33','#e86829'),('#c6fcff','#4df3ff','#308dff')]
def frame(i):
 global im,d
 im=world.copy();d=ImageDraw.Draw(im)
 charge=min(i/6,1);hit=i-9;late=max(0,hit)/12;end=i==22
 shift=[(0,0),(0,0),(-14,8),(12,-5),(-8,4),(6,-2),(-4,1),(2,0)][min(7,max(0,hit+2))] if 0<=hit<=5 else (0,0)
 x=166-36*charge;y=153+6*charge;ang=-9+charge*18;fx=267-charge*45;fy=198+charge*3
 if i>=7:
  t=[.24,.62,1,1,.96,.82,.67,.5,.33,.19,.10,.04,0,0,0,0][i-7];x=130+135*t;y=159-18*t;ang=9-26*t;fx=222+168*t;fy=201-35*t
 if i>=18 or end:
  t=min(1,(i-17)/4);x+=36*t;y-=6*t;ang-=18*t;fx+=45*t;fy-=3*t
 for k in range(3):
  u=x-57-k*13;v=y+25+k*20;a=54+charge*25
  poly([(u-a,v+19),(u,v-9),(u+15,v+9)],'#2aa4fc');poly([(u-a*.7,v+14),(u,v-6),(u,v+6)],cyan)
 if hit<0:
  paste(monster,413,188+charge*6,6-charge*8)
  for k,(xx,yy,s) in enumerate([(321,122,9),(445,119,12),(471,232,8),(333,235,6),(377,76,6)]):gem(xx,yy+5*m.sin(i*.7+k),s,chips[0])
 if 1<=i<=8:
  for k in range(12):
   a=k*m.pi/6+i*.27;r=112-8*i;line([(fx+r*m.cos(a),fy+r*m.sin(a)),(fx+r*1.18*m.cos(a+.12),fy+r*1.18*m.sin(a+.12))],cyan,1.7)
  halo(fx,fy,38+charge*21,'#00f4ff9c')
 if 7<=i<=13:
  for k in range(19):
   j=k*57%218+46;u=(k*29)%135;line([(u,j+23),(u+110+17*(k%5),j)],['#30deff','#506fff','#ffffff'][k%3],1+k%3)
 if hit>=0 and hit<11:
  halo(388,174,74,'#36d9ffcc');r=60+hit*17
  el(386,173,r,r,None,'#69eeff' if hit<6 else '#3494ec',max(1,9-hit))
  if hit<6:
   for mlt,c in [(1,'#ff982b'),(.85,'#ffec81'),(.59,'#fffdeb')]:
    poly([(387+mlt*(1-hit*.10)*r0*m.cos(a),174+mlt*(1-hit*.10)*r0*m.sin(a))for a,r0 in [(k*m.pi/18,155-(k*47%53) if k%2==0 else 62) for k in range(36)]],c)
 paste(robot,x-12,y-9,ang)
 if i in [7,8,9,10,11]:
  for j,c in [(22,'#1dafff'),(13,cyan),(5,milk)]:line([(x-64,fy+24),(fx,fy)],c,j)
 paste(fist,fx,fy,ang+5,.86+(.29 if 8<=i<=10 else 0))
 if 0<=hit<12:
  rng=random.Random(37)
  for k in range(46):
   a=k*2.399;v=rng.uniform(110,290);t=(hit+1)/12;dist=30+v*(1-(1-t)**2);u=390+dist*m.cos(a);z=176+dist*m.sin(a)-120*t+212*t*t
   if k%3==1:line([(u,z),(u-22*(1-t)*m.cos(a),z-22*(1-t)*m.sin(a))],milk if k%2 else cyan,2)
   else:gem(u,z,rng.uniform(5,17)*(1-t*.83),chips[k%3])
  if hit<3:star(386,163,72-hit*17,milk)
 if hit>=7 or end:
  sc=1 if end else [.36,.82,1.08,1.02,1][min(4,hit-7)]
  paste(medal,390,166,0,sc)
  for k in range(9):
   a=k*2*m.pi/9;star(390+99*m.cos(a),166+92*m.sin(a),[6,9,4][k%3],gold if k%2 else cyan)
 if shift!=(0,0):im=ImageChops.offset(im,*pt(shift))
 im=Image.composite(im,Image.new('RGBA',im.size,navy),mask)
 rgb=im.resize((810,504),Image.Resampling.LANCZOS).convert('RGB')
 # Indexed PNG keeps every frame at native resolution without dither noise.
 rgb.quantize(256,method=Image.Quantize.MEDIANCUT).save(out/f'{i}.png',optimize=True)
for i in range(23):frame(i)

# Short low-frequency thump, pitched snap and decaying granular debris.
import wave
sr=44100;t=np.arange(int(sr*.56))/sr
noise=np.random.default_rng(704).standard_normal(t.size)
x=.65*np.sin(2*np.pi*(49*t+3.9*(1-np.exp(-44*t))))*np.exp(-14*t)
x+=.28*noise*np.exp(-65*t)+.14*np.sin(2*np.pi*(290*t+20*(1-np.exp(-65*t))))*np.exp(-24*t)
for k in range(13):
 dt=np.maximum(t-.044-.014*k,0);x+=.092*np.sin(2*np.pi*(520+191*k)*dt)*np.exp(-65*dt-0.105*k)
x+=.07*np.sin(2*np.pi*1046*t)*np.exp(-12*np.maximum(t-.165,0))*(t>.165)
with wave.open(str(out/'hit.wav'),'wb') as f:
 f.setparams((1,2,sr,0,'NONE','NONE'));f.writeframes((np.tanh(x)*20100).astype('<i2').tobytes())
