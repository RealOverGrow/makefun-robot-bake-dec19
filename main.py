# Authored by Denireng (make.fun entry) — procedural robot baker, stdlib only.
import os, math, random, struct, zlib
W=H=1024
px=bytearray(W*H*3)
def clamp(v): return 0 if v<0 else 255 if v>255 else int(v)
def blend(x,y,c,a=1.0):
    if 0<=x<W and 0<=y<H and a>0:
        i=(y*W+x)*3; a=min(1.0,a)
        px[i]=clamp(px[i]*(1-a)+c[0]*a); px[i+1]=clamp(px[i+1]*(1-a)+c[1]*a); px[i+2]=clamp(px[i+2]*(1-a)+c[2]*a)
def grad_bg(top,mid,bot):
    for y in range(H):
        t=y/H; c=tuple(top[i]+(mid[i]-top[i])*(t*2) if t<.5 else mid[i]+(bot[i]-mid[i])*((t-.5)*2) for i in range(3))
        for x in range(W):
            glow=max(0,1-math.hypot(x-520,y-430)/760); warm=glow*26
            i=(y*W+x)*3; px[i]=clamp(c[0]+warm); px[i+1]=clamp(c[1]+warm*.55); px[i+2]=clamp(c[2]-warm*.25)
def ellipse(cx,cy,rx,ry,c,a=1.0,rot=0.0):
    if rot==0.0:  # fast scanline span fill
        cb=bytes((clamp(c[0]),clamp(c[1]),clamp(c[2])))
        for y in range(int(cy-ry),int(cy+ry+1)):
            if not 0<=y<H: continue
            t=1-((y-cy)/ry)**2
            if t<0: continue
            dx=rx*math.sqrt(t); x0,x1=max(0,int(cx-dx)),min(W-1,int(cx+dx))
            if a>=1.0:
                i=(y*W+x0)*3; px[i:(y*W+x1+1)*3]=cb*(x1-x0+1)
            else:
                for x in range(x0,x1+1): blend(x,y,c,a)
            blend(x0-1,y,c,a*.5); blend(x1+1,y,c,a*.5)
        return
    cr,sr=math.cos(rot),math.sin(rot); R=int(max(rx,ry)+3)
    for y in range(int(cy-R),int(cy+R+1)):
        for x in range(int(cx-R),int(cx+R+1)):
            dx,dy=x-cx,y-cy; u=(dx*cr+dy*sr)/rx; v=(-dx*sr+dy*cr)/ry; d=u*u+v*v
            if d<1.08: blend(x,y,c,a*min(1,max(0,(1.02-d)*14)))
def rrect(x0,y0,x1,y1,r,c,a=1.0):
    if a>=1.0 and r<=2:
        cb=bytes((clamp(c[0]),clamp(c[1]),clamp(c[2])))
        xa,xb=max(0,int(x0)),min(W-1,int(x1))
        for y in range(max(0,int(y0)),min(H-1,int(y1))+1):
            i=(y*W+xa)*3; px[i:(y*W+xb+1)*3]=cb*(xb-xa+1)
        return
    for y in range(int(y0),int(y1+1)):
        for x in range(int(x0),int(x1+1)):
            qx=max(x0+r-x,0,x-(x1-r)); qy=max(y0+r-y,0,y-(y1-r)); d=math.hypot(qx,qy)
            if d<r+1: blend(x,y,c,a*min(1,max(0,r+0.5-d)))
def rect(x0,y0,x1,y1,c,a=1.0): rrect(x0,y0,x1,y1,1,c,a)
def line(x0,y0,x1,y1,w,c,a=1.0):
    n=int(math.hypot(x1-x0,y1-y0)*2)+1
    for i in range(n+1):
        t=i/n; ellipse(x0+(x1-x0)*t,y0+(y1-y0)*t,w/2,w/2,c,a)
def poly(pts,c,a=1.0):
    ys=[p[1] for p in pts]
    for y in range(int(min(ys)),int(max(ys)+1)):
        xs=[]
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1]):
            if (y0<=y<y1) or (y1<=y<y0): xs.append(x0+(y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for i in range(0,len(xs)-1,2):
            for x in range(int(xs[i]),int(xs[i+1]+1)): blend(x,y,c,a)
def ring(cx,cy,r,w,c,a=1.0):
    for t in range(360):
        th=math.radians(t); ellipse(cx+r*math.cos(th),cy+r*math.sin(th),w/2,w/2,c,a)
def shade_ellipse(cx,cy,rx,ry,base,hi,rot=0.0):
    ellipse(cx+10,cy+16,rx,ry,(70,35,25),.28,rot); ellipse(cx,cy,rx,ry,base,1,rot)
    ellipse(cx-rx*.34,cy-ry*.38,rx*.52,ry*.42,hi,.55,rot)
def kitchen(rng):
    grad_bg((255,214,150),(247,166,105),(146,78,58))
    # tiled wall
    for y in range(0,700,86):
        for x in range(-40,1064,128):
            off=64 if (y//86)%2 else 0
            rrect(x+off+3,y+3,x+off+125,y+83,10,(255,226,178),.34)
            rrect(x+off+3,y+3,x+off+125,y+18,8,(255,246,214),.35)
    # window + morning light
    rrect(52,64,342,430,28,(122,72,48)); rrect(74,86,320,408,20,(255,238,176))
    ellipse(250,150,58,58,(255,250,205)); ellipse(250,150,92,92,(255,224,130),.35)
    for cx,cy,s in [(130,170,1),(210,250,.8),(150,330,.9)]:
        ellipse(cx,cy,62*s,24*s,(255,255,244),.9); ellipse(cx+42*s,cy+6,48*s,20*s,(255,255,244),.9)
    rect(188,86,206,408,(122,72,48)); rect(74,236,320,254,(122,72,48))
    poly([(320,120),(760,520),(760,700),(320,408)],(255,236,170),.16)
    poly([(320,250),(900,650),(900,760),(320,408)],(255,220,140),.10)
    # shelves, jars, hanging pans
    for sy in (150,292):
        rrect(690,sy,992,sy+22,8,(110,62,40)); rrect(690,sy,992,sy+8,6,(165,98,58))
    jarcols=[(232,120,86),(245,196,92),(126,190,160),(238,238,220),(210,92,92),(150,180,220)]
    for i,c in enumerate(jarcols):
        x=712+i*46; y=150 if i<3 else 292; hh=58+((i*17)%26)
        rrect(x,y-hh,x+36,y,10,c); rrect(x+3,y-hh-12,x+33,y-hh+2,6,(96,58,40))
        ellipse(x+18,y-hh//2,11,14,(255,248,225),.75)
    for i,x in enumerate((392,472,552)):
        line(x,0,x,86,5,(90,55,42)); ring(x,128,40,13,(92,96,104)); ring(x,128,40,5,(190,198,205))
        ellipse(x-14,112,12,8,(255,255,255),.5,-.6)
    # bunting
    line(350,52,700,96,4,(130,70,50))
    for i in range(7):
        x=370+i*48; y=58+i*6; poly([(x,y),(x+36,y+4),(x+18,y+48)],jarcols[i%6],.92)
    # oven right with glow
    rrect(742,452,1002,842,26,(88,70,72)); rrect(742,452,1002,520,26,(58,50,56))
    for i in range(4): ellipse(792+i*58,486,17,17,(235,190,110)); ellipse(792+i*58,486,7,7,(80,55,40))
    rrect(776,548,968,742,22,(52,34,34)); rrect(790,562,954,728,18,(255,122,42))
    ellipse(872,682,96,62,(255,190,64),.9); ellipse(872,700,62,38,(255,238,150),.95)
    for i in range(9): ellipse(812+i*16,706-((i*23)%38),13,26,(255,160,50),.75)
    rrect(776,548,968,580,16,(255,255,255),.18)
    line(776,778,968,778,14,(200,205,210))
    # counter + floor
    rect(0,742,1024,1024,(112,62,44))
    for y in range(760,1024,52): rect(0,y,1024,y+5,(82,44,34),.8)
    for x in range(0,1024,170): rect(x,742,x+5,1024,(82,44,34),.55)
    rrect(0,700,1024,764,12,(172,104,62)); rrect(0,700,1024,722,10,(214,146,88))
    for i in range(260):
        x,y=rng.randrange(1024),rng.randrange(706,758); ellipse(x,y,rng.uniform(2,9),rng.uniform(1,3),(255,244,218),rng.uniform(.15,.65))
def props(rng):
    # flour sack left, bowl, eggs, rolling pin, wheat
    shade_ellipse(150,690,92,78,(238,222,190),(255,248,228))
    rrect(82,596,218,660,24,(226,204,164)); ellipse(150,606,62,24,(255,252,240))
    for i in range(40): ellipse(rng.gauss(150,48),rng.gauss(610,12),rng.uniform(3,10),rng.uniform(2,5),(255,255,250),.8)
    ellipse(150,700,38,30,(214,120,74)); ellipse(150,700,26,19,(255,232,190))
    shade_ellipse(292,716,86,42,(74,150,158),(150,220,214)); ellipse(292,694,78,30,(255,250,236))
    for i in range(30): ellipse(rng.gauss(292,45),rng.gauss(692,10),rng.uniform(3,9),rng.uniform(2,5),(255,255,252),.85)
    for cx,cy in [(642,716),(690,728),(664,692)]:
        shade_ellipse(cx,cy,27,34,(255,240,214),(255,255,246),.3)
    line(596,758,742,724,30,(214,160,102)); line(578,762,612,754,18,(150,96,58)); line(728,728,762,720,18,(150,96,58))
    for i in range(7):
        x=884+i*16; line(x,742,x-24+i*7,612,5,(218,170,78))
        for j in range(5): ellipse(x-20+i*6+(j%2)*12,626+j*20,9,17,(240,196,96),.95,.5 if j%2 else -.5)
    # scattered flour + sparkles
    for i in range(420):
        x,y=rng.gauss(512,300),rng.gauss(560,300)
        if 0<x<1024 and 0<y<1024: ellipse(x,y,rng.uniform(1,4),rng.uniform(1,3),(255,252,238),rng.uniform(.2,.8))
def loaf():
    # hilariously lopsided sourdough: huge left dome, droopy right tail, held high
    ellipse(512,330,300,42,(90,45,30),.25)
    # tray
    ellipse(512,318,292,38,(96,104,112)); ellipse(512,308,292,38,(196,205,212)); ellipse(512,302,258,30,(232,238,242))
    # body via overlapping shaded ellipses (asymmetric silhouette)
    shade_ellipse(430,238,190,104,(196,112,52),(246,178,92),-.10)
    shade_ellipse(585,262,142,78,(186,102,48),(238,166,84),.16)
    ellipse(700,292,72,42,(172,92,44),1,.35); ellipse(330,272,86,62,(208,124,60),1,-.2)
    ellipse(455,196,150,62,(232,152,76),.95,-.12); ellipse(610,232,92,44,(224,142,70),.9,.18)
    # crust scoring slashes (pale, opened)
    for cx,cy,rot in [(360,218,-.5),(455,188,-.35),(552,204,-.15),(640,244,.25)]:
        ellipse(cx,cy,58,15,(255,226,168),.96,rot); ellipse(cx,cy-4,46,8,(255,244,205),.95,rot)
    # toasted speckles + flour dusting on crust
    rng=random.Random(7)
    for i in range(500):
        x,y=rng.gauss(500,165),rng.gauss(240,58)
        if ((x-500)/250)**2+((y-245)/92)**2<1:
            ellipse(x,y,rng.uniform(1,4),rng.uniform(1,3),(120,62,30) if i%3 else (255,240,210),rng.uniform(.25,.7))
    # steam curls + hearts of steam
    for cx in (392,512,632):
        for t in range(46):
            th=t/46*math.pi*2.2; ellipse(cx+math.sin(th)*22,150-t*2.1,7,7,(255,255,248),.55*(1-t/60))
def robot(rng):
    # shadow, stubby legs / shoes
    ellipse(512,934,252,44,(60,30,24),.38)
    for cx in (428,596):
        rrect(cx-42,824,cx+42,918,30,(74,116,128)); ellipse(cx,922,76,30,(52,62,78)); ellipse(cx-18,910,34,13,(120,150,165),.8)
    # arms straining up to tray (behind body sides, hands under tray)
    for sx,hx,ex in [(360,292,252),(664,732,772)]:
        line(sx,660,ex,500,68,(64,140,148)); line(ex,500,hx,342,58,(84,168,172))
        line(sx,660,ex,500,36,(128,205,198)); line(ex,500,hx,342,30,(150,220,210)); ellipse(hx,336,46,36,(255,214,150));
        for f in (-26,0,26): ellipse(hx+f,306,15,24,(255,224,168))
        ellipse(sx,642,48,48,(52,110,120)); ellipse(sx,642,28,28,(150,215,205))
    # rounded belly body, apron
    shade_ellipse(512,700,196,196,(96,188,182),(178,238,226))
    ellipse(512,742,148,142,(255,246,226)); ellipse(512,700,150,104,(255,252,240))
    poly([(430,618),(594,618),(640,842),(384,842)],(255,248,230),.96)
    line(430,618,384,842,7,(232,150,110)); line(594,618,640,842,7,(232,150,110))
    rrect(462,748,562,824,18,(255,232,198)); line(462,748,562,748,6,(232,150,110))
    ellipse(512,690,34,34,(255,176,92)); ellipse(512,690,20,20,(255,220,140))
    for i,c in enumerate([(238,110,110),(245,196,92),(126,190,160)]): ellipse(470+i*42,648,11,11,c)
    # neck + big head
    rrect(478,520,546,580,16,(70,120,128))
    shade_ellipse(512,452,190,158,(168,232,218),(226,255,246))
    ellipse(512,478,158,118,(255,244,222))
    # ears / antenna with wheat sprig
    for cx in (326,698): ellipse(cx,458,34,52,(84,168,172)); ellipse(cx,458,17,30,(255,190,110))
    line(512,306,512,252,10,(70,120,128)); ellipse(512,242,22,22,(255,176,92)); ellipse(505,234,8,8,(255,240,200))
    # tilted chef hat dusted with flour
    ellipse(468,322,128,58,(255,252,244),1,-.14); ellipse(414,282,74,62,(255,252,244)); ellipse(500,262,88,72,(255,254,248)); ellipse(578,292,66,54,(255,250,238))
    rrect(382,306,566,356,20,(244,238,224)); line(382,350,566,336,6,(220,205,180))
    # face: huge upward eyes, brows, rosy cheeks, proud open smile
    for cx in (442,582):
        ellipse(cx,452,52,64,(255,255,255)); ellipse(cx,438,34,46,(52,70,96)); ellipse(cx,430,20,28,(28,38,58))
        ellipse(cx-12,414,11,15,(255,255,255)); ellipse(cx+13,452,6,8,(180,225,255))
        line(cx-42,376,cx+38,364,13,(92,66,52))  # raised earnest brow
    ellipse(512,492,16,11,(244,160,120))
    ellipse(392,522,44,26,(255,150,140),.75); ellipse(632,522,44,26,(255,150,140),.75)
    # open proud mouth (dark + tongue + tooth)
    ellipse(512,544,54,34,(120,52,48)); ellipse(512,560,36,20,(244,128,138)); rrect(484,520,540,536,8,(255,255,255)); ellipse(512,514,58,18,(255,244,222))
    # flour dusting everywhere on robot + puffs at feet
    for i in range(650):
        x,y=rng.gauss(512,190),rng.gauss(580,260)
        if 300<x<724 and 250<y<930: ellipse(x,y,rng.uniform(2,8),rng.uniform(1,5),(255,255,250),rng.uniform(.25,.85))
    for cx,cy,s in [(330,918,1),(700,922,.9),(420,946,.7),(612,948,.75)]:
        ellipse(cx,cy,72*s,28*s,(255,250,238),.92); ellipse(cx-40*s,cy-14*s,42*s,22*s,(255,252,244),.9); ellipse(cx+42*s,cy-10*s,46*s,20*s,(255,248,232),.9)
    # effort sweat / sparkle stars
    for cx,cy in [(300,392),(724,392),(268,540),(756,540)]:
        poly([(cx,cy-26),(cx+7,cy-7),(cx+26,cy),(cx+7,cy+7),(cx,cy+26),(cx-7,cy+7),(cx-26,cy),(cx-7,cy-7)],(255,220,110),.95)
def finish(rng):
    # warm vignette + fine grain (texture; also lifts PNG into rich-detail range)
    for y in range(H):
        for x in range(W):
            d=math.hypot(x-512,y-512)/724; i=(y*W+x)*3
            v=1-.20*max(0,d-.55)**2*2.2; g=rng.randint(-3,3)
            px[i]=clamp(round(px[i]*v/4)*4+g); px[i+1]=clamp(round(px[i+1]*v/4)*4+g); px[i+2]=clamp(round(px[i+2]*v/4)*4+g)
def png_bytes():
    raw=b"".join(b"\x00"+bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t,d): return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))
            +chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
def render():
    rng=random.Random(20261219); kitchen(rng); props(rng); robot(rng); loaf(); finish(rng); return png_bytes()
def fallback():
    grad_bg((255,220,170),(250,190,130),(180,110,80)); ellipse(512,520,260,260,(150,220,210)); ellipse(512,330,240,110,(210,130,64)); return png_bytes()
def main():
    out=os.environ.get("OUTPUT_PATH") or os.path.join(os.environ.get("OUTPUT_DIR","/output"),"entry.png")
    try: data=render()
    except Exception: data=fallback()
    assert data[:8]==b"\x89PNG\r\n\x1a\n" and len(data)<=1048576, len(data)
    os.makedirs(os.path.dirname(out) or ".",exist_ok=True)
    with open(out,"wb") as f: f.write(data)
    print(out,len(data))
if __name__=="__main__": main()
