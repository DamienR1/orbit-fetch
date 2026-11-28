#!/usr/bin/env python3
"""Regenerate the orbit-fetch pixel art.  Needs numpy + pillow.
   python3 tools/generate.py      -> writes planets/*.png and preview.png
"""
import os
import numpy as np, math
from PIL import Image

def vnoise(n, freq, seed):
    r=np.random.default_rng(seed); g=r.random((freq+1,freq+1))
    x=np.linspace(0,freq,n,endpoint=False); i=x.astype(int); f=x-i; f=f*f*(3-2*f)
    a=g[np.ix_(i,i)];b=g[np.ix_(i,i+1)];c=g[np.ix_(i+1,i)];d=g[np.ix_(i+1,i+1)]
    fy=f[:,None];fx=f[None,:]
    return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy
def fbm(n,seed,base=4,oct=4):
    t=sum(vnoise(n,base*2**o,seed+o)*0.5**o for o in range(oct)); return (t-t.min())/(t.max()-t.min())
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.0
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)])
def ldir(deg): t=math.radians(deg); return math.cos(t),-math.sin(t)
def crop(img):
    a=img[...,3]>0; ys,xs=np.where(a); return Image.fromarray(img[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.uint8),'RGBA')

PALS={
 'earth':['#1c2d4a','#2d5f8a','#6fa8c7','#4e8a3c','#9bbf5a','#f3e6c8'],
 'gas':['#5a2a1c','#c8452b','#e8722a','#e9b44c','#f3e6c8'],
 'lava':['#2a1414','#5a2a1c','#c8452b','#e8722a','#e9b44c'],
 'ice':['#2d4a6a','#6fa8c7','#a9d1e3','#e6f1f5','#ffffff'],
 'moon':['#3a3a48','#6b6b7a','#9a98a3','#c9c4bb','#e8e2d6'],
 'purple':['#241a3a','#4b3370','#7b5aa6','#c08ad1','#f0d0e8'],
 'neptune':['#16304d','#2d5f8a','#4f86b0','#6fa8c7','#a9d1e3'],
 'desert':['#3a1e14','#7a3a1e','#b8622e','#d8925a','#f0c890'],
 'toxic':['#14281e','#2e5a32','#5a9a3c','#a8d05a','#e4f5a0'],
 'venus':['#6a5a3a','#b8a070','#e0cc98','#f3e6c8','#fffaf0'],
 'rock':['#2a2630','#5a5260','#7d7268','#a3978a','#cfc3ad'],
}

def surface(N, kind, seed, L, nx=None, ny=None, nz=None, inside=None):
    yy,xx=np.mgrid[0:N,0:N]; c=(N-1)/2; R=N/2-0.5
    dx=(xx-c)/R; dy=(yy-c)/R
    if inside is None:
        d2=dx*dx+dy*dy; inside=d2<=1; nx,ny,nz=dx,dy,np.sqrt(np.clip(1-d2,0,1))
    u=np.nan_to_num(np.arcsin(np.clip(dx/np.maximum(np.sqrt(np.clip(1-dy*dy,0,1)),1e-3),-1,1))/np.pi+0.5)
    v=yy/N
    U=(np.clip(u,0,.999)*255).astype(int); V=(np.clip(v,0,.999)*255).astype(int)
    tx=fbm(256,seed,4,5)[V,U]
    lx,ly=L
    light=np.clip(nx*lx*.75+ny*ly*.75+nz*.6,0,1)
    extra=None
    if kind=='gas': val=np.sin((v*9+tx*1.6)*np.pi)*.5+.5
    elif kind=='purple': val=np.sin((v*6+tx*2.2)*np.pi)*.5+.5
    elif kind=='neptune': val=np.sin((v*5+tx*1.2)*np.pi)*.3+.5
    elif kind=='desert': val=np.sin((v*4+tx*2.6)*np.pi)*.35+tx*.4+.2
    elif kind=='toxic': val=np.sin((v*7+tx*2.0)*np.pi)*.5+.5
    elif kind=='venus': val=np.sin((v*3+u*1.5+tx*3.0)*np.pi)*.4+.5
    elif kind=='earth': val=np.where(tx<.5,tx*.9,0.55+tx*.45)
    elif kind=='lava':
        val=tx*.4; extra=np.abs(fbm(256,seed+9,6,3)-.5)[V,U]<.05
    elif kind in('moon','rock'):
        val=tx*.6+.2
    else: val=tx
    pal=np.array([hexc(p) for p in PALS[kind]]); k=len(pal)
    shade=val*0.55+light*0.6-0.15
    q=np.clip(shade*k+(BAYER[yy%4,xx%4]-.5)*0.6,0,k-1).astype(int)
    col=pal[q]
    col=np.where((light<0.08)[...,None],(col*0.35).astype(int),col)
    if extra is not None:
        col=np.where((extra&inside)[...,None],np.where((light>.35)[...,None],hexc('#e9b44c'),hexc('#e8722a')),col)
    if kind in('moon','rock'):
        r2=np.random.default_rng(seed)
        for _ in range(max(2,N//5)):
            cx_,cy_,cr_=r2.uniform(.2,.8)*N,r2.uniform(.2,.8)*N,r2.uniform(.05,.11)*N
            dd=np.hypot(xx-cx_,yy-cy_)
            col=np.where(((dd<cr_)&inside)[...,None],(col*0.7).astype(int),col)
            rim=(dd>=cr_)&(dd<cr_+1)&((xx-cx_)*lx+(yy-cy_)*ly<0)&inside
            col=np.where(rim[...,None],np.minimum(col*1.25,255).astype(int),col)
    return col, inside

def planet(N, kind, seed, light_deg=135, ring=None):
    """ring=(tilt_deg, colors)"""
    S=N*2 if ring else N
    img=np.zeros((S,S,4),int); off=(S-N)//2
    col,inside=surface(N,kind,seed,ldir(light_deg))
    sub=img[off:off+N,off:off+N]; sub[inside,:3]=col[inside]; sub[inside,3]=255
    if ring:
        tilt,rcols=ring; t=math.radians(tilt)
        Y,X=np.mgrid[0:S,0:S]; cx=(S-1)/2; dx=X-cx; dy=Y-cx
        rx=dx*math.cos(t)+dy*math.sin(t); ry=-dx*math.sin(t)+dy*math.cos(t)
        rr=np.hypot(rx/(N*.95),ry/(N*.30))
        ringm=(rr>0.70)&(rr<1.0)&~((rr>0.83)&(rr<0.86))
        Pd=(dx**2+dy**2)<=(N/2-.5)**2
        show=ringm&(~Pd|(ry>=0))
        rc=np.array([hexc(c) for c in rcols])
        idx=np.clip(((rr-.70)/.30*3).astype(int),0,2)
        rgb=rc[idx]
        # planet's shadow falls across the ring on the side away from the light
        lx,ly=ldir(light_deg)
        shadowed=((dx*lx+dy*ly)<0)&(np.abs(dx*ly-dy*lx)<N/2-.5)&ringm&~Pd
        rgb=np.where(shadowed[...,None],(rgb*.45).astype(int),rgb)
        # dither ring brightness by light side
        img[show,:3]=rgb[show]; img[show,3]=255
    return crop(img)

def sun(N=36):
    S=N+16; img=np.zeros((S,S,4),int)
    Y,X=np.mgrid[0:S,0:S]; c=(S-1)/2; R=N/2; dx=X-c; dy=Y-c; d=np.hypot(dx,dy)
    # dithered corona
    glow=np.clip(1-(d-R)/7,0,1); gm=(d>R)&(glow>BAYER[Y%4,X%4]*1.1)
    img[gm,:3]=hexc('#c8452b'); img[gm,3]=255
    gm2=(d>R)&(glow*1.6-.6>BAYER[Y%4,X%4]); img[gm2,:3]=hexc('#e8722a')
    # surface
    sub=np.zeros((N,N),bool)
    tx=fbm(256,21,5,4); yy,xx=np.mgrid[0:S,0:S]
    T=tx[(np.clip(Y/S,0,.999)*255).astype(int),(np.clip(X/S,0,.999)*255).astype(int)]
    heat=np.clip(1-(d/R)**2,0,1)*0.7+T*0.45
    pal=np.array([hexc(p) for p in ['#c8452b','#e8722a','#e9b44c','#f7dc9a','#fff4d6']])
    q=np.clip(heat*5+(BAYER[Y%4,X%4]-.5)*.7,0,4).astype(int)
    disk=d<=R
    m=disk
    img[m,:3]=pal[q][m]; img[m,3]=255
    return crop(img)

def paste(canvas, im, x, y):
    a=np.array(im).astype(int); h,w=a.shape[:2]
    x=int(round(x-w/2)); y=int(round(y-h/2))
    m=a[...,3]>0; canvas[y:y+h,x:x+w][m]=a[m]

def solar_system(W=128,H=60):
    img=np.zeros((H,W,4),int); Y,X=np.mgrid[0:H,0:W]; sx,sy=(W-1)/2,(H-1)/2; F=2.2
    e=np.hypot(X-sx,(Y-sy)*F)
    for r in [15,25,36,48,61]:
        m=(np.abs(e-r)<0.55)&(((X//2+Y)%2)==0); img[m,:3]=hexc('#33476a'); img[m,3]=255
    specs=[(15,200,6,'moon',5,None),(25,40,8,'lava',5,None),(36,125,10,'earth',3,None),
           (48,-35,12,'gas',11,(18,['#f3e6c8','#e9b44c','#c08a5a'])),(61,165,10,'ice',8,None)]
    pl=[]
    for r,a,n,k,sd,rg in specs:
        t=math.radians(a); px=sx+r*math.cos(t); py=sy+r*math.sin(t)/F
        ld=math.degrees(math.atan2(-(sy-py),(sx-px)))
        pl.append((py,px,planet(n,k,sd,ld,rg)))
    s=sun(16)
    for py,px,im in sorted(pl,key=lambda p:p[0]):
        if py<sy: paste(img,im,px,py)
    paste(img,s,sx,sy)
    for py,px,im in sorted(pl,key=lambda p:p[0]):
        if py>=sy: paste(img,im,px,py)
    return crop(img)

def rock(N, seed, light_deg):
    rng=np.random.default_rng(seed)
    yy,xx=np.mgrid[0:N,0:N]; c=(N-1)/2; R=N/2-0.5
    dx=(xx-c)/R; dy=(yy-c)/R; th=np.arctan2(dy,dx); d=np.hypot(dx,dy)
    k=rng.uniform(0,6,4); amp=rng.uniform(.06,.14,4)
    rr=0.88+sum(amp[i]*np.sin((i+2)*th+k[i]) for i in range(4))
    inside=d<=rr
    n=np.clip(d/np.maximum(rr,1e-3),0,1)
    nx=dx/np.maximum(d,1e-3)*n; ny=dy/np.maximum(d,1e-3)*n; nz=np.sqrt(np.clip(1-n*n,0,1))
    col,_=surface(N,'rock',seed,ldir(light_deg),nx,ny,nz,inside)
    img=np.zeros((N,N,4),int); img[inside,:3]=col[inside]; img[inside,3]=255
    return crop(img)

def asteroids(W=84,H=56):
    img=np.zeros((H,W,4),int)
    for x,y,n,sd,ld in [(22,22,30,3,135),(58,13,16,7,135),(60,40,20,11,135),(34,46,10,4,135),(77,26,9,9,135),(8,46,7,2,135)]:
        paste(img,rock(n,sd,ld),x,y)
    return crop(img)

if __name__=='__main__':
    ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import extras
    SCALE=10   # pre-upscale with nearest-neighbour so kitty's resize keeps pixels sharp
    items=[
     ('earth',  planet(32,'earth',3,135)),
     ('saturn', planet(32,'gas',11,40,(-20,['#f3e6c8','#e9b44c','#c08a5a']))),
     ('lava',   planet(32,'lava',5,200)),
     ('ice',    planet(32,'ice',8,300)),
     ('moon',   planet(32,'moon',2,0)),
     ('violet', planet(32,'purple',13,230,(24,['#f0d0e8','#c08ad1','#7b5aa6']))),
     ('neptune',planet(32,'neptune',6,80,(0,['#e6f1f5','#a9d1e3','#6fa8c7']))),
     ('sun',sun()),('solar-system',solar_system()),('asteroids',asteroids()),
     ('desert', planet(32,'desert',17,120)),
     ('toxic',  planet(32,'toxic',23,320,(-30,['#e4f5a0','#a8d05a','#5a9a3c']))),
     ('venus',  planet(32,'venus',29,60)),
     ('black-hole',extras.black_hole()),('comet',extras.comet()),('galaxy',extras.galaxy()),
     ('rocket',extras.rocket_detailed()),('satellite',extras.satellite_detailed()),
    ]
    os.makedirs(os.path.join(ROOT,'planets'),exist_ok=True)
    for n,im in items:
        im.resize((im.width*SCALE,im.height*SCALE),Image.NEAREST).save(os.path.join(ROOT,'planets',f'{n}.png'),optimize=True)
    sc=5;pad=26
    def sheet(row):
        W=sum(i.width*sc for i in row)+pad*(len(row)+1);H=max(i.height*sc for i in row)+pad*2
        s=Image.new('RGBA',(W,H),(17,27,48,255));x=pad
        for i in row:
            b=i.resize((i.width*sc,i.height*sc),Image.NEAREST); s.alpha_composite(b,(x,(H-b.height)//2)); x+=b.width+pad
        return s
    rows=[sheet([im for _,im in items[i:j]]) for i,j in ((0,7),(7,13),(13,18))]
    out=Image.new('RGBA',(max(r.width for r in rows),sum(r.height for r in rows)),(17,27,48,255)); y=0
    for r in rows: out.alpha_composite(r,((out.width-r.width)//2,y)); y+=r.height
    out.save(os.path.join(ROOT,'preview.png'))
