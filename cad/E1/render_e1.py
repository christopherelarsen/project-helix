"""Orthographic exploded view from revision E1 binary STL meshes.
Transforms printed parts back into their seated seam frame, then translates
only on the blade span axis for display. No changes to model geometry.
"""
import struct, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
SRC=HERE if (HERE/"E1_sleeve.stl").exists() else Path("e1_view_input/unpacked")
DST=HERE
R=436.521; H=914.4*(1+5**.5)/2
def rot_xy(p,angle):
    c,s=np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))
    return p@np.array([[c,s],[-s,c]])
def mesh(file, anchor):
    d=(SRC/file).read_bytes()
    n=struct.unpack_from("<I",d,80)[0]
    assert len(d)==84+50*n
    tri=np.frombuffer(d,offset=84,dtype=np.dtype([("n","<f4",(3,)),("p","<f4",(3,3)),("a","<u2")]))["p"].astype(float)
    flat=tri.reshape(-1,3)
    flat[:,:2]=rot_xy(rot_xy(flat[:,:2],-45)+[0,R],120*anchor/H)-[0,R]
    flat[:,2]+=anchor
    return tri
left=mesh("E1_left.stl",-35)
sleeve=mesh("E1_sleeve.stl",-24)
right=mesh("E1_right.stl",0)
steel=(174,195,210); blue=(40,137,171); gold=(243,166,52)
def norm(v):return v/np.linalg.norm(v)
CAM=norm(np.array([.32,.82,.48]))
RIGHT=norm(np.array([0.,0.,1.])-CAM*CAM[2])
UP=norm(np.cross(CAM,RIGHT))
def frame(roll=0):
    a=np.deg2rad(roll);r=RIGHT*np.cos(a)+UP*np.sin(a);u=-RIGHT*np.sin(a)+UP*np.cos(a)
    return r,u,CAM
def projection(t,b):
    return t@np.stack(b,axis=1)
def render(parts, width,height, *, roll=-12, padding=24, crop_center=None, zoom=None, highlight=False):
    basis=frame(roll)
    xyz=[projection(t,basis) for t,_ in parts]
    allp=np.concatenate([q.reshape(-1,3) for q in xyz])
    center=(allp.min(0)+allp.max(0))/2 if crop_center is None else projection(np.asarray(crop_center),basis)
    scale=min((width-2*padding)/np.ptp(allp[:,0]),(height-2*padding)/np.ptp(allp[:,1])) if zoom is None else zoom
    buf=np.ones((height,width,3),dtype=np.uint8)*np.array([242,247,250],np.uint8)
    zbuf=np.full((height,width),-np.inf,dtype=np.float32)
    light=norm(CAM*.74+UP*.70-RIGHT*.42)
    fill=norm(CAM*.65-UP*.5+RIGHT*.4)
    for (tri,col),q in zip(parts,xyz):
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
        diffuse=np.maximum(0,n@light)*.57 + np.maximum(0,n@fill)*.18 + .33
        # Backfaces still rendered because real slots/cavities expose inner surfaces.
        facecols=np.clip(np.asarray(col)[None,:]*diffuse[:,None],0,255).astype(np.uint8)
        if highlight:
            c=tri.mean(axis=1)
            a=-120*c[:,2]/H
            circ=c[:,:2]+[0,R]
            ax=circ[:,0]*np.cos(np.deg2rad(a))-circ[:,1]*np.sin(np.deg2rad(a))
            tab=(np.abs(ax)<3.9)&(np.abs(c[:,2])>4.2)&(np.abs(c[:,2])<19.8)
            facecols[tab]=np.clip(np.array(gold)[None,:]*diffuse[tab,None],0,255).astype(np.uint8)
        screen=q.copy(); screen[:,:,0]=(q[:,:,0]-center[0])*scale+width/2;screen[:,:,1]=height/2-(q[:,:,1]-center[1])*scale
        for t,color in zip(screen,facecols):
            x0=max(0,int(np.floor(t[:,0].min())));x1=min(width-1,int(np.ceil(t[:,0].max())))
            y0=max(0,int(np.floor(t[:,1].min())));y1=min(height-1,int(np.ceil(t[:,1].max())))
            if x1<x0 or y1<y0:continue
            a,b,c=t;dx1=b[0]-a[0];dy1=b[1]-a[1];dx2=c[0]-a[0];dy2=c[1]-a[1];den=dx1*dy2-dy1*dx2
            if abs(den)<1e-11:continue
            yy,xx=np.ogrid[y0:y1+1,x0:x1+1];xx=xx+.5-a[0];yy=yy+.5-a[1]
            u=(xx*dy2-yy*dx2)/den;v=(yy*dx1-xx*dy1)/den
            z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])
            zb=zbuf[y0:y1+1,x0:x1+1]
            keep=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(z>zb)
            zb[keep]=z[keep];buf[y0:y1+1,x0:x1+1][keep]=color
    def pos(p):
        x,y,z=projection(np.asarray(p),basis)
        return ((x-center[0])*scale+width/2,height/2-(y-center[1])*scale)
    return Image.fromarray(buf),pos

W,HIMG=1800,1200
im=Image.new("RGB",(W,HIMG),"#f2f7fa")
draw=ImageDraw.Draw(im)
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf";boldpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(sz,b=False):return ImageFont.truetype(boldpath if b else fontpath,sz)
INK="#17354a"; MUTED="#536d7d"; LINE="#6a8697"
draw.text((65,42),"PROJECT HELIX  /  E1",font=font(28,True),fill="#227f96")
draw.text((65,83),"Exploded snap-registration joint",font=font(48,True),fill=INK)
draw.text((65,147),"Actual E1 CAD meshes  •  PETG fit-test coupons  •  separated along blade span",font=font(25),fill=MUTED)
main,mp=render([(left+[0,0,-55],steel),(sleeve,blue),(right+[0,0,55],steel)],1160,870,roll=-10,padding=40)
im.paste(main,(35,230));draw=ImageDraw.Draw(im)
# labels placed near each part, independent of ambient labels.
for t,x in [("LEFT SHELL",155),("KEYED SLEEVE",505),("RIGHT SHELL",865)]:
    draw.text((x,200),t,font=font(23,True),fill=INK)
# arrows below drawing
def arrow(x1,y1,x2,y2,col="#547c91"):
    draw.line((x1,y1,x2,y2),fill=col,width=4)
    a=math.atan2(y2-y1,x2-x1)
    draw.polygon([(x2,y2),(x2-15*math.cos(a-.50),y2-15*math.sin(a-.50)),(x2-15*math.cos(a+.50),y2-15*math.sin(a+.50))],fill=col)
draw.text((65,1130),"Assembly: slide both shells toward the sleeve until the catches seat.",font=font(24),fill=MUTED)
# Right panel: zoom on actual two tabs on visible side, clipped by view.
draw.rounded_rectangle((1220,198,1748,1095),radius=22,fill="#e3edf3")
draw.text((1252,229),"SNAP DETAIL",font=font(25,True),fill=INK)
zoom,zp=render([(sleeve,blue)],480,516,roll=0,crop_center=[0,7,0],zoom=9.2,highlight=False)
im.paste(zoom,(1244,279));draw=ImageDraw.Draw(im)
# callout coordinates calculated from geometry, arrows point to tab around +7/-7 span.
for z,targetx,targety in [(-8,1280,825),(8,1684,825)]:
    px,py=zp([0,13,z]);arrow(targetx,targety,1244+px,279+py,"#cb8924")
draw.text((1252,850),"Flexible tabs",font=font(28,True),fill=INK)
draw.text((1252,892),"4 total (2 on each face)",font=font(22),fill=MUTED)
draw.text((1252,930),"Slots allow brief deflection.",font=font(22),fill=MUTED)
draw.text((1252,965),"Blind pockets are inside shells.",font=font(22),fill=MUTED)
draw.text((1252,1010),"24 mm sleeve engagement / side",font=font(18,True),fill="#227f96")
draw.text((1252,1040),"Retention while adhesive cures",font=font(18),fill=MUTED)
im.save(DST/"Helix_E1_exploded_view.png",optimize=True)
print(DST/"Helix_E1_exploded_view.png")
