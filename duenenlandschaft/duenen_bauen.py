# Duenenlandschaft mit Mond und roter Welle - baut die Szene komplett per Python auf (Blender 5.x)
# Alle x/z-Angaben sind Bildpixel der Vorlage (1536 x 768). Jede Flaeche liegt zwischen zwei glatten Kurven,
# leuchtet an der Kante und faellt nach innen ins Dunkle ab. Die Flaechen sind in der Tiefe gestaffelt.
import bpy, math, random
import numpy as np
W,H=1536,768; D=20.0; rr=random.Random(5)
def P(px,pz,y=0.0): s=(D+y)/D/100; return ((px-W/2)*s,y,(H/2-pz)*s)
def lin(c):
    if isinstance(c,str): c=[int(c[i:i+2],16) for i in(0,2,4)]
    return np.array([(x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c])
def sm(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def mix(a,b,t): t=np.asarray(t)[...,None]; return (np.sqrt(a)*(1-t)+np.sqrt(b)*t)**2          # gleichmaessig fuers Auge
def abfall(d,f): return np.clip((1-np.exp(-2.6*d/f))/(1-math.exp(-2.6)),0,1)       # Kante hell, dann schnell dunkel

scene=bpy.data.scenes.new("Duenenlandschaft")
if bpy.context.window: bpy.context.window.scene=scene
cols={}
def col(n):
    if n not in cols: cols[n]=bpy.data.collections.new(n); scene.collection.children.link(cols[n])
    return cols[n]
def neu(n):
    m=bpy.data.materials.new(n)
    if not m.node_tree: m.use_nodes=True
    m.node_tree.nodes.clear(); return m,m.node_tree.nodes.new,m.node_tree.links.new
def m_flach():
    m,N,L=neu("Verlauf"); a=N('ShaderNodeVertexColor'); a.layer_name="Col"; e=N('ShaderNodeEmission'); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); o=N('ShaderNodeOutputMaterial')
    g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=260; n.inputs['Detail'].default_value=1; L(g.outputs['Position'],n.inputs['Vector'])   # feines Korn gegen Streifenbildung
    r=N('ShaderNodeMapRange'); L(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.25; r.inputs[2].default_value=.75; r.inputs[3].default_value=.95; r.inputs[4].default_value=1.05
    s=N('ShaderNodeVectorMath'); s.operation='SCALE'; L(a.outputs[0],s.inputs[0]); L(r.outputs[0],s.inputs['Scale'])
    L(s.outputs[0],e.inputs[0]); L(a.outputs[1],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
def m_kugel(n,c):
    m,N,L=neu(n); b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.38; b.inputs['Specular IOR Level'].default_value=.35; L(b.outputs[0],o.inputs[0]); return m
V=m_flach()
def mesh(name,v,f,c,m,cs=None,glatt=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    if cs is not None: a=me.color_attributes.new("Col",'FLOAT_COLOR','POINT'); a.data.foreach_set("color",np.asarray(cs,dtype=np.float32).ravel())
    if glatt: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); col(c).objects.link(o); me.materials.append(m); return o
def kurve(p):
    """glatte Kurve z(x) durch Punkte (kubisch, Steigung aus den Nachbarn)"""
    x=np.array([q[0] for q in p],float); z=np.array([q[1] for q in p],float); h=np.diff(x); s=np.diff(z)/h
    m=np.empty_like(x); m[0],m[-1]=s[0],s[-1]; m[1:-1]=(s[:-1]*h[1:]+s[1:]*h[:-1])/(h[1:]+h[:-1])
    def f(X):
        X=np.asarray(X,float); i=np.clip(np.searchsorted(x,X)-1,0,len(x)-2); t=(X-x[i])/h[i]; a=t<0; b=t>1; u=np.clip(t,0,1)
        r=(2*u**3-3*u**2+1)*z[i]+(u**3-2*u**2+u)*h[i]*m[i]+(-2*u**3+3*u**2)*z[i+1]+(u**3-u**2)*h[i]*m[i+1]
        return r+np.where(a,(X-x[0])*m[0],0)+np.where(b,(X-x[-1])*m[-1],0)
    return f
tiefe=9.0
def y_():
    global tiefe; tiefe-=.11; return tiefe
def zw(tab):                                            # Farbe oder Zahl entlang x: [(x,Wert)]
    if not isinstance(tab,list): 
        c=lin(tab) if isinstance(tab,(str,tuple)) else tab; return lambda X:np.broadcast_to(c,X.shape+((3,) if not np.isscalar(c) else ())) if not np.isscalar(c) else np.full(X.shape,float(c))
    xs=[t[0] for t in tab]; w=[lin(t[1]) if isinstance(t[1],(str,tuple)) else t[1] for t in tab]
    if np.isscalar(w[0]): return lambda X:np.interp(X,xs,w)
    return lambda X:np.stack([np.interp(X,xs,[q[k] for q in w]) for k in range(3)],-1)
def flaeche(name,oben,unten=None,x0=-220,x1=1756,rand="808080",innen="101010",fall=40,licht=None,rand_u=None,fall_u=30,schatten=(16,.5),schatten_u=None,farbe=None,ein=None,gr="Duenen",dx=3,linie_=1.3,pot=1.0):
    """Flaeche zwischen oben(x) und unten(x). rand->innen ueber 'fall' Pixel ab Oberkante, rand_u analog ab Unterkante"""
    o=kurve(oben) if isinstance(oben,list) else oben; u=kurve(unten) if isinstance(unten,list) else unten
    X=np.linspace(x0,x1,int((x1-x0)/dx)+2); Zo=o(X); Zu=u(X) if u else np.full_like(X,1000.); Zu=np.maximum(Zu,Zo+.01); h=Zu-Zo
    dt=np.array([0,.7,1.4,2.5,4,6,9,13,18,25,34,46,62,82,110,150,210]); 
    t=np.concatenate([np.minimum(dt[None,:]/np.maximum(h[:,None],1e-3),.5 if u else 1.0),1-np.minimum((dt[::-1] if u else np.array([0.]))[None,:]/np.maximum(h[:,None],1e-3),.5 if u else 0)],1)
    n=t.shape[1]; XX=np.repeat(X[:,None],n,1); ZZ=Zo[:,None]+h[:,None]*t; d=ZZ-Zo[:,None]; du=Zu[:,None]-ZZ
    if farbe: C=farbe(XX,ZZ,d,du)
    else:
        R,I,F=zw(rand)(XX),zw(innen)(XX),zw(fall)(XX); C=mix(R,I,abfall(d,F)**pot)
        if rand_u: C=mix(zw(rand_u)(XX),C,abfall(du,zw(fall_u)(XX)))
    if licht is not None: C=mix(zw(licht)(XX),C,sm(d/linie_/1.6))
    A=np.ones_like(XX)
    if ein:                                             # seitlich einblenden: (x_a,x_b) bzw. zusaetzlich (x_c,x_d)
        A=sm((XX-ein[0])/(ein[1]-ein[0]))
        if len(ein)>2: A=A*sm((ein[3]-XX)/(ein[3]-ein[2]))
    y=y_(); s=(D+y)/D/100; pts=np.stack([(XX-W/2)*s,np.full_like(XX,y),(H/2-ZZ)*s],-1).reshape(-1,3)
    I=np.arange(XX.size).reshape(XX.shape); f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    mesh(name,pts.tolist(),f.tolist(),gr,V,np.concatenate([C,A[...,None]],-1).reshape(-1,4))
    for (hh,al),Z,r in((schatten or (0,0),Zo,-1),(schatten_u or (0,0),Zu,1)):   # weicher Schatten auf die Flaeche dahinter
        if not al: continue
        q=np.array([0,.12,.28,.5,.75,1.]); ZS=Z[:,None]+r*hh*q[None,:]; XS=np.repeat(X[:,None],6,1); ys=y+.03; s=(D+ys)/D/100
        pts=np.stack([(XS-W/2)*s,np.full_like(XS,ys),(H/2-ZS)*s],-1).reshape(-1,3); I=np.arange(XS.size).reshape(XS.shape); f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
        a=al*(1-sm(q))[None,:]*(A[:,:1] if ein else 1)*np.ones_like(XS); mesh(name+" Schatten",pts.tolist(),f.tolist(),"Schatten",V,np.concatenate([np.zeros(XS.shape+(3,)),a[...,None]],-1).reshape(-1,4))
def bogen(p,n=14):                                      # Catmull-Rom durch Punkte in der Ebene (auch rueckwaerts laufend)
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o+[p[-1]])
def linie(p,b,c,a=1.0,spitz=(.15,.15),glueh=0,gr="Linien",y=None,c2=None):
    q=bogen(p); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nrm=np.stack([-t[:,1],t[:,0]],-1); s=np.linspace(0,1,len(q)); w=b/2*np.minimum(1,np.minimum(s/max(spitz[0],1e-6),(1-s)/max(spitz[1],1e-6)))+.12
    y=y_() if y is None else y; C=lin(c); C2=lin(c2) if c2 else C; v=[];cs=[]; prof=[(-1-glueh,0),(-1,1 if not glueh else .35),(0,1),(1,1 if not glueh else .35),(1+glueh,0)]
    for i in range(len(q)):
        for k,al in prof: z=q[i]+nrm[i]*w[i]*k; v.append(P(z[0],z[1],y)); cs.append((*(C*(1-s[i])+C2*s[i]),a*al))
    m=5; mesh("Linie",v,[(i*m+k,i*m+k+1,(i+1)*m+k+1,(i+1)*m+k) for i in range(len(q)-1) for k in range(m-1)],gr,V,cs)
def mulde(name,p,farbe,kante,kb=2.0,schatten=7,sa=.75,gr="Ebene",innen_=None,ib=26):
    """geschlossene Form: Schattensaum aussen, Lichtkante, Flaeche mit Verlauf nach innen"""
    q=bogen(p,10); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nrm=np.stack([-t[:,1],t[:,0]],-1); ar=np.sum(q[:-1,0]*q[1:,1]-q[1:,0]*q[:-1,1]); nrm=nrm if ar>0 else -nrm   # nach innen
    y=y_(); n=len(q); K=lin(kante)
    v=[P(*a,y) for a in q]; X,Z=q[:,0],q[:,1]; cs=[(*c,1) for c in farbe(X,Z)]; me=mesh(name,v,[tuple(range(n))],gr,V,cs)
    def saum(offs,yy,nm):
        v=[];cs=[]
        for i in range(n):
            for o,c,a in offs: r=q[i]+nrm[i]*o; v.append(P(r[0],r[1],yy)); cs.append((*c,a))
        m=len(offs); mesh(name+nm,v,[(i*m+k,i*m+k+1,(i+1)*m+k+1,(i+1)*m+k) for i in range(n-1) for k in range(m-1)],gr,V,cs)
    nul=np.zeros(3); saum([(-schatten,nul,0),(-schatten*.5,nul,sa*.35),(0,nul,sa)],y+.02," Schatten")
    if innen_ is not None: J=lin(innen_); saum([(0,J,.95),(ib*.3,J,.6),(ib,J,0)],y-.01," Saum")
    saum([(-.3,K,0),(.2,K,1),(kb*.6,K,.8),(kb*1.6,K,0)],y-.02," Kante")

# ---------- Himmel, Mond
def himmel(X,Z):
    c=np.broadcast_to(lin((10,14,15)),X.shape+(3,)).copy()
    for x,z,a,b,f in((610,95,190,150,(96,104,94)),(660,130,360,230,(40,48,48)),(455,185,125,95,(118,100,58)),(455,235,230,150,(52,48,34)),(330,60,260,160,(40,42,34))):
        c+=np.exp(-(((X-x)/a)**2+((Z-z)/b)**2))[...,None]*lin(f)
    return c*(1-.75*sm((X-1050)/600))[...,None]*(1-.35*sm((150-X)/300))[...,None]
xs=np.linspace(-240,1776,190); zs=np.linspace(-90,860,100); XX,ZZ=np.meshgrid(xs,zs); C=himmel(XX,ZZ); I=np.arange(XX.size).reshape(XX.shape)
mesh("Himmel",[P(a,b,12) for a,b in zip(XX.ravel(),ZZ.ravel())],np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4).tolist(),"Himmel",V,np.concatenate([C,np.ones(C.shape[:2]+(1,))],-1).reshape(-1,4))
def scheibe(name,cx,cz,ringe,y,n=128):
    v=[P(cx,cz,y)]; cs=[(*lin(ringe[0][1]),ringe[0][2])]; f=[]
    for r,c,a in ringe[1:]:
        for i in range(n): w=2*math.pi*i/n; v.append(P(cx+r*math.cos(w),cz+r*math.sin(w),y)); cs.append((*lin(c),a))
    f+=[(0,1+(i+1)%n,1+i) for i in range(n)]
    for k in range(len(ringe)-2):
        b=1+k*n; f+=[(b+i,b+(i+1)%n,b+n+(i+1)%n,b+n+i) for i in range(n)]
    mesh(name,v,f,"Himmel",V,cs)
scheibe("Mond Schein",453,112,[(0,"fff0a8",1),(80,"fff0a8",1),(86,"ffe48a",.75),(92,"f0cc70",.42),(104,"d8b45c",.22),(124,"b89850",.10),(160,"907c48",0)],11.8)
scheibe("Mond",453,112,[(0,"ffe07c",1),(40,"ffe282",1),(66,"ffe690",1),(77,"ffecac",1),(82,"fff5d4",1),(83.6,"fffbe8",1),(84.4,"fff2c0",0)],11.6)
scheibe("Kleiner Mond",587.5,224,[(0,"f8d27a",1),(8,"fbdc8a",1),(11.5,"fdeaa8",1),(12.6,"fdeaa8",0)],11.6)

# ---------- Huegel hinten links
flaeche("Huegel L1",[(130,350),(150,318),(170,314),(200,315),(240,322),(300,340)],x0=130,x1=300,rand=(44,44,38),innen=(24,26,24),fall=60)
flaeche("Huegel L2",[(70,350),(98,318),(110,303),(124,298),(138,305),(152,328),(172,362)],x0=72,x1=175,rand=(62,69,68),innen=(24,30,30),fall=60)
flaeche("Huegel L3",[(-220,340),(40,322),(82,315),(110,324),(150,356),(190,370)],x1=190,rand=(74,72,60),innen=(30,31,28),fall=36)
flaeche("Huegel L4",[(-220,345),(0,316),(20,304),(46,298),(66,303),(92,324),(125,346),(160,360)],x1=160,rand=(66,68,60),innen=(33,34,30),fall=50)
linie([(-60,312),(0,316),(50,328),(95,345),(125,355),(146,357)],1.6,(150,72,28),.9)
flaeche("Huegel L5",[(-220,300),(0,321),(40,346),(75,362),(110,367),(140,360),(180,345)],x1=185,rand=(92,90,74),innen=(22,24,22),fall=26)

# ---------- schwarzer Berg mit Faltenwurf rechts
flaeche("Kuppe klein",[(340,412),(360,394),(378,389),(396,393),(414,407),(440,424),(480,440)],x0=340,x1=480,ein=(340,350,425,478),rand=(224,160,88),innen=(74,42,16),fall=22)
flaeche("Falte 1",[(300,336),(335,382),(380,408),(430,430),(480,443),(530,449),(640,452)],x0=300,x1=640,rand=(100,104,94),innen=(20,25,25),fall=26)
flaeche("Falte 2",[(285,290),(305,340),(338,384),(380,421),(420,444),(460,452),(500,451),(570,438)],x0=285,x1=570,rand=(136,132,112),innen=(19,22,21),fall=22)
flaeche("Falte 3",[(282,290),(305,348),(335,398),(372,440),(415,468),(465,478),(510,474),(570,452)],x0=282,x1=570,rand=(140,82,34),innen=(17,21,22),fall=10)
flaeche("Schwarzer Berg",[(-220,440),(60,398),(90,387),(130,374),(170,345),(205,310),(230,281),(244,268),(259,264),(272,270),(284,294),(300,334),(326,392),(362,440),(415,474),(470,488),(560,482)],x1=560,rand=[(0,(30,32,30)),(215,(34,40,40)),(245,(84,100,104)),(265,(150,166,166)),(288,(150,150,138)),(330,(80,84,76)),(400,(34,38,36))],innen=[(150,(14,16,15)),(258,(9,11,11)),(278,(15,20,21)),(420,(15,19,20))],fall=[(0,30),(230,22),(262,14),(290,8),(330,8),(420,20)],dx=2)
flaeche("Bergfuss",[(150,455),(200,480),(240,496),(290,503),(350,505),(410,502),(460,492),(540,462)],x0=150,x1=540,rand=[(150,(20,24,24)),(300,(70,76,72)),(420,(60,62,56)),(540,(30,30,28))],innen=(13,16,16),fall=30,ein=(150,240))

# ---------- mittlere Huegelkette
flaeche("Kette grau",[(700,470),(740,440),(770,414),(794,393),(808,388),(822,391),(838,396),(856,388),(880,381),(1000,400)],x0=700,x1=1000,rand=(56,62,61),innen=(30,36,36),fall=60)
flaeche("Kette rechts hinten",[(1040,430),(1105,410),(1127,387),(1140,381),(1152,389),(1168,394),(1200,366),(1225,357),(1268,353),(1300,338),(1320,321),(1370,312)],x0=1040,x1=1370,rand=(38,43,42),innen=(20,24,23),fall=60)
KETTE=[(660,455),(684,418),(700,402),(714,397),(728,402),(746,421),(765,433),(790,437),(820,429),(848,405),(868,377),(884,357),(900,351),(916,357),(930,378),(936,383),(944,367),(954,355),(963,352),(973,357),(986,379),(1005,397),(1022,400),(1040,389),(1054,376),(1068,372),(1081,379),(1096,399),(1116,411),(1145,418),(1164,412),(1178,405),(1190,403),(1202,408),(1222,421),(1250,428),(1320,420)]
def braun(X,Z,d,du):
    o=[(684,"b07a34"),(700,"b88840"),(714,"8a5c24"),(730,"5c3a12"),(760,"40270c"),(850,"a87232"),(885,"c08a44"),(900,"a06a28"),(918,"6a4014"),(934,"54300c"),(940,"a87232"),(955,"b88440"),(966,"925e24"),(985,"6a4216"),(1022,"5a3610"),(1045,"8a5822"),(1066,"8c5a24"),(1085,"6e4418"),(1115,"3c260c"),(1160,"4a2e12"),(1185,"7c4c1c"),(1205,"3a2208"),(1320,"1c1408")]
    c=zw(o)(X); return mix(c*.66,c*.34,sm(d/70))
flaeche("Kette braun",KETTE,x0=665,x1=1320,farbe=braun,licht=[(660,"c89850"),(712,"d0a050"),(740,"604018"),(850,"b88040"),(900,"e0b060"),(930,"604018"),(960,"d8a458"),(1000,"60401a"),(1068,"b07838"),(1110,"40280c"),(1188,"b07030"),(1230,"302010")],dx=2)
flaeche("Kette Sockel",[(640,440),(690,437),(745,443),(790,441),(826,428),(850,405),(862,390),(880,389),(905,389),(928,386),(938,386),(960,405),(995,417),(1030,420),(1080,413),(1112,412),(1160,424),(1182,412),(1198,412),(1225,427),(1320,424)],x0=660,x1=1320,rand=[(690,(12,14,14)),(800,(40,48,48)),(850,(50,60,60)),(900,(18,22,23)),(960,(24,29,30)),(1100,(28,33,33)),(1300,(16,19,19))],innen=[(690,(24,28,28)),(860,(20,25,26)),(1000,(36,42,42)),(1150,(34,39,39)),(1300,(22,26,26))],fall=70,schatten=None,dx=2)
for p,b,c in [([(766,437),(800,436),(828,427),(850,406),(872,376)],1.4,(128,70,30)),([(893,358),(892,405),(882,435),(862,451),(830,461),(795,457),(765,440)],1.4,(120,62,26)),([(905,358),(907,405),(912,440),(925,461),(960,469),(1030,471),(1105,471)],1.6,(140,72,30)),([(1182,412),(1165,434),(1140,452),(1102,464)],1.3,(116,58,25)),([(1192,411),(1195,428),(1187,444),(1160,461)],1.4,(130,66,28)),([(716,400),(727,436),(738,462),(765,473),(860,474)],1.4,(130,70,32)),([(770,476),(900,473),(1040,473),(1150,470)],1.2,(120,66,30)),([(860,470),(960,467),(1090,469)],1.0,(110,64,34))]: linie(p,b,c,.95)

# ---------- grosser Berg rechts
BERG=[(1040,485),(1100,477),(1150,468),(1195,453),(1238,428),(1280,390),(1310,345),(1332,295),(1347,253),(1359,230),(1373,221),(1387,226),(1402,248),(1430,284),(1470,315),(1512,333),(1560,341),(1756,335)]
G1=kurve([(1040,488),(1130,480),(1200,462),(1260,431),(1291,405),(1318,370),(1340,328),(1352,287),(1358,258),(1366,232),(1373,221.3)])
def berg(X,Z,d,du):
    f=[lin(q) for q in((92,46,13),(68,34,9),(46,20,4),(34,13,3))]; k2=np.interp(Z,[221,260,320,360,400],[1374,1377,1377,1372,1362]); k3=np.interp(Z,[221,260,320,370,420],[1379,1388,1400,1420,1430])
    c=mix(f[0]*np.ones(X.shape+(3,)),f[1]*np.ones(X.shape+(3,)),sm((X-k2)/3)); c=mix(c,f[2]*np.ones(X.shape+(3,)),sm((X-k3)/3)); c=mix(c,f[3]*np.ones(X.shape+(3,)),sm((X-1440)/70)); return c*(1-.25*sm((Z-300)/90))[...,None]
flaeche("Grosser Berg",BERG,x0=1040,x1=1756,farbe=berg,licht=[(1330,"c08a40"),(1372,"a86a2c"),(1390,"4a200a"),(1500,"2a1206")],schatten=(26,.45),dx=1.5)
flaeche("Berg Schattenseite",[(1040,488),(1150,476),(1230,448),(1296,406),(1360,391),(1420,373),(1480,358),(1520,350),(1600,345),(1756,335)],x0=1040,x1=1756,rand=[(1100,(20,24,24)),(1300,(30,34,33)),(1420,(24,27,26)),(1560,(20,20,17))],innen=[(1100,(12,14,14)),(1400,(20,24,24)),(1560,(18,20,19))],fall=90,schatten=None,dx=2)
for p,r,x in [([(1060,486),(1180,476),(1270,452),(1330,420),(1366,398)],(44,50,49),(1318,1366)),([(1060,488),(1200,480),(1310,455),(1385,420),(1424,390)],(48,52,50),(1370,1422)),([(1080,490),(1230,484),(1360,456),(1450,414),(1520,370)],(46,49,45),(1460,1518))]:
    flaeche("Berg Falte",p,x0=1060,x1=x[1],rand=r,innen=(11,13,13),fall=46,ein=(1060,1200,x[0],x[1]),schatten=None,dx=2)
flaeche("Goldstreifen",BERG,G1,x0=1040,x1=1372.5,farbe=lambda X,Z,d,du:zw([(1040,(226,84,30)),(1110,(222,110,40)),(1180,(206,128,52)),(1260,(192,138,64)),(1330,(190,136,66)),(1373,(150,96,40))])(X)*(1-.25*sm((Z-250)/60)*sm((330-Z)/60))[...,None],licht=[(1040,(240,120,60)),(1200,(226,170,90)),(1330,(232,184,104)),(1372,(180,120,60))],schatten=None,dx=1.2)

# ---------- Ebene: Mulden und orange Terrassen
K=lambda c:(lambda X,Z:np.broadcast_to(lin(c),X.shape+(3,)))
flaeche("Becken Grund",[(730,482),(900,480),(1080,484),(1250,480),(1400,455),(1500,420),(1756,330)],x0=730,x1=1756,rand=(30,34,34),innen=(24,29,30),fall=60,schatten=None)
RAUS=[(1700,640),(700,640)]
# dunkle Baender rechts, von hinten nach vorn: hellen sich zur Unterkante auf
def band(name,unten,hoehe,r,i,fu,x0,x1,oben=None,ein=None,sch=(12,.8)):
    u=kurve(unten); o=kurve(oben) if oben else (lambda X:u(X)-hoehe); ob=lambda X:np.minimum(np.maximum(o(X)-(6 if oben else 0),481.5) if oben else o(X),u(X)-.5)
    flaeche(name,ob,u,x0,x1,rand=i,innen=i,rand_u=r,fall_u=fu,schatten=None,schatten_u=sch,ein=ein,gr="Ebene")
band("Senke unten",[(700,440),(722,520),(768,592),(830,633),(900,660),(1000,677),(1090,680),(1300,668)],110,[(700,(8,10,10)),(850,(52,58,57)),(960,(108,116,112)),(1090,(120,128,124))],(4,5,6),44,712,1300,[(700,430),(724,500),(770,560),(830,602),(900,631),(1000,651),(1130,657),(1300,648)],None,(16,.8))
band("Senke mitte",[(700,430),(724,500),(770,560),(830,602),(900,631),(1000,651),(1130,657),(1300,648)],80,[(700,(20,22,22)),(790,(70,72,66)),(900,(96,102,98)),(1130,(92,102,100))],(3,4,5),24,712,1300,[(690,430),(712,468),(745,506),(800,555),(860,592),(930,618),(1010,631),(1100,636),(1185,635),(1300,628)],None,(18,.95))
flaeche("Becken Mitte",[(900,500),(1000,494),(1200,500),(1756,360)],[(900,560),(1000,585),(1100,598),(1200,602),(1300,596),(1450,560),(1756,440)],880,1756,rand=(26,30,31),innen=(22,27,28),rand_u=(30,38,38),fall_u=26,schatten=None,gr="Ebene")
band("Band rechts 3",[(960,548),(1050,571),(1130,582),(1210,585),(1290,583),(1380,570),(1480,543),(1560,505),(1756,395)],34,(36,43,43),(13,17,18),18,960,1756,ein=(960,1010),sch=(9,.7))
linie([(968,552),(1050,571.5),(1130,582),(1210,585.5),(1295,583)],1.7,(112,28,12),1); linie([(1438,557),(1482,543.5),(1530,521),(1600,482)],1.5,(110,42,18),1,(.05,.05))
band("Band rechts 2",[(955,545),(1030,558),(1100,563),(1160,563),(1250,552),(1350,525),(1450,481),(1560,424),(1756,310)],58,(34,40,40),(14,18,19),26,955,1756,ein=(955,1000),sch=(12,.8))
linie([(957,549),(1030,558.5),(1100,563.5),(1160,563.5),(1250,552.5),(1350,525.5),(1450,481.5),(1560,424.5),(1640,378)],1.9,(118,30,13),1,(.06,.02))
band("Band rechts 1",[(930,520),(975,535),(1020,548),(1080,553),(1140,550),(1200,539),(1260,518),(1310,500),(1380,484),(1460,452),(1560,398),(1756,280)],60,[(930,(60,72,74)),(1080,(40,48,49)),(1200,(46,54,54)),(1300,(28,32,32)),(1756,(30,34,33))],(14,17,17),18,925,1756,ein=(925,945),sch=(9,.75))
# schwarze Mulde
mulde("Mulde grau",[(1330,476),(1200,482),(1060,484),(985,486),(945,490),(928,497),(925,506),(934,518),(962,526),(1000,534),(1040,546),(1080,551),(1130,549),(1200,535),(1262,512),(1300,497),(1370,476),(1440,448),(1440,440),(1330,476)],lambda X,Z:zw([(925,(58,68,69)),(1000,(38,45,46)),(1100,(20,24,25)),(1440,(16,19,19))])(X),(92,104,104),1.6)
mulde("Mulde schwarz",[(1330,480),(1200,487),(1090,488),(1020,490),(983,496),(966,507),(972,519),(998,530),(1036,543),(1080,549),(1130,547),(1198,533),(1258,511),(1300,495),(1360,477),(1330,480)],K((5,6,7)),(46,54,55),1.6)
flaeche("Mulde Deckel",[(1120,486),(1250,480),(1360,455),(1450,418),(1560,360),(1756,250)],[(1120,487),(1200,505),(1300,494),(1370,474),(1450,444),(1560,392),(1756,280)],1130,1756,rand=(26,29,28),innen=(8,10,10),fall=34,rand_u=(20,22,21),fall_u=12,schatten=None,ein=(1130,1260),gr="Ebene")
for k in range(5): o=k*3.2; linie([(1300+o*2,496-o*1.6),(1230,514-o*.6),(1160,530-o*.3),(1122,539),(1117,541.5),(1126,543.2),(1190,534),(1270,514),(1350,489-o*1.2),(1450,452-o*2),(1560,402-o*3),(1660,350-o*3)] if k==0 else [(1124+k*7,538.5-k*2.2),(1190,526.5-o*.62),(1270,506-o),(1350,482-o*1.5),(1450,446-o*2.2),(1560,396-o*3.2),(1660,344-o*3.4)],1.3,[(150,86,40),(110,74,42),(92,70,46),(80,66,48),(70,60,46)][k],.85,(.03,.02),c2=(60,54,44))
linie([(905,521),(945,522),(975,529),(1010,540),(1045,549),(1080,551)],2.6,(150,34,14),1,(.1,.4))
# orange Ebene
def orange(X,Z): return zw([(730,(238,92,32)),(800,(240,116,40)),(900,(236,118,42)),(1000,(222,96,34)),(1120,(206,58,20)),(1250,(190,30,10))])(X)
RB=[(690,430),(712,468),(745,506),(800,555),(860,592),(930,618),(1010,631),(1100,636),(1185,635),(1300,628)]
band("Rot 1",RB,46,[(700,(150,16,4)),(760,(214,34,8)),(900,(238,62,20)),(1100,(226,54,16)),(1300,(200,34,10))],(110,4,0),16,700,1300,[(695,430),(718,466),(752,500),(805,543),(870,580),(945,604),(1030,614),(1120,618),(1300,614)],None,(14,.95))
band("Rot 2",[(695,430),(718,466),(752,500),(805,543),(870,580),(945,604),(1030,614),(1120,618),(1300,614)],36,[(700,(150,16,4)),(760,(230,50,14)),(900,(236,72,24)),(1100,(170,16,4)),(1300,(160,12,4))],(100,2,0),9,704,1300,[(700,434),(724,466),(760,496),(815,535),(880,568),(955,592),(1040,605),(1130,609),(1300,606)],None,(6,.7))
band("Rot 3",[(700,434),(724,466),(760,496),(815,535),(880,568),(955,592),(1040,605),(1130,609),(1300,606)],34,[(700,(190,30,8)),(780,(238,84,26)),(950,(226,60,18)),(1130,(186,20,6)),(1300,(170,14,4))],(120,4,0),10,708,1300,[(735,484),(770,503),(830,535),(900,564),(980,588),(1060,599),(1150,602),(1300,599)],None,(6,.7))
plain=[(1700,480),(1100,481),(900,481),(735,481),(728,483),(745,496),(790,520),(850,548),(920,574),(1000,594),(1090,602),(1180,603),(1300,600),(1300,596),(1150,597),(1050,588),(980,570),(920,545)]
O=kurve([(735,484),(770,503),(830,535),(900,564),(980,588),(1060,599),(1150,602),(1300,599)]); OT=kurve([(700,480),(900,481),(1000,481),(1300,486)])
KB=kurve([(896,502),(905,518),(925,535),(960,554),(1010,573),(1070,588),(1140,597),(1220,599),(1300,597)])
flaeche("Orange Ebene links",OT,O,732,897,farbe=lambda X,Z,d,du:mix(lin((206,40,10))*np.ones(X.shape+(3,)),orange(X,Z),sm(du/7)),schatten=None,schatten_u=(4,.5),gr="Ebene",dx=2)
flaeche("Orange Ebene rechts",KB,O,896.5,1300,farbe=lambda X,Z,d,du:mix(lin((206,40,10))*np.ones(X.shape+(3,)),orange(X,Z),sm(du/7)),schatten=(5,.7),schatten_u=(4,.5),gr="Ebene",dx=2)
flaeche("Orange Ebene oben",OT,kurve([(860,503),(896,503),(903,496),(916,491.5),(940,488),(975,485.5),(1040,483.5),(1120,483)]),893,1100,farbe=lambda X,Z,d,du:orange(X*0+850,Z)*(1-.25*sm((X-960)/120))[...,None],schatten=None,gr="Ebene",dx=1.5)
for p,c in [([(960,483),(860,486),(812,490),(795,496),(800,505),(836,524),(890,546),(960,571),(1050,592),(1140,599),(1240,600)],(150,20,4)),([(980,483),(895,486),(848,490),(833,497),(842,508),(880,527),(940,550),(1010,573),(1090,591),(1180,598)],(140,24,6)),([(1000,484),(925,487),(876,491),(860,498),(868,508),(893,518),(906,522)],(120,26,8)),([(1040,484),(960,486.5),(915,492),(898,500),(903,516),(925,535),(962,555),(1012,574),(1072,589),(1140,597)],(60,14,6))]:
    linie(p,5.5,(70,6,0),.55,(.25,.25),1.2); linie([(a+1.6,b+.9) for a,b in p],1.5,"ff9a4c",.75,(.2,.3)); linie(p,2.0,c,.95,(.2,.25))
linie([(735,496),(790,500),(840,515)],1.2,(200,40,10),.7)
flaeche("Horizontstreifen",[(700,481),(800,479),(900,477.5),(1000,477),(1080,476),(1150,469)],[(700,486),(800,485),(900,483.5),(1000,483),(1080,481.5),(1150,474)],725,1150,rand=(250,96,44),innen=(214,40,12),fall=4,schatten=None,gr="Ebene",ein=(725,740,1090,1150))
linie([(740,478.5),(900,476),(1060,474.5),(1140,469)],1.3,(150,44,20),.9)

# ---------- rote Welle und roter Gipfel
def welle(X,Z,d,du):
    c=zw([(240,(236,120,54)),(300,(240,96,34)),(380,(236,80,24)),(450,(222,46,10)),(520,(196,18,3)),(580,(178,10,0)),(620,(200,24,4))])(X); return mix(c*.86,c*1.12,sm(d/36))
flaeche("Rote Welle",[(200,486),(245,509),(290,516),(340,517),(400,510),(450,498),(500,476),(538,449),(560,427),(575,415),(588,412),(602,416),(618,422),(650,428)],x0=205,x1=650,farbe=welle,licht=[(240,(250,150,80)),(330,(216,60,20)),(450,(230,60,20)),(540,(236,70,24)),(588,(255,130,60)),(620,(240,90,30))],dx=2,schatten=(12,.5))
for p,r,i,f in [([(245,512),(300,526),(355,532),(410,531),(465,519),(515,499),(552,470),(578,438),(592,416),(612,418)],(246,112,40),(186,22,3),10),([(250,514),(310,530),(370,536),(430,532),(490,517),(545,490),(580,455),(600,420),(615,420)],(252,140,56),(208,50,10),9),([(250,515),(320,535),(390,540),(450,534),(510,517),(565,487),(600,446),(612,421),(622,424)],(255,176,84),(228,96,28),9)]:
    flaeche("Welle Falte",p,x0=p[0][0],x1=p[-1][0],rand=r,innen=i,fall=f,dx=1.5,schatten=(5,.4),ein=(p[0][0],p[0][0]+30,p[-1][0]-14,p[-1][0]))
flaeche("Roter Gipfel",[(520,512),(565,489),(598,458),(618,424),(631,398),(643,383),(657,376),(670,380),(683,397),(694,428),(710,460),(745,500)],[(520,522),(575,498),(610,493),(645,491),(690,493),(718,501),(746,514)],522,745,dx=1.2,ein=(522,560,743,746),
 farbe=lambda X,Z,d,du:mix(zw([(520,(250,170,80)),(600,(255,160,66)),(628,(236,80,26)),(650,(206,24,6))])(X),mix(mix(lin((150,7,1))*np.ones(X.shape+(3,)),lin((134,5,0))*np.ones(X.shape+(3,)),sm((X-np.interp(Z,[376,430,490],[651,648,641]))/3)),lin((88,2,0))*np.ones(X.shape+(3,)),sm((X-np.interp(Z,[376,430,490],[668,681,690]))/3)),sm(d/zw([(520,20),(590,34),(625,34),(650,10),(690,6)])(X))),licht=[(520,(255,200,120)),(600,(255,190,100)),(640,(255,130,60)),(660,(250,90,40)),(690,(150,14,4)),(800,(200,40,12))],schatten=(14,.45))
flaeche("Rote Flanke",[(692,425),(700,446),(716,470),(740,492),(790,528),(840,556)],[(692,440),(712,478),(740,510),(790,552),(840,584)],692,770,rand=(255,110,50),innen=(214,44,12),fall=12,rand_u=(150,14,4),fall_u=9,schatten=None,schatten_u=(8,.6),dx=1.5,ein=(690,700,745,770))
# helle Falten unter der Welle
for p,r,i,f in [([(180,474),(230,502),(280,527),(340,541),(400,543),(460,535),(520,517),(560,501),(610,498)],(214,164,100),(84,58,34),9),([(180,476),(230,505),(285,532),(345,546),(405,548),(470,538),(530,518),(570,503),(610,501)],(176,150,112),(64,54,42),9),([(180,478),(235,510),(290,538),(350,551),(410,553),(475,543),(535,521),(575,506),(612,504)],(206,192,164),(52,54,50),13)]:
    flaeche("Helle Falte",p,x0=180,x1=612,rand=r,innen=i,fall=f,dx=2,schatten=(4,.5),ein=(180,240,556,596))

# ---------- dunkler Sattel in der Mitte
def sattel(X,Z,d,du):
    c=np.broadcast_to(lin((13,16,17)),X.shape+(3,)).copy()
    g=np.exp(-(((X-410)/150)**2+((Z-625)/78)**2)); c+=g[...,None]*lin((76,88,88)); g=np.exp(-(((X-500)/120)**2+((Z-560)/46)**2)); c+=g[...,None]*lin((34,42,44))
    g=np.exp(-(((X-585)/70)**2+((Z-575)/60)**2)); c+=g[...,None]*lin((22,27,29)); k=np.interp(Z,[480,520,560,620,700,770],[690,712,736,790,860,940]); c*=(1-.72*sm((X-600)/110)*sm((Z-505)/60))[...,None]; return np.maximum(c,lin((3,5,6)))
flaeche("Sattel",[(180,480),(240,515),(290,541),(345,555),(400,558),(470,552),(515,536),(548,514),(572,496),(600,488),(645,484),(690,485),(715,494),(735,512),(765,570),(810,618),(870,650),(950,674),(1050,686),(1200,690)],x0=180,x1=1200,farbe=sattel,licht=[(200,(120,124,118)),(330,(190,194,188)),(450,(150,158,156)),(530,(120,130,128)),(575,(60,66,66)),(640,(22,22,21)),(720,(24,24,22)),(850,(12,16,18)),(1200,(10,14,16))],dx=2,schatten=(9,.45))
linie([(712,494),(725,530),(748,570),(785,605),(830,632)],1.6,(66,52,40),.8,(.1,.5),.6)
flaeche("Sattel hell",[(430,558),(470,552),(515,536),(548,514),(572,496),(600,488),(645,484)],[(430,562),(470,557),(530,549),(580,540),(612,528),(630,514),(640,500),(645,484.6)],432,645,rand=[(440,(120,130,128)),(520,(104,112,111)),(575,(60,66,66)),(645,(28,31,31))],innen=[(440,(60,70,71)),(560,(40,47,49)),(645,(26,30,31))],fall=16,schatten=None,schatten_u=(10,.28),dx=1,ein=(432,500))

# ---------- goldene Duenen links
flaeche("Gold 1",[(-220,420),(-60,366),(0,357),(24,355),(48,360),(78,377),(118,413),(168,454),(218,487),(262,511),(320,532)],x1=320,ein=(-222,-221,268,318),rand=[(-220,(190,140,70)),(20,(236,196,118)),(80,(255,232,160)),(160,(222,184,116)),(262,(170,130,80))],innen=[(-50,(150,90,36)),(60,(142,82,32)),(130,(120,70,30)),(200,(90,60,32))],fall=[(0,16),(60,16),(120,12),(200,8)],licht=(255,240,190),dx=2,schatten=(20,.6))
for k,(p,b) in enumerate([([(-220,440),(-40,400),(0,392),(28,389),(58,392),(98,411),(148,444),(198,475),(250,505),(320,535)],(140,80,30)),([(-220,470),(-40,432),(0,424),(38,420),(74,424),(110,438),(158,463),(212,492),(268,520),(330,543)],(122,66,24)),([(-220,490),(-40,462),(0,453),(32,446),(70,443),(108,449),(150,465),(200,488),(258,518),(330,547)],(92,50,18))]):
    flaeche(f"Gold {k+2}",p,x1=330,ein=(-222,-221,272,328),rand=[(-220,(170,116,50)),(40,(214,168,90)),(120,(232,190,116)),(200,(196,150,90)),(330,(120,90,60))],innen=b,fall=[(0,12),(100,10),(200,6)],dx=2,schatten=(9,.35))
LB=[(-220,540),(-40,498),(0,488),(28,480),(56,477),(86,481),(120,494),(160,518),(200,548),(240,574),(288,594),(345,603),(420,609),(480,615),(512,622)]
flaeche("Schiefer 1",[(-220,520),(-40,484),(0,472),(40,460),(80,456),(120,461),(168,477),(225,505),(285,535),(345,558),(410,573),(462,587),(492,600),(506,612),(512,621.5)],[(a,b+3) for a,b in LB],-220,512,rand=[(0,(52,48,34)),(120,(60,68,68)),(250,(98,112,116)),(380,(104,118,120)),(512,(70,82,84))],innen=[(0,(16,19,20)),(200,(17,22,24)),(400,(46,54,55)),(512,(36,43,44))],fall=[(0,18),(200,30),(512,24)],dx=2,schatten=(14,.65))
flaeche("Braune Duene",LB,[(-220,600),(0,536),(50,530),(100,535),(150,549),(200,568),(260,596),(300,607),(350,611),(430,616),(490,620),(512,624)],-220,512,rand=[(0,(104,66,26)),(80,(110,70,28)),(200,(70,40,14)),(300,(24,14,6)),(512,(30,18,8))],innen=[(0,(48,27,8)),(200,(20,10,2)),(512,(8,5,2))],fall=34,licht=[(-50,(160,110,50)),(60,(210,160,80)),(200,(214,160,84)),(350,(190,134,64)),(512,(226,160,76))],dx=2,schatten=(9,.6),schatten_u=(7,.6))
flaeche("Weisse Duene",[(-220,590),(-50,545),(0,534),(50,528),(100,533),(150,547),(200,564),(250,586),(300,611),(350,640),(420,675),(485,701),(560,722)],x1=560,ein=(-222,-221,490,558),rand=[(-50,(52,58,56)),(60,(120,126,122)),(150,(176,190,192)),(230,(196,214,218)),(300,(150,170,174)),(400,(96,112,118)),(560,(70,84,90))],innen=(3,5,6),fall=[(0,30),(100,42),(220,60),(300,52),(450,30)],licht=[(0,(90,94,90)),(120,(200,208,206)),(250,(200,216,220)),(420,(130,150,158))],dx=2,schatten=(10,.6),pot=.8)

# ---------- Vordergrund
flaeche("Goldhuegel rechts",[(1030,704),(1080,681),(1135,656),(1190,627),(1240,601),(1300,577),(1360,562),(1420,557),(1470,560),(1560,574),(1756,625)],x0=1030,rand=[(1030,(96,114,120)),(1150,(120,132,130)),(1230,(130,122,92)),(1320,(116,96,56)),(1420,(86,64,30)),(1756,(40,28,10))],innen=[(1030,(30,38,42)),(1250,(20,18,12)),(1400,(20,14,5)),(1756,(12,9,3))],fall=[(1030,30),(1250,46),(1420,40)],licht=[(1030,(120,142,150)),(1200,(166,166,146)),(1320,(190,160,96)),(1450,(150,112,54)),(1756,(80,56,24))],schatten=(12,.7))
FR=[(-220,655),(-60,612),(0,595),(45,587),(86,584),(130,588),(185,600),(250,624),(330,659),(420,692),(520,718),(620,735),(700,742),(770,744),(850,740),(930,726),(1010,702),(1080,676),(1150,648),(1220,626),(1290,612),(1360,607),(1430,611),(1500,623),(1560,638),(1756,700)]
flaeche("Vordergrund",FR,rand=[(-50,(30,40,44)),(100,(44,58,64)),(250,(74,94,102)),(450,(80,102,112)),(700,(74,94,102)),(950,(82,104,112)),(1130,(70,90,98)),(1300,(34,46,52)),(1560,(22,30,34))],innen=[(0,(2,3,4)),(700,(4,7,9)),(1300,(3,7,10)),(1560,(4,7,9))],fall=[(-50,24),(100,28),(300,46),(500,54),(800,48),(1050,62),(1250,60),(1400,44)],licht=[(-50,(56,74,82)),(150,(78,102,112)),(450,(122,150,160)),(900,(126,154,162)),(1150,(120,146,154)),(1360,(74,98,108)),(1756,(50,64,70))],schatten=(9,.6),pot=.8)
u=kurve(FR); linie([(x,float(u(x))+3.4) for x in range(480,1200,45)],1.4,(120,148,158),.6,(.3,.3),.8)

# ---------- Kugeln (echte Koerper)
import bmesh
def kugel(name,cx,cz,r,c,y,sch=1.0):
    m=bpy.data.meshes.new(name); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=64,v_segments=32,radius=r/100*(D+y)/D)
    for f in b.faces: f.smooth=True
    b.to_mesh(m); b.free(); o=bpy.data.objects.new(name,m); o.location=P(cx,cz,y); col("Kugeln").objects.link(o); m.materials.append(c)
    if sch: scheibe(name+" Schatten",cx+r*.75,cz+r*.55,[(0,(0,0,0),.75*sch),(r*.7,(0,0,0),.6*sch),(r*1.1,(0,0,0),.3*sch),(r*1.7,(0,0,0),0)],y+.3,48)
GO=m_kugel("Kugel Gold",tuple(lin((226,142,50)))); RO=m_kugel("Kugel Rot",tuple(lin((206,22,22))))
for q in [(790,328,9.6,GO,10.5),(1003.5,287.5,5.6,RO,10.5),(1150,552,12.6,RO,-1.2),(721,375,3.6,RO,10.5),(766.5,364,2.2,RO,10.5),(1194,369,2.8,RO,-.5),(486,353,3.6,GO,10.5),(510,378.5,2.5,GO,10.5),(561,189,2.3,GO,10.5),(690,263,1.2,GO,10.5),(1127,350,1.2,RO,10.5),(1150,353,1.1,RO,10.5)]: kugel(f"Kugel {q[0]:.0f}",*q)
for x,z in [(650,231),(799,305),(758,322),(917,305),(935,319),(789,365),(733,335),(467,367),(482,376),(606,350),(575,372),(1027,300),(495,388),(489,398)]: kugel(f"Funke {x}",x,z,.75,GO,10.5,0)

# ---------- Licht, Kameras, Render
from mathutils import Vector
def sonne(n,d,e,ang,c):
    l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.angle=ang; l.color=c; o=bpy.data.objects.new(n,l); col("Licht und Kamera").objects.link(o); o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler(); o.location=Vector(d)*8
sonne("Mondlicht",(-.55,-.55,.63),3.4,.2,(1,.93,.78))
w=bpy.data.worlds.new("Welt Duenen"); scene.world=w
if not w.node_tree: w.use_nodes=True
bg=next((n for n in w.node_tree.nodes if n.type=='BACKGROUND'),None)
if bg: bg.inputs[0].default_value=(.4,.5,.5,1); bg.inputs[1].default_value=.03
def kamera(n,breite,dz=0):
    c=bpy.data.cameras.new(n); c.sensor_width=36; c.lens=36*D/(breite/100); c.clip_end=200; c.shift_y=dz/breite; o=bpy.data.objects.new(n,c); col("Licht und Kamera").objects.link(o); o.location=(0,-D,0); o.rotation_euler=(math.pi/2,0,0); return o
cam=kamera("Kamera",1536); cam2=kamera("Kamera Ultrawide",1770,-6)
uw=bpy.data.scenes.new("Duenen Ultrawide 3440x1440")
for c_ in cols.values(): uw.collection.children.link(c_)
uw.world=w
for s,c,(rx,ry,pc) in((scene,cam,(1536,768,250)),(uw,cam2,(3440,1440,100))):
    s.camera=c; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=rx,ry,pc
    s.cycles.samples=256; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.cycles.transparent_max_bounces=160
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
for win in (bpy.context.window_manager.windows if bpy.context.window_manager else []):
    for ar in win.screen.areas:
        if ar.type=='VIEW_3D': ar.spaces[0].region_3d.view_perspective='CAMERA'
