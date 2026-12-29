# Glasbloecke: schwarze Rahmen, orange Glaskoerper, Rauten und Farbspritzer (Blender 5.x)
# x/z-Angaben sind Bildpixel der Vorlage (1536 x 768), h = Hoehe zum Betrachter (1.0 = 100 px).
# Kamera steht rechts unterhalb und wird per Objektivverschiebung (Shift) ausgeglichen: Fronten bleiben rechtwinklig,
# rechte Seiten und Unterkanten werden sichtbar.
import bpy, math, random
import numpy as np
W,H=1536,768; D=40.0; OX,OZ=22.0,-9.0
rr=random.Random(3)
def P(px,pz,h=0):
    x,z=(px-W/2)/100,(H/2-pz)/100; t=h/D; return (x+(OX-x)*t,-h,z+(OZ-z)*t)
def lin(c):
    if isinstance(c,str): c=[int(c[i:i+2],16) for i in(0,2,4)]
    if isinstance(c,(int,float)): c=(c,c*.985,c*.95)
    return tuple((x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
def mix(a,b,t): t=max(0,min(1,t)); return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def mal(c,f): return tuple(x*f for x in c)

scene=bpy.data.scenes.new("Glasbloecke")
if bpy.context.window: bpy.context.window.scene=scene
cols={}
def col(n):
    if n not in cols: cols[n]=bpy.data.collections.new(n); scene.collection.children.link(cols[n])
    return cols[n]
def neu(n):
    m=bpy.data.materials.new(n)
    if not m.node_tree: m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear(); return m,nt.nodes.new,nt.links.new
def m_flach():                                         # Farbe pur, Alpha aus der Vertexfarbe
    m,N,L=neu("Farbe flach"); a=N('ShaderNodeVertexColor'); a.layer_name="Col"; e=N('ShaderNodeEmission'); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); o=N('ShaderNodeOutputMaterial')
    L(a.outputs[0],e.inputs[0]); L(a.outputs[1],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
def m_koerper(n,emis,rough,spec,hell=1,diff=1.0,coat=0,korn=.1):
    m,N,L=neu(n); a=N('ShaderNodeVertexColor'); a.layer_name="Col"; g=N('ShaderNodeNewGeometry')
    t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=7; t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.7; L(g.outputs['Position'],t.inputs['Vector'])
    r=N('ShaderNodeMapRange'); L(t.outputs[0],r.inputs[0]); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=(1-korn)*hell; r.inputs[4].default_value=(1+korn)*hell
    x=N('ShaderNodeVectorMath'); x.operation='SCALE'; L(a.outputs[0],x.inputs[0]); L(r.outputs[0],x.inputs['Scale'])
    y=N('ShaderNodeVectorMath'); y.operation='SCALE'; L(x.outputs[0],y.inputs[0]); y.inputs['Scale'].default_value=diff
    b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); L(y.outputs[0],b.inputs['Base Color']); L(x.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emis
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08; L(b.outputs[0],o.inputs[0]); return m
FLACH=m_flach(); STEIN=m_koerper("Schiefer",.50,.45,.22); KANTE=m_koerper("Schiefer Kante",.45,.35,.4,2.3); GLAS=m_koerper("Glas orange",.82,.16,.35,1,.22,.18,.03); GKANTE=m_koerper("Glas Kante",.95,.2,.4,1.25,.3,.2,.02); LACK=m_koerper("Lack",.72,.3,.35,1,.45,0,.03)

def mesh(name,v,f,c,m,cs,fase=0,m2=None,seg=3,ecken=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    a=me.color_attributes.new("Col",'FLOAT_COLOR','CORNER' if ecken else 'POINT'); a.data.foreach_set("color",np.array([tuple(q)+((1,) if len(q)==3 else ()) for q in cs],dtype=np.float32).ravel())
    o=bpy.data.objects.new(name,me); col(c).objects.link(o); me.materials.append(m)
    if fase:
        b=o.modifiers.new("Fase",'BEVEL'); b.width=fase; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=.6
        if m2: me.materials.append(m2); b.material=1
    return o
def flaeche_(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
def platte(name,p,h,th,c,m,farbe,fase=.02,m2=None,seite=.45,sf=None):
    """Prisma aus Bildpunkten p, Front auf h, Dicke th. farbe(x,z) oder Farbe"""
    f_=farbe if callable(farbe) else (lambda x,z:farbe)
    if flaeche_(p)>0: p=p[::-1]
    n=len(p); v=[P(x,z,h) for x,z in p]; back=[(a[0],a[1]+th,a[2]) for a in v]; cs=[f_(x,z) for x,z in p]
    sc=[(sf(x,z) if sf else mal(f_(x,z)[:3],seite)) for x,z in p]; ec=list(cs)
    for i in range(n): k=(i+1)%n; ec+=[sc[i],mal(sc[i],.55),mal(sc[k],.55),sc[k]]
    return mesh(name,v+back,[tuple(range(n))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],c,m,ec,fase,m2,ecken=True)
def rund(x0,z0,x1,z1,r=4,k=4):
    o=[]
    for cx,cz,a0 in((x1-r,z0+r,-90),(x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180)):
        for i in range(k+1): a=math.radians(a0+90*i/k); o.append((cx+r*math.cos(a),cz+r*math.sin(a)))
    return o
def clip(p,x0,x1,z0,z1):
    for ax,l,s in((0,x0,1),(0,x1,-1),(1,z0,1),(1,z1,-1)):
        o=[]
        for i in range(len(p)):
            a,b=p[i],p[(i+1)%len(p)]; da,db=(a[ax]-l)*s,(b[ax]-l)*s
            if da>=0: o.append(a)
            if da*db<0: t=da/(da-db); o.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        p=o
        if not p: return p
    return p
def fleck(name,p,h,c,a=1.0,cn="Spritzer",farbe2=None):
    if len(p)<3: return
    if flaeche_(p)>0: p=p[::-1]
    zs=[q[1] for q in p]; z0,z1=min(zs),max(zs); f2=farbe2 or c
    mesh(name,[P(x,z,h) for x,z in p],[tuple(range(len(p)))],cn,FLACH,[mix(c,f2,(z-z0)/max(1,z1-z0))+(a,) for x,z in p])
zaehler=0
def nr(): 
    global zaehler; zaehler+=1; return f"{zaehler:03d}"

# ---------- Hintergrund
VERLAUF=[(-60,232),(0,227),(100,218),(200,203),(300,176),(370,140),(400,112),(500,78),(600,48),(700,27),(768,17),(830,12)]
def hg(x,z):
    v=float(np.interp(z,[q[0] for q in VERLAUF],[q[1] for q in VERLAUF])); r=abs(x-740)/900
    v*=1.02-.05*r*r-.03*r; u=max(0,1-math.hypot((x-700)/620,(z-430)/260)); v+=u*(70 if z<520 else 70*max(0,1-(z-520)/260))
    if x>1000: v*=1-.30*max(0,min(1,(x-1000)/450))*max(0,min(1,(z-380)/150))
    return lin((v,v*.985,v*.945))
nx,nz=120,70; v=[];cs=[]
for j in range(nz+1):
    for i in range(nx+1): x=-220+1976*i/nx; z=-80+930*j/nz; v.append(P(x,z,-1.6)); cs.append(hg(x,z)+(1,))
mesh("Hintergrund",v,[(j*(nx+1)+i,(j+1)*(nx+1)+i,(j+1)*(nx+1)+i+1,j*(nx+1)+i+1) for j in range(nz) for i in range(nx)],"Hintergrund",FLACH,cs)
def kreis(cx,cz,r,n=64,rz=None): return [(cx+r*math.cos(2*math.pi*i/n),cz+(rz or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
fleck("Sonnenscheibe",kreis(818,100,140,128),-1.5,lin((255,255,254)),1,"Hintergrund")
def blob(cx,cz,r,un=.25,n=40,ex=1.0,rot=0):
    ph=[rr.uniform(0,6.28) for _ in range(4)]; am=[un*rr.uniform(.4,1)/(k+1)**.6 for k in range(4)]; o=[]
    for i in range(n):
        a=2*math.pi*i/n; q=r*(1+sum(am[k]*math.sin((k+2)*a+ph[k]) for k in range(4))); x,z=q*math.cos(a)*ex,q*math.sin(a); o.append((cx+x*math.cos(rot)-z*math.sin(rot),cz+x*math.sin(rot)+z*math.cos(rot)))
    return o
hh=-1.4
def weich(p,n=3):                                       # Ecken abrunden (Chaikin)
    for _ in range(n): p=[q for i in range(len(p)) for a,b in((p[i],p[(i+1)%len(p)]),) for q in((a[0]*.8+b[0]*.2,a[1]*.8+b[1]*.2),(a[0]*.2+b[0]*.8,a[1]*.2+b[1]*.8))]
    return p
def spritz(p,c,a,f2=None,h=None):
    global hh
    if 4<len(p)<20: p=weich(p)
    hh+=.0016; fleck("Fleck "+nr(),p,hh if h is None else h,lin(c),a,"Spritzer",lin(f2) if f2 else None)
# graue Tuscheflecken
for cx,cz,r,g,a,ex in [(1085,60,46,150,.5,.7),(1130,95,60,165,.45,1.6),(1215,75,46,160,.45,.5),(1290,165,60,165,.4,1),(1230,300,70,175,.45,1),(1290,250,60,185,.4,1),(1400,330,60,165,.3,1.1),(370,200,36,70,.75,1),(345,205,26,95,.7,.8),(300,320,34,85,.8,1.3),(335,330,38,50,.85,1),(290,290,26,120,.6,.9),(330,430,24,40,.8,.9),(370,480,62,85,.45,1.3),(330,470,40,80,.5,1),(430,580,60,110,.35,1.4),(380,620,50,80,.3,1.2),(480,600,60,120,.4,1.4),(640,95,34,175,.7,.8),(635,60,22,185,.6,1),(740,700,42,42,.7,1.3),(590,690,40,48,.5,1.2),(700,690,30,40,.6,1),(1210,600,34,22,.85,1),(1060,600,40,140,.5,1.2),(1030,590,30,180,.6,1),(470,150,16,150,.3,1)]:
    spritz(blob(cx,cz,r,.32,ex=ex),g,a,g*.8)
for p in ([(400,440),(462,430),(462,532),(438,530),(430,500),(410,490)],[(396,395),(462,395),(462,440),(396,440)],[(462,540),(500,540),(500,562),(462,560)],[(1000,577),(1045,577),(1040,592),(1015,600),(1000,596)]): spritz(p,(228,226,224),.95)
for x0,z0,x1,z1,w,a in [(1190,150,1350,0,14,.35),(1230,130,1400,0,5,.4),(1215,360,1410,255,1.5,.7),(1230,180,1330,290,3,.4),(560,430,440,440,8,.25)]:
    dx,dz=x1-x0,z1-z0; l=math.hypot(dx,dz); nx_,nz_=-dz/l*w/2,dx/l*w/2; spritz([(x0+nx_,z0+nz_),(x1+nx_,z1+nz_),(x1-nx_,z1-nz_),(x0-nx_,z0-nz_)],150,a)
# orange Farbflecken
O1,O2,O3,RO="ffa417","ff8a12","ffb938","f0560e"
for p,c,f2,a in [([(1126,226),(1165,226),(1215,300),(1186,345),(1126,345)],"f2640f","e04c06",1),([(1165,226),(1222,228),(1262,262),(1282,284),(1243,308),(1205,300),(1165,262)],"ffab25","ffb740",.95),([(1200,248),(1216,236),(1236,252),(1222,275),(1204,266)],"f4500e","f4500e",1),([(1222,275),(1234,262),(1246,268),(1232,286),(1220,284)],"f4500e","f4500e",1),([(1188,226),(1206,226),(1208,240),(1196,244)],"f5922a","f5922a",1),([(1175,280),(1194,272),(1210,296),(1196,304)],"f68a1e","f68a1e",.95),
 ([(1192,140),(1204,140),(1206,156),(1196,164)],"ffb027","ffa417",1),([(1180,392),(1250,372),(1298,386),(1272,413),(1240,438),(1212,418),(1190,412)],"ffa61f","ffb840",1),([(1212,402),(1236,390),(1252,400),(1226,420)],"e8820f","e8820f",.9),([(1190,388),(1220,384),(1212,406),(1188,412)],"f08c14","e87a0c",.95),([(1266,436),(1300,424),(1330,436),(1314,456),(1280,454)],"f39a1c","dd7f10",1),([(1318,425),(1331,438),(1318,452),(1306,440)],"ffab22","ffab22",1),
 ([(1072,600),(1084,560),(1100,547),(1160,548),(1178,570),(1166,596),(1156,600),(1146,588),(1124,608),(1096,606)],"ff9a18","ffb42c",1),([(1100,547),(1118,547),(1108,575),(1098,604),(1084,594)],"ffb136","ffb136",.7),
 ([(594,140),(622,114),(640,135),(636,170),(642,262),(612,268),(612,170)],"ff9a18","f07a10",1),([(636,160),(652,148),(666,162),(660,262),(640,262)],"f58b1c","e06a08",1),([(634,160),(652,152),(664,164),(650,178)],"f4520e","f4520e",1),([(612,225),(630,236),(622,262),(612,270)],"f2b02c","f2a01c",.9),([(637,330),(650,325),(660,336),(650,348),(637,350)],"f77a1a","f77a1a",1),
 ([(893,627),(948,627),(948,712),(925,716),(900,705)],"d94a08","c83c04",1),([(1010,75),(1040,66),(1036,104),(1010,104)],"ffa52a","ffd070",.8),([(970,203),(998,203),(998,214),(970,214)],"ffb52c","ffa01c",1)]: spritz(p,c,a,f2)
for cx,cz,r,c,a in [(1225,262,34,"ffd48a",.45),(1190,330,20,"f2c050",.8),(372,358,22,"f2a868",.6),(352,346,15,"f7c08c",.45),(388,372,13,"ff9d50",.6),(310,435,16,"b86a2c",.6),(1255,330,20,"e8e0d8",.5)]: spritz(blob(cx,cz,r,.35),c,a)

# ---------- Schieferbloecke
B_="Schiefer"
def schraffur(name,x0,z0,x1,z1,h,ton,k):
    """gemalte Struktur: schraege Flaechen und feine Kratzer, auf die Front begrenzt"""
    g=0; m=2.5; X0,X1,Z0,Z1=x0+m,x1-m,z0+m,z1-m; w=x1-x0; hh_=z1-z0; v=[];f=[];cs=[]
    def add(p,c,a):
        nonlocal g
        p=clip(p,X0,X1,Z0,Z1)
        if len(p)<3: return
        if flaeche_(p)>0: p=p[::-1]
        g+=1; b=len(v); v.extend(P(x,z,h+.0025+.0006*g) for x,z in p); f.append(tuple(range(b,b+len(p)))); cs.extend(c+(a,) for _ in p)
    for _ in range(k):                                  # Flaechen
        s=rr.choice([1,1,1,-1]); cx,cz=rr.uniform(x0,x1),rr.uniform(z0,z1); l=rr.uniform(.4,1.5)*max(w,hh_)/2; b=rr.uniform(.08,.42)*min(w,hh_); ux,uz=.707,-.707*s
        t=ton*rr.choice([.45,.6,.75,1.2,1.35,1.55]); add([(cx-ux*l-uz*b*.5,cz-uz*l+ux*b*.5),(cx+ux*l-uz*b*.5,cz+uz*l+ux*b*.5),(cx+ux*l+uz*b*.5,cz+uz*l-ux*b*.5),(cx-ux*l+uz*b*.5,cz-uz*l-ux*b*.5)],lin(min(235,t)),rr.uniform(.25,.6))
    for _ in range(int(k*1.5)):                         # Kratzer
        an=math.radians(rr.choice([-45,-45,-52,-38,45,0,90])+rr.uniform(-6,6)); cx,cz=rr.uniform(x0,x1),rr.uniform(z0,z1); l=rr.uniform(.12,.55)*max(w,hh_); b=rr.uniform(.35,1.0); ux,uz=math.cos(an),math.sin(an)
        t=rr.choice([ton*.25,ton*.3,min(240,ton*1.8+30),min(240,ton*1.6+20)]); add([(cx-ux*l,cz-uz*l),(cx+uz*b,cz-ux*b),(cx+ux*l,cz+uz*l),(cx-uz*b,cz+ux*b)],lin(t),rr.uniform(.3,.7))
    if v: mesh(name,v,f,"Struktur",FLACH,cs)
def block(name,x0,z0,x1,z1,h,th,ton,k=None,r=4,kante=True):
    f=lambda x,z:mix(lin(ton*1.14),lin(ton*.80),((x-x0)/(x1-x0)*.35+(z-z0)/(z1-z0)*.65))
    platte(name,rund(x0,z0,x1,z1,r),h,th,B_,STEIN,f,.016,KANTE if kante else None,.16)
    if k is None: k=max(3,int((x1-x0)*(z1-z0)/900))
    if k: schraffur(name+" Struktur",x0,z0,x1,z1,h,ton,k)
for i,q in enumerate([(640,250,884,430,-.35,.4,9),(612,395,700,560,-.4,.3,9),(858,150,1010,560,-.35,.4,8),(996,380,1192,560,-.35,.35,12),(655,415,890,610,-.3,.3,8),(1100,222,1135,390,-.3,.3,9),(860,560,925,630,-.35,.3,9),(404,388,660,434,-.3,.3,13)]): block(f"Grund {i+1}",*q,k=2,kante=False)
for q in [("Block links",298,262,374,338,.05,.42,50),("Saeule oben",664,129,731,205,.05,.35,56),("Saeule unten",664,208,734,262,.03,.33,44),("Block dunkel Mitte",739,167,862,250,-.05,.25,28),("Block oben 1",766,48,857,119,.35,.45,66),("Block oben 2",766,125,857,217,.42,.45,122),
 ("Block gross oben",866,60,990,187,.72,.42,138),("Block klein 1",1012,106,1050,168,.05,.2,30),("Block klein 2",1010,173,1048,213,.02,.2,24),("Block breit",1056,127,1190,213,.25,.2,56),("Block breit Ende",1206,161,1247,214,.10,.3,42),
 ("Block hell",884,218,960,330,.45,.35,150),("Block hell unten",884,335,960,384,.45,.35,86),("Block Mitte rechts",964,221,1104,381,.35,.3,72),("Block klein 3",1124,227,1163,273,.0,.2,38),("Block Reihe 1",1110,341,1168,382,.15,.2,74),("Block Reihe 2",1173,341,1270,384,.20,.2,80),("Block Reihe 0",1192,328,1250,342,.0,.2,40),
 ("Block unter Rahmen",1009,432,1083,481,.10,.2,80),("Block unter Rahmen dunkel",1000,386,1083,430,.05,.2,17),("Block links unten",461,436,600,542,.15,.3,46),("Block links unten 2",602,468,660,542,.18,.3,66),("Block links unten 3",602,437,656,465,.10,.2,26),
 ("Block tief 1",498,545,597,606,.10,.3,27),("Block tief 2",604,547,645,587,.10,.2,72),("Block tief 3",606,591,659,665,.15,.25,30),("Block grau unten",798,640,874,696,.10,.2,118),("Block grau Seite",850,574,876,641,.06,.2,74),("Block ganz unten",807,699,879,727,.02,.3,18),
 ("Reihe tief 1",920,497,959,543,-.02,.2,44),("Reihe tief 2",961,497,1028,543,.02,.2,62),("Reihe tief 3",1030,484,1186,545,-.05,.2,27),("Reihe tief 4",1190,472,1250,545,.02,.25,34),("Block rechts frei",1267,472,1361,523,.15,.25,24),("Fuss 1",925,547,960,625,-.02,.2,15),("Fuss 2",962,547,1000,625,.0,.2,24),("Fuss 3",1001,546,1096,577,-.08,.2,28),("Oranger Sockel",678,418,852,667,.10,.3,25)]: block(*q)
fleck("Schattenstreifen",[(463,438),(598,438),(598,461),(463,461)],.17,lin(12),.8,"Struktur")
def rahmen(name,x0,z0,x1,z1,b,s,h,tiefe,ton,rb=5):
    """Rahmen: helle Frontleiste, schraege Innenwand, dunkler Boden"""
    platte(name+" Koerper",rund(x0,z0,x1,z1,rb),h-.02,.5,B_,STEIN,lin(ton*.35),.014,None,.4)
    a=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]; i=[(x0+b,z0+b),(x1-b,z0+b),(x1-b,z1-b),(x0+b,z1-b)]; t=[(x0+b+s,z0+b+s),(x1-b-s,z0+b+s),(x1-b-s,z1-b-s),(x0+b+s,z1-b-s)]
    f_=[1.25,.95,.75,1.0]
    for k in range(4):
        q=[a[k],a[(k+1)%4],i[(k+1)%4],i[k]]; mesh(f"{name} Leiste {k+1}",[P(x,z,h) for x,z in q],[(3,2,1,0)],B_,STEIN,[lin(ton*f_[k]*rr.uniform(.9,1.1)) for _ in q])
        # Innenwand: liegt als Bildflaeche knapp ueber dem Koerper, dadurch ohne Loch im Netz
        q=[i[k],i[(k+1)%4],t[(k+1)%4],t[k]]; g=[.28,.5,.42,.55][k]; mesh(f"{name} Innenwand {k+1}",[P(x,z,h-.004) for x,z in q],[(3,2,1,0)],B_,STEIN,[lin(ton*g*1.15)]*2+[lin(ton*g*.16)]*2)
    mesh(name+" Boden",[P(x,z,h-.006) for x,z in t],[(3,2,1,0)],B_,STEIN,[lin(5)]*4)
rahmen("Rahmen gross",396,136,594,390,10,18,.42,.3,80); block("Rahmen gross Seite 1",597,141,611,391,.30,.4,40,2); block("Rahmen gross Seite 2",616,150,635,408,.12,.3,74,4)
rahmen("Rahmen klein oben",740,254,850,341,6,3,.20,.2,74,3); block("Schiefer im Rahmen",816,258,846,336,.24,.1,58,6)
rahmen("Rahmen klein unten",882,388,986,482,9,4,.30,.2,112,4)
rahmen("Rahmen Glas gross",680,414,850,645,3,10,.16,.2,34,5)

# ---------- Orange Glaskoerper
G_="Glas"
def glas(name,x0,z0,x1,z1,h,th,r,streifen=6,pane=None):
    hell,mitte,tief=lin("ffdc68"),lin("f79606"),lin("c84c02"); w,hg_=x1-x0,z1-z0
    def f(x,z):
        u,w_=(x-x0)/w,(z-z0)/hg_; d=math.hypot((u-.72)*.95,(w_-.27)*1.05); c=mix(hell,mitte,d/.42); return mix(c,tief,(w_-.45)/.62*(1.05-.35*u))
    platte(name,rund(x0,z0,x1,z1,r,6),h,th,G_,GLAS,lambda x,z:mix(lin("ffc048"),lin("f07a10"),(z-z0)/hg_),.045 if w>60 else .03,GKANTE,.40,lambda x,z:mix(lin("f06a08"),lin("b83400"),(z-z0)/hg_))
    e=4.5 if w>60 else 3; n=22; v=[];cs=[]                 # Front mit Verlauf
    for j in range(n+1):
        for i in range(n+1):
            x=x0+e+(w-2*e)*i/n; z=z0+e+(hg_-2*e)*j/n; v.append(P(x,z,h+.003)); cs.append(f(x,z))
    mesh(name+" Front",v,[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(n) for i in range(n)],G_,GLAS,cs)
    v=[];fl=[];cs=[]; g=0
    def add(p,c,a):
        nonlocal g
        p=clip(p,x0+e+1,x1-e-1,z0+e+1,z1-e-1)
        if len(p)<3: return
        if flaeche_(p)>0: p=p[::-1]
        g+=1; b=len(v); v.extend(P(x,z,h+.006+.0008*g) for x,z in p); fl.append(tuple(range(b,b+len(p)))); cs.extend(c+(a,) for _ in p)
    def strich(ax,az,bx,bz,b,c,a):
        l=math.hypot(bx-ax,bz-az); nx_,nz_=-(bz-az)/l*b/2,(bx-ax)/l*b/2; add([(ax+nx_,az+nz_),(bx+nx_,bz+nz_),(bx-nx_,bz-nz_),(ax-nx_,az-nz_)],c,a)
    X=lambda u:x0+w*u; Z=lambda t:z0+hg_*t
    add([(X(.33),Z(.38)),(X(.78),Z(.06)),(X(1),Z(.06)),(X(1),Z(.44)),(X(.42),Z(.44))],lin("ffeeb0"),.30)            # Lichtfeld
    add([(X(.0),Z(.70)),(X(.12),Z(.77)),(X(.26),Z(.72)),(X(.26),Z(.92)),(X(.05),Z(1)),(X(0),Z(1))],lin("a83c00"),.55)   # Schattenfeld
    strich(X(-.05),Z(.58),X(.72),Z(.02),w*.045,lin("ffd050"),.75); strich(X(.22),Z(-.02),X(.56),Z(.20),w*.03,lin("ffe070"),.8); strich(X(.52),Z(1.0),X(.98),Z(.70),w*.05,lin("ffd050"),.7)
    for _ in range(streifen):
        u,t,l=rr.uniform(.1,1),rr.uniform(.1,.95),rr.uniform(.1,.38); s=rr.choice([1,1,1,-1]); strich(X(u-l),Z(t+l*.62*s),X(u+l),Z(t-l*.62*s),rr.uniform(.5,1.3),lin(rr.choice(["7a2a00","b84a00","fff0b0","5a1c00"])),rr.uniform(.5,.85))
    if pane:
        p0=X(pane); add([(p0,Z(-.1)),(X(1.1),Z(-.1)),(X(1.1),Z(1.1)),(p0,Z(1.1))],lin("d85c04"),.42); strich(p0,Z(-.1),p0,Z(1.1),5,lin("ffd66a"),.95); add([(X(.12),Z(.95)),(X(.44),Z(.72)),(X(.72),Z(.97)),(X(.6),Z(1.1)),(X(.1),Z(1.1))],lin("8a3000"),.6); add([(X(.2),Z(.75)),(X(.5),Z(.58)),(X(.62),Z(.66)),(X(.3),Z(.88))],lin("ff9430"),.5)
        add([(X(.58),Z(.04)),(X(.8),Z(.04)),(X(.8),Z(.38)),(X(.58),Z(.38))],lin("ffd060"),.3)
    mesh(name+" Reflexe",v,fl,G_,FLACH,cs)
glas("Glas gross links",431,173,542,348,.78,.40,6,14); glas("Glas gross unten",691,421,827,632,.80,.34,9,16,.80)
glas("Glas klein 1",752,264,792,330,.44,.22,4,5); glas("Glas klein 2",850,250,873,322,.62,.16,4,3); glas("Glas klein 3",894,402,967,466,.55,.18,5,7)

# ---------- Linien
def linie(p,w0,w1,c,h=.9,c2=None,a0=1,a1=1,cn="Linien"):
    """Linienzug, laeuft von Breite w0 auf w1 zu"""
    ges=sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1)); s=0; v=[];f=[];cs=[]; c=lin(c); c2=lin(c2) if c2 else c
    for i in range(len(p)-1):
        (ax,az),(bx,bz)=p[i],p[i+1]; l=math.dist(p[i],p[i+1]); ux,uz=(bx-ax)/l,(bz-az)/l; n=8
        e0=w0/2 if i else 0
        for k in range(n+1):
            d=-e0+(l+e0)*k/n; t=(s+max(0,d))/ges; w=(w0+(w1-w0)*t)/2; b=mix(c,c2,t)+(a0+(a1-a0)*t,); x,z=ax+ux*d,az+uz*d
            v+=[P(x-uz*w,z+ux*w,h),P(x+uz*w,z-ux*w,h)]; cs+=[b,b]
        b=len(v)-2*(n+1); f+=[(b+2*k,b+2*k+2,b+2*k+3,b+2*k+1) for k in range(n)]; s+=l
    mesh("Linie "+nr(),v,f,cn,FLACH,cs)
SW=(8,8,7)
for q in [([(396,231),(143,230)],5.5,.4,-.4),([(396,244),(172,244)],3,.4,-.4),([(396,255),(222,254)],4.5,.4,-.4),([(300,285),(143,284)],6,.4,-.4),([(300,299),(232,299)],2,.3,-.4),([(1055,111),(1452,111)],4,1,-.2),([(1057,121),(1515,121)],7,.6,.3),([(505,566),(60,562)],8,.4,-.3),([(600,506),(327,506)],4,.4,.3),([(620,518),(400,518)],2,.3,.3),([(520,607),(325,607)],2.5,.3,-.2),
 ([(1085,436),(1246,437)],6,3,.3),([(1258,418),(1340,421)],5,.4,.0),([(1262,456),(1345,457)],5,.4,.0),([(1367,439),(1455,439)],4,.4,.0),([(553,-90),(553,138)],7,7,.1),([(564,-90),(564,138)],2.6,2.6,.1),([(588,-90),(588,138)],3,3,.1),
 ([(1107,380),(1109,690)],6.5,.6,.5),([(1134,380),(1134,742)],9,1.5,.5),([(1148,380),(1147,850)],10,6,.5),([(1179,380),(1180,850)],6.5,5,.5),([(1060,500),(1060,850)],1.8,1.8,.3),([(1069,450),(1070,850)],2.4,2.4,.3),([(947,626),(947,850)],2.6,2.6,.0),([(960,626),(960,850)],2.6,2.6,.0),([(861,728),(861,850)],2,2,.0),([(1192,566),(1240,566)],3,2,.1)]: linie(q[0],q[1],q[2],SW,q[3])
linie([(1008,75),(1366,75)],6,.5,(66,64,61),-.2); linie([(1165,560),(1166,700)],5,4,(70,67,63),-.6); linie([(605,645),(420,645),(180,644)],2,.4,(150,150,150),-.5,(120,118,112),.6,.0); linie([(420,644),(230,644)],2.6,.3,(250,250,250),-.48,None,1,0)
R1,G1="f4600f","ffb21e"
linie([(257,408),(614,405),(614,489),(190,489)],4,3.2,"ffb52a",.95,"f04a14"); linie([(307,424),(666,424)],5,4,"f8701a",.93,"f04a14"); linie([(437,354),(862,353)],3,2.5,"f0480e",.96)
linie([(870,342),(870,508),(1170,508)],4,3,"f06010",.95,"f0580e"); linie([(902,392),(902,716)],3.6,2.4,"ff8c1c",.97,"c85008"); linie([(1000,217),(1130,218),(1428,219)],6,3,"f4520e",.8)
for p,w,w1,c,h in [([(636,294),(752,294)],3.4,3,"f5781a",.4),([(635,314),(702,314)],2.4,1.5,"f0600f",.3),([(664,152),(766,151)],2,1.8,"f0901e",.2),([(296,322),(412,322)],2.6,1.8,"f5821a",.6),([(326,17),(326,206)],2.2,1.6,"f0a02a",-.5),([(625,10),(625,116)],1.6,1.4,"f0a53a",-.5),([(640,352),(640,404)],3.5,3,"f0600f",.3),([(1187,226),(1187,500)],3,2.6,"f0701a",.6),([(1126,155),(1126,382)],2.2,1.6,"c89048",.6),([(1121,240),(1121,392)],3,2,"c8641a",.5),([(661,132),(661,350)],4,3,"f0700f",-.0),([(677,132),(677,402)],1.8,1.4,"f0982a",.3),([(1068,238),(1068,330)],2.2,1.4,"d07a24",.5),([(1083,222),(1083,330)],1.6,1.2,"d07a24",.5),
 ([(1245,575),(1245,768)],1.8,.6,"d8921e",-.6),([(1195,577),(1292,577)],3,3,"f5a01c",-.6),([(1050,607),(1205,607)],2.4,2.2,"f0981c",-.6),([(1232,607),(1372,607)],2.2,1,"e8921c",-.6),([(990,632),(1176,632)],3,1,"f59a1a",-.6),([(1252,544),(1410,544)],2.2,.4,"d07a14",-.6),([(695,668),(695,850)],6,5,"b84c0a",-.5),([(663,600),(662,745)],7,2,"c4500c",-.5),([(518,556),(400,652),(270,758)],2,.8,"ffb01e",.6),([(797,626),(664,742)],1.6,.8,"b87024",.95),([(904,626),(958,576)],2.4,1.6,"f08a1c",.3),([(890,595),(952,595)],1.6,1,"c07a24",.3),([(1322,228),(1393,157)],1.6,.8,"c8641a",-.6),([(1335,310),(1416,255)],1,.4,"b87a60",-.6),([(880,232),(915,200)],3,1.6,"e8801a",.5),([(240,357),(312,357)],1.6,1.6,"f0a53a",-.6),([(1185,170),(1105,170)],.5,.5,"d07a24",-.7)]: linie(p,w,w1,c,h)
linie([(400,652),(518,556)],4.5,1.5,"ffb51e",.62,"d08818"); linie([(400,652),(270,758)],4.5,.6,"ffb01e",.61,"c06a10")
linie([(1290,570),(1400,570),(1512,570)],17,17,"f59a16",-.65,"9a5c0c",1,0)

# ---------- Rauten und Punkte (kleine Koerper)
def raute(cx,cz,rx,rz,c,h=.5,d=.10,rot=0):
    p=[(0,-rz),(rx,0),(0,rz),(-rx,0)]; co,si=math.cos(rot),math.sin(rot); p=[(cx+x*co-z*si,cz+x*si+z*co) for x,z in p]; k=lin(c); n="Raute "+nr()
    platte(n,p,h,d,"Rauten",LACK,k,.02 if rx>14 else .012,None,.55)
    q=[(cx+(x-cx)*.72,cz+(z-cz)*.72) for x,z in p]; fleck(n+" Feld",q,h+.004,mix(k,(1,1,1),.05),.7,"Rauten",mal(k,1.0))
    a,b=q[3],q[0]; l=.85; fleck(n+" Licht",[(a[0]+(b[0]-a[0])*(1-l),a[1]+(b[1]-a[1])*(1-l)),(a[0]+(b[0]-a[0])*l,a[1]+(b[1]-a[1])*l),(a[0]+(b[0]-a[0])*l+rx*.10,a[1]+(b[1]-a[1])*l+rz*.10),(a[0]+(b[0]-a[0])*(1-l)+rx*.10,a[1]+(b[1]-a[1])*(1-l)+rz*.10)],h+.006,mix(k,(1,.95,.8),.45),.6,"Rauten")
for q in [(187,161,37,36,"ff9c0c",-.3),(305,163,20,20,"fb9410",-.3),(543,99,34,34,"ff7408",-.2),(237,492,12.5,12.5,"ff8a1a",.99),(540,609,16,15,"f57a14",.7),(543,688,10,10,"f8a11d",.0),(646,610,11,11,"e8701a",.4),(410,286,16,15,"ff7614",.75),(767,372,12,13,"f04a10",.5),(1164,46,22,22,"2f2a26",-.2),(1254,97,17,15,"332d29",.35),(1440,167,15,15,"d8871a",-.3),(1310,211,25,24,"ff9410",-.2),(1279,252,19,18,"ffa012",-.3),(1325,260,27,26,"ffa012",-.35),(1344,328,19,19,"d98314",-.3),(1430,343,16,15,"ffb02a",-.3),(1316,388,17,17,"ffac1a",-.3),(1372,421,14,14,"ffa21a",-.3),(1407,456,16,16,"ffa51c",-.2),(1381,385,10,10,"3a3a38",-.2),(1255,456,24,23,"3a322c",.5),(1332,551,20,20,"dc8010",-.4),(1316,572,36,30,"f09a1a",-.35),(205,409,21,21,"6f6a64",-.5),(524,481,16,14,"2a2826",.97),(719,433,12,11,"5a5550",.95),(769,711,6,6,"f8a11d",.0),(970,709,7,7,"dd6a18",.0),(1186,588,12,12,"ffa21a",-.1),(949,263,11,8,"ffb21e",.6),(691,389,8,8,"ffb21e",.5),(746,367,6,6,"f58a1c",.5),(926,747,6,5,"e8841c",-.2)]: raute(*q)
def punkt(cx,cz,r,c,h=.6):
    p=blob(cx,cz,r,.045 if r>5 else .10,36); platte("Punkt "+nr(),p,h,.05,"Punkte",LACK,lin(c),.008 if r>4 else .004,None,.55)
A,Bk,Gr,Rd="ffa21a",(24,20,18),(120,117,113),"f4500e"
for q in [(354,85,5,A,-.4),(235,180,5,A,-.4),(496,111,12.5,Bk,-.3),(484,74,9.5,Gr,-.5),(503,57,5,Gr,-.5),(493,45,6,Gr,-.5),(458,105,6,Gr,-.5),(512,52,3.5,"ff8a1a",-.4),(582,46,3.5,"ff9a2a",-.4),(512,46,0.8,A,-.4),(686,116,9,(80,79,78),-.4),(711,107,8,"f08a24",-.4),(672,99,4,A,-.4),(613,98,4,A,-.4),(648,45,5.5,(195,193,190),-.6),(983,26,11,(196,194,190),-.7),(1115,22,9.5,(48,45,43),-.3),(1156,-2,12,(205,203,198),-.7),(994,55,7.5,A,-.4),(272,210,5,Gr,-.5),(308,199,4,(165,155,140),-.5),(345,231,5,Bk,-.3),(301,252,9,Bk,-.35),(334,253,7,Bk,-.35),(279,255,5.5,Bk,-.35),(259,286,5,Bk,-.35),(1204,112,5,Bk,-.1),(1213,125,5.5,Bk,.35),
 (246,326,4,Bk,-.4),(228,338,3.5,Bk,-.4),(296,378,3,Bk,-.4),(272,361,4.5,"ff8a1a",-.4),(361,376,4,Bk,-.3),(379,366,6,Bk,-.3),(345,277,2.6,A,.2),(349,291,4.5,"f0801a",.2),(378,323,3.6,A,.65),(400,186,3,"f0c020",.6),(404,192,3,"f0c020",.6),(520,155,3.2,"f0b020",.6),(534,165,3.5,Rd,.6),(561,241,6,Rd,.6),(585,262,7.5,Rd,.5),(565,277,4.5,"ff9020",.5),(590,213,3.6,"ffc82a",.5),(606,220,3,"ffc82a",.5),(599,267,4,"e0b850",.5),(425,330,4.5,"f0601a",.7),(428,357,4.5,Rd,.7),(405,357,3,Rd,.7),(524,382,3.4,"e07a1a",.6),
 (694,210,4.5,"f0b020",.4),(697,146,3,"f0c040",.4),(657,293,7,(140,120,98),.5),(777,101,4.6,"f58a1c",.6),(862,73,3,"f07a14",.5),(971,104,7.5,A,.9),(906,142,4,"f59a1c",.9),(947,78,2.6,(50,48,47),.9),(998,125,2.6,"f08a1c",.6),(888,204,4,A,.5),(946,306,5,"f0a030",.6),(934,331,3,A,.6),(903,377,3.4,"f0901c",.6),(1027,329,3.2,"e0b020",.6),(1105,373,4.2,A,.6),(1233,174,4.2,"f0901c",.4),(1214,188,2,"ffb020",.4),
 (1227,143,4.6,"f08a1c",-.3),(1258,177,7,A,-.4),(1256,133,2.6,"f08a1c",-.4),(1314,180,4.6,A,-.4),(1324,171,2.6,A,-.4),(1359,172,2.4,"d8801a",-.4),(1350,202,2.8,"e08a1c",-.4),(1267,204,2.8,A,-.4),(1379,255,6.6,"d0841c",-.4),(1439,243,4.8,"c8781a",-.4),(1309,317,10.5,"ff8c14",-.4),(1328,337,10.5,Bk,-.2),(1210,320,6.5,Bk,-.3),(1277,265,4.5,(110,80,50),-.2),(1240,384,4.4,"f59a24",.4),(1248,361,3.4,"e0a820",.4),(1314,413,9,Bk,.1),(1344,387,3,A,-.4),(1360,448,2.4,A,-.4),(1377,601,7.3,"f0981c",-.4),(1222,617,4.6,"e86a14",-.3),(1232,636,4.4,"d8520e",-.3),(1214,658,3.4,Bk,-.4),(1217,566,6,Bk,.0),
 (190,458,13,(125,121,114),-.6),(421,469,2.6,Rd,-.3),(617,522,7.5,Rd,.5),(622,563,7.5,Rd,.4),(632,556,3.6,Rd,.4),(678,553,10,"f4480a",.6),(591,584,4.8,A,.4),(615,652,4.6,A,.4),(449,652,6.8,"ff9c18",-.3),(417,655,3.6,"f0a01c",-.3),(518,640,3,A,-.3),(518,451,6,"f58a1c",.4),(555,449,2.6,"f0600f",.4),(573,440,3.2,A,.4),(585,426,12,"e08018",.97),(686,714,5.4,A,-.2),(660,697,8,"c8480c",-.3),(476,719,4.6,(42,40,38),-.6),(541,722,6,(48,46,43),-.6),(785,733,5.5,(38,37,35),-.6),
 (983,677,19,A,-.2),(1093,694,17,"cc4c06",-.3),(1066,668,13.5,"d85008",-.3),(1055,681,4.6,"c8600f",-.3),(938,663,9.5,"ff5a10",-.1),(955,645,15,"e05008",-.25),(908,738,14,A,-.2),(860,748,21,"a84808",-.4),(975,689,4.6,"d8700f",-.2),(988,614,6.2,"ffa81e",.4),(1001,652,3.2,"e8941c",-.3),(1016,593,5.6,(70,68,66),-.4),(1190,769,0.8,A,-.3),(848,437,4,Rd,.5),(830,409,6.5,(100,103,108),.5),(703,375,5.5,(110,114,120),.5),(781,384,2.8,Rd,.5),(804,398,6,"b8703c",.5),(858,552,4,"f0580e",.5),(870,489,3,"f58a1c",.6),(746,661,4,"e8600f",.4),(712,650,3,"d8520c",.4),(850,657,3.4,A,.4),(652,762,0.8,A,-.2),(635,764,14,"ffa414",-.2),(649,760,6,"ffa414",-.21),(717,290,5.5,"ff9c18",.5),(568,190,0.8,A,.5),(1009,520,0.8,A,.4)]:
    if q[2]>1: punkt(*q)
# feine Spritzer rund um das Zentrum
sp=[]
for _ in range(260):
    zone=rr.choice([(655,355,215,60),(1190,170,120,70),(500,90,90,70),(1040,60,60,50),(860,440,30,150),(1230,330,110,120),(640,120,60,60),(330,190,60,50),(540,700,130,40)]); x=zone[0]+rr.gauss(0,.45)*zone[2]+(100 if zone[0]==655 else 0); z=zone[1]+rr.gauss(0,.45)*zone[3]
    c=rr.choice([A,"f0600f","ffb938",(40,38,36),(130,128,125)] if zone[0]!=655 else [Rd,A,(130,130,130),"c8480c"]); r=abs(rr.gauss(0,1))*1.1+.4; fleck("Spritzer "+nr(),blob(x,z,r,.35,10,rr.uniform(1,2.2),rr.uniform(0,3.1)),.55 if 640<x<880 and z>250 else -.3,lin(c),.95,"Punkte")

# ---------- Licht, Kameras, Render
from mathutils import Vector
def sonne(n,d,e,ang,c):
    l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.angle=ang; l.color=c; o=bpy.data.objects.new(n,l); col("Licht und Kamera").objects.link(o); o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler(); o.location=Vector(d)*8
sonne("Hauptlicht",(-.45,-.75,.62),1.5,.12,(1,.98,.95)); sonne("Streiflicht",(-.65,-.22,.72),1.6,.1,(1,.97,.92))
w=bpy.data.worlds.new("Welt Glasbloecke"); scene.world=w
if not w.node_tree: w.use_nodes=True
bg=next((n for n in w.node_tree.nodes if n.type=='BACKGROUND'),None)
if bg: bg.inputs[0].default_value=(1,.98,.95,1); bg.inputs[1].default_value=.12
def kamera(n,breite,dz=0):
    c=bpy.data.cameras.new(n); c.sensor_width=36; c.lens=36*D/(breite/100); c.clip_end=200; c.shift_x=-OX/(breite/100); c.shift_y=(-OZ+dz)/(breite/100); o=bpy.data.objects.new(n,c); col("Licht und Kamera").objects.link(o); o.location=(OX,-D,OZ); o.rotation_euler=(math.pi/2,0,0); return o
cam=kamera("Kamera",1536); cam2=kamera("Kamera Ultrawide",1760)
uw=bpy.data.scenes.new("Glasbloecke Ultrawide 3440x1440")
for c_ in cols.values(): uw.collection.children.link(c_)
uw.world=w
for s,c,(rx,ry,pc) in((scene,cam,(1536,768,250)),(uw,cam2,(3440,1440,100))):
    s.camera=c; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=rx,ry,pc
    s.cycles.samples=512; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=96
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
for win in (bpy.context.window_manager.windows if bpy.context.window_manager else []):
    for ar in win.screen.areas:
        if ar.type=='VIEW_3D': ar.spaces[0].region_3d.view_perspective='CAMERA'
