# Art-Deco-Relief in Schwarz, Gold und Rot - baut die Szene komplett per Python auf (Blender 5.x)
# Alle x/z-Angaben sind Bildpixel der Vorlage (1536 x 768), h = Hoehe zum Betrachter (1.0 = 100 px)
import bpy, math, random
import numpy as np
W,H=1536,768
rr=random.Random(4)
def P(px,pz,h=0): return ((px-W/2)/100,-h,(H/2-pz)/100)
def lin(c):
    if isinstance(c,str): c=[int(c[i:i+2],16) for i in(0,2,4)]
    return tuple((x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
def mix(a,b,t): t=max(0,min(1,t)); return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def grau(z,f=1.0):                                   # Schwarzton der Platten: oben heller, unten fast schwarz
    c=mix(lin((60,58,53)),lin((15,15,13)),(max(z,0)/768)**.62); return tuple(x*f for x in c)

def G(z): return grau(z)[1]/grau(0)[1]                 # Helligkeitsabfall nach unten, steckt im Material
scene=bpy.data.scenes.new("Art-Deco-Relief")
if bpy.context.window: bpy.context.window.scene=scene
cols={}
def col(n):
    if n not in cols: cols[n]=bpy.data.collections.new(n); scene.collection.children.link(cols[n])
    return cols[n]
def mat(name,metal,rough,emis,spec=.5,brush=0,hell=1.0,abfall=False):
    m=bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear(); N,L=nt.nodes.new,nt.links.new
    b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); L(b.outputs[0],o.inputs[0])
    a=N('ShaderNodeVertexColor'); a.layer_name="Col"; g=N('ShaderNodeNewGeometry')
    mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,.6,0); mp.inputs['Scale'].default_value=(1,1,1) if not brush else (3,1,90); L(g.outputs['Position'],mp.inputs[0])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=90 if not brush else 1.6; n.inputs['Detail'].default_value=5; L(mp.outputs[0],n.inputs['Vector'])
    r=N('ShaderNodeMapRange'); L(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.93*hell; r.inputs[4].default_value=1.07*hell
    x=N('ShaderNodeVectorMath'); x.operation='SCALE'; L(a.outputs[0],x.inputs[0]); L(r.outputs[0],x.inputs['Scale'])
    if abfall:
        sx=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sx.inputs[0]); mz=N('ShaderNodeMapRange'); L(sx.outputs['Z'],mz.inputs[0]); mz.inputs[1].default_value=3.84; mz.inputs[2].default_value=-3.84
        rp=N('ShaderNodeValToRGB'); el=rp.color_ramp.elements; st=[0,.02,.06,.13,.25,.4,.6,.8,1]
        while len(el)<len(st): el.new(.5)
        for e_,t_ in zip(el,st): e_.position=t_; q_=G(t_*768); e_.color=(q_,q_,q_,1)
        L(mz.outputs[0],rp.inputs[0]); y=N('ShaderNodeVectorMath'); y.operation='MULTIPLY'; L(x.outputs[0],y.inputs[0]); L(rp.outputs[0],y.inputs[1]); x=y
    L(x.outputs[0],b.inputs['Base Color']); L(x.outputs[0],b.inputs['Emission Color'])
    b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; b.inputs['Emission Strength'].default_value=emis; b.inputs['Specular IOR Level'].default_value=spec
    return m
BLACK=mat("Schwarz matt",0,.5,.26,.07,abfall=True); GOLD=mat("Gold gebuerstet",.55,.34,.50,.5,1); RED=mat("Rot Lack",.0,.36,.36,.15); STEEL=mat("Stahl dunkel",.35,.3,.35); KANTE=mat("Lichtkante",.0,.4,.0,.3,0,6.5,True); KGOLD=mat("Goldkante",.3,.3,.35,.5,0,1.9)

def mesh(name,v,f,c,m,cs,bevel=0,seg=2,smooth=False,ang=.35):
    if m==BLACK: cs=[tuple(k/G(H/2-p[2]*100) for k in q) for q,p in zip(cs,v)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    a=me.color_attributes.new("Col",'FLOAT_COLOR','POINT'); a.data.foreach_set("color",np.array([tuple(q)+(1,) for q in cs],dtype=np.float32).ravel())
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); col(c).objects.link(o); me.materials.append(m)
    if bevel:
        b=o.modifiers.new("Fase",'BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=ang
        if m in(BLACK,GOLD): me.materials.append(KANTE if m==BLACK else KGOLD); b.material=1      # Fasen fangen das Licht
    return o
def area(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
def solid(name,pts,h0,c,m=BLACK,color=None,h=None,bevel=.011,seg=2):
    """Prisma: pts=[(x,z)] oder [(x,z,h)], unten h0. color = Farbe, Liste je Punkt oder Funktion(x,z)"""
    q=[(p[0],p[1],p[2] if len(p)>2 else h) for p in pts]
    if isinstance(color,list): cl=list(color)
    else: cl=[(color or grau)(p[1]) if color is None else (color(p[0],p[1]) if callable(color) else color) for p in q]
    if area([(p[0],p[1]) for p in q])>0: q=q[::-1]; cl=cl[::-1]
    n=len(q); v=[P(*p) for p in q]+[P(p[0],p[1],h0) for p in q]
    f=[tuple(range(n))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    return mesh(name,v,f,c,m,cl+[tuple(x*.8 for x in k) for k in cl],bevel,seg)
def rect(name,x0,z0,x1,z1,h0,h,c,f=1.0,m=BLACK,color=None,bevel=.011):
    return solid(name,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],h0,c,m,color or (lambda x,z:grau(z,f)),h,bevel)
def clip(p,x0=-1e5,x1=1e5,z0=-1e5,z1=1e5):
    for ax,lim,s in((0,x0,1),(0,x1,-1),(1,z0,1),(1,z1,-1)):
        o=[]
        for i in range(len(p)):
            a,b=p[i],p[(i+1)%len(p)]; da,db=(a[ax]-lim)*s,(b[ax]-lim)*s
            if da>=0: o.append(a)
            if da*db<0: t=da/(da-db); o.append(tuple(a[k]+(b[k]-a[k])*t for k in range(len(a))))
        p=o
        if not p: return p
    return p
def disc(name,cx,cz,r,h0,h,c,m,color,bevel=.012,x0=-1e5,x1=1e5,n=160,seg=2):
    p=clip([(cx+r*math.sin(2*math.pi*i/n),cz-r*math.cos(2*math.pi*i/n)) for i in range(n)],x0,x1)
    return solid(name,p,h0,c,m,color,h,bevel,seg)
def revolve(name,cx,cz,prof,c,m,cf,n=160):
    """Drehkoerper um die Blickachse: prof=[(r,h)], cf(r,winkel)->Farbe"""
    v=[];cs=[];f=[]
    for r,h in prof:
        for i in range(n): a=2*math.pi*i/n; v.append(P(cx+r*math.sin(a),cz-r*math.cos(a),h)); cs.append(cf(r,a))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,(j+1)*n+i,(j+1)*n+k,j*n+k))
    return mesh(name,v,f,c,m,cs,smooth=True)

T,B=-260,1030                                         # Platten laufen oben/unten ueber das Bild hinaus
# ---------- Grundplatten
rect("Rueckwand",-700,T,2240,B,-.9,-.6,"Platten",.25,bevel=0)
def platte(name,h,xf):
    """Platte mit weichem Schattenverlauf quer: xf=[(x,Helligkeit)]"""
    n=len(xf); v=[P(x,T,h) for x,_ in xf]+[P(x,B,h) for x,_ in xf]+[P(x,T,-.6) for x,_ in xf]+[P(x,B,-.6) for x,_ in xf]
    f=[(i,n+i,n+i+1,i+1) for i in range(n-1)]+[(0,2*n,3*n,n),(n-1,2*n-1,4*n-1,3*n-1)]
    cs=[tuple(k*q for k in grau(z)) for z in(T,B,T,B) for _,q in xf]
    mesh("Platte "+name,v,f,"Platten",BLACK,cs,.011)
for n_,h,xf in [("A",0,[(-700,.9),(30,.95),(62,.7),(76,.4),(84,.15)]),("B",.08,[(89,1.15),(130,1.15),(290,1.05),(320,.9)]),("C",0,[(324,.3),(331,.7),(338,.9),(346,.8)]),
  ("E",0,[(516,.2),(524,.45),(536,.8),(549,1.0)]),("F",.07,[(551,1.0),(568,.85),(583,.55),(594,.2)]),("H",.02,[(921,.2),(930,.5),(944,.9),(957,1.0)]),("I",.06,[(960,1.0),(976,.85),(989,.5),(999,.2)]),
  ("K",-.02,[(1111,.15),(1121,.45),(1133,.85),(1148,.95)]),("L",.06,[(1268,.95),(1420,.85),(1440,.8),(1455,.75)]),("M",0,[(1460,.12),(1470,.3),(1488,.6),(1520,.8),(2240,.8)])]: platte(n_,h,xf)

# ---------- Medaillon links oben
X0,X1=89.5,319.5; M_="Medaillon"
for i,(cz,r,h,f) in enumerate([(221,189.5,.12,.95),(223,181,.16,.9),(224,176,.21,1.05),(225,165,.27,1.05),(231,146,.35,1.05)]):
    disc(f"Ring {i+1}",206,cz,r,.05,h,M_,BLACK,(lambda x,z,f=f,i=i:grau(z*.8,f*(1+(1.6 if 0<i<4 else 0)*max(0,min(1,(z-300)/60))))),.012,X0,X1)
disc("Ring gross",206,228.5,124,.0,.47,M_,BLACK,lambda x,z:grau(z*.9,.95),.02)
revolve("Mulde",206,223,[(112,.475),(104,.40),(98,.40)],M_,BLACK,lambda r,a:lin((22,17,12)))
def goldring(r,a):
    s=.5+.5*math.cos(a-.35); return mix(lin((150,86,18)),lin((255,214,120)),s**1.3)
revolve("Goldrand",206,222,[(102.5,.38),(102,.54),(100.5,.59),(98.5,.605),(96.5,.59),(95,.55),(93.6,.48)],M_,GOLD,goldring)
FACH=[(0,30,"ffd670"),(30,63,"f7c863"),(63,92,"dfa74f"),(92,111,"b77e36"),(111,152,"70450a"),(152,180,"522d05"),(180,206,"552f05"),(206,250,"5f3807"),(250,275,"85540f"),(275,297,"8f5d17"),(297,328,"ad772b"),(328,341,"b98437"),(341,360,"dba548")]
for i,(a0,a1,c) in enumerate(FACH):                   # Faecher: flacher Kegel aus Facetten
    k=max(2,int((a1-a0)/4)); p=[(206,222)]+[(206+92.5*math.sin(math.radians(a0+(a1-a0)*j/k)),222-92.5*math.cos(math.radians(a0+(a1-a0)*j/k))) for j in range(k+1)]
    v=[P(x,z,.68 if j==0 else .50) for j,(x,z) in enumerate(p)]; c=lin(c)
    mesh(f"Facette {i+1:02d}",v,[(0,j+2,j+1) for j in range(k)],M_,GOLD,[tuple(q*.9 for q in c)]+[tuple(q*1.04 for q in c)]*(k+1))

# ---------- Strahlenkranz links unten
S_="Strahlen"
def ray(i,x0,z0,x1,z1,w,h,f=1.0,base=.07):            # dreieckige Leiste, laeuft spitz zu
    l=math.hypot(x1-x0,z1-z0); nx,nz=-(z1-z0)/l*w/2,(x1-x0)/l*w/2
    v=[P(x0+nx,z0+nz,base),P(x0,z0,base+h),P(x0-nx,z0-nz,base),P(x1+nx*.45,z1+nz*.45,base),P(x1,z1,base+h*.6),P(x1-nx*.45,z1-nz*.45,base)]
    c=mix(lin((92,86,76)),lin((52,49,43)),(z0-440)/320); c=tuple(q*f*3.0 for q in c)
    mesh(f"Strahl {i:03d}",v,[(0,1,4,3),(1,2,5,4),(3,4,5),(2,1,0)],S_,STEEL,[c]*6)
cx,cz=206,625; i=0
for k,z0 in enumerate([442,447,463,480,496,511,525,538,551]):
    t=k/8; ray(i,cx-14-22*t-6,cz-76+66*t,89.8,z0,3.2,.07,.35 if k==0 else 1.5); i+=1
for x,z in [(258,455),(285,488),(319.5,493),(287,578),(89.8,597),(89.8,658),(89.8,669),(89.8,718),(162,749),(228,749),(319.5,695)]:
    l=math.hypot(x-cx,z-cz); ray(i,cx+(x-cx)/l*30,cz+(z-cz)/l*30,x,z,3.0,.07,1.35); i+=1
ray(i,224,716,272,770,2.2,.05,1.2); i+=1
for k in range(74):                                   # kurze Strahlen
    a=math.radians(-28+k*(360/74)+rr.uniform(-2,2)); d=math.degrees(a)%360
    if 285<d<332: continue
    L_=rr.uniform(52,92)*(1.05 if 60<d<120 or 185<d<290 else .9)
    ray(i,cx+29*math.sin(a),cz-29*math.cos(a),cx+L_*math.sin(a),cz-L_*math.cos(a),rr.uniform(1.8,3.2),rr.uniform(.03,.06),rr.choice([.45,.6,.8,1.1,1.3])); i+=1
revolve("Knopf Rand",206,625,[(31.5,.05),(31.5,.30),(30,.34),(28.5,.34),(27.5,.30)],S_,GOLD,lambda r,a:mix(lin((120,66,12)),lin((244,190,110)),(.5+.5*math.cos(a+.3))**1.6))
def knopf(r,a): return mix(lin((138,78,8)),lin((196,126,34)),.5-.5*math.cos(a)*r/28)
revolve("Knopf Mulde",206,625,[(28,.31),(22,.285),(14,.27),(6,.263),(.01,.262)],S_,GOLD,knopf)

# ---------- Leistenfeld mit Goldschraffur und rotem Juwel
D_="Leisten links"
rect("Feld Grund",346,T,516,B,-.6,-.32,D_,.25)
for n_,(x0,x1,h,f) in enumerate([(348,350.2,.03,1.7),(353,360,-.2,.4),(362,364.4,.03,1.7),(367,374,-.2,.4),(376.5,378.8,.03,1.7),(382,389,-.2,.35),(391,393.6,.03,1.6),(397,403,-.2,.4),(405,414,-.06,.75),(415.5,417.5,.06,1.8),(418.5,422,.02,1.5),(423,430.5,.08,2.1),(431.5,433.4,.1,2.3),(436,442,-.2,.25),(444.5,447,.04,1.9),(450,454,-.1,.5),(456,459,-.06,.9),(462,466,-.02,1.0)]):
    rect(f"Leiste {n_+1:02d}",x0,T,x1,633,-.5,h,D_,f)
rect("Schraffur Grund",467.5,T,513,262,-.5,-.18,D_,.2)
for k in range(30):
    z=255-17.45*k
    if z<T: break
    g=lambda x,zz:mix(lin((236,186,100)),lin((150,98,34)),(x-468)/60+(zz)/900)
    solid(f"Schraffur {k+1:02d}",[(468,z),(512.5,z-44),(512.5,z-53.5),(468,z-9.5)],-.2,D_,GOLD,g,.03,.012)
solid("Keil links",[(470,265),(490,245),(490,672),(470,672)],-.4,D_,BLACK,lambda x,z:grau(z*.8,.95),-.02)
solid("Keil Kante",[(490.6,243),(492,241.5),(492,672),(490.6,672)],-.4,D_,BLACK,lambda x,z:grau(z*.5,1.6),.02,.004)
solid("Keil rechts",[(493,241),(512,222),(512,672),(493,672)],-.4,D_,BLACK,lambda x,z:grau(z,.7),-.08)
solid("Stift hell",[(495,237.5),(499,236.5),(498.6,246),(497,245)],-.1,D_,STEEL,lin((190,186,176)),.06,.006)
for k,z in enumerate([296,334,369,403,450,476,512]): 
    revolve(f"Niet {k+1}",497,z,[(2.6,-.09),(2.2,-.05),(1,-.035),(.01,-.03)],D_,BLACK,lambda r,a:grau(300,.9),24)
rect("Boden Juwel",350,632,511,668,-.4,-.12,D_,.45)
for k,z in enumerate([668,703,739,775,811,847]):
    solid(f"Stufe {k+1}",[(348,z,.02),(514,z,.02),(514,z+17,.12),(348,z+17,.12)],-.5,D_,BLACK,[lin((40,38,35)),lin((40,38,35)),lin((66,63,58)),lin((66,63,58))])
revolve("Juwel Fassung",438,569,[(72,-.1),(72,.34),(70.5,.38),(67.5,.38),(65.8,.33)],D_,STEEL,lambda r,a:mix(lin((24,27,28)),lin((190,190,188)),max(0,math.cos(a+.25))**5))
def juwel(q):
    pal={0:["ffb030","b01c00","b00400","9c0300"],1:["7a4a04","440600","4c0000","6e0400"],2:["8a5806","600a00","6c0000","880600"],3:["ffe880","cc3c14","a81005","b00700"]}[q]
    c=[lin(x) for x in pal]; c[0]=tuple(k*(1.9 if q in(0,3) else 1) for k in c[0])
    def f(r,a): t=r/65.5; return mix(c[0],c[1],t/.30) if t<.30 else (mix(c[1],c[2],(t-.30)/.45) if t<.75 else mix(c[2],c[3],(t-.75)/.25))
    return f
for q in range(4):
    v=[];cs=[];f=[]; R_=[.01,5,10,15,20,28,38,50,60,65.5]; n=24
    for r in R_:
        for j in range(n+1): a=math.pi/2*(q+j/n); v.append(P(438+r*math.sin(a),569-r*math.cos(a),.36+.10*(1-(r/65.5)**2))); cs.append(juwel(q)(r,a))
    for b in range(len(R_)-1):
        for j in range(n): f.append((b*(n+1)+j,b*(n+1)+j+1,(b+1)*(n+1)+j+1,(b+1)*(n+1)+j))
    mesh(f"Juwel {q+1}",v,f,D_,RED,cs,smooth=True)

# ---------- Mittelfeld: Winkel, Lamellen, goldener Pfeil
C_="Mitte"; A0,A1,XM=598,917.5,760
rect("Mitte Grund",595,T,920,B,-.7,-.45,C_,.2)
rect("Mitte Platte",A0,T,899,322,-.5,.0,C_,1.0); rect("Mitte Randstreifen",900.5,T,A1,322,-.5,-.08,C_,.45)
def winkel(name,za,zb,h,fl,fr,k=1.86,zmax=321,hr=None,base=-.3,m=BLACK):
    for s,f in((-1,fl),(1,fr)):
        p=[(XM,za),(XM,zb),(XM+s*220,zb+k*220),(XM+s*220,za+k*220)]
        p=clip(p,A0,A1,-1e5,zmax)
        solid(f"{name} {'L' if s<0 else 'R'}",p,base,C_,m,(lambda x,z,f=f:grau(z*.75,f)),h if s<0 or hr is None else hr,.014)
winkel("Winkel Grund",-44,600,.0,.05,.04)
winkel("Winkel 1",-40,-26,.30,1.6,.75,zmax=280)
winkel("Winkel 2",-14,24,.42,3.0,.8,zmax=280)
winkel("Winkel 3a",37,56,.22,.75,.55); winkel("Winkel 3b",56,87,.27,.62,.62)
winkel("Winkel 4a",103,119,.13,.55,.4); winkel("Winkel 4b",119,149,.18,.6,.45)
winkel("Winkel 5",165,420,.04,.5,.12)
for k,z in enumerate([323,345,366,388,410,431]):
    f=lambda x,zz:lin((150,143,130))
    rect(f"Lamelle {k+1}",A0,z-.9,A1,z+1.1,-.4,.06,C_,m=STEEL,color=f,bevel=.004)
    if k<5:
        solid(f"Lamellenkeil {k+1}",[(604,z+3),(623,z+3),(604,z+17)],-.42,C_,BLACK,lin((58,55,50)),-.15,.004)
        rect(f"Lamellengrund {k+1}",A0,z+2,A1,z+20,-.44,-.36,C_,.28)
rect("Mitte unten",A0,433,A1,B,-.5,-.22,C_,.75)
# goldener Pfeil: zwei geneigte Flaechen mit Grat in der Mitte
g1=[lin((250,202,106)),lin((204,146,64)),lin((92,52,12)),lin((146,94,32))]
solid("Pfeil L",[(XM,219,.86),(XM,443,.86),(A0,703,.50),(A0,517,.50)],-.25,C_,GOLD,g1,bevel=.012)
g2=[lin((140,82,24)),lin((74,38,5)),lin((48,22,1)),lin((66,34,4))]
solid("Pfeil R",[(XM,219,.86),(XM,443,.86),(A1,703,.50),(A1,517,.50)],-.25,C_,GOLD,g2,bevel=.012)
solid("Pfeil Fase L",[(XM,444,.80),(XM,478,.62),(A0,738,.30),(A0,704,.46)],-.25,C_,GOLD,[lin((58,22,0)),lin((52,20,0)),lin((84,46,8)),lin((92,50,8))],bevel=.008)
solid("Pfeil Fase R",[(XM,444,.80),(XM,478,.62),(A1,738,.30),(A1,704,.46)],-.25,C_,GOLD,[lin((176,108,30)),lin((160,94,24)),lin((132,74,16)),lin((150,86,20))],bevel=.008)
solid("Innenwinkel L",[(XM,479,.52),(XM,513,.42),(621,734,.22),(A0,745,.20),(A0,739,.26)],-.3,C_,BLACK,[lin((74,71,66)),lin((92,88,82)),lin((72,69,64)),lin((60,58,54)),lin((66,64,59))])
solid("Innenwinkel R1",[(XM,479,.52),(XM,513,.50),(896,733,.26),(A1,744,.20),(A1,739,.26)],-.3,C_,BLACK,lin((13,13,11)))
solid("Innenwinkel R2",[(XM,514,.50),(XM,547,.40),(881,744,.20),(895,734,.26)],-.3,C_,BLACK,[lin((40,39,35)),lin((34,33,30)),lin((26,26,23)),lin((30,29,26))])
rect("Treppe Grund",A0+4,480,A1-3,B,-.4,-.2,C_,.12)
solid("Treppe Spitze",[(XM-.5,555,-.02),(XM-.5,582,.08),(740,582,.08)],-.3,C_,BLACK,lin((52,50,46)))
solid("Treppe Spitze R",[(XM+.5,555,-.02),(XM+.5,582,.08),(780,582,.08)],-.3,C_,BLACK,lin((26,25,22)))
for k,z in enumerate([615,647,679,711,742]):
    w=(z-540)*.63; zz=[lin((14,14,12)),lin((14,14,12)),lin((86,82,75)),lin((86,82,75))]
    solid(f"Treppe {k+1}",[(XM-w+10,z-20,-.16),(XM+w-10,z-20,-.16),(XM+w,z,.04+.01*k),(XM-w,z,.04+.01*k)],-.35,C_,BLACK,zz)
solid("Sockel",[(602,747,.1),(914,747,.1),(911,764,.2),(605,764,.2)],-.3,C_,BLACK,[lin((46,44,40))]*2+[lin((84,81,75))]*2)
solid("Sockel 2",[(602,768,.1),(914,768,.1),(911,785,.2),(605,785,.2)],-.3,C_,BLACK,[lin((40,38,35))]*2+[lin((70,67,62))]*2)

# ---------- Stelen rechts der Mitte
R_="Stelen"
rect("Stelen Grund",999,T,1112,B,-.6,-.22,R_,.55); rect("Stelen Grund 2",1148,T,1268,B,-.6,-.16,R_,.65)
def stele(i,x0,x1,zl,zr,h,f,m=BLACK,c=None): solid(f"Stele {i:02d}",[(x0,zl),(x1,zr),(x1,B),(x0,B)],-.5,R_,m,c or (lambda x,z:grau(max(z,0)*.75,f*1.3)),h,.010)
for i,a in enumerate([(1002,1014,8,36,-.02,.45),(1015,1024,70,90,-.14,.3),(1024.6,1026.6,64,64,.06,2.0),(1028,1037,100,140,-.10,.4),(1038,1046.5,166,153,.0,.7),(1047,1048.6,152,152,.06,1.8),(1063.5,1075,T,T,.12,1.75),(1076.5,1087,T,T,.0,.75),(1088.4,1090.6,T,T,.08,1.8),(1095.5,1105,12,-2,.04,.8),(1105.6,1107.6,T,T,.09,1.9),(1110,1121,40,52,-.12,.4),(1122,1124,55,56,-.02,.5),
    (1150,1152,61,61,.04,1.4),(1161.5,1170,53,38,.06,1.35),(1175,1184,18,4,.10,1.6),(1187,1197.5,T,T,.14,1.85),(1199,1208,T,T,.20,2.3),(1212,1220,8,22,.0,.55),(1224,1230.5,47,47,.02,.8),(1234,1241.5,79,79,.04,1.0),(1250,1258,298,308,.02,1.15)]): stele(i+1,*a)
stele(30,1152.4,1156,61,61,.07,1,GOLD,lambda x,z:mix(lin((186,112,30)),lin((92,46,6)),z/500))
# goldener Kristall
solid("Kristall L",[(1057,542,.62),(1057,639,.62),(1014,602,.34)],-.1,R_,GOLD,[lin((190,140,68)),lin((140,90,30)),lin((156,104,42))],bevel=.01)
solid("Kristall R",[(1057,542,.62),(1057,639,.62),(1093,601,.34)],-.1,R_,GOLD,[lin((96,56,14)),lin((78,42,8)),lin((84,46,10))],bevel=.01)
for k in range(8):
    z=29.5*k; a,b=mix(lin((104,60,12)),lin((118,68,12)),k/5),mix(lin((96,54,9)),lin((112,64,10)),k/5)
    solid(f"Schaft L{k+1}",[(1014,602+z,.24),(1057,639+z,.46),(1057,667.5+z,.47),(1014,630.5+z,.25)],-.1,R_,GOLD,[a,a,b,b],bevel=.007)
    if k<4: solid(f"Schaft R{k+1}",[(1057,639+z,.46),(1093,601+z,.22),(1093,629.5+z,.23),(1057,667.5+z,.47)],-.1,R_,GOLD,[lin((66,34,4)),lin((58,29,2)),lin((54,26,2)),lin((62,30,3))],bevel=.007)
# rotes Zopfband mit Goldspitze
Z_="Zopfband"
solid("Band Grund",[(1211,268),(1246.5,303),(1246.5,765),(1211,722)],-.3,Z_,RED,lambda x,z:lin((38,4,2)),.06)
solid("Band Spitze",[(1211,267),(1225.5,244),(1246.5,275),(1246.5,303),(1229,270),(1220,262)],-.2,Z_,GOLD,lambda x,z:mix(lin((236,140,40)),lin((180,76,8)),(z-244)/50),.24,.012)
zk=0; z=272.0
while z<740:
    lo=lambda x:722+(x-1211)*1.21-3
    p=[(1212,z),(1220,z+.5),(1225,z+7),(1219.5,z+14.2),(1212,z+14.8)]
    if z+15<lo(1212): solid(f"Schuppe A{zk:02d}",[(x,q,.2 if x>1213 else .12) for x,q in p],.0,Z_,RED,lambda x,q:mix(lin((92,4,3)),lin((150,10,6)),(x-1212)/13),bevel=.008)
    p=[(1230,z+7),(1234.5,z+13),(1230.5,z+20.5),(1226,z+14)]
    if z+20<lo(1230) and z>276: solid(f"Schuppe B{zk:02d}",[(x,q,.26) for x,q in p],.0,Z_,RED,lin((140,8,5)),bevel=.018)
    p=[(1236,z+16),(1246,z+6),(1246,z+17),(1236,z+28)]
    if z+28<lo(1240) and z>300: solid(f"Schuppe C{zk:02d}",[(x,q,.22 if x<1240 else .1) for x,q in p],.0,Z_,RED,lin((78,5,3)),bevel=.012)
    z+=15.5; zk+=1
solid("Band Kante",[(1211,723.5),(1246.5,766.5),(1246.5,B),(1211,B)],-.3,Z_,BLACK,lambda x,z:grau(z,.8),.05)

# ---------- Obelisk rechts
O_="Obelisk"; Q0,Q1,QM=1268.5,1420,1344.5
solid("Spitze L",[(QM,75,.72),(QM,202,.72),(Q0,202,.42)],.0,O_,GOLD,[lin((255,216,118)),lin((234,172,80)),lin((226,164,72))],bevel=.012)
solid("Spitze R",[(QM,75,.72),(QM,202,.72),(Q1,202,.42)],.0,O_,GOLD,[lin((150,92,26)),lin((122,70,16)),lin((104,58,12))],bevel=.012)
solid("Block L",[(QM,203.5,.70),(QM,349,.70),(Q0,349,.40),(Q0,203.5,.40)],.0,O_,BLACK,[lin((62,60,55)),lin((44,42,38)),lin((40,39,35)),lin((58,56,51))])
solid("Block R",[(QM,203.5,.70),(QM,349,.70),(Q1,349,.40),(Q1,203.5,.40)],.0,O_,BLACK,[lin((28,27,23)),lin((21,20,17)),lin((19,18,15)),lin((25,24,20))])
rect("Lamellenkern",Q0+1,350,Q1-1,714,.0,.10,O_,.12)
SL=[(353,369),(375,393),(399,416),(422,439),(445,462),(468,485),(491,508),(514,528),(534,547),(553,566),(572,585),(591,604),(610,622),(628,641),(647,660),(666,678),(685,697),(703,715)]
for k,(a,b) in enumerate(SL):
    d=max(.62,1-k*.022); c=[tuple(q*d for q in lin((34,32,29)))]*2+[tuple(q*d for q in lin((78,75,68)))]*2
    solid(f"Lamelle O{k+1:02d}",[(Q0,a,.22),(Q1,a,.22),(Q1,b,.36),(Q0,b,.36)],.0,O_,BLACK,c,bevel=.009)
for a,b in((353,508),(647,678)): rect(f"Mittelnaht {a}",1344.6,a,1345.5,b,.2,.372,O_,color=lambda x,z:lin((12,12,10)),bevel=0)
def kugel(n_,x,z,r,m,c0,c1,h=.40):
    pr=[(r*math.cos(t),h+r/100*.9*math.sin(t)) for t in np.linspace(0,math.pi/2-.02,14)]
    revolve(n_,x,z,[(r,.2)]+pr,O_,m,lambda q,a:mix(c0,c1,.5+.5*math.cos(a+.7)*q/r),48)
for k,(x,z,r) in enumerate([(1343.7,529,6),(1344.7,549,6),(1344.7,624,6),(1344.7,698,6.3)]): kugel(f"Goldperle {k+1}",x,z,r,GOLD,lin((70,36,4)),lin((220,164,84)))
revolve("Roter Knopf",1345,579,[(12.3,.2),(12.3,.46),(11.4,.50),(10,.515),(5,.52),(.01,.52)],O_,RED,lambda q,a:mix(lin((200,14,6)),lin((236,72,24)),max(0,math.cos(a+.6))**2*(q>10)),64)

# ---------- Licht, Kameras, Render
from mathutils import Vector
def sonne(n,d,e,ang,c):
    l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.angle=ang; l.color=c; o=bpy.data.objects.new(n,l); col("Licht und Kamera").objects.link(o)
    o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler(); o.location=Vector(d)*8
sonne("Hauptlicht",(-.50,-.72,.62),2.1,.14,(1,.97,.92)); sonne("Streiflicht",(-.62,-.16,.70),4.2,.10,(1,.95,.87))
w=bpy.data.worlds.new("Welt Relief"); scene.world=w
if not w.node_tree: w.use_nodes=True
bg=next((n for n in w.node_tree.nodes if n.type=='BACKGROUND'),None)
if bg: bg.inputs[0].default_value=(.9,.95,1,1); bg.inputs[1].default_value=.04
def kamera(n,breite,x,z):
    c=bpy.data.cameras.new(n); c.type='ORTHO'; c.ortho_scale=breite/100; c.clip_end=100; o=bpy.data.objects.new(n,c); col("Licht und Kamera").objects.link(o)
    o.location=((x-W/2)/100,-12,(H/2-z)/100); o.rotation_euler=(math.pi/2,0,0); return o
cam=kamera("Kamera",1536,768,384); cam2=kamera("Kamera Ultrawide",1790,768,384)
uw=bpy.data.scenes.new("Relief Ultrawide 3440x1440")
for c_ in cols.values(): uw.collection.children.link(c_)
uw.world=w
for s,c,(rx,ry,pc) in((scene,cam,(1536,768,250)),(uw,cam2,(3440,1440,100))):
    s.camera=c; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=rx,ry,pc
    s.cycles.samples=512; s.cycles.use_denoising=True; s.cycles.max_bounces=6
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
for win in (bpy.context.window_manager.windows if bpy.context.window_manager else []):
    for ar in win.screen.areas:
        if ar.type=='VIEW_3D': ar.spaces[0].region_3d.view_perspective='CAMERA'
