"""Building blocks: models, people, joints, materials, sampled animation. 1 unit = 1 stud, z up."""
import bpy,sys,os,re,json,math
from mathutils import Matrix,Vector,Euler
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=os.path.dirname(P)  # P: this reel's folder; R: the folder that also holds town-story-engine
ENG=os.path.join(R,'town-story-engine')
sys.path.insert(0,os.path.join(ENG,'blender'));import rbx_import
FPS=30
def lin(h):
    h=h.lstrip('#');return tuple(((c+.055)/1.055)**2.4 if c>.04045 else c/12.92 for c in(int(h[i:i+2],16)/255 for i in(0,2,4)))
FOG=lin('#1b2c4d')
def fog(m,near=70,far=520,top=.9):
    nt=m.node_tree;out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
    if not out or not out.inputs[0].links:return
    src=out.inputs[0].links[0].from_socket;cd=nt.nodes.new('ShaderNodeCameraData');mr=nt.nodes.new('ShaderNodeMapRange')
    mr.inputs[1].default_value=near;mr.inputs[2].default_value=far;mr.inputs[3].default_value=0;mr.inputs[4].default_value=top
    em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*FOG,1);mx=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(cd.outputs['View Distance'],mr.inputs[0]);nt.links.new(mr.outputs[0],mx.inputs[0]);nt.links.new(src,mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],out.inputs[0])
def mat(name,col,rough=.7,emit=0,alpha=1,img=None,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    c=(*lin(col),1) if isinstance(col,str) else (*col[:3],1)
    b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if img:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=img;nt.links.new(t.outputs[0],b.inputs['Base Color'])
        if emit:nt.links.new(t.outputs[0],b.inputs['Emission Color'])
    elif emit:b.inputs['Emission Color'].default_value=c
    b.inputs['Emission Strength'].default_value=emit;b.inputs['Alpha'].default_value=alpha
    if alpha<1:m.surface_render_method='BLENDED';m.show_transparent_back=False
    return m
def simple(m,emit=0,alpha=1,rough=.7):
    """same look, one clean material: keeps the colour picture or the flat colour, drops missing maps"""
    img=None;col=tuple(m.diffuse_color)
    if m.node_tree:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b:
            s=b.inputs['Base Color'];col=tuple(s.default_value)
            seen=[l.from_node for l in s.links]
            while seen:
                n=seen.pop()
                if n.type=='TEX_IMAGE' and n.image and n.image.size[0]>0:img=n.image;break
                for i in n.inputs:seen+=[l.from_node for l in i.links]
    return mat(m.name+'_s',col,rough,emit,alpha,img)
def empty(n,parent=None,loc=(0,0,0)):
    e=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(e);e.parent=parent;e.location=loc;e.rotation_mode='XYZ';return e
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o);o.parent=parent;return o
def box(name,size,loc,m,parent=None,rot=(0,0,0),bevel=0,taper=1):
    """taper: top size compared with the bottom"""
    x,y,z=(v/2 for v in size);k=taper;V_=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x*k,-y*k,z),(x*k,-y*k,z),(x*k,y*k,z),(-x*k,y*k,z)]
    me=bpy.data.meshes.new(name);me.from_pydata(V_,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.materials.append(m)
    o=link(bpy.data.objects.new(name,me),parent);o.location=loc;o.rotation_euler=rot
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=2;b.limit_method='NONE'
        for p in me.polygons:p.use_smooth=False
    return o
def card(name,w,h,loc,m,parent=None,rot=(0,0,0)):
    """a picture standing up, facing -y, uv the right way round"""
    me=bpy.data.meshes.new(name);me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);u=me.uv_layers.new(name='UVMap')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=c
    me.materials.append(m);o=link(bpy.data.objects.new(name,me),parent);o.location=loc;o.rotation_euler=rot;return o
def copy(o,loc=None,rot=None,scale=None,parent=None):
    q=o.copy();link(q,parent if parent is not None else o.parent)
    if loc is not None:q.location=loc
    if rot is not None:q.rotation_euler=rot
    if scale is not None:q.scale=(scale,)*3 if not hasattr(scale,'__len__') else scale
    return q
def ball(name,r,loc,m,parent=None,scale=(1,1,1),sub=3):
    import bmesh
    me=bpy.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r);bm.to_mesh(me);bm.free();me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    o=link(bpy.data.objects.new(name,me),parent);o.location=loc;o.scale=scale;return o
def cyl(name,r,h,loc,m,parent=None,rot=(0,0,0),r2=None,v=20):
    import bmesh
    me=bpy.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=v,radius1=r,radius2=r if r2 is None else r2,depth=h);bm.to_mesh(me);bm.free();me.materials.append(m)
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    o=link(bpy.data.objects.new(name,me),parent);o.location=loc;o.rotation_euler=rot;return o
def ring(name,R_,r,loc,m,parent=None,rot=(0,0,0),a=24,b=10):
    v=[((R_+r*math.cos(q))*math.cos(p),(R_+r*math.cos(q))*math.sin(p),r*math.sin(q)) for p in(2*math.pi*i/a for i in range(a)) for q in(2*math.pi*j/b for j in range(b))]
    f=[(i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+(j+1)%b,i*b+(j+1)%b) for i in range(a) for j in range(b)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    o=link(bpy.data.objects.new(name,me),parent);o.location=loc;o.rotation_euler=rot;return o
def grid(name,x0,x1,y0,y1,st,fn,m):
    nx,ny=int((x1-x0)/st),int((y1-y0)/st);v=[(x0+i*st,y0+j*st,fn(x0+i*st,y0+j*st)) for j in range(ny+1) for i in range(nx+1)]
    q=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],q);me.materials.append(m);o=link(bpy.data.objects.new(name,me))
    for p in me.polygons:p.use_smooth=True
    return o
def tex(path):return bpy.data.images.load(os.path.join(P,'build','tex',path),check_existing=True)
class Rig:
    """root empty at the feet; joints by R6 name; face = which way the model looks at rest (-1: -Y, 1: +Y)"""
    def __init__(s,root,j,parts,face,h):s.root,s.j,s.parts,s.face,s.h=root,j,parts,face,h
FACES={}
def person(av,name,height=5,face=None):
    r=rbx_import.import_avatar(os.path.join(ENG,'assets','avatars_classic',av),name);k=height/5;r['root'].scale=(k,)*3
    for e in r['joints'].values():e.rotation_mode='XYZ'
    if face:
        for n in r['parts']['Head'].material_slots[0].material.node_tree.nodes:
            if n.type=='TEX_IMAGE':n.image=bpy.data.images.load(os.path.join(ENG,'assets','generated','faces',face+'.png'),check_existing=True)
    g=Rig(r['root'],r['joints'],r['parts'],1,height);g.accs=[r['parts'][a['part']] and next(o for o in bpy.data.objects if o.name.startswith('%s_%s'%(name,a['name'])[:60]) and o.type=='MESH') for a in r['data']['accessories']];return g
def accessory(av,idx,rig,part,scale=1,loc=(0,0,0)):
    """put one bundled accessory (hat, bag) on a joint of another rig. Its own space: part centre of a 5-stud R6."""
    d=os.path.join(ENG,'assets','avatars_classic',av);a=json.load(open(d+'/avatar.json'))['accessories'][idx]
    m=rbx_import.accessory_material(rig.root.name+'_acc',os.path.join(d,a['texture']),a['tint']);o=rbx_import.make_mesh(rig.root.name+'_acc',a,m,bpy.context.scene.collection)
    o.parent=rig.j[part];o.scale=(scale,)*3;o.location=loc;o.rotation_euler=(0,0,math.pi if rig.face<0 else 0);return o
# ---- sampled animation
def key(o,f,loc=None,rot=None,scale=None):
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=f)
    if scale is not None:o.scale=(scale,)*3;o.keyframe_insert('scale',frame=f)
def place(r,f,pos,to,lean=0,bob=0):
    """to = heading as a direction (x,y)"""
    a=math.atan2(to[1],to[0])-math.pi/2+(math.pi if r.face<0 else 0);key(r.root,f,(pos[0],pos[1],pos[2]+bob),(lean*(-r.face),0,a))
def limbs(r,f,la=0,ra=0,ll=0,rl=0,head=(0,0,0),torso=(0,0,0),lo=0,ro=0,li=0,ri=0):
    """li/ri turn a raised arm inwards. degrees; + swings a limb forward; lo/ro lift the arm sideways; head=(nod down, tilt, turn left)"""
    s=r.face;d=math.radians
    for n,v,o in(('Left Arm',la,lo),('Right Arm',ra,ro),('Left Leg',ll,0),('Right Leg',rl,0)):
        side=(-1 if n[0]=='L' else 1)*(-1 if s>0 else 1)*-1
        key(r.j[n],f,rot=(d(v)*s,d(o)*(-1 if n[0]=='R' else 1)*s,d(-li if n=='Left Arm' else ri if n=='Right Arm' else 0)))
    key(r.j['Head'],f,rot=(-d(head[0])*s,d(head[1]),d(head[2])));key(r.j['Torso'],f,rot=(-d(torso[0])*s,d(torso[1]),d(torso[2])))
def walk(r,f,t,pos,to,rate=1.7,amp=26,zombie=0,phase=0,head=(0,0,0),arms=None):
    w=math.sin((t*rate+phase)*math.pi*2);place(r,f,pos,to,bob=abs(math.cos((t*rate+phase)*math.pi*2))*.12)
    a=arms if arms is not None else (-w*amp*.8+zombie,w*amp*.8+zombie*.8)
    limbs(r,f,a[0],a[1],w*amp,-w*amp,head=(head[0],head[1]+w*4,head[2]),torso=(6 if zombie else 2,w*3,0))
# ---- this film: faces that swap, coats that follow, one stage shared by many shots
class Clock:
    def __init__(s):
        d=json.load(open(P+'/build/timing.json'));s.shots={x['n']:x for x in d['shots']};s.end=d['end']
    def f0(s,n):return round(s.shots[n]['t']*FPS)+1
    def f1(s,n):return s.f0(n+1)-1 if n+1 in s.shots else round(s.end*FPS)
    def fr(s,n):
        """(frame, seconds since the cut) for every frame of a shot"""
        a=s.f0(n);return [(f,(f-a)/FPS) for f in range(a,s.f1(n)+1)]
    def d(s,n):return (s.f1(n)-s.f0(n)+1)/FPS
def ease(t,a,b):
    x=min(1,max(0,(t-a)/(b-a))) if b>a else float(t>=a);return x*x*(3-2*x)
def mix(a,b,k):return tuple(x+(y-x)*k for x,y in zip(a,b)) if hasattr(a,'__len__') else a+(b-a)*k
def curve(t,*k):
    """curve(t,(0,0),(.4,20),(.5,-60)): smooth steps through (time,value) pairs"""
    if t<=k[0][0]:return k[0][1]
    for (a,u),(b,v) in zip(k,k[1:]):
        if t<=b:return mix(u,v,ease(t,a,b))
    return k[-1][1]
def settle(t,a,amp,hz=2.6,d=4):return 0 if t<a else amp*math.exp(-(t-a)*d)*math.cos((t-a)*hz*2*math.pi)
def face(r,f,n):
    if not hasattr(r,'heads'):r.heads={};r.on=None;h=r.parts['Head'];h.hide_render=h.hide_viewport=True
    if n not in r.heads:
        h=r.parts['Head'];o=h.copy();o.data=h.data.copy();o.name=r.root.name+'_face_'+n;m=h.material_slots[0].material.copy();o.data.materials.clear();o.data.materials.append(m)
        for q in m.node_tree.nodes:
            if q.type=='TEX_IMAGE':q.image=bpy.data.images.load(os.path.join(P,'build','faces',n+'.png'),check_existing=True)
        o.hide_viewport=False;link(o,h.parent);r.heads[n]=o;o.hide_render=True;o.keyframe_insert('hide_render',frame=0)
    if r.on==n:return
    if r.on:q=r.heads[r.on];q.hide_render=True;q.keyframe_insert('hide_render',frame=f)
    q=r.heads[n];q.hide_render=False;q.keyframe_insert('hide_render',frame=f);r.on=n
FACEQ=[]
def faces_apply():
    """in story order, whatever order the shots were written in"""
    for a,r,out in sorted(FACEQ,key=lambda x:x[0]):
        for f in sorted(out):face(r,f,out[f])
    FACEQ.clear()
def faces(r,C,n,seq,blink=()):
    """seq: (seconds after the cut, face); blink: seconds. Call shots in order."""
    a=C.f0(n);ev=[(a+round(t*FPS),x) for t,x in seq];out={}
    for f,x in ev:out[f]=x
    for b in blink:
        f=a+round(b*FPS);cur=[x for q,x in ev if q<=f][-1];base=cur.split('_')[0]
        if f+3<=C.f1(n) and os.path.exists(f'{P}/build/faces/{base}_blink.png'):
            out[f]=base+'_blink'
            if not any(f<q<=f+3 for q in out):out[f+3]=cur
    FACEQ.append((a,r,out))
def drop(o):bpy.data.objects.remove(o)
def bare(r,keep=()):
    for i,o in enumerate(r.accs):
        if i not in keep:drop(o)
def coat(r,m,w=1.0,sleeve=1.7,length=1.6,flare=1.0,trim=None,buttons=None,collar=True):
    T=r.j['Torso'];n=r.root.name;r.skirt=[]
    box(n+'_coat',(2.1*w,1.16*w,2.1),(0,0,0),m,T,bevel=.06)
    for s,a in((-1,'Left Arm'),(1,'Right Arm')):box(n+'_sleeve',(1.1*w,1.12*w,sleeve),(s*(.5+.02+.05*(w-1)*10),0,.57-sleeve/2),m,r.j[a],bevel=.06)
    for s in(1,-1):
        e=empty(n+'_skirt',T,(0,.0,-.98));hw=.58*w
        o=box(n+'_tail',(2.14*w*flare,hw,length),(0,s*hw/2,-length/2),m,e,taper=1/flare,bevel=.04);r.skirt.append(e)
    tm=trim or m
    box(n+'_line',(.05,.03,2.0),(0,.585*w,0),tm,T);box(n+'_line2',(.05,.03,length*.94),(0,.58*w,-length/2),tm,r.skirt[0])
    if collar:
        for s in(-1,1):box(n+'_lapel',(.5,.09,.95),(s*.36,.6*w,.62),tm,T,(0,s*.38,0),bevel=.03);
        box(n+'_collar',(1.5*w,1.0,.28),(0,-.12,1.08),tm,T,bevel=.06)
    if buttons:
        for z in(.05,-.4,-.85):
            for s in(-1,1):cyl(n+'_button',.085,.06,(s*.34,.6*w,z),buttons,T,(math.pi/2,0,0),v=12)
def scarf(r,m,m2):
    T=r.j['Torso'];n=r.root.name;ring(n+'_scarf',.6,.17,(0,.04,.93),m,T);ring(n+'_scarf2',.72,.17,(0,.06,.78),m,T,(.06,.05,0))
    r.tail=[];p=empty(n+'_tail0',T,(.42,.8,.8))
    for i in range(5):
        o=box(n+'_scarftail',(.46,.13,.4),(0,0,-.19),m if i%2==0 else m2,p,bevel=.03);r.tail.append(p);p=empty(n+'_tail%d'%(i+1),p,(0,0,-.37))
def cloth(r,f,sk=(0,0),tail=0,side=0):
    """coat tails in degrees (front out, back out); scarf tail lifts by `tail`, swings by `side`"""
    if hasattr(r,'skirt'):
        for e,v,s in zip(r.skirt,sk,(1,-1)):key(e,f,rot=(math.radians(v)*s,0,0))
    if hasattr(r,'tail'):
        for i,e in enumerate(r.tail):key(e,f,rot=(math.radians(tail*(1 if i==0 else .45)),math.radians(side*(1 if i==0 else .5)),0))
def pose(r,f,pos,to,la=0,ra=0,ll=0,rl=0,head=(0,0,0),torso=(0,0,0),lo=0,ro=0,li=0,ri=0,bob=0,lean=0,sk=None,tail=0,side=0):
    place(r,f,pos,to,lean,bob);limbs(r,f,la,ra,ll,rl,head,torso,lo,ro,li,ri);fr_=max(ll,rl,0);bk=max(-ll,-rl,0)
    e=sk or (0,0);cloth(r,f,(fr_*1.0+e[0],bk*1.0+e[1]),tail+fr_*.35+max(0,torso[0]),side)
def step(t,rate,amp=26,ph=0):
    """-> legs/arms for a walk: dict for pose()"""
    w=math.sin((t*rate+ph)*2*math.pi);return dict(la=-w*amp*.8,ra=w*amp*.8,ll=w*amp,rl=-w*amp,bob=abs(math.cos((t*rate+ph)*2*math.pi))*.12)
class Stage:
    """who is seen in which shot; everything else waits far below"""
    def __init__(s,C):s.C=C;s.use={}
    def see(s,o,*shots):s.use.setdefault(o,set()).update(shots);return o
    def finish(s,shots):
        for o,u in s.use.items():
            z=o.location.copy();anim=o.animation_data and o.animation_data.action and any(c.data_path=='location' for c in curves(o.animation_data.action))
            for n in shots:
                f=s.C.f0(n)
                if n not in u:key(o,f,loc=(0,0,-600))
                elif not anim:key(o,f,loc=z)
class Cam:
    def __init__(s,C):
        s.C=C;s.cams={}
    def shot(s,n,p0,p1,q0,q1,fov,roll=(0,0),focus=None,fstop=1.4,shake=None,path=None,key_=None):
        """p: camera from/to, q: looks at from/to, fov vertical. path(t)->(p,q,fov) replaces the straight move"""
        cd=bpy.data.cameras.new('Shot_%03d'%n);c=link(bpy.data.objects.new('Shot_%03d'%n,cd));cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.clip_start=.1;cd.clip_end=3000;c.rotation_mode='QUATERNION'
        cd.lens=12/math.tan(math.radians(fov)/2);L=s.C.fr(n);D=len(L)
        if focus is not None:cd.dof.use_dof=True;cd.dof.aperture_fstop=fstop
        last=None
        for i,(f,t) in enumerate(L):
            k=i/max(1,D-1);p,q=Vector(mix(p0,p1,k)),Vector(mix(q0,q1,k));fv=fov
            if path:p,q,fv=path(t);p,q=Vector(p),Vector(q);cd.lens=12/math.tan(math.radians(fv)/2);cd.keyframe_insert('lens',frame=f)
            if shake:
                for t0,a in shake:
                    if t>=t0:
                        e=a*max(0,1-(t-t0)*FPS/12);v=Vector((math.sin(t*91),math.cos(t*77),math.sin(t*113+1)))*e;p=p+v;q=q+v*.6
            R_=(q-p).to_track_quat('-Z','Y')@__import__('mathutils').Quaternion((0,0,1),math.radians(mix(roll[0],roll[1],k)))
            if last and last.dot(R_)<0:R_=-R_
            last=R_;c.location=p;c.rotation_quaternion=R_;c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
            if focus is not None:
                fo=focus(t) if callable(focus) else focus;cd.dof.focus_distance=(Vector(fo)-p).length;cd.dof.keyframe_insert('focus_distance',frame=f)
        m=bpy.context.scene.timeline_markers.new('Shot_%03d'%n,frame=s.C.f0(n));m.camera=c;s.cams[n]=c;return c
def curves(a):
    try:
        for l in a.layers:
            for s in l.strips:
                for cb in s.channelbags:yield from cb.fcurves
    except AttributeError:yield from a.fcurves
def hold_at_cuts(starts):
    """straight lines between keys, never across a cut"""
    import bisect;st=sorted(starts)
    for a in bpy.data.actions:
        for c in curves(a):
            ks=c.keyframe_points;const=c.data_path in('hide_render','angle')
            for i in range(len(ks)):
                m='CONSTANT' if const else 'LINEAR'
                if i<len(ks)-1 and not const:
                    x,y=ks[i].co.x,ks[i+1].co.x;j=bisect.bisect_right(st,x)
                    if j<len(st) and st[j]<=y:m='CONSTANT'
                ks[i].interpolation=m
def light(kind,name,loc,col,en,**k):
    d=bpy.data.lights.new(name,kind);d.color=lin(col);d.energy=en;o=link(bpy.data.objects.new(name,d));o.location=loc
    for a,b in k.items():setattr(d,a,b)
    return o
def aim(o,to):o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
def setup(world,strength,samples=16):
    sc=bpy.context.scene;w=bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(*lin(world),1);bg.inputs[1].default_value=strength
    r=sc.render;r.engine='BLENDER_EEVEE';r.resolution_x,r.resolution_y=1080,1920;r.fps=FPS;ee=sc.eevee;ee.taa_render_samples=samples
    for k,v in(('use_raytracing',False),('use_shadows',True),('shadow_ray_count',1),('shadow_step_count',6),('use_fast_gi',False),('bokeh_max_size',60)):
        try:setattr(ee,k,v)
        except Exception as x:print('skip',k,x)
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None';r.image_settings.file_format='JPEG';r.image_settings.quality=94;r.use_persistent_data=True;return w
def text(name,s,size,loc,m,parent=None,rot=(math.pi/2,0,0),depth=.05,font='Montserrat-900.ttf'):
    c=bpy.data.curves.new(name,'FONT');c.body=s;c.size=size;c.extrude=depth;c.align_x='CENTER';c.align_y='CENTER';c.font=bpy.data.fonts.load(os.path.join(ENG,'assets','fonts',font),check_existing=True);c.materials.append(m)
    o=link(bpy.data.objects.new(name,c),parent);o.location=loc;o.rotation_euler=rot;return o
