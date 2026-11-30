"""Editable PXL construction kit: silhouette families, modular facades and interiors.
Parameters change geometry at native resolution; palette references remain in metadata.
"""
import hashlib, json, subprocess, time
from pathlib import Path
from PIL import Image
from .environment import ROOT, LAB, dump, style_for
from .terrain import NODE, PXL

VEGETATION=['oak','pine','birch','dead_tree','bush','fern','flowers','tall_grass','mushrooms','fallen_branch','stump','vines']
BUILDINGS=['small_house','large_house','blacksmith_workshop','general_store','tavern','barn','watchtower','chapel','castle_gate']
OBJECTS=['rock','boulder','ore','barrel','crate','wagon','lantern','torch','well','fountain','bench','bridge','signpost','fence','gate','statue','gravestone','campfire','tent','chest','table','chair','bed','cabinet','shelf','rug','bookshelf','fireplace','furnace','anvil','counter','pillar','wood_support','mine_cart','sack','pottery','bottle_rack','hay_bale','weapon_rack','bucket','wheel','candle','banner','stairs']
PAL={'k':'#1b1630','s':'#2a2140','d':'#4e352c','w':'#714c33','W':'#97683e','h':'#bf8b51','l':'#d4b588','p':'#b09b7c','P':'#d4c4a0','g':'#314f39','G':'#486847','L':'#739354','H':'#91a963','n':'#444152','N':'#716d7f','I':'#a7a2b1','i':'#5a5668','r':'#663849','R':'#924653','t':'#b06464','b':'#326b79','B':'#7ab5b4','y':'#e8bc63','Y':'#fff0b4','a':'#c79058','c':'#3a6ea5','C':'#274a70','f':'#e2585e'}

KIT=r'''
function oval(c,x,y,w,h,color){c.ellipse(x+w/2,y+h/2,w/2,h/2,color);}

function timber(c,x,y,w,h){c.rect(x,y,w,h,'k');c.rect(x+1,y+1,w-2,h-2,'w');c.vline(x+1,y+1,h-2,'W');}
function stone(c,x,y,w,h){c.rect(x,y,w,h,'n');for(let yy=y;yy<y+h;yy+=8)for(let xx=x-8;xx<x+w;xx+=16){let ox=xx+((yy-y)/8%2)*8;c.rect(Math.max(x,ox+1),yy+1,Math.min(x+w,ox+15)-Math.max(x,ox+1),6,'i');c.hline(Math.max(x,ox+2),yy+1,Math.max(0,Math.min(x+w,ox+14)-Math.max(x,ox+2)),'N');}}
function windowPart(c,x,y){c.rect(x,y,17,24,'k');c.rect(x+2,y+2,13,19,'C');c.rect(x+3,y+3,6,8,'b');c.rect(x+4,y+4,3,5,'B');c.rect(x+9,y+3,4,8,'y');c.vline(x+8,y+1,21,'w');c.hline(x+1,y+12,15,'w');c.rect(x-2,y+23,21,3,'d');c.hline(x-2,y+23,21,'h');}
function doorPart(c,x,y){c.rect(x,y,25,42,'k');c.rect(x+2,y+2,21,39,'w');for(let i=4;i<23;i+=5)c.vline(x+i,y+3,37,'d');c.hline(x+2,y+3,21,'h');c.hline(x+2,y+31,21,'d');c.rect(x+18,y+21,3,3,'y');c.rect(x-3,y+41,31,4,'N');}
function barrel(c,x,y){oval(c,x,y,26,29,'k');c.rect(x+1,y+6,24,19,'w');oval(c,x+2,y+1,22,9,'h');oval(c,x+4,y+3,18,5,'d');for(let i=5;i<24;i+=5)c.vline(x+i,y+10,15,'d');c.rect(x+1,y+9,24,3,'n');c.hline(x+2,y+9,21,'I');c.rect(x+1,y+22,24,3,'n');c.hline(x+2,y+22,21,'N');}
function box(c,x,y,w,h){c.rect(x,y+4,w,h-4,'k');c.rect(x+2,y+6,w-4,h-8,'w');c.poly([x,y+4,x+6,y,x+w,y,x+w,y+4],'h');c.line(x+3,y+7,x+w-4,y+h-4,'h');c.line(x+w-4,y+7,x+3,y+h-4,'d');c.rect(x+2,y+5,w-4,2,'h');}
function rock(c,x,y,w,h){c.poly([x+3,y+h-3,x,y+h/2,x+w/4,y+2,x+w*2/3,y,x+w-1,y+h/3,x+w-2,y+h-2],'k');c.poly([x+3,y+h-5,x+2,y+h/2,x+w/4,y+4,x+w*2/3,y+2,x+w-3,y+h/3,x+w-4,y+h-4],'i');c.poly([x+3,y+h/2,x+w/4,y+4,x+w*2/3,y+2,x+w/2,y+h/2],'N');c.line(x+w/4,y+4,x+w/2,y+7,'I');}
function roof(c,x,y,w,h){c.poly([x,y+h,x+w/2,y,x+w,y+h,x+w-4,y+h+7,x+4,y+h+7],'k');c.poly([x+4,y+h-1,x+w/2,y+3,x+w-4,y+h-1],'R');for(let yy=10;yy<h;yy+=6){let inset=(h-yy)*w/(2*h);c.hline(x+inset+3,y+yy,w-2*inset-6,'r');for(let xx=x+inset+6;xx<x+w-inset-4;xx+=12)c.vline(xx+((yy/6)%2)*4,y+yy,4,'t');}c.line(x+4,y+h-1,x+w/2,y+3,'t');c.rect(x+4,y+h+1,w-8,4,'d');}
function leaves(c,x,y,v){
 c.poly([x+8,y+2,x+19,y,x+28,y+4,x+34,y+13,x+32,y+25,x+23,y+31,x+10,y+30,x+1,y+23,x,y+12],'k');
 c.poly([x+8,y+4,x+18,y+2,x+27,y+6,x+32,y+14,x+30,y+24,x+22,y+29,x+10,y+28,x+3,y+22,x+2,y+12],'g');
 c.poly([x+8,y+4,x+18,y+2,x+27,y+6,x+29,y+13,x+23,y+18,x+19,y+15,x+12,y+21,x+5,y+18,x+2,y+12],'G');
 c.poly([x+8,y+4,x+18,y+2,x+24,y+6,x+18,y+9,x+13,y+8,x+9,y+13,x+5,y+10],'L');
 for(let j=0;j<5;j++){let xx=x+6+(j*7+v)%20,yy=y+7+(j*5)%13;c.hline(xx,yy,3,j%2?'L':'G');c.px(xx+1,yy-1,j%2?'L':'G');}
}
function tree(c,kind,W,H,v){let tx=W/2+(v-1)*3;let base=H-5;
 timber(c,tx-6,H/2,12,H/2-6);c.line(tx,base-5,tx-9,base,'d');c.line(tx+3,base-6,tx+13,base,'d');
 if(kind==='dead_tree'){c.line(tx,H/2,tx-20,H/3,'d',4);c.line(tx,H*.65,tx+23,H*.36,'w',4);c.line(tx-20,H/3,tx-18,H/5,'W',3);c.line(tx+23,H*.36,tx+20,H*.22,'W',3);return;}
 if(kind==='birch'){c.rect(tx-5,H*.3,9,H*.64,'P');for(let y=H*.38;y<H-12;y+=10)c.hline(tx-5,y,5,'n');}
 if(kind==='pine'){for(let j=0;j<4;j++){let yy=5+j*19;let hw=12+j*6;c.poly([tx,yy,tx-hw,yy+39,tx+hw,yy+39],'k');c.poly([tx,yy+3,tx-hw+3,yy+36,tx+hw-3,yy+36],'G');c.poly([tx,yy+3,tx-hw+3,yy+36,tx-2,yy+29],'L');}return;}
 let clusters=kind==='birch'?6:9;for(let j=0;j<clusters;j++){let angle=j*2.399;let xx=tx+Math.cos(angle)*(14+v*2)-17;let yy=H*.32+Math.sin(angle)*(13+v)-16;leaves(c,xx,yy,v+j);}}
function plant(c,kind,W,H,v){let x=W/2,y=H-5;
 if(kind==='fallen_branch'){c.line(4,y-3,W-4,y-11,'d',4);c.line(15,y-6,12,y-17,'W',2);return;}
 if(kind==='stump'){timber(c,x-10,y-17,20,17);oval(c,x-12,y-20,24,8,'h');oval(c,x-6,y-18,12,4,'d');return;}
 if(kind==='vines'){for(let j=0;j<3;j++){c.line(5+j*9+v,0,7+j*9+v,H-4-j*7-v*3,'g',2);for(let k=6+v;k<H-10-j*7-v*3;k+=8)oval(c,3+j*9+v,k,8,4,'G');}return;}
 if(kind==='bush'){for(let j=0;j<5;j++){let xx=3+j*6,yy=8-(j%2)*4;oval(c,xx,yy,17,20,'g');oval(c,xx+1,yy+1,14,13,'G');c.hline(xx+4,yy+2,5,'L');}return;}
 if(kind==='mushrooms'){for(let j=0;j<3;j++){let xx=4+j*11,yy=y-7-(j%2)*7;c.rect(xx+4,yy,3,8,'P');oval(c,xx,yy-4,11,6,'r');c.px(xx+3,yy-3,'P');}return;}
 for(let j=0;j<6+v;j++){let xx=3+(j*11)%(W-8),yy=y-(j%3)*3;let hh=7+(j*7+v*3)%(H-10);c.line(xx,yy,xx-2,yy-hh,'g');c.line(xx-1,yy-2,xx+3,yy-hh+3,'G');if(kind==='flowers'){oval(c,xx-4,yy-hh-2,5,4,j%2?'y':'f');c.px(xx-2,yy-hh,'Y');}else if(kind==='fern'){for(let k=3;k<hh;k+=4)c.line(xx-2,yy-k,xx+5,yy-k-3,'L');}else c.px(xx-2,yy-hh,'L');}}
'''

# Deliberate object families, each has semantic construction rather than random combinations.
DRAW={
'rock':"rock(c,4,10,25,21)", 'boulder':"rock(c,2,4,51,40)",
'ore':"rock(c,3,8,43,31);for(let j=0;j<5;j++){c.poly([9+j*6,14+j%3*3,12+j*6,10+j%3*3,15+j*6,16+j%3*3,11+j*6,20+j%3*3],'b');c.px(12+j*6,13+j%3*3,'B');}",
'barrel':"barrel(c,3,3)",'crate':"box(c,2,2,29,29)",
'wagon':"box(c,6,10,58,28);for(let x of [13,51]){oval(c,x,29,14,14,'k');oval(c,x+2,31,10,10,'W');c.line(x+7,30,x+7,41,'d');}c.line(62,27,78,36,'W',3)",
'lantern':"c.rect(11,2,10,3,'n');c.rect(8,9,16,20,'k');c.rect(10,12,12,13,'y');c.rect(13,14,5,9,'Y');c.line(10,4,8,9,'I');c.line(22,4,24,9,'N');c.rect(8,27,16,3,'N')",
 'torch':"timber(c,13,12,5,28);c.poly([10,15,12,7,15,2,16,9,21,4,23,16,18,22],'f');c.poly([14,17,16,9,19,14,18,19],'y')",
'well':"stone(c,6,39,48,22);oval(c,5,33,50,15,'N');oval(c,11,36,38,9,'k');timber(c,6,13,5,35);timber(c,48,13,5,35);roof(c,0,1,62,25);c.line(28,23,28,43,'h');c.rect(24,40,9,9,'w')",
'fountain':"oval(c,2,30,60,28,'n');oval(c,5,30,54,21,'N');oval(c,10,33,44,14,'b');stone(c,26,9,12,32);oval(c,17,7,30,10,'I');oval(c,21,8,22,5,'B');c.line(27,13,18,34,'B');c.line(37,14,46,34,'B')",
'bench':"timber(c,5,15,4,22);timber(c,45,15,4,22);c.rect(2,9,50,10,'w');c.hline(2,9,50,'h');c.rect(2,24,50,7,'W');c.hline(2,24,50,'h')",
'bridge':"for(let x=0;x<96;x+=8){c.rect(x,9,7,44,'w');c.vline(x+1,9,44,'h');}timber(c,0,6,96,5);timber(c,0,53,96,5)",
'signpost':"timber(c,15,8,5,37);c.poly([2,3,31,3,37,11,31,19,2,19],'d');c.rect(4,5,25,12,'W');c.line(9,10,24,10,'l');c.line(22,7,26,10,'l');c.line(22,13,26,10,'l')",
'fence':"for(let x of [1,27,53])timber(c,x,3,5,31);timber(c,0,10,60,4);timber(c,0,24,60,4)",
'gate':"timber(c,2,3,6,37);timber(c,53,3,6,37);timber(c,8,11,45,5);timber(c,8,29,45,5);c.line(10,29,51,13,'h',3)",
'statue':"stone(c,10,42,28,14);c.poly([17,42,20,18,31,18,36,42],'N');oval(c,21,4,10,13,'N');c.line(21,23,11,30,'I',3);c.line(31,22,39,13,'N',3);c.hline(21,6,5,'I')",
'gravestone':"oval(c,6,4,24,20,'n');c.rect(6,14,24,25,'n');oval(c,8,6,20,17,'N');c.rect(8,14,20,22,'N');c.vline(18,12,17,'i');c.hline(12,18,12,'i')",
'campfire':"for(let j=0;j<7;j++)rock(c,3+j*5,24+(j%2)*3,8,7);c.line(9,26,31,31,'w',4);c.line(11,32,30,24,'h',3)",
 'tent':"c.poly([3,49,32,3,62,49],'k');c.poly([6,47,32,7,58,47],'p');c.poly([32,7,32,47,58,47],'w');c.poly([19,47,32,22,43,47],'k');c.line(2,49,62,49,'h')",
'chest':"box(c,3,12,36,23);oval(c,3,3,36,18,'k');oval(c,5,5,32,14,'w');c.rect(5,13,32,6,'W');c.rect(10,7,3,26,'y');c.rect(29,7,3,26,'y');c.rect(20,18,5,7,'y')",
 'table':"timber(c,5,22,5,22);timber(c,47,22,5,22);c.poly([1,13,10,4,57,4,57,26,1,26],'k');c.rect(3,12,52,11,'W');c.poly([3,12,11,6,55,6,55,12],'h');c.hline(6,17,46,'w');c.hline(6,22,46,'d')",
 'chair':"timber(c,3,3,4,33);timber(c,24,3,4,33);timber(c,7,5,17,10);c.rect(4,24,23,6,'W');c.hline(5,24,21,'h');timber(c,4,28,4,15);timber(c,23,28,4,15)",
'bed':"timber(c,3,3,39,8);timber(c,3,10,4,59);timber(c,38,10,4,59);c.rect(7,12,31,50,'C');c.rect(8,13,29,12,'P');c.rect(8,28,29,29,'c');c.vline(8,29,28,'b');c.rect(3,60,39,7,'W')",
'cabinet':"box(c,3,6,42,52);c.rect(7,12,32,39,'w');c.vline(23,12,39,'d');c.rect(18,29,2,3,'y');c.rect(27,29,2,3,'y')",
'shelf':"timber(c,4,2,4,51);timber(c,42,2,4,51);for(let y of [9,28,47]){c.rect(3,y,45,5,'W');for(let j=0;j<3;j++){c.rect(12+j*9,y-7,5,7,j%2?'r':'b');c.hline(12+j*9,y-7,5,'P');}}",
'rug':"c.rect(2,4,58,35,'r');c.rect(5,7,52,29,'y');c.rect(7,9,48,25,'R');c.poly([31,12,46,21,31,31,16,21],'t');for(let x=3;x<60;x+=4){c.vline(x,1,3,'h');c.vline(x,39,3,'h');}",
'bookshelf':"timber(c,2,3,5,59);timber(c,49,3,5,59);for(let y of [8,28,48]){c.rect(3,y+12,50,5,'W');for(let j=0;j<7;j++){c.rect(8+j*6,y,4,12,['r','b','g','y'][j%4]);c.hline(9+j*6,y+2,2,'P');}}",
'fireplace':"stone(c,2,3,61,53);c.rect(14,24,36,29,'k');c.rect(7,18,52,7,'N');c.line(21,48,42,48,'w',4);c.rect(0,54,65,6,'I')",
'furnace':"stone(c,6,2,48,59);c.rect(12,21,35,31,'k');c.rect(9,53,41,5,'N');c.rect(18,2,25,13,'n');c.hline(7,16,46,'N')",
'anvil':"c.poly([3,11,41,11,49,6,47,19,31,24,28,32,38,35,39,41,10,41,10,36,20,32,17,25,9,23],'k');c.poly([5,12,40,12,46,9,44,17,27,22,13,20],'N');c.hline(6,12,32,'I');c.rect(21,23,7,11,'i');c.rect(12,36,25,3,'N')",
'counter':"box(c,1,9,94,34);c.rect(1,7,94,9,'h');c.hline(2,8,91,'l');for(let x=8;x<90;x+=19)c.vline(x,19,19,'d')",
'pillar':"stone(c,8,8,20,47);c.rect(4,3,28,8,'I');c.rect(3,53,30,8,'N');c.vline(10,12,37,'N')",
'wood_support':"timber(c,3,4,9,72);timber(c,65,4,9,72);timber(c,1,3,76,10);c.line(12,35,34,13,'W',5);c.line(65,35,43,13,'W',5)",
'mine_cart':"c.poly([3,13,46,13,40,37,10,37],'k');c.poly([6,15,43,15,38,33,12,33],'i');c.hline(4,13,42,'I');for(let x of [10,32]){oval(c,x,32,10,11,'k');oval(c,x+2,34,6,7,'N');}rock(c,11,3,22,13)",
'sack':"oval(c,4,9,26,29,'d');oval(c,5,9,23,26,'p');c.poly([10,12,9,3,24,3,21,13],'h');c.hline(10,10,12,'w');c.line(9,24,12,17,'l')",
'pottery':"oval(c,3,11,27,25,'d');oval(c,4,10,24,22,'R');c.rect(10,4,12,9,'t');oval(c,8,2,16,6,'d');oval(c,10,3,12,3,'k');c.vline(8,15,10,'t')",
'bottle_rack':"timber(c,2,3,4,35);timber(c,40,3,4,35);for(let j=0;j<4;j++){c.rect(8+j*8,13,6,17,'g');c.rect(10+j*8,8,2,8,'G');c.vline(9+j*8,16,9,'L');}timber(c,2,29,42,5)",
'hay_bale':"c.rect(2,6,42,29,'w');c.rect(3,6,39,25,'y');for(let y=9;y<29;y+=4)c.hline(4,y,36,'h');c.rect(12,6,3,27,'d');c.rect(31,6,3,27,'d')",
'weapon_rack':"timber(c,3,10,4,40);timber(c,44,10,4,40);timber(c,3,15,45,5);for(let j=0;j<3;j++){c.rect(11+j*12,6,3,28,'I');c.rect(8+j*12,33,9,3,'y');c.rect(11+j*12,36,3,10,'w');}",
'bucket':"oval(c,4,9,23,9,'k');c.poly([4,13,27,13,24,33,8,33],'w');oval(c,5,9,21,6,'h');oval(c,8,10,15,4,'k');c.line(6,13,8,2,'N');c.line(8,2,23,2,'N');c.line(23,2,26,13,'N')",
'wheel':"oval(c,3,3,30,30,'k');oval(c,5,5,26,26,'W');oval(c,8,8,20,20,'k');c.line(18,7,18,29,'h',3);c.line(7,18,29,18,'h',3);c.line(10,10,26,26,'w',2);oval(c,15,15,6,6,'N')",
'candle':"oval(c,5,27,24,7,'n');c.rect(14,9,7,21,'P');c.vline(14,10,18,'l');c.poly([15,9,16,2,18,0,21,7,19,11],'y');c.px(18,5,'Y')",
'banner':"timber(c,5,2,4,57);c.rect(9,5,25,34,'r');c.poly([9,39,21,32,34,39,34,6,9,6],'R');c.poly([21,12,28,21,21,28,14,21],'y')",
'stairs':"for(let y=0;y<5;y++){c.rect(2,8+y*8,52,10,'n');c.rect(3,8+y*8,50,6,'N');c.hline(3,8+y*8,50,'I');}"
}

SIZES={'wagon':(80,48),'well':(64,68),'fountain':(64,64),'bridge':(96,64),'counter':(96,48),'wood_support':(80,80),'bed':(48,72),'bookshelf':(58,66),'fireplace':(68,64),'furnace':(64,66),'boulder':(56,48),'tent':(66,56),'table':(60,48),'bench':(56,42),'fence':(64,40),'gate':(64,48),'statue':(48,60),'pillar':(40,64),'banner':(40,64),'stairs':(58,56)}

def build_assets(seed=410,force=False,custom=None):
    definitions=ROOT/'Building Library';definitions.mkdir(parents=True,exist_ok=True)
    for name,config in (custom or {}).items():
        dump(definitions/f'{name}.definition.json',config)
    custom={p.name.removesuffix('.definition.json'):json.loads(p.read_text()) for p in definitions.glob('*.definition.json')}
    out=ROOT/'Editable Sources/world_kit';out.mkdir(parents=True,exist_ok=True)
    records={}; lines=['pal('+json.dumps(PAL)+')',KIT]
    def add(name,w,h,body,kind,params,collision=True):
        lines.append(f'sprite({json.dumps(name)},{{w:{w},h:{h}}},(c)=>{{{body}}})')
        anchor=[w//2,h-4]
        footprint=[-max(4,w//3),-max(5,min(24,h//5)),max(8,w*2//3),max(5,min(24,h//5))] if collision else []
        records[name]={'schema':'pallab/environment-asset@1','id':name,'kind':kind,'dimensions':[w,h],'anchor':anchor,'collision':footprint,'layer':'ground_decorations' if name=='rug' else 'depth','palette':'fantasy-gba-environment','source':'world_kit.px.js','parameters':params,'license':'CC0-1.0 (original generated artwork)','engine':'PXL'}
    for kind in VEGETATION:
        tree=kind in ['oak','pine','birch','dead_tree']
        for v in range(3):
            w,h=(80+v*6,108+v*8) if tree else (44+v*2,36+v*3)
            if kind=='vines':w,h=36,72
            body=f"{'tree' if tree else 'plant'}(c,'{kind}',{w},{h},{v});"
            add(f'{kind}_{v}',w,h,body,'vegetation',{'template':kind,'growth':v,'seed':seed},tree or kind=='stump')
    for name in OBJECTS:
        w,h=SIZES.get(name,(52,60) if name in ['cabinet','shelf'] else (48,48))
        if name in ['barrel','crate','lantern','torch','chair','sack','pottery','bucket','wheel','candle','mushrooms']:w,h=36,48
        add(name,w,h,DRAW[name], 'object',{'template':name,'seed':seed},name not in ['rug','bridge','torch','candle','banner'])
    building_jobs=[(name,name,{}) for name in BUILDINGS]
    for name,config in custom.items():
        if config.get('kind')=='building':building_jobs.append((name,config['template'],config))
    for asset_id,kind,config in building_jobs:
        w,h=(144,168) if kind in ['small_house','blacksmith_workshop','general_store'] else (208,200)
        if kind=='watchtower':w,h=104,224
        if kind=='chapel':w,h=176,232
        if kind=='castle_gate':w,h=256,200
        w=int(config.get('width',w));h=int(config.get('height',h))
        if not 104<=w<=320 or not 140<=h<=320:raise ValueError('building dimensions outside supported bounds')
        roof_h=70 if w>150 else 54; wall_top=h-83; left=12;right=w-12
        if kind in ['watchtower','chapel']: wall_top=h-152
        wall_height=h-31-wall_top
        body=f"stone(c,{left},{h-31},{w-24},24);c.rect({left},{wall_top},{w-24},{wall_height},'p');c.rect({left+2},{wall_top+2},{w-28},{wall_height-3},'P');"
        for x in [left,right-5,w//2-2]:body+=f'timber(c,{x},{wall_top},5,{wall_height});'
        body+=f'timber(c,{left},{h-35},{w-24},5);doorPart(c,{w//2-12},{h-48});'
        for x in range(24,w-36,48):
            if abs(x-w//2)<28:continue
            body+=f'windowPart(c,{x},{wall_top+12});'
        body+=f'roof(c,3,{wall_top-roof_h},{w-6},{roof_h});'
        if kind not in ['barn','castle_gate','watchtower']:
            body+=f'stone(c,{w-40},{wall_top-roof_h+9},13,32);c.rect({w-42},{wall_top-roof_h+6},17,5,"n");'
        if kind in ['tavern','general_store','blacksmith_workshop']:
            body+=f'timber(c,{w-14},{h-83},4,37);c.rect({w-34},{h-73},37,20,"d");c.rect({w-32},{h-71},33,16,"W");'
            if kind=='blacksmith_workshop':body+=f"c.poly([{w-28},{h-66},{w-10},{h-66},{w-15},{h-60},{w-25},{h-60}],'I');"
            else:body+=f"oval(c,{w-24},{h-68},12,11,'y');"
        if kind=='chapel':body+=f'timber(c,{w//2-2},3,5,30);timber(c,{w//2-12},10,25,5);'
        if kind=='castle_gate':
            body=f"stone(c,10,12,65,174);stone(c,{w-75},12,65,174);stone(c,75,65,{w-150},43);"
            for x in [10,w-75]:
                for dx in [0,24,48]: body+=f'stone(c,{x+dx},3,17,18);'
                body+=f"windowPart(c,{x+25},46);windowPart(c,{x+25},104);"
            body+=f"timber(c,76,102,{w-152},5);"
        if kind=='barn':
            body+=f"doorPart(c,{w//2-26},{h-48});doorPart(c,{w//2},{h-48});"
        add(asset_id,w,h,body,'building',{'template':kind,'width':w,'height':h,'roof':'gable','seed':seed})
        records[asset_id]['entrance']=[w//2,h-3]
        records[asset_id]['collision']=[-w//2+14,-42,w-28,32]
    source='\n'.join(lines)
    digest=hashlib.sha256(source.encode()).hexdigest(); marker=out/'index.json'
    if not force and marker.exists() and json.loads(marker.read_text()).get('sha256')==digest:return json.loads(marker.read_text())
    src=out/'world_kit.px.js';src.write_text(source)
    t=time.perf_counter();r=subprocess.run([NODE,str(PXL),'build',str(src),'--out',str(out),'--scale','2'],capture_output=True,text=True)
    (out/'pxl.log').write_text(r.stdout+r.stderr)
    if r.returncode: raise RuntimeError('PXL world kit: '+r.stderr[-1500:])
    for name,record in records.items():
        target=ROOT/({'vegetation':'Vegetation Library','building':'Building Library','object':'Environmental Objects'}[record['kind']]);target.mkdir(exist_ok=True)
        import shutil
        shutil.copy2(out/'sprites'/f'{name}.png',target/f'{name}.png')
        record['source']=str(src);dump(target/f'{name}.json',record)
    result={'schema':'pallab/asset-index@1','sha256':digest,'seconds':time.perf_counter()-t,'assets':records}
    dump(marker,result)
    return result

if __name__=='__main__':
    r=build_assets(); print(len(r['assets']),r['seconds'])
