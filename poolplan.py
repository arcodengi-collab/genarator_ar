import json,csv,math
from pathlib import Path
base=Path('..')
data={r['Room Name']:r for r in csv.DictReader(open(base/'arch_room_schedule.csv',encoding='utf-8-sig'))}
doc=json.load(open('examples/house.opencalque'))
doc.update(name='Courtyard 21 | Pool House',id='poolhouse21',nodes={},materials={})
doc.pop('info',None)
for k,c in dict(water='#d1e7eb',deck='#eee7db',stone='#edf0ef',oak='#faf4e9',plain='#fcfbf7').items():
 doc['materials'][k]=dict(id=k,name=k.title(),fill=c)
doc['layers']['furniture']['color']='#4b5659'
doc['layers']['notes']['color']='#325863'
N=doc['nodes']
def page(i,name):
 global P,F,edges
 F=i;P='page_'+str(i);edges={}
 N[P]=dict(id=P,name=name,parent=None,type='page',order='a'+str(i))
def add(type,layer,**kw):
 id='n'+str(len(N));N[id]=dict(id=id,parent=P,order='c%03d'%len(N),type=type,layer=layer,**kw)
def room(k,x,y,lx,ly,mat='plain',rot=False):
 key='F%d_'%F+k;r=data[key];w,h=[round(float(r[t])*1000)+100 for t in ('Width (m)','Length (m)')]
 if rot:w,h=h,w
 name={'BEDROOM':'Bedroom 2','BEDROOM.001':'Bedroom 3','MASTER_BATH':'Ensuite','STAIR':'Stair','PUMP':'Pump','HALLWAY':'Hall'}.get(k,k.title())
 add('room','rooms',name=name,x=lx,y=ly,size=135,material=mat)
 for a,b,c,d in [(0,y,x,x+w),(0,y+h,x,x+w),(1,x,y,y+h),(1,x+w,y,y+h)]:
  edges.setdefault((a,b),[]).append((c,d,1100 if k in ['TERRACE','BALCONY','POOL'] else int(float(r['Height (m)'])*1000)))
def walls():
 for (a,b),runs in edges.items():
  pts=sorted(set(i for run in runs for i in run[:2]))
  for c,d in zip(pts,pts[1:]):
   heights=[h for s,e,h in runs if s<=c and e>=d]
   if heights:
    pt=lambda z:dict(x=b,y=z) if a else dict(x=z,y=b)
    add('wall','layer_1',a=pt(c),b=pt(d),thickness=100,height=max(heights))
def obj(k,x,y,r=0,**props):
 add('parametric','layer_1' if k in ['door','window'] else 'furniture',kind=k if '.' in k and not k.startswith(('stair','sofa','washbasin')) else 'arch.'+k,x=x,y=y,rotation=r,props=props)
def door(x,y,w,r=0,t='Single',**p):obj('door',x,y,r,width=w,type=t,**p)
def win(x,y,w,r=0):obj('window',x,y,r,width=w)
def stair():obj('stair.u',150,3440,width=1080,steps=16,gap=140,tread=280,height=3000,turn='Right',goes='Up' if F==1 else 'Down')
def title(x,y,s,t):
 for dy,size,msg in [(0,355,s),(520,180,t)]:add('text','notes',x=x,y=y+dy,text=msg,size=size)
def dim(x,y,X,Y,o):add('dimension','notes',a=dict(x=x,y=y),b=dict(x=X,y=Y),offset=o,size=155,unit='m',decimals=2,showUnit=True)
page(1,'01   Ground floor')
room('STAIR',0,0,1300,3920)
room('FOYER',0,4600,1350,5960)
room('GARAGE',-5600,1600,-2800,2270,'stone')
room('STORAGE',-5200,-1000,-4190,810,'stone')
room('KITCHEN',-3100,-2000,-1390,130,'stone')
room('PANTRY',0,-3600,1280,-1550)
room('DINING',2600,-1000,4750,2120,'oak',True)
room('LIVING',2600,2600,4500,3480,'oak')
room('POWDER',6700,300,7510,1590,'stone')
room('TERRACE',6700,2600,7990,5200,'deck')
room('POOL',9300,-400,11350,3650,'water')
room('PUMP',8300,-2500,9100,-1380,'stone')
walls()
door(1900,7700,1200,180,'Double');door(-5300,7700,5000,0,'Opening only')
door(0,6020,900,270);door(2600,4750,1160,90,'Opening only')
door(260,4600,2050,0,'Opening only');door(2950,2600,3350,0,'Opening only')
door(-1000,1600,900,180);door(-3100,390,820,90);door(0,-1270,960,90,'Opening only')
door(2600,-915,830,90,'Opening only');door(6700,1220,800,270);door(6700,2860,2600,90,'Sliding')
door(9300,3100,3800,90,'Opening only');door(8670,-2500,850)
win(-2750,-2000,1350);win(-5200,-500,1100,90);win(820,-3600,1050);win(3450,-1000,2500);win(8300,1500,650,90);win(3200,7700,2550);win(0,2260,1150,90) if False else None
stair()
for x in [-5200,-2510]:obj('out.car',x,7300,270,length=4400,width=1770)
obj('sideboard',60,6590,270,width=900,depth=330) if False else None
obj('sideboard',2540,6600,90,width=950,depth=350)
for x,top in [(-3050,'Sink'),(-1850,'Hob')]:obj('baseunit',x,-1950,width=1200,depth=600,top=top)
obj('fridge',-650,-1950,width=600)
obj('baseunit',50,-3550,width=2450,depth=600)
obj('furn.shelf',2550,-2820,90,length=1550,depth=350)
obj('furn.shelf',-5150,-950,length=1900,depth=420)
obj('furn.shelf',-5150,1480,270,length=1900,depth=400)
obj('furn.table',3940,250,length=1800,width=900,seats=6)
obj('sideboard',6650,-800,90,width=1000,depth=380)
obj('toilet',7770,2550,180);obj('washbasin',8250,500,90,width=600)
obj('sofa.corner',2800,7550,270,length=1930,returnLength=2120,depth=850)
obj('sideboard',6650,5590,90,width=1700,depth=350)
obj('furn.tv',6650,5820,90,width=1200)
obj('sideboard',4200,6590,270,width=1040,depth=550,height=380,doors=1)
obj('armchair',8050,2780);obj('armchair',8000,7510,180)
obj('out.shrub',8780,7040,diameter=650)
title(-5560,-3540,'01    /    POOL HOUSE','GROUND FLOOR     +0.00 m      /      12 SPACES')
dim(-5600,7700,0,7700,700);dim(0,7700,2600,7700,700);dim(2600,7700,6700,7700,700);dim(6700,7700,9300,7700,700);dim(9300,7700,13400,7700,700);dim(13400,-400,13400,7700,-690)
page(2,'02   Upper floor')
room('STAIR',0,0,1300,3930)
room('HALLWAY',-2500,4600,20,5410,rot=True)
room('BEDROOM',-3600,500,-1750,3310,'oak')
room('BEDROOM.001',-2500,6200,-850,7500,'oak')
room('BATHROOM',1100,6200,2490,7270,'stone',True)
room('MASTER',2600,1100,4730,4930,'oak')
room('CLOSET',2600,-2500,3910,-580)
room('MASTER_BATH',300,-3100,1660,-1670,'stone')
room('BALCONY',6700,2100,7600,4150,'deck')
walls()
door(260,4600,2050,0,'Opening only');door(-975,4600,900,180);door(-2320,6200,900);door(1240,6200,820)
door(2600,5780,900,270);door(2860,1100,920,0,'Opening only');door(2600,-1110,820,90)
door(6700,3500,2130,90,'Sliding')
win(-3600,1500,1900,90);win(-2500,8100,1650,90);win(2400,8300,1050);win(5300,1100,1100);win(3660,6200,1880) if False else win(4160,6200,1950)
win(970,-3100,1070);win(3430,-2500,970);win(-2150,500,1000)
stair()
for x,y,r in [(-2910,550,0),(420,10250,180),(4250,1150,0)]:
 w=1800 if x>0 else 1400
 obj('furn.bed',x,y,r,width=w,length=2000)
 for dx in [-520,w+60]:obj('bedside',x+dx*(1 if r==0 else -1),y,r,width=450,depth=420)
obj('wardrobe',-3470,4550,180,width=1400,depth=600) if False else obj('wardrobe',-2050,4550,180,width=1550,depth=600)
obj('desk',-50,850,90,width=1250,depth=570);obj('officechair',-1300,1805,270)
obj('wardrobe',970,6250,90,width=1460,depth=600)
obj('desk',-2450,9410,270,width=1250,depth=475);obj('officechair',-1380,8455,90)
obj('showertray',3000,6250,width=950,depth=1000);obj('toilet',3550,8250,180);obj('washbasin',2170,8250,180,width=850)
obj('wardrobe',5150,-2450,90,width=3400,depth=600)
obj('wardrobe',2650,-1230,270,width=1180,depth=600)
obj('bathtub',350,-3050, length=1700,width=750);obj('toilet',350,-1860,270);obj('washbasin.double',1750,-50,180,width=1300)
obj('sideboard',5510,6150,180,width=1800,depth=400)
obj('armchair',6550,4560,180)
obj('armchair',7020,2220);obj('out.shrub',7640,5640,diameter=720)
title(-3580,-3020,'02    /    PRIVATE','UPPER FLOOR    +3.00 m    /    9 SPACES')
dim(-2500,10300,1100,10300,610);dim(8600,2100,8600,6200,-610)
json.dump(doc,open(base/'PoolHouse.opencalque','w'),ensure_ascii=True,indent=1)


