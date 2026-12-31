from cast import *
def plaster(n,c,sc=.6,dark=.8,rough=.95):
    """a wall colour with soft stains"""
    m=mat(n,c,rough);nt=m.node_tree;b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');g=nt.nodes.new('ShaderNodeNewGeometry');t=nt.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=4
    r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.62;k=lin(c);r.color_ramp.elements[0].color=(*(x*dark for x in k),1);r.color_ramp.elements[1].color=(*k,1)
    nt.links.new(g.outputs['Position'],t.inputs['Vector']);nt.links.new(t.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color']);return m
def bricks(n,c1,c2,mortar,scale=1,w=.9,h=.4,rough=.8,axis='xy'):
    m=mat(n,c1,rough);nt=m.node_tree;b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');g=nt.nodes.new('ShaderNodeNewGeometry');s=nt.nodes.new('ShaderNodeSeparateXYZ');j=nt.nodes.new('ShaderNodeCombineXYZ');t=nt.nodes.new('ShaderNodeTexBrick')
    t.inputs['Color1'].default_value=(*lin(c1),1);t.inputs['Color2'].default_value=(*lin(c2),1);t.inputs['Mortar'].default_value=(*lin(mortar),1);t.inputs['Scale'].default_value=scale;t.inputs['Brick Width'].default_value=w;t.inputs['Row Height'].default_value=h;t.inputs['Mortar Size'].default_value=.02
    nt.links.new(g.outputs['Position'],s.inputs[0])
    for i,a in enumerate(axis):nt.links.new(s.outputs['XYZ'.index(a.upper())],j.inputs[i])
    nt.links.new(j.outputs[0],t.inputs['Vector']);nt.links.new(t.outputs[0],b.inputs['Base Color']);return m
EAR=[None]
def ear_mesh():
    """a sculpted ear: rim, inner fold, lobe. Faces -y, 2.2 tall, centre at the ear hole"""
    if EAR[0]:return EAR[0]
    import bmesh
    sc=bpy.context.scene;tmp=[]
    def tube(pts,r):
        c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=4;c.use_fill_caps=True;s=c.splines.new('NURBS');s.points.add(len(pts)-1);s.use_endpoint_u=True;s.order_u=4;s.resolution_u=6
        for p,(x,y,z,k) in zip(s.points,pts):p.co=(x,y,z,1);p.radius=k*r
        o=bpy.data.objects.new('t',c);sc.collection.objects.link(o);tmp.append(o)
    tube([(-.12,-.02,.02,.8),(-.36,-.14,.16,.9),(-.5,-.2,.5,1),(-.36,-.26,.98,1.05),(.12,-.3,1.2,1.1),(.62,-.3,.92,1.1),(.7,-.28,.38,1.05),(.55,-.26,-.14,.95),(.36,-.22,-.56,.9),(.12,-.2,-.86,1.1),(-.14,-.18,-.98,1.25)],.14)
    tube([(-.2,-.1,.72,.7),(.12,-.16,.66,.9),(.36,-.2,.36,1),(.32,-.22,-.02,1),(.16,-.22,-.34,1),(-.08,-.22,-.5,1.05),(-.24,-.2,-.44,.9)],.13)
    tube([(.1,-.12,.98,.7),(.2,-.14,.7,.8),(.34,-.16,.42,.8)],.1)
    def bl(r,l,s):
        me=bpy.data.meshes.new('t');bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r);bm.to_mesh(me);bm.free();o=bpy.data.objects.new('t',me);o.location=l;o.scale=s;sc.collection.objects.link(o);tmp.append(o)
    bl(.62,(.06,.02,.42),(1,.2,1.25));bl(.5,(.1,.02,-.3),(.85,.24,1.1));bl(.3,(-.1,-.14,-.86),(1,.55,1));bl(.17,(-.38,-.2,-.16),(.8,.8,1.3));bl(.42,(.05,.22,.1),(1.1,.8,1.7))
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();bm=bmesh.new()
    for o in tmp:
        e=o.evaluated_get(dg);me=e.to_mesh();me.transform(o.matrix_world);bm.from_mesh(me);e.to_mesh_clear()
    me=bpy.data.meshes.new('EarRaw');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('EarRaw',me);sc.collection.objects.link(o)
    q=o.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=.05;q.use_smooth_shade=True;z=o.modifiers.new('s','SMOOTH');z.iterations=5;z.factor=.5
    bpy.context.view_layer.update();out=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));out.name='Ear'
    for x in tmp+[o]:bpy.data.objects.remove(x)
    for p in out.polygons:p.use_smooth=True
    m=mat('earplaster','#b3b1ab',.9);nt=m.node_tree;b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexCoord');s=nt.nodes.new('ShaderNodeSeparateXYZ');r=nt.nodes.new('ShaderNodeValToRGB')
    mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.42;mr.inputs[2].default_value=.0;nt.links.new(t.outputs['Object'],s.inputs[0]);nt.links.new(s.outputs[1],mr.inputs[0]);nt.links.new(mr.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color'])
    r.color_ramp.elements[0].color=(*lin('#c3c1ba'),1);r.color_ramp.elements[1].color=(*lin('#66666a'),1);r.color_ramp.elements[0].position=.15
    out.materials.clear();out.materials.append(m);EAR[0]=out;print('ear faces',len(out.polygons));return out
class Ear:
    """on a wall: pos = where the neck meets the plaster, normal = way the wall faces"""
    def __init__(s,pos,normal,size=1,flip=False,lift=.62):
        a=math.atan2(normal[1],normal[0])+math.pi/2;s.base=empty('Ear',None,pos);s.base.rotation_euler=(0,0,a);s.base.scale=(size,)*3
        cyl('ear_neck',.62,.5,(0,-.12,0),M('earneck','#a3a29d',rough=.95),s.base,(math.pi/2,0,0),r2=.4);ring('ear_plate',.6,.1,(0,-.03,0),M('earneck','#a3a29d'),s.base,(math.pi/2,0,0))
        s.t=empty('EarTurn',s.base,(0,-lift,0));s.o=bpy.data.objects.new('EarMesh',ear_mesh());link(s.o,s.t);s.o.scale=(-1 if flip else 1,1,1);s.lift=lift;s.a=a;s.last=None
        cyl('ear_arm',.26,.7,(0,.32,0),M('earneck','#a3a29d',rough=.95),s.t,(math.pi/2,0,0));s.t.rotation_mode='XYZ'
    def toward(s,p):
        d=Vector(p)-s.base.location;a=math.degrees(math.atan2(d.y,d.x)+math.pi/2-s.a);a=(a+180)%360-180;return max(-62,min(62,a))
    def key(s,f,yaw=0,lean=0,tilt=0,flare=1):
        key(s.t,f,loc=(0,-s.lift-lean,0),rot=(math.radians(tilt),0,math.radians(yaw)));s.t.scale=(flare,)*3;s.t.keyframe_insert('scale',frame=f)
def snow(n='snow'):return M(n,'#eef3f8',rough=.9)
def flakes(x0,x1,y0,y1,h,n,fall,end,seed=1,z=0,r=.045):
    """one light mesh of flakes that sinks through the whole film"""
    import random;R_=random.Random(seed);v=[];q=[]
    for _ in range(n):
        x,y,zz=R_.uniform(x0,x1),R_.uniform(y0,y1),R_.uniform(0,h);k=r*R_.uniform(.6,1.3);i=len(v);v+=[(x+k,y,zz),(x-k,y+k,zz),(x-k,y-k,zz),(x,y,zz+k*1.5),(x,y,zz-k*1.5)];q+=[(i,i+1,i+3),(i+1,i+2,i+3),(i+2,i,i+3),(i+1,i,i+4),(i+2,i+1,i+4),(i,i+2,i+4)]
    me=bpy.data.meshes.new('Flakes');me.from_pydata(v,[],q);m=M('flake','#ffffff',emit=.35);me.materials.append(m);o=link(bpy.data.objects.new('Flakes',me));o.visible_shadow=False
    key(o,1,loc=(0,0,z));key(o,end,loc=(1.5,-1,z-fall*end/FPS));return o
def drift(n,x0,x1,y0,y1,hi,axis,m,seed=0,st=.6):
    """snow piled against a wall: high on one side, gone on the other"""
    def h(x,y):
        k=(x-x0)/(x1-x0) if axis=='x+' else (x1-x)/(x1-x0) if axis=='x-' else (y-y0)/(y1-y0);k=max(0,min(1,k));w=math.sin(x*.9+y*.6+seed)*.18+math.sin(y*1.7+seed*2)*.12;return max(-.05,hi*(k**2.2)*(1+w*1.4)+w*.12-.06)
    return grid(n,x0,x1,y0,y1,st,h,m)
def window(loc,rotz,m,frame,w=2,h=2.8,parent=None):
    e=empty('Win',parent,loc);e.rotation_euler=(0,0,rotz);box('w',(w,.12,h),(0,0,0),m,e)
    for a,b,c,d in((w+.4,.3,0,h/2+.1),(w+.4,.3,0,-h/2-.1)):box('wf',(a,.45,b),(c,-.05,d),frame,e)
    for x in(-w/2-.1,w/2+.1,0):box('wf',(.2 if x else .1,.36,h),(x,-.05,0),frame,e)
    box('wsnow',(w+.3,.5,.16),(0,-.1,-h/2+.12),snow(),e,bevel=.05);return e
def door(loc,rotz,m,frame):
    e=empty('Door',None,loc);e.rotation_euler=(0,0,rotz);box('d',(2.8,.2,6),(0,0,3),m,e);box('df',(3.6,.5,.4),(0,-.05,6.2),frame,e,bevel=.04)
    for x in(-1.6,1.6):box('df',(.4,.45,6.2),(x,-.05,3.1),frame,e,bevel=.04)
    ball('knob',.13,(.95,-.2,3),M('gold','#d9a93a',rough=.35,metal=.6),e);box('step',(3.8,1.2,.35),(0,-.5,.17),frame,e,bevel=.05);box('dsnow',(3.5,.5,.18),(0,-.06,6.45),snow(),e,bevel=.06);return e
def lamp(loc,m,glow):
    e=empty('LampPost',None,loc);cyl('lp',.16,9,(0,0,4.5),m,e,r2=.11);cyl('lb',.4,.6,(0,0,.3),m,e,r2=.25);box('lh',(.9,.9,1.1),(0,0,9.4),glow,e,taper=1.25);box('lt',(1.4,1.4,.25),(0,0,10.05),m,e,taper=.4);box('ls',(1.2,1.2,.16),(0,0,10.22),snow(),e,taper=.5);return e
def puff(n,m,loc,r):return ball(n,r,loc,m,sub=2)
def whistle_note(name,m,parent=None,s=1):
    e=empty(name,parent);ball(name+'h',.2*s,(0,0,0),m,e,(1.25,.6,.9));box(name+'s',(.06*s,.08*s,.85*s),(.22*s,0,.42*s),m,e);box(name+'f',(.3*s,.08*s,.12*s),(.36*s,0,.78*s),m,e,(0,.5,0));return e
class Film:
    """clock, stage, camera and one warm key light shared by the shots of one file"""
    def __init__(s,shots):
        s.C=Clock();s.S=Stage(s.C);s.K=Cam(s.C);s.shots=shots;s.W=json.load(open(P+'/audio/words.json'))['words']
        s.kl=light('AREA','Key',(0,0,0),'#ffd2a0',1,shape='DISK',size=3,use_shadow=False)
    def w(s,n,line,word,k=0):
        """seconds after the cut of shot n at which a word of a line (1..42) is spoken"""
        return [x['start'] for x in s.W if x['line']==line-1 and re.sub(r"[^a-z']",'',x['word'].lower())==word][k]-(s.C.f0(n)-1)/FPS
    def key(s,n,pos,to,en,col='#ffd2a0'):
        f=s.C.f0(n);s.kl.location=pos;aim(s.kl,to);s.kl.keyframe_insert('location',frame=f);s.kl.keyframe_insert('rotation_euler',frame=f);s.kl.data.energy=en;s.kl.data.keyframe_insert('energy',frame=f);s.kl.data.color=lin(col);s.kl.data.keyframe_insert('color',frame=f)
    def save(s,fn):
        sc=bpy.context.scene;faces_apply();s.S.finish(s.shots);hold_at_cuts([s.C.f0(n) for n in s.C.shots]);sc.frame_start=s.C.f0(min(s.shots));sc.frame_end=s.C.f1(max(s.shots))
        bpy.ops.wm.save_as_mainfile(filepath=P+'/build/'+fn);print('SAVED',fn,len(bpy.data.objects),'objects')
def baby(name):
    r=person('mia',name,1.95);face(r,0,'happy');return r
def soft(n,c,a=.42,emit=.25):
    """smoke and steam: solid in the middle, gone at the edge"""
    m=mat(n,c,1,emit,.3);nt=m.node_tree;b_=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');lw=nt.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;mr=nt.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP'
    mr.inputs[1].default_value=.75;mr.inputs[2].default_value=.0;mr.inputs[3].default_value=0;mr.inputs[4].default_value=a;nt.links.new(lw.outputs[1],mr.inputs[0]);nt.links.new(mr.outputs[0],b_.inputs['Alpha']);return m

def earsnap(C,n,es,target,t0,amp=.3,rest=None):
    """these ears snap round to a point in shot n, one after the other"""
    for j,e in enumerate(es):
        d=(j*2%5)/FPS;y1=e.toward(target);r0=(12,-18,8,-10,16)[j%5] if rest is None else rest
        for f,t in C.fr(n):k=ease(t,t0+d-.14,t0+d);e.key(f,mix(r0,y1,k)-math.copysign(9,y1-r0)*ease(t,t0+d-.32,t0+d-.16)*(1-k)+settle(t,t0+d,7,3.4,7),amp*k,settle(t,t0+d,5,4,7),1+.07*k)
def bits(S,C,n,t0,at,m,cnt,size,speed,up,floor,g=22,seed=1,box_=True,spread=1.0):
    """debris: cnt little pieces thrown from a point at t0"""
    import random;R_=random.Random(seed+n)
    for i in range(cnt):
        r=R_.uniform(*size);o=box('bitdust',(r*2,r*1.6,r),(0,0,-600),m) if box_ else ball('bitdust',r,(0,0,-600),m,sub=1);S.see(o,n);a=R_.uniform(0,6.283);v=R_.uniform(*speed);u0=R_.uniform(*up);s0=R_.uniform(.1,spread)
        for f,t in C.fr(n):
            u=t-t0;z=at[2]+u0*u-g/2*u*u
            key(o,f,loc=(0,0,-600) if u<0 else (at[0]+math.cos(a)*(s0+v*min(u,.7)),at[1]+math.sin(a)*(s0+v*min(u,.7)),max(floor+r*.5,z)),rot=(u*8,u*6+i,i) if z>floor+r else (0,0,i))
def puffs(S,C,n,t0,at,m,cnt,R0,v,size,rise=1.0,seed=2):
    """soft dust or steam rolling outwards from t0"""
    import random;R_=random.Random(seed+n)
    for i in range(cnt):
        o=ball('dustpuff',1,(0,0,-600),m,sub=2);S.see(o,n);a=i*6.283/cnt+R_.uniform(-.2,.2);q=R_.uniform(*size)
        for f,t in C.fr(n):u=t-t0;key(o,f,loc=(0,0,-600) if u<0 or u>1.1 else (at[0]+math.cos(a)*(R0+v*u),at[1]+math.sin(a)*(R0+v*u),at[2]+rise*u),scale=max(.01,q*min(1,.3+u*5)*(1-ease(u,.35,1.1))))
def show(o,C,n,t0,t1=99,loc=(0,0,0)):
    for f,t in C.fr(n):key(o,f,loc=loc if t0<=t<t1 else (0,0,-600))
def kneel(k):return -1.52*k      # root height for both knees on the floor
def eyecard(name,par=None):
    """Wren's one eye, drawn large: skin, eye, a pupil that can shake, hair over the brow"""
    e=empty(name,par);card(name+'_skin',6,8,(0,.05,0),mat(name+'skin','#ffffff',.8,img=tex('eye_skin.png')),e);pu=empty(name+'_p',e);m=mat(name+'pupil','#ffffff',.25,img=tex('eye_pupil.png'));nt=m.node_tree
    def cut(m):
        nt=m.node_tree;b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');t=next(q for q in nt.nodes if q.type=='TEX_IMAGE');nt.links.new(t.outputs[1],b.inputs['Alpha']);t.extension='CLIP'
    cut(m);card(name+'_pupil',1.5,1.5,(0,-.02,0),m,pu);h=mat(name+'hair','#ffffff',.85,img=tex('eye_hair.png'));cut(h);card(name+'_hair',6.4,3.6,(0,-.12,2.3),h,e);return e,pu

CO=['#3c4654','#4a4038','#34454a','#4d4452'];AV=['ben','ivy','jax','milo','theo','lily','skye','kai','nora','dex','red','tess'];HT=[4.8,4.8,5,5,5,4.7,4.8,4.7,4.9,5,5.1,4.8]
def spyman(i,name=None):
    """the same spy, the same coat, in every file"""
    return make('citizen',name or 'Spy%02d'%i,av=AV[i%12],h=HT[i%12],c=CO[(i+i//12)%4],t=CO[(i+i//12+1)%4])
def worldkey(C,cols):
    """sky colour and strength per shot: {shot: (hex, strength)}"""
    bg=next(n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND')
    for n,(c,s) in cols.items():
        for f in(C.f0(n),C.f1(n)):bg.inputs[0].default_value=(*lin(c),1);bg.inputs[0].keyframe_insert('default_value',frame=f);bg.inputs[1].default_value=s;bg.inputs[1].keyframe_insert('default_value',frame=f)
def humvee(name='Hum'):
    """wide, flat, unbranded; nose looks along -y; snow on the roof is a separate object"""
    e=empty(name);o=M('olive','#3b4032',rough=.6);o2=M('olive2','#2e3227',rough=.65);k=M('hblack','#121416',rough=.5);g=M('hglass','#1f2a31',rough=.15)
    box('hu1',(8.3,16.4,1.9),(0,0,2.9),o,e,bevel=.12);box('hu2',(8.1,5.6,1.0),(0,-5.2,4.2),o,e,taper=.93,bevel=.1);box('hu3',(8.2,8.6,2.5),(0,2.6,5.0),o,e,taper=.84,bevel=.12);box('hu4',(6.95,7.3,.25),(0,2.6,6.35),o2,e,bevel=.05)
    for s_ in(-1,1):
        box('hug',(2.75,.12,1.35),(s_*1.55,-1.5,5.35),g,e,(-.16,0,0))
        for y in(.8,4.3):box('hud',(.14,2.5,1.2),(s_*3.86,y,5.3),g,e,(0,-s_*.12,0))
        for y in(-5.2,5.0):cyl('tyre',1.75,1.35,(s_*3.75,y,1.75),k,e,(0,math.pi/2,0),v=30);cyl('hub',.8,1.45,(s_*3.75,y,1.75),o2,e,(0,math.pi/2,0),v=16);box('arch',(1.5,4.4,.3),(s_*3.75,y,3.75),o2,e,bevel=.08)
        cyl('lampr',.62,.2,(s_*2.9,-8.22,3.25),k,e,(math.pi/2,0,0),v=24);box('mir',(.5,.2,.9),(s_*4.6,-1.9,4.9),k,e)
    for i in range(7):box('gril',(.32,.14,1.25),(-1.5+.5*i,-8.24,3.1),k,e)
    box('bump',(8.6,.7,.8),(0,-8.5,1.75),o2,e,bevel=.08);cyl('tur',1.5,.7,(0,3.0,6.8),o2,e,v=28);TU=empty(name+'Tur',e,(0,3.0,7.2));box('tus',(2.2,.25,1.2),(0,-1.1,.45),o2,TU,bevel=.05);cyl('tub',.13,2.6,(0,-2.3,.45),k,TU,(math.pi/2,0,0),v=12)
    return e,TU

def low(k,deg):
    """how far the hips drop when straight legs swing out by deg, so the soles just touch the floor"""
    a=math.radians(deg);return -(2*k*(1-math.cos(a))-.56*k*math.sin(a))+.15*min(1,deg/20)
