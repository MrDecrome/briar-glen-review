"""Transparent Pixelbolt environmental recipes, cached by editable source content."""
import hashlib,json,math,random,subprocess,time
from pathlib import Path
from .environment import LAB,ROOT,dump,load
from .terrain import NODE
PB=LAB/'repos/Pixelbolt/bin/pixelbolt.js'
NAMES=['river_water','pond_ripples','waterfall','campfire_flame','torch_flame','fireplace_flame','chimney_smoke','furnace_flame','fog','rain','snowfall','floating_leaves','dust','fireflies','magic_particles']

def recipe(name,seed=410):
    w,h=(96,64) if name in ['rain','snowfall','fog','floating_leaves'] else (32,32)
    palette={'a':'#7ab5b499','b':'#b7d8c499','c':'#d7e8d7aa','l':'#739354','L':'#bf8b51','s':'#c4c1ce35','y':'#e8bc63','Y':'#fff0b455'}
    rng=random.Random(seed);points=[(rng.randrange(w),rng.randrange(h),rng.randrange(8)) for _ in range(14)]
    frames=[]
    for f in range(8):
        ops=[]
        if name=='river_water':
            for j in range(7):
                x=(j*11)%w;y=(j*7+f*2)%h
                ops.append({'op':'line','x':x,'y':y,'x2':min(w-1,x+5),'y2':y,'color':'a'})
        elif name=='pond_ripples':
            for j in range(2):
                radius=3+(f+j*4)%8
                ops.append({'op':'ellipse','x':16-radius,'y':18-radius//2,'w':radius*2,'h':radius,'color':'a','filled':False})
        elif name=='fog':
            for j in range(3):ops.append({'op':'ellipse','x':-25+(f*3+j*31)%90,'y':j*16,'w':67,'h':13,'color':'s'})
        else:
            for x,y,phase in points:
                if name in ['rain','snowfall']:
                    yy=(y+f*(4 if name=='rain' else 1))%h
                    ops.append({'op':'line' if name=='rain' else 'pixel','x':x,'y':yy,'color':'a' if name=='rain' else 'c',**({'x2':x-1,'y2':yy+4} if name=='rain' else {})})
                elif name=='floating_leaves':
                    xx=(x+f*2)%w;yy=(y+int(math.sin((f+phase)*math.pi/4)*2))%h
                    ops.append({'op':'polygon','points':[[xx,yy],[xx+3,yy-1],[xx+2,yy+2],[xx,yy+3]],'color':'l' if phase%2 else 'L'})
                elif name=='dust':
                    if (phase+f)%8<4:ops.append({'op':'pixel','x':x,'y':(y-f)%h,'color':'s'})
                else:
                    if (phase+f)%8<5:
                        xx=x+int(math.sin((f+phase)*math.pi/4)*2);yy=y+int(math.cos((f+phase)*math.pi/4)*2)
                        ops.append({'op':'pixel','x':xx,'y':yy,'color':'y'})
                        if name=='magic_particles':ops.append({'op':'line','x':xx-1,'y':yy,'x2':xx+1,'y2':yy,'color':'a'})
        frames.append({'name':f'f{f}','duration':160,'ops':ops})
    return {'version':1,'name':name,'width':w,'height':h,'palette':palette,'frames':frames,'animations':{name:{'frames':[f'f{f}' for f in range(8)],'loop':True}}}

def build_effects(force=False):
    results={}
    for name in NAMES:
        out=ROOT/'Animated Effects'/name;out.mkdir(parents=True,exist_ok=True)
        fluid=None
        if name in ['campfire_flame','torch_flame','fireplace_flame','furnace_flame','chimney_smoke','waterfall']:
            srcname='chimney-smoke' if name=='chimney_smoke' else 'waterfall' if name=='waterfall' else 'campfire'
            fluid=load(LAB/f'repos/Pixelbolt/examples/{srcname}.fluid.json');fluid['name']=name
            fluid.pop('symbols',None)
            for block in fluid['effects'].values():
                block['obstacles']=[]
                if name=='torch_flame':
                    for emitter in block.get('emitters',[]):emitter['radius']=3;emitter['rate']=1;emitter['density']=.9;emitter['temperature']=1.3
            source=fluid
        else:source=recipe(name)
        sha=hashlib.sha256(json.dumps(source,sort_keys=True).encode()).hexdigest();marker=out/'metadata.json'
        if not force and marker.exists() and load(marker).get('sha256')==sha and load(marker).get('anchor')==([32,57] if name=='chimney_smoke' else [source['width']//2,source['height']-4]):results[name]=load(marker);continue
        t=time.perf_counter();sourcepath=dump(out/('source.fluid.json' if fluid else 'recipe.json'),source)
        recipepath=out/'recipe.json';logs=[]
        commands=[]
        if fluid:commands.append([NODE,str(PB),'compile',str(sourcepath),'--out',str(recipepath),'--frames','8','--force'])
        commands.append([NODE,str(PB),'render',str(recipepath),'--out',str(out/'out'),'--gif','--look','--force'])
        for cmd in commands:
            r=subprocess.run(cmd,capture_output=True,text=True);logs.append(r.stdout+r.stderr)
            if r.returncode:raise RuntimeError(name+': '+r.stderr[-1000:])
        (out/'build.log').write_text('\n'.join(logs))
        doc=load(recipepath);frames=doc['frames'];durations=[f.get('duration',100) for f in frames]
        result={'id':name,'engine':'Pixelbolt','source':str(sourcepath),'sha256':sha,'dimensions':[doc['width'],doc['height']],'frames':len(frames),'durations_ms':durations,'loop':True,'anchor':([32,57] if name=='chimney_smoke' else [doc['width']//2,doc['height']-4]),'layer':'effects','transparent':True,'license':'MIT-derived recipe; original generated output CC0-1.0','seconds':time.perf_counter()-t}
        dump(marker,result);results[name]=result
    dump(ROOT/'Animated Effects/index.json',results);return results
if __name__=='__main__':
    for k,v in build_effects().items():print(k,v['frames'],round(v['seconds'],3))
