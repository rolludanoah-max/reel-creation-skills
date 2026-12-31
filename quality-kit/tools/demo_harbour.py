"""One still: a harbour pier built the "Walls Have Ears" way.  blender -b -P tools/demo_harbour.py"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
import kit,random
bpy.ops.wm.read_factory_settings(use_empty=True)
kit.FOG=lin('#f4dcc0')
sc=setup('#c9d6e2',.62,32) and bpy.context.scene
R_=random.Random(4)
sun=light('SUN','Sun',(0,0,60),'#ffe2bd',3.5,angle=.06);aim(sun,(16,20,24));fill=light('SUN','Fill',(0,0,60),'#8fb0ff',.55,use_shadow=False);aim(fill,(-20,40,30))
def sky(low,mid,high):
    """the camera sees a sky that changes with height; the light in the scene stays one even colour"""
    nt=sc.world.node_tree;bg=next(n for n in nt.nodes if n.type=='BACKGROUND');out=next(n for n in nt.nodes if n.type=='OUTPUT_WORLD');t=nt.nodes.new('ShaderNodeTexCoord');z=nt.nodes.new('ShaderNodeSeparateXYZ');r=nt.nodes.new('ShaderNodeValToRGB');b=nt.nodes.new('ShaderNodeBackground');lp=nt.nodes.new('ShaderNodeLightPath');mx=nt.nodes.new('ShaderNodeMixShader')
    e=r.color_ramp.elements;e[0].position=.0;e[0].color=(*lin(low),1);e[1].position=.62;e[1].color=(*lin(high),1);q=e.new(.26);q.color=(*lin(mid),1)
    L=nt.links;L.new(t.outputs['Generated'],z.inputs[0]);L.new(z.outputs[2],r.inputs[0]);L.new(r.outputs[0],b.inputs[0]);L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);L.new(bg.outputs[0],mx.inputs[1]);L.new(b.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],out.inputs[0])
sky('#f8dcb8','#b9d3dc','#5b9cc4')
def wood(n,c,d=.72):return plaster(n,c,1.3,d,.8)
W=[wood('pl%d'%i,c) for i,c in enumerate(('#8a5a36','#7c4f2f','#96653f','#6f4529'))];DK=wood('post','#4e3323');RP=M('rope','#cdb283',rough=1);IR=M('iron','#3a3f46',rough=.45,metal=.5);TR=M('trim','#f0e4cf',rough=.8);GL=M('glow','#ffcf6e',emit=2.4)
# pier: single planks, each a little different, with nails; posts with rope
for i in range(30):
    y=-13+i*.93;box('Plank',(15.5+R_.uniform(-.5,.5),.86,.3),(R_.uniform(-.12,.12),y,-.15+R_.uniform(-.03,.03)),R_.choice(W),None,(0,R_.uniform(-.008,.008),R_.uniform(-.012,.012)),bevel=.04)
    for x in(-6.6,6.6):cyl('nail',.07,.03,(x,y,.02),IR,v=8)
for s_ in(-1,1):
    pts=[]
    for i in range(6):
        y=-9+i*4.6;cyl('Post',.42,4.6,(s_*7.3,y,.6),DK,v=14);cyl('Cap',.5,.22,(s_*7.3,y,2.95),TR,v=14)
        for z in(2.0,2.14):ring('Wrap',.44,.075,(s_*7.3,y,z),RP)
        pts.append(y)
    for a,b in zip(pts,pts[1:]):
        c=bpy.data.curves.new('Rope','CURVE');c.dimensions='3D';c.bevel_depth=.085;p=c.splines.new('POLY');p.points.add(12)
        for i in range(13):k=i/12;p.points[i].co=(s_*7.3,a+(b-a)*k,2.05-1.0*4*k*(1-k)*.62,1)
        c.materials.append(RP);link(bpy.data.objects.new('Rope',c))
# sea with real waves
sea=mat('sea','#2b8f9c',.16);grid('Sea',-90,90,-30,15,.75,lambda x,y:-2.1+.22*math.sin(x*.55+y*.3)+.16*math.sin(y*.9-x*.2)+.07*math.sin(x*1.9+y*1.6),sea)
# quay
cob=bricks('cobble','#b39a80','#9c846c','#6e5b4b',1,1.5,.75);box('Quay',(150,60,3),(0,44.6,-1.5),cob);box('Kerb',(150,1.1,.45),(0,15,.12),plaster('kerb','#a7968a'),bevel=.08)
def win(x,y,z,w,h,lit,sh):
    box('glass',(w,.1,h),(x,y-.04,z),GL if lit else M('glass','#46606e',rough=.15))
    for a,b,c,d in((w+.5,.24,0,h/2+.1),(w+.7,.26,0,-h/2-.12),(.2,h,-w/2-.1,0),(.2,h,w/2+.1,0),(.1,h,0,0),(w,.1,0,.1)):box('frame',(a,.34,b),(x+c,y-.1,z+d),TR,bevel=.03)
    for s in(-1,1):
        box('shutter',(w*.46,.14,h+.1),(x+s*(w*.78+.12),y-.1,z),sh,bevel=.03)
        for k in range(5):box('slat',(w*.36,.06,.1),(x+s*(w*.78+.12),y-.2,z-h*.36+k*h*.18),sh)
    box('sill',(w+.6,.7,.36),(x,y-.42,z-h/2-.42),DK,bevel=.05)
    for k in range(6):ball('leaf',.24,(x-w*.45+k*w*.18,y-.5,z-h/2-.12+R_.uniform(-.05,.1)),M('leaf','#4f8a4a',rough=.9),sub=2);ball('bloom',.13,(x-w*.45+k*w*.18+.05,y-.74,z-h/2+.04+R_.uniform(-.06,.08)),M('bloom%d'%(k%2),('#e2574c','#f6c945')[k%2]),sub=2)
def house(x,y,w,h,col,roof,sh,seed):
    sh=M('sh'+sh,sh,rough=.75)
    d=9;wl=plaster('wall'+col,col,.45,.84);box('House',(w,d,h),(x,y+d/2,h/2),wl);box('Base',(w+.3,d+.3,1.2),(x,y+d/2,.6),bricks('base','#8f7a68','#7d6958','#574739',1,1.3,.6,axis='xz'),bevel=.05)
    for s in(-1,1):box('Corner',(.5,.4,h),(x+s*(w/2-.2),y-.08,h/2),TR,bevel=.04)
    box('Band',(w+.3,.35,.35),(x,y-.1,h*.5),TR,bevel=.04)
    rf=w*.42;rm=plaster('roof'+roof,roof,2.2,.7)
    me=bpy.data.meshes.new('Gable');me.from_pydata([(x-w/2,y,h),(x+w/2,y,h),(x,y,h+rf),(x-w/2,y+d,h),(x+w/2,y+d,h),(x,y+d,h+rf)],[],[(0,1,2),(5,4,3)]);me.materials.append(wl);link(bpy.data.objects.new('Gable',me))
    L=math.hypot(w/2,rf);a=math.atan2(rf,w/2);n=7
    for s in(-1,1):
        for i in range(n):k=(i+.5)/n;box('Tiles',(L/n*1.35,d+1.4,.26),(x+s*(w/2)*(1-k)*1.06+s*.1,y+d/2,h+rf*k*1.02+.12),rm,None,(0,s*(a-.10),0),bevel=.05)
    box('Ridge',(.55,d+1.6,.4),(x,y+d/2,h+rf+.28),rm,bevel=.1)
    cx=x+w*.24;box('Chimney',(1.5,1.5,4.2),(cx,y+4,h+rf*.62),bricks('chim','#a4553d','#8d4633','#5b3226',1,.9,.4,axis='xz'));box('ChCap',(1.8,1.8,.35),(cx,y+4,h+rf*.62+2.2),TR,bevel=.06)
    ws=(-.26,.26) if w<13 else(-.3,0,.3)
    for i,u in enumerate(ws):
        win(x+u*w,y,h*.74,1.7,2.5,(i+seed)%2==0,sh)
    dx=x-w*.2;box('Door',(2.6,.2,5.2),(dx,y-.1,2.7),sh,bevel=.05);box('DoorT',(3.4,.5,.4),(dx,y-.2,5.45),TR,bevel=.05);ball('Knob',.15,(dx+.9,y-.32,2.7),M('gold','#d9a93a',rough=.35,metal=.6));box('Step',(3.6,1.4,.4),(dx,y-.7,.2),plaster('kerb2','#a7968a'),bevel=.06)
    win(x+w*.24,y,3.7,1.9,2.4,True,sh)
    box('LampArm',(.12,.9,.12),(dx+1.9,y-.45,5.0),IR);box('Lantern',(.5,.5,.7),(dx+1.9,y-.85,4.6),GL,taper=1.2);box('LantT',(.7,.7,.12),(dx+1.9,y-.85,5.02),IR,taper=.5)
H=[(-31,27,13,13,'#d9a27e','#8c4a3a','#3f6f73',0),(-17,24,12,15,'#e6cf9a','#4b6a86','#8a3f36',1),(-3.6,26,12.4,12.5,'#c98a76','#5b7a58','#2f5563',0),(10,23.5,12,16,'#a9bfb4','#b0573a','#5a4630',1),(24,26,13,13,'#e3b27c','#51607e','#6b3f52',0),(38,27,13,15,'#d2a59a','#7e4436','#3f6f73',1)]
for h in H:house(*h)
far=[plaster('far%d'%i,c,.3,.9) for i,c in enumerate(('#d6a98a','#c79a86','#dcbc98'))];fr=M('farroof','#8f6a62')
for i in range(12):x=-70+i*13;h=16+R_.uniform(0,8);box('Far',(11,8,h),(x,48+R_.uniform(0,8),h/2),far[i%3]);cyl('FarR',8.6,7,(x,52,h+3.4),fr,None,(0,0,math.pi/4),r2=.1,v=4)
# bunting and lights between houses
FL=[M('fl%d'%i,c,rough=.9) for i,c in enumerate(('#e2574c','#f6c945','#4a90a4','#f0e4cf'))]
for x0,y0,z0,x1,y1,z1 in((-22,23,12,16,22.6,13),(-7.3,8,8.5,7.3,8,8.5)):
    for i in range(19):
        k=i/18;x,y,z=x0+(x1-x0)*k,y0+(y1-y0)*k,z0+(z1-z0)*k-2*4*k*(1-k)*.8
        if i<18:
            k2=(i+1)/18;q=Vector((x0+(x1-x0)*k2,y0+(y1-y0)*k2,z0+(z1-z0)*k2-2*4*k2*(1-k2)*.8));v=q-Vector((x,y,z));o=cyl('Str',.035,v.length,Vector((x,y,z))+v/2,DK,v=6);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
        if i%3==0:ball('Bulb',.17,(x,y,z-.2),GL,sub=2)
        else:
            s=(x1-x0)/18*.36;me=bpy.data.meshes.new('Flag');me.from_pydata([(x-s,y,z),(x+s,y,z),(x,y+.06,z-1.0)],[],[(0,1,2)]);me.materials.append(FL[i%4]);link(bpy.data.objects.new('Flag',me))
for s_ in(-1,1):cyl('Mast',.16,9,(s_*7.3,8,4.4),DK,v=12)
# things people left lying about
def crate(x,y,z,k,r):
    e=empty('Crate',None,(x,y,z));e.rotation_euler=(0,0,r);box('cb',(k,k,k),(0,0,k/2),W[1],e)
    for i in range(4):
        a=i*math.pi/2;f=empty('f',e,(0,0,k/2));f.rotation_euler=(0,0,a)
        for u in(-1,1):box('cs',(k*1.06,.12,k*.16),(0,-k/2,u*k*.44),W[2],f,bevel=.03);box('cv',(k*.16,.13,k),(u*k*.44,-k/2,0),W[2],f,bevel=.03)
        box('cd',(k*1.15,.08,k*.13),(0,-k/2,0),W[2],f,(0,.72,0),bevel=.02)
def barrel(x,y,k=1):
    e=empty('Barrel',None,(x,y,0));e.scale=(k,)*3;cyl('b1',.72,1.1,(0,0,.55),W[0],e,r2=.95);cyl('b2',.95,1.1,(0,0,1.65),W[0],e,r2=.72);cyl('lid',.62,.06,(0,0,2.2),W[3],e)
    for z,r in((.3,.8),(.95,.93),(1.25,.93),(1.95,.8)):ring('hoop',r,.06,(0,0,z),IR,e)
crate(-5.2,3.4,0,2.2,.2);crate(-5.0,3.5,2.25,1.5,.55);crate(-4.6,6.2,0,1.8,-.2);barrel(5.3,3.6,1.05);barrel(5.9,5.9)
for i,(c,x,y) in enumerate((('#e2574c',-5.4,3.2),('#f6c945',-5.0,3.9),('#7fb069',-4.7,3.2))):ball('fruit',.26,(x,y,3.9),M('fr%d'%i,c,rough=.5),sub=3)
for i in range(4):ring('Coil',.85-.07*i,.13,(4.4,-1.2,.13+i*.2),RP)
e=empty('Buoy',None,(-7.3,-4.4,1.55));e.rotation_euler=(math.pi/2,0,math.pi/2)
for i in range(8):
    a=i*math.pi/4;box('bu',(.52,.36,.36),(.72*math.cos(a),.72*math.sin(a),.62),FL[0] if i%2 else TR,e,(0,0,a+math.pi/2),bevel=.12)
# a sign, a gull
box('SgP',(.3,.3,5.2),(5.9,.6,2.6),DK,bevel=.04);box('Sg',(3.1,.24,1.1),(5.5,.4,4.6),W[2],None,(0,-.06,0),bevel=.06);text('SgT','HARBOUR',.52,(5.5,.24,4.6),TR,rot=(math.pi/2,-.06,0))
g=empty('Gull',None,(5.9,.6,5.2));wm=M('gull','#f4f1ea');gm=M('gullg','#8b949c');ball('gb',.34,(0,0,.42),wm,g,(1.35,.8,.8));ball('gh',.21,(-.42,0,.8),wm,g);cyl('gk',.07,.26,(-.7,0,.78),FL[1],g,(0,-math.pi/2,0),r2=.01,v=8)
for s_ in(-1,1):ball('gw',.3,(.12,s_*.22,.46),gm,g,(1.4,.3,.65));ball('ge',.04,(-.55,s_*.15,.86),IR,g,sub=2);cyl('gl',.03,.3,(0,s_*.1,.12),FL[1],g,v=6)
for x,y,z,k in((-26,150,62,1.2),(8,170,84,1.5),(38,150,54,1.0)):
    for i in range(7):ball('Cloud',R_.uniform(3.5,6)*k,(x+(i-3)*4.6*k,y,z+R_.uniform(-1,1.6)),M('cloud','#fff3e4',emit=.9),None,(1.3,.6,.72))
# people: layered clothes, big drawn faces, each doing something
jx=person('jax','Hero',5);face(jx,1,'shock');coat(jx,M('navy','#27508a',rough=.9),sleeve=1.45,length=.95,flare=1.1,trim=M('navyt','#e9dcc0',rough=.9),buttons=M('gold','#d9a93a',rough=.35,metal=.6));scarf(jx,M('red','#c94436',rough=.95),M('red2','#e8dcc4',rough=.95))
box('Strap',(.2,1.3,2.9),(0,0,.02),M('leather','#6b4526',rough=.6),jx.j['Torso'],(0,.72,0),bevel=.03);box('Bag',(.5,.95,.9),(1.22,.35,-1.2),M('leather','#6b4526',rough=.6),jx.j['Torso'],bevel=.1)
pose(jx,1,(-.9,-1.0,-.03),(.12,-1),la=22,ra=-14,ll=-10,rl=14,head=(0,4,10),torso=(4,0,0),lo=30,ro=40,tail=6,side=4)
def extra(av,n,x,y,to,fc,**k):
    r=person(av,n,5);face(r,1,fc);pose(r,1,(x,y,0),to,**k);return r
extra('nora','E1',3.3,6.8,(-.5,-1),'happy',ra=150,ro=14);extra('gary','E3',9.5,18.5,(-.6,-1),'neutral',la=20,ll=-16,rl=16);extra('lily','E4',-7.6,18.0,(1,-.5),'grin',ra=30,ll=18,rl=-18)
kk=light('AREA','Key',(-5,-8,8),'#ffe3c4',170,shape='DISK',size=4,use_shadow=False);aim(kk,(0,-1,3.6))
for m in list(bpy.data.materials):
    if m.use_nodes and not m.name.startswith(('glow','Hero','cloud')):
        try:fog(m,24,150,.86)
        except Exception as x:print('fog',m.name,x)
cd=bpy.data.cameras.new('c');c=link(bpy.data.objects.new('c',cd));cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.lens=12/math.tan(math.radians(60)/2);c.location=(3.0,-13.4,4.3);aim(c,(-.3,0,4.35));c.rotation_euler.rotate_axis('Z',.035);cd.clip_end=800;sc.camera=c
sc.frame_set(1);sc.render.filepath=P+'/stills/harbour_raw.jpg';bpy.ops.render.render(write_still=True);print('OK harbour')
