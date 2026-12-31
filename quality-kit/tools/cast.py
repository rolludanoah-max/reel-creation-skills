"""Every character, built once. Always make people through make(kind, name)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
M_={}
def M(n,c,**k):
    if n not in M_:M_[n]=mat(n,c,**k)
    return M_[n]
def cap(r,m,band,visor,top=.95):
    H=r.j['Head'];n=r.root.name;cyl(n+'_band',.66,.3,(0,0,.98),band,H);cyl(n+'_crown',.68,.34,(0,0,1.26),m,H,r2=top);cyl(n+'_top',top,.06,(0,0,1.45),m,H,r2=top*.9);box(n+'_visor',(.95,.5,.07),(0,.72,.86),visor,H,(-.3,0,0),bevel=.03);cyl(n+'_badge',.13,.06,(0,.68,1.02),M('gold','#d9a93a',rough=.35,metal=.6),H,(math.pi/2,0,0),v=12)
def helmet(r,m,closed=True):
    H=r.j['Head'];n=r.root.name;ball(n+'_helm',.8,(0,0,.62),m,H,(1,1,.9));cyl(n+'_brim',.95,.1,(0,0,.6),m,H,r2=.84)
    if closed:cyl(n+'_mask',.7,.75,(0,0,.32),M('mask','#5b6166',rough=.45),H);box(n+'_slit',(.9,.06,.12),(0,.68,.42),M('slit','#0c0e10'),H)
def gloves(r,m,sides='LR'):
    for s,a,c in((-1,'Left Arm','L'),(1,'Right Arm','R')):
        if c in sides:box(r.root.name+'_glove'+c,(1.1,1.1,.62),(s*.5,0,-1.24),m,r.j[a],bevel=.08)
def mitten(r,m):gloves(r,m)
def shawl(r,m):
    T=r.j['Torso'];n=r.root.name;box(n+'_shawl',(2.2,1.24,.95),(0,0,.58),m,T,taper=.86,bevel=.08)
    for s,a in((-1,'Left Arm'),(1,'Right Arm')):box(n+'_shawlarm',(1.14,1.18,.8),(s*.5,0,.18),m,r.j[a],bevel=.08)
    box(n+'_knot',(.5,.22,.5),(0,.62,.35),m,T,(0,.78,0),bevel=.06)
def make(kind,name=None,**k):
    name=name or kind
    if kind=='wren':
        r=person('remy',name,4.2);r.accs[0].location+=Vector((0,-.12,.2));coat(r,M('wrencoat','#46524c'),w=1.15,sleeve=2.2,length=1.5,flare=1.08,trim=M('wrentrim','#36403b'),buttons=M('wrenbtn','#a98a55'));scarf(r,M('mustard','#e0a52e',rough=.9),M('mustard2','#c98d1e',rough=.9));face(r,0,'worried')
    elif kind=='heron':
        r=person('teacher',name,5.5);bare(r,(0,));coat(r,M('heroncoat','#7d8791'),sleeve=1.55,length=1.75,flare=1.1,trim=M('herontrim','#5f6973'),buttons=M('heronbtn','#39424a'));gloves(r,M('whiteglove','#f4f1ea',rough=.85),'R');face(r,0,'smug')
    elif kind=='owl':
        r=person('mom',name,5.0);bare(r);accessory('grandma',0,r,'Head',loc=(0,0,.5));coat(r,M('owlcoat','#1f4d3a'),sleeve=1.6,length=.7,trim=M('owltrim','#163a2b'),buttons=M('gold','#d9a93a',rough=.35,metal=.6))
        g=M('gold','#d9a93a',rough=.35,metal=.6);r.glasses=empty(name+'_glasses',r.j['Head'],(0,.64,.52))
        for s in(-1,1):ring(name+'_lens',.25,.035,(s*.29,.0,.02),g,r.glasses,(math.pi/2,0,0));box(name+'_arm',(.04,.6,.04),(s*.6,-.32,.05),g,r.glasses)
        box(name+'_bridge',(.12,.04,.04),(0,0,.04),g,r.glasses);face(r,0,'neutral')
    elif kind=='pigeon':
        r=person('gary',name,4.9);H=r.j['Head'];d=M('phones','#2b2f36',rough=.5)
        box(name+'_band',(1.75,.2,.12),(0,0,1.42),d,H,bevel=.05)
        for s in(-1,1):box(name+'_bandside',(.12,.2,.8),(s*.86,0,1.05),d,H,bevel=.05);cyl(name+'_cup',.36,.24,(s*.9,0,.55),M('phonecup','#c9713a'),H,(0,math.pi/2,0))
        c=M('crumb','#e8c98c')
        for i,(x,z) in enumerate(((-.4,.3),(.2,.5),(.5,-.1),(-.1,-.2),(-.6,-.4),(.35,.1))):box(name+'_crumb',(.1,.06,.08),(x,.52,z),c,r.j['Torso'],(0,i,0))
        r.biscuit=cyl(name+'_biscuit',.33,.12,(.5,.5,-1.45),M('biscuit','#c98f4a',rough=.9),r.j['Right Arm'],(math.pi/2,0,0));face(r,0,'worried')
    elif kind=='magpie':
        r=person('rosa',name,4.8);H=r.j['Head'];T=r.j['Torso'];b=M('belt','#6b4526')
        box(name+'_belt',(2.12,1.14,.28),(0,0,-.88),b,T,bevel=.04)
        for i,x in enumerate((-.7,-.25,.3,.75)):box(name+'_tool',(.14,.12,.5),(x,.62,-.95),M('tool%d'%(i%3),('#b9c0c6','#c23b2e','#e0c040')[i%3],rough=.4),T,(0,(i-1.5)*.12,0),bevel=.02)
        box(name+'_pocket',(.62,.1,.5),(.5,.55,.25),M('pocket','#3a3d44'),T)
        for i in range(5):cyl(name+'_pen',.04,.45,(.27+.115*i,.56,.55),M('pen%d'%i,('#2f62c9','#d23b3b','#2f9a58','#e8b12c','#eeeeee')[i]),T,v=8)
        g=M('goggle','#7a5230')
        box(name+'_strap',(1.5,1.44,.2),(0,-.05,.98),g,H,bevel=.08)
        for s in(-1,1):cyl(name+'_gog',.3,.3,(s*.33,.82,1.02),M('brass','#b58a3c',rough=.35,metal=.6),H,(math.pi/2,0,0));cyl(name+'_lens',.22,.32,(s*.33,.83,1.02),M('goglens','#8fe0ef',rough=.15),H,(math.pi/2,0,0))
        face(r,0,'sus')
    elif kind=='vane':
        r=person('principal',name,5.3);bare(r,(1,));k_=M('vaneblack','#17181c',rough=.55);red=M('vanered','#b3202a');coat(r,k_,sleeve=1.6,length=1.75,flare=1.12,trim=M('vanetrim','#2a2c33'),buttons=M('silver','#c8ccd2',rough=.3,metal=.7));gloves(r,red);cap(r,k_,red,M('visor','#08090b',rough=.25))
        r.cup=empty(name+'_cup',r.j['Right Arm'],(.5,.72,-1.35));r.cup.rotation_euler=(-math.pi/2,0,0);w=M('china','#f3f0e8',rough=.25);cyl(name+'_teacup',.2,.34,(0,0,.1),w,r.cup,r2=.32);cyl(name+'_tea',.27,.02,(0,0,.24),M('tea','#7a3f17',rough=.2),r.cup);cyl(name+'_saucer',.42,.05,(0,0,-.1),w,r.cup);ring(name+'_handle',.12,.035,(.34,0,.1),w,r.cup,(math.pi/2,0,0))
        face(r,0,'evil')
    elif kind=='guard':
        r=person('principal',name,5.2);bare(r);coat(r,M('guardcoat','#3d444c'),sleeve=1.65,length=1.5,trim=M('guardtrim','#2c3239'),buttons=M('silver','#c8ccd2',rough=.3,metal=.7));gloves(r,M('guardglove','#22262b'));helmet(r,M('helm','#6f777e',rough=.4))
    elif kind=='norrowman':     # border soldier with a face
        r=person(k.get('av','principal'),name,5.0);bare(r,(1,) if k.get('av','principal')=='principal' else ());coat(r,M('norcoat','#59626b'),sleeve=1.65,length=1.5,trim=M('nortrim','#434b53'),buttons=M('silver','#c8ccd2',rough=.3,metal=.7));helmet(r,M('helm','#6f777e',rough=.4),False);face(r,0,'sus')
    elif kind=='fairman':       # Fairmarch soldier: blue coat, golden scarf-free, bobble hat
        r=person(k.get('av','jax'),name,5.0);bare(r);coat(r,M('faircoat','#2f5fa8'),sleeve=1.65,length=1.1,trim=M('fairtrim','#f0e6cf'),buttons=M('gold','#d9a93a',rough=.35,metal=.6));H=r.j['Head'];cyl(name+'_hat',.68,.5,(0,0,1.05),M('fairhat','#d9703a',rough=.95),H,r2=.5);cyl(name+'_cuff',.72,.24,(0,0,.86),M('fairtrim','#f0e6cf'),H);ball(name+'_bob',.22,(0,0,1.42),M('fairtrim','#f0e6cf'),H);face(r,0,'happy')
    elif kind=='grandma_n' or kind=='grandma_f':
        r=person('grandma',name,4.6);shawl(r,M('shawlN','#8b9095',rough=.95) if kind[-1]=='n' else M('shawlF','#b5654a',rough=.95));face(r,0,'sus')
    elif kind=='hatman':
        r=person('fogg',name,5.0)
        drop(r.accs[0])
        coat(r,M('hatcoat','#7a6a58'),sleeve=1.65,length=1.3,trim=M('hattrim','#5f5143'),buttons=M('hatbtn','#3a3028'));r.hat=hat(name,r.j['Head'],(0,0,.95));face(r,0,'happy')
    elif kind=='general':
        r=person('dad',name,5.2);bare(r);g=M('gencoat','#5d6a50');T=r.j['Torso']
        box(name+'_jacket',(2.1,1.14,2.1),(0,0,0),g,T,bevel=.05);box(name+'_belt',(2.14,1.18,.24),(0,0,-.8),M('belt','#6b4526'),T);box(name+'_buckle',(.36,.06,.3),(0,.6,-.8),M('gold','#d9a93a',rough=.35,metal=.6),T)
        for s,a in((-1,'Left Arm'),(1,'Right Arm')):box(name+'_sleeve',(1.1,1.12,1.65),(s*.5,0,-.26),g,r.j[a],bevel=.05);box(name+'_epau',(1.05,.8,.14),(s*.45,0,.6),M('gold','#d9a93a',rough=.35,metal=.6),r.j[a],bevel=.04)
        for i in range(6):
            x=-.72+.27*(i%3);z=.55-.5*(i//3);box(name+'_ribbon',(.2,.05,.22),(x,.6,z),M('rib%d'%(i%3),('#3767b8','#e8dfc8','#6d4aa8')[i%3]),T);cyl(name+'_medal',.11,.05,(x,.61,z-.2),M('gold','#d9a93a',rough=.35,metal=.6),T,(math.pi/2,0,0),v=12)
        cap(r,g,M('capband','#3b4434'),M('visor','#08090b',rough=.25))
        skin=M('genskin',tuple(rbx_import.lin(json.load(open(ENG+'/assets/avatars_classic/dad/avatar.json'))['parts']['Head']['color'])));pk=mat('hearts','#f29ab8',img=tex('hearts.png'),rough=.9);r.trousers=[];r.shorts=[]
        for s,a in((-1,'Left Leg'),(1,'Right Leg')):
            J=r.j[a];r.trousers.append(box(name+'_trouser',(1.06,1.08,1.75),(0,0,-.82),g,J,bevel=.04));r.shorts+=[box(name+'_skin',(1.03,1.03,1.45),(0,0,-.98),skin,J,bevel=.03)]
            o=box(name+'_short',(1.12,1.14,.85),(0,0,-.38),pk,J);cube_uv(o,1.3);r.shorts.append(o);box(name+'_boot',(1.1,1.16,.42),(0,.03,-1.8),M('boot','#1d1b1a',rough=.4),J,bevel=.05)
        face(r,0,'angry')
    elif kind=='citizen':       # grey Norrow people
        r=person(k['av'],name,k.get('h',5));c=k.get('c','#7c8186');coat(r,M('cit'+c,c),sleeve=1.65,length=1.35,trim=M('citt'+c,k.get('t','#62676c')));
        if k.get('cap'):
            bare(r);cyl(name+'_beanie',.66,.45,(0,0,1.0),M('beanie'+k['cap'],k['cap'],rough=.95),r.j['Head'],r2=.52);cyl(name+'_bt',.52,.1,(0,0,1.26),M('beanie'+k['cap'],k['cap'],rough=.95),r.j['Head'],r2=.3)
        face(r,0,'neutral')
    r.kind=kind;return r
def cube_uv(o,k=1):
    me=o.data;u=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n=[abs(x) for x in p.normal];a=n.index(max(n));i,j=[(1,2),(0,2),(0,1)][a]
        for l in p.loop_indices:v=me.vertices[me.loops[l].vertex_index].co;u.data[l].uv=(v[i]/k,v[j]/k)
def hat(name,parent=None,loc=(0,0,0)):
    e=empty(name+'_hat',parent,loc);b=M('brownhat','#6e4425',rough=.9);cyl(name+'_hbrim',.98,.08,(0,0,0),b,e);cyl(name+'_hcrown',.66,.7,(0,0,.36),b,e,r2=.58);cyl(name+'_hband',.675,.16,(0,0,.12),M('hatband','#33211a'),e);return e
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);setup('#cfd8e0',.75);sc=bpy.context.scene
    ROW=[['wren','heron','owl','pigeon'],['magpie','vane','guard','hatman'],['grandma_n','grandma_f','general','general2']]
    for j,row in enumerate(ROW):
        for i,k in enumerate(row):
            r=make(k.rstrip('2'),k);z=(2-j)*7.0;x=(i-1.5)*4.7;to=(-.16*(i-1.5)*.6+.12,-1);pose(r,1,(x,0,z),to,la=4,ra=-4,lo=3,ro=3)
            if k=='general2':
                for o in r.trousers:o.hide_render=True
            box('shelf',(4.6,4,.3),(x,0,z-.16),M('shelf%d'%((i+j)%2),('#b9c2c8','#a9b3ba')[(i+j)%2]))
    box('back',(40,.5,40),(0,3,8),M('back','#8f9aa3'))
    s=light('SUN','Sun',(0,0,30),'#fff2dd',3.0,angle=.05);aim(s,(8,14,0));k=light('SUN','Fill',(0,0,30),'#a9c4ff',.6,use_shadow=False);aim(k,(-14,20,18))
    C=bpy.data.cameras.new('c');c=link(bpy.data.objects.new('c',C));C.sensor_fit='VERTICAL';C.sensor_height=24;C.lens=40;c.location=(0,-37,10.4);aim(c,(0,0,9.6));sc.camera=c;C.clip_end=500
    sc.frame_set(1);sc.render.resolution_x,sc.render.resolution_y=1500,1700;sc.render.filepath=P+'/stills/cast.jpg';bpy.ops.render.render(write_still=True);print('OK')
