"""Extra faces: <name>_blink, <name>_l, <name>_r. The engine's own pictures stay untouched."""
import os,shutil,numpy as np
from PIL import Image
from scipy import ndimage as nd
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=os.path.join(P,'..','town-story-engine','assets','generated','faces');O=os.path.join(P,'build','faces')
os.makedirs(O,exist_ok=True);sleep=np.array(Image.open(A+'/sleep.png').convert('RGBA'));yy,xx=np.mgrid[:1024,:1024]
for fn in os.listdir(A):
    n=fn[:-4];im=np.array(Image.open(f'{A}/{fn}').convert('RGBA'));shutil.copy(f'{A}/{fn}',O)
    white=(im[...,:3].min(2)>235)&(im[...,3]>200);lab,k=nd.label(white)
    if k<2:continue
    sz=nd.sum(white,lab,range(1,k+1));eyes=[i+1 for i in np.argsort(sz)[::-1][:2] if sz[i]>8000]
    if len(eyes)<2:continue
    fill=[nd.binary_fill_holes(nd.binary_closing(np.pad(lab==e,60),iterations=48)[60:-60,60:-60]) for e in eyes]
    b=im.copy()
    for f in fill:
        ys,xs=np.nonzero(f);cx,cy=xs.mean(),(ys.min()+ys.max())/2;rx,ry=(xs.max()-xs.min())/2+36,(ys.max()-ys.min())/2+36;m=(((xx-cx)/rx)**4+((yy-cy)/ry)**4<1);m&=(yy>ys.min()-34);b[m]=0
        c=int(xx[f].mean());top=int(yy[f].mean());src=sleep[490:570,200:480] if c<512 else sleep[490:570,520:800]
        x0=c-140;y0=top-20;r=b[y0:y0+80,x0:x0+280];a=src[...,3:]>r[...,3:];b[y0:y0+80,x0:x0+280]=np.where(a,src,r)
    Image.fromarray(b).save(f'{O}/{n}_blink.png')
    for s,d in(('l',-46),('r',46)):
        b=im.copy()
        for f in fill:
            dark=f&(im[...,:3].max(2)<140);dark&=nd.binary_erosion(f,iterations=2)
            if not dark.any():continue
            b[f]=np.where(f[f][:,None],(255,255,255,255),0)
            cx=xx[dark].mean();ex=xx[f].mean();sh=int(ex+d-cx);mv=np.roll(dark,sh,1)&f;b[mv]=(20,20,20,255)
        Image.fromarray(b).save(f'{O}/{n}_{s}.png')
S=Image.new('RGB',(24*80,4*80),'#d9a877')
for i,fn in enumerate(sorted(os.listdir(A))):
    for j,s in enumerate(('','_blink','_l','_r')):
        q=f'{O}/{fn[:-4]}{s}.png'
        if os.path.exists(q):m=Image.open(q).resize((80,80));S.paste(m,(i*80,j*80),m)
S.save(P+'/build/faces2.png')
