# Baut die Szene komplett per Python auf (Blender 5.x). Bildkoordinaten: 1536 x 768 px
import bpy, math, random, sys, os
import numpy as np
random.seed(7); rng=np.random.default_rng(7)
D=20.0; W,H=1536,768
def P(px,py,y=0.0):
    s=(D+y)/D/100; return ((px-W/2)*s, y, (H/2-py)*s)
def lin(h,a=1):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(a,)
def mix(a,b,t): t=max(0,min(1,t)); return tuple(a[i]*(1-t)+b[i]*t for i in range(4))

scene=bpy.data.scenes.new("Abstrakte Landschaft")
if bpy.context.window: bpy.context.window.scene=scene
cols={}
def col(n):
    if n not in cols:
        cols[n]=bpy.data.collections.new(n); scene.collection.children.link(cols[n])
    return cols[n]
def add(name,data,c,mat=None):
    o=bpy.data.objects.new(name,data); col(c).objects.link(o)
    if mat: data.materials.append(mat)
    return o
def mesh(name,v,f,c,mat,colors=None):
    m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); m.update()
    if colors is not None:
        a=m.color_attributes.new("Col",'FLOAT_COLOR','POINT')
        a.data.foreach_set("color",np.asarray(colors,dtype=np.float32).ravel())
    return add(name,m,c,mat)

# ---------- Materialien
def newmat(n):
    m=bpy.data.materials.new(n)
    if not m.node_tree: m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear()
    return m,nt,nt.nodes.new,nt.links.new
def m_vcol():
    m,nt,N,L=newmat("Vertexfarbe leuchtend")
    a=N('ShaderNodeVertexColor'); a.layer_name="Col"; e=N('ShaderNodeEmission'); t=N('ShaderNodeBsdfTransparent')
    x=N('ShaderNodeMixShader'); o=N('ShaderNodeOutputMaterial')
    L(a.outputs[0],e.inputs[0]); L(a.outputs[1],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
def ramp(N,stops):
    r=N('ShaderNodeValToRGB'); el=r.color_ramp.elements
    while len(el)<len(stops): el.new(.5)
    for e,(p,c) in zip(el,stops): e.position=p; e.color=c
    return r
def m_planet(name,glow,rim,band,seed):
    """Planet: Verlauf aus der Normalen (Glanzpunkt oben, unten fast schwarz), Lichtsichel am Rand, feine Risse in einem Band.
    glow/rim = Richtung von Glanz und Sichel, band = Liste (cx,cz,Winkel,halbe Laenge,halbe Breite,Staerke)"""
    m,nt,N,L=newmat(name); o=N('ShaderNodeOutputMaterial'); g=N('ShaderNodeNewGeometry'); t=N('ShaderNodeTexCoord')
    def M(op,a,b=None,clamp=False):
        x=N('ShaderNodeMath'); x.operation=op; x.use_clamp=clamp
        for i,q in enumerate((a,b)):
            if q is None: continue
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            else: L(q,x.inputs[i])
        return x.outputs[0]
    def dot(v):
        x=N('ShaderNodeVectorMath'); x.operation='DOT_PRODUCT'; L(g.outputs['Normal'],x.inputs[0]); l=math.sqrt(sum(q*q for q in v)); x.inputs[1].default_value=tuple(q/l for q in v); return x.outputs['Value']
    def step(v,a,b):
        x=N('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP'; L(v,x.inputs[0]); x.inputs[1].default_value=a; x.inputs[2].default_value=b; return x.outputs[0]
    def mixc(f,a,b,mode='MIX'):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
        (L(f,x.inputs[0]) if not isinstance(f,(int,float)) else setattr(x.inputs[0],'default_value',f))
        for i,q in((6,a),(7,b)):
            if isinstance(q,tuple): x.inputs[i].default_value=q
            else: L(q,x.inputs[i])
        return x.outputs[2]
    r=ramp(N,[(0,lin("110c0d")),(.2,lin("1c0f10")),(.456,lin("441414")),(.648,lin("7a1b14")),(.816,lin("bf2614")),(.888,lin("cf4423")),(.945,lin("de7142")),(1,lin("f0a070"))])
    d=dot(glow); L(M('ADD',M('MULTIPLY',d,.8),.2),r.inputs[0]); base=r.outputs[0]
    # Risse
    sep=N('ShaderNodeSeparateXYZ'); L(t.outputs['Object'],sep.inputs[0]); X,Z=sep.outputs['X'],sep.outputs['Z']
    mask=None
    for cx,cz,an,hl,hw,st in band:
        ca,sa=math.cos(an),math.sin(an); dx,dz=M('SUBTRACT',X,cx),M('SUBTRACT',Z,cz)
        u=M('DIVIDE',M('ADD',M('MULTIPLY',dx,ca),M('MULTIPLY',dz,sa)),hl); w=M('DIVIDE',M('SUBTRACT',M('MULTIPLY',dz,ca),M('MULTIPLY',dx,sa)),hw)
        e=M('MULTIPLY',M('MAXIMUM',M('SUBTRACT',1,M('ADD',M('MULTIPLY',u,u),M('MULTIPLY',w,w))),0),st); mask=e if mask is None else M('MAXIMUM',mask,e)
    an=band[0][2]; mp=N('ShaderNodeMapping'); mp.vector_type='TEXTURE'; mp.inputs['Rotation'].default_value=(0,-an-.25,0); mp.inputs['Scale'].default_value=(1.7,1,.75); mp.inputs['Location'].default_value=(seed,seed*.7,seed*1.3); L(t.outputs['Object'],mp.inputs[0])
    def noise(sc,de,ro,di):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=de; n.inputs['Roughness'].default_value=ro; n.inputs['Distortion'].default_value=di; L(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    flaeche=step(M('ADD',noise(4.2,15,.76,.9),M('MULTIPLY',mask,.17)),.632,.672)
    linie=M('SUBTRACT',1,step(M('ABSOLUTE',M('SUBTRACT',noise(2.7,12,.68,1.1),.5)),.0,.017)); linie=M('MULTIPLY',linie,step(mask,.08,.45))
    korn=step(noise(48,3,.7,0),.36,.52)
    k=M('MULTIPLY',M('MAXIMUM',flaeche,M('MULTIPLY',linie,.75)),M('ADD',M('MULTIPLY',korn,.6),.4),True)
    base=mixc(M('MULTIPLY',k,.82),base,lin("1f1214"))
    fl=noise(5,8,.6,.3); fr=ramp(N,[(.3,(.88,.86,.86,1)),(.7,(1.08,1.06,1.05,1))]); L(fl,fr.inputs[0]); base=mixc(1.0,base,fr.outputs[0],'MULTIPLY')
    # Lichtsichel
    v=M('MULTIPLY',dot((0,1,0)),-1); s=M('SUBTRACT',M('SUBTRACT',M('MULTIPLY',dot((rim[0],0,rim[1])),.82),.37),v)
    base=mixc(step(s,-.10,.05),base,mixc(.5,base,lin("f08a55"))); base=mixc(step(s,.0,.09),base,lin("fbeedb"))
    e=N('ShaderNodeEmission'); L(base,e.inputs[0]); L(e.outputs[0],o.inputs[0]); return m
def m_flat(n,c,e=0,rough=.6):
    m,nt,N,L=newmat(n); b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); L(b.outputs[0],o.inputs[0])
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough; b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=e; return m
def m_mount():
    m,nt,N,L=newmat("Berge"); a=N('ShaderNodeVertexColor'); a.layer_name="Col"
    g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=22; n.inputs['Detail'].default_value=8; L(g.outputs['Position'],n.inputs['Vector'])
    r=ramp(N,[(.3,(.82,.82,.82,1)),(.7,(1.1,1.1,1.1,1))]); L(n.outputs[0],r.inputs[0])
    x=N('ShaderNodeVectorMath'); x.operation='MULTIPLY'; L(a.outputs[0],x.inputs[0]); L(r.outputs[0],x.inputs[1])
    b=N('ShaderNodeBsdfDiffuse'); e=N('ShaderNodeEmission'); s=N('ShaderNodeMixShader'); o=N('ShaderNodeOutputMaterial'); s.inputs[0].default_value=.25
    L(x.outputs[0],b.inputs[0]); L(x.outputs[0],e.inputs[0])
    L(e.outputs[0],s.inputs[1]); L(b.outputs[0],s.inputs[2]); L(s.outputs[0],o.inputs[0]); return m
VC=m_vcol(); PLANET=m_planet("Planet gross",(.20,-.80,.62),(.42,.91),[(.36,.26,-.72,.88,.23,1.0),(-.3,-.52,-.05,.5,.13,.55)],3.1)
PLANET2=m_planet("Planet klein",(-.02,-.80,.62),(-.12,.99),[(.12,.45,-.18,.62,.17,.95),(.55,-.05,-.75,.42,.2,1.0),(-.42,-.38,-.15,.45,.17,.85)],7.7); MOUNT=m_mount()
RED=m_flat("Rot Linien",lin("d2301c"),.22); DISC=m_flat("Rot Scheiben",lin("e23c22"),.18); GREY=m_flat("Mond grau",lin("a3a596"),.55,.9)

# ---------- Himmel
cream=lin("e5e2c6"); midc=lin("aaaa90"); dark=lin("2f3638"); fog=lin("2a3133"); black=lin("0a0e10")
Y=40; nx,ny=160,90; v=[];cs=[];f=[]
for j in range(ny+1):
    for i in range(nx+1):
        px=-160+(W+320)*i/nx; py=-60+(H+120)*j/ny; v.append(P(px,py,Y))
        r=math.hypot((px-820)/760,(py-110)/520); c=mix(cream,midc,(r-.12)/.5); c=mix(c,dark,(r-.5)/.6)
        c=mix(c,fog,(py-240)/220); c=mix(c,black,(py-500)/200); cs.append(c)
for j in range(ny):
    for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
mesh("Himmel",v,f,"Himmel",VC,cs)
def poly(name,pts,y,cf,c):
    return mesh(name,[P(x,z,y) for x,z in pts],[tuple(range(len(pts)))],c,VC,[cf(x,z) for x,z in pts])
def himmel(px,py):
    r=math.hypot((px-820)/760,(py-110)/520); c=mix(cream,midc,(r-.12)/.5); c=mix(c,dark,(r-.5)/.6)
    c=mix(c,fog,(py-240)/220); return mix(c,black,(py-500)/200)
def puff(k,px,py,rx,ry,rot,y,hell=.6,a=.9,feder=.05,tief=.88):
    """Weicher Wolkenball: heller Saum oben, geht nach unten in die Himmelsfarbe ueber"""
    n=72; ri=[0,.2,.4,.55,.7,.8,.88,.94,1-feder,1]; v=[];cs=[];f=[]; ca,sa=math.cos(rot),math.sin(rot); lx=-.35 if px>800 else .35
    hl=lin("f3f0d8")
    for i,q in enumerate(ri):
        for j in range(1 if i==0 else n):
            u,w=q*math.cos(2*math.pi*j/n),q*math.sin(2*math.pi*j/n)          # w>0 = nach unten
            x=px+u*rx*ca-w*ry*sa; z=py+u*rx*sa+w*ry*ca
            up=-w*.94+u*lx; s=max(0,min(1,.42+.58*up)); s=s*s*(3-2*s)*(.55+.45*q*q)
            loc=himmel(x,z); sh=tuple(c*tief for c in loc[:3])+(1,); c=mix(sh,mix(loc,hl,hell),s)
            fade=max(0,min(1,(.75-(-up))/1.15)); fade=fade*fade*(3-2*fade)
            v.append(P(x,z,y)); cs.append(c[:3]+(a*fade*(0 if i==len(ri)-1 else 1),))
    for j in range(n): f.append((0,1+j,1+(j+1)%n))
    for i in range(1,len(ri)-1):
        b=1+(i-1)*n
        for j in range(n): f.append((b+j,b+n+j,b+n+(j+1)%n,b+(j+1)%n))
    mesh(f"Wolke {k:03d}",v,f,"Himmel",VC,cs)
wr=random.Random(5); W_=[]
# grosse weiche Baender, die zu den Seiten hin ansteigen
for i in range(28):
    x=wr.uniform(560,1480); z=wr.uniform(120,330)-max(0,x-1000)*.28; steig=-.12-max(0,x-900)/600*.55
    W_.append((x,z,wr.uniform(70,170),wr.uniform(12,30),steig+wr.uniform(-.06,.06),.24,.7,.5,.94))
for i in range(16):
    x=wr.uniform(180,600); W_.append((x,wr.uniform(5,95)+(400-x)*.12,wr.uniform(60,130),wr.uniform(14,30),.25+(400-x)/900,.26,.65,.5,.94))
# Wolkenbaelle aus der Vorlage
for x,z,rx,ry,rot,h in [(1012,18,42,40,0,.55),(1050,42,48,44,0,.65),(1112,28,50,40,-.5,.45),(1150,55,48,32,-.6,.4),(1063,88,27,24,-.2,.6),(1046,68,19,17,0,.6),(1031,96,15,14,0,.6),(1100,92,36,22,-.4,.45),(1180,95,55,24,-.6,.35),
 (700,122,42,21,0,.55),(748,134,46,24,0,.6),(802,130,40,20,0,.6),(852,138,44,18,-.1,.6),(776,156,32,13,0,.5),(832,160,24,11,0,.55),(868,166,32,13,0,.55),(690,170,46,18,.1,.4),
 (975,160,46,20,-.2,.55),(1010,144,34,18,-.3,.6),(1052,150,48,20,-.35,.5),(1105,135,55,22,-.45,.4),(930,186,60,14,-.1,.45),(1010,186,66,15,-.2,.45),(1080,176,60,16,-.35,.4),
 (985,227,23,18,0,.85),(940,240,56,14,-.15,.55),(1022,236,44,13,-.1,.5),(1078,220,46,15,-.3,.5),(885,262,66,13,-.08,.4),(800,248,60,12,.05,.35),(1000,268,70,14,-.12,.4),(760,290,60,14,0,.35),(900,300,80,14,-.05,.3),
 (1240,168,40,26,-.3,.6),(1192,205,32,28,-.2,.7),(1056,268,27,36,0,.8),(1330,40,34,46,.15,.6),
 (436,16,38,34,0,.6),(486,28,38,30,0,.65),(462,44,26,20,0,.55),(528,68,46,20,.05,.6),(592,64,56,24,0,.65),(400,40,40,24,.3,.4),(318,66,46,46,0,.25)]:
    W_.append((x,z,rx,ry,rot,h,.95,.05,.9))
W_.sort(key=lambda q:(q[7]<.2,q[1]+q[3]))            # Baender hinten, tiefer sitzende Baelle vorn
for k,(x,z,rx,ry,rot,h,a,fe,ti) in enumerate(W_): puff(k,x,z,rx,ry,rot,34-k*.035,h,a,fe,ti)
puff(900,276,60,44,44,0,29,.95,1,.03,.95); puff(901,1158,226,33,32,0,29,.95,1,.03,.92); puff(902,1326,86,33,34,0,29,.85,1,.03,.9)
random.seed(21)

# Diagonale Felsflanken oben links / rechts
def flank(name,x0,sgn):
    S=.86; rr=random.Random(name); k=0
    def strip(off,start,L,th,c,a,yy):          # Streifen parallel zum Hang, laeuft spitz und transparent aus
        nonlocal k
        q=[(start,off+S*start-th/2),(start+L*.3,off+S*(start+L*.3)-th/2),(start+L,off+S*(start+L)),(start+L*.45,off+S*(start+L*.45)+th/2),(start,off+S*start+th/2)]
        p=[(x0+sgn*x,z) for x,z in q]; al=[a,a,0,a*.8,a]
        mesh(f"{name} {k:02d}",[P(x,z,yy) for x,z in p],[(0,1,3,4),(1,2,3)],"Himmel",VC,[c[:3]+(w,) for w in al]); k+=1
    for i in range(30):                        # breite dunkle Flaechen
        t=i/29; off=-190+t*640+rr.uniform(-8,8); reach=300-190*abs(t-.42)*1.5
        c=mix(lin("4d5652"),lin("1a2326"),min(1,t*1.5)); c=mix(c,rr.choice([lin("39433f"),lin("141c1f"),lin("2c3638")]),.45)
        strip(off,-150,150+reach*rr.uniform(.85,1.15),rr.uniform(48,80),c,.86,28-i*.02)
    for i in range(26):                        # schmale Lichtstreifen
        off=rr.uniform(-170,330); st=rr.choice([-150,rr.uniform(-20,120)])
        strip(off,st,rr.uniform(90,240),rr.uniform(2,9),rr.choice([lin("7d8375"),lin("666e65"),lin("8f9484")]),rr.uniform(.3,.7),27.2-i*.02)
flank("Flanke links",0,1); flank("Flanke rechts",W,-1)

# ---------- Gotische Türme: Silhouetten aus der Vorlage nachgezeichnet
# Name -> (Tiefe y, Farbe oben, Farbe unten, Ausblenden von/bis in px, Punkte)
def T_(pts,k=3,ox=640,oy=30): return [(x/k+ox,y/k+oy) for x,y in pts]
TUERME={
"Turm 01 blass hinten":(27,"b4b69f","979c8c",(545,600),T_([(335,640),(362,520),(373,425),(385,440),(405,370),(427,248),(447,360),(455,380),(468,520),(475,640),(500,800),(520,1000)])),
"Turm 02 blass rechts":(27,"a3a692","a9ab98",(185,222),T_([(1380,600),(1392,500),(1405,370),(1415,280),(1423,190),(1431,330),(1440,600)])),
"Turm 03 Paar rechts":(26.5,"8b9084","9fa290",(180,224),T_([(1410,600),(1416,480),(1425,420),(1433,300),(1444,268),(1455,320),(1463,370),(1471,322),(1480,410),(1487,510),(1494,600)])),
"Turm 04 links":(27,"2c3538","5d6562",(205,285),T_([(458,440),(468,270),(478,170),(490,108),(498,120),(508,175),(520,250),(532,330),(548,460)],2,0,50)),
"Turm 05 Kathedrale":(25,"969d8e","6a7573",(545,600),T_([(80,760),(88,690),(97,590),(106,560),(114,455),(122,500),(133,495),(147,410),(165,380),(175,335),(182,370),(198,330),(205,225),(222,150),(242,62),(262,170),(275,280),(290,370),(303,405),(312,375),(326,318),(343,410),(350,560),(363,605),(371,560),(385,610),(405,660),(415,600),(425,540),(434,508),(445,570),(462,620),(476,620),(490,690),(502,780),(512,900),(520,1030),(560,1150)])),
"Turm 06":(23,"8b9489","566261",(545,600),T_([(515,1180),(526,1060),(533,930),(538,910),(543,940),(552,870),(560,820),(568,900),(577,960),(584,1060),(600,1200)])),
"Turm 07":(22.5,"7f8982","4f5b5a",(545,600),T_([(1080,1180),(1098,1000),(1108,900),(1122,820),(1135,790),(1150,712),(1165,790),(1175,880),(1190,1000),(1204,1150)])),
"Turm 08":(22,"78827c","485454",(545,600),T_([(385,1200),(397,1020),(405,1060),(420,960),(432,900),(450,835),(467,910),(480,980),(497,1060),(515,1130),(545,1240)])),
"Turm 09":(21.5,"78827d","465253",(545,600),T_([(680,1180),(692,1070),(705,1010),(718,900),(735,870),(753,800),(770,860),(777,930),(793,980),(806,1060),(825,1180)])),
"Turm 10":(21,"6a7571","3e4a4c",(545,600),T_([(975,1200),(990,1070),(1003,1020),(1015,1000),(1027,930),(1040,1000),(1058,1060),(1075,1110),(1095,1180),(1125,1310)])),
"Turm 11 am Block":(20,"5b6664","364144",(545,600),T_([(1100,1380),(1125,1150),(1140,1000),(1150,910),(1168,915),(1175,870),(1187,740),(1198,750),(1207,800),(1215,750),(1225,830),(1245,840),(1262,830),(1290,860),(1330,900)])),
"Turm 12 gross Mitte":(18,"485455","2d383c",(545,600),T_([(720,1250),(735,1160),(745,1085),(757,1160),(785,1200),(800,1120),(815,1020),(832,970),(845,890),(855,855),(868,780),(877,745),(887,697),(908,697),(915,745),(935,805),(945,860),(960,940),(972,1010),(978,1010),(985,1180),(995,1290),(1012,1400)])),
"Turm 13 dunkel vorn":(15,"313b3e","252f33",(545,600),T_([(290,1260),(305,1180),(316,1100),(325,1040),(345,1020),(356,980),(373,1030),(385,1075),(395,1180),(402,1145),(420,1185),(440,1205),(460,1255),(475,1240),(490,1235),(493,1185),(502,1225),(520,1180),(540,1150),(550,1115),(575,1080),(585,960),(598,860),(612,840),(620,780),(628,750),(640,800),(650,835),(667,830),(675,950),(688,1030),(700,1110),(715,1180),(730,1240),(735,1230),(745,1310),(760,1400)])),
}
def turm(name,y,ct,cb,fade,pts):
    rr=random.Random(name); ct,cb=lin(ct),lin(cb); xs=[p[0] for p in pts]; zs=[p[1] for p in pts]; top=min(zs)
    f=lambda x: float(np.interp(x,xs,zs))
    peaks={round(xs[i],2) for i in range(1,len(xs)-1) if zs[i]<=zs[i-1] and zs[i]<=zs[i+1]}
    # Umriss in schmale Mauerstufen zerlegen; Hauptspitzen bleiben spitz
    sil=[]; x=xs[0]
    while x<xs[-1]:
        w=rr.uniform(.9,2.6); x2=min(x+w,xs[-1])
        near=min((abs(p-(x+x2)/2) for p in peaks),default=99)
        if near<3.2: sil+=[(x,f(x)),(x2,f(x2))]; x=x2; continue
        z=(f(x)+f(x2))/2
        if rr.random()<.16 and abs(f(x2)-f(x))>1: h=rr.uniform(4,11); sil+=[(x,z),((x+x2)/2,z-h),(x2,z)]      # Fiale
        else: sil+=[(x,z),(x2,z+rr.uniform(-.4,.4))]
        x=x2
    for p in peaks:
        sil.append((p,f(p)))
    sil.sort(key=lambda q:q[0])
    v=[];cs=[];F=[]; base=fade[1]; rows=[0,.25,.5,.75,1]
    for px,z in sil:
        z=min(z,base-1)
        for t in rows+[2]:
            zz=z+(fade[0]-z)*t if t<=1 else base
            if z>fade[0]: zz=z+(base-z)*min(t,1.25)/1.25
            a=1 if zz<=fade[0] else max(0,1-(zz-fade[0])/(fade[1]-fade[0]))
            v.append(P(px,zz,y)); cs.append(mix(mix(ct,cb,(zz-top)/max(1,min(fade[0],480)-top)),fog,(zz-370)/125)[:3]+(a,))
    m=len(rows)+1
    for i in range(len(sil)-1):
        for j in range(m-1): a=i*m+j; F.append((a,a+1,a+m+1,a+m))
    mesh(name,v,F,"Türme",VC,cs)
for n_,a_ in TUERME.items(): turm(n_,*a_)

# ---------- Berge: nachgezeichnete Gratlinien, dunkle Schraegflaechen, spitze Lichtstreifen
# GRAT: Name -> (Tiefe y, Gratpunkte in Bildpixeln, [(x von, x bis, Richtung, Helligkeit, Bandbreite px, Anzahl, Laenge px)])
BERGE={
"Berg 01 Spitze hinten":(5.6,[(900,520),(930,490),(950,470),(970,452),(990,466),(1030,495),(1100,550),(1200,620)],[(925,972,-1,.45,10,16,60),(972,1090,1,.12,14,14,80)]),
"Berg 02 Mitte hinten":(5.0,[(735,600),(768,566),(800,556),(820,541),(835,546),(865,545),(880,556),(940,600)],[(745,822,-1,.40,10,22,50),(860,930,1,.10,10,8,50)]),
"Berg 03 Senke":(4.5,[(490,500),(540,530),(562,545),(580,555),(597,554),(630,578),(662,598),(690,600),(715,578),(742,560),(768,568),(800,600)],[(530,665,1,.50,8,30,60),(690,745,-1,.35,10,16,45),(742,790,1,.35,8,10,40)]),
"Berg 04 rechts hinten":(4.0,[(1120,600),(1160,580),(1200,553),(1225,547),(1250,556),(1275,578),(1300,590),(1340,570),(1400,545),(1450,540)],[(1130,1228,-1,.30,16,26,60),(1225,1290,1,.12,10,10,40)]),
"Berg 05 am Pfeiler":(3.5,[(290,492),(303,505),(318,520),(336,518),(352,530),(372,546),(392,562),(440,600)],[(300,400,1,.55,12,34,60)]),
"Berg 06 grosser Mittelberg":(3.0,[(740,640),(790,606),(828,574),(855,570),(868,552),(884,533),(902,519),(932,515),(948,508),(962,500),(976,497),(990,504),(1006,519),(1032,522),(1052,545),(1100,585),(1180,640)],[(868,978,-1,.92,15,75,130),(780,868,-1,.45,12,30,70),(985,1034,-1,.55,14,20,32),(1040,1150,1,.10,20,14,90)]),
"Berg 07 Hang Mitte":(2.4,[(250,600),(330,585),(400,575),(450,560),(485,530),(505,535),(524,537),(545,549),(574,565),(585,579),(603,583),(622,597),(645,614),(690,640),(740,670)],[(495,640,1,.72,12,60,90)]),
"Berg 08 grosser Hang rechts":(1.95,[(1230,640),(1290,592),(1318,584),(1345,560),(1380,535),(1405,527),(1430,509),(1452,506),(1475,488),(1498,478),(1512,470),(1556,466),(1650,425)],[(1330,1500,-1,.75,42,95,120),(1290,1420,-1,.55,14,34,70),(1450,1645,-1,.42,50,60,95)]),
"Berg 09 Hang links aussen":(-1.0,[(-110,430),(-30,484),(0,502),(16,507),(32,522),(60,540),(84,556),(108,569),(130,571),(165,590),(230,640)],[(-110,112,1,.66,24,125,95),(60,140,1,.45,8,20,50)]),
"Berg 10 Schulter":(-1.5,[(230,585),(256,563),(270,556),(289,555),(304,567),(322,577),(345,596),(372,613),(398,633),(418,643),(450,665),(520,712)],[(288,430,1,.55,7,36,75),(240,290,-1,.12,14,8,30)]),
"Berg 11 kleine Kuppen":(-2.0,[(420,690),(462,664),(490,656),(505,647),(522,640),(545,644),(565,655),(585,661),(612,657),(640,665),(700,700)],[(520,600,1,.42,14,28,45),(450,525,-1,.30,10,16,30),(585,625,-1,.40,8,12,30)]),
"Berg 12 Kuppen rechts":(-2.5,[(830,660),(858,640),(880,630),(902,633),(940,628),(972,613),(996,620),(1022,616),(1045,614),(1064,592),(1080,576),(1096,574),(1118,581),(1140,574),(1152,571),(1166,579),(1200,600),(1290,660)],[(1050,1158,-1,.70,22,55,85),(930,1064,-1,.42,20,48,60),(845,935,-1,.38,14,28,40)]),
"Berg 13 Hauptberg links":(-3.0,[(60,610),(110,571),(130,562),(148,544),(164,534),(190,532),(213,532),(222,540),(246,558),(262,570),(284,590),(304,606),(326,628),(345,643),(366,654),(402,653),(424,670),(436,676),(466,669),(482,682),(510,703),(538,724),(600,770)],[(192,362,1,.95,20,120,150),(178,330,1,.72,62,40,130),(350,540,1,.62,14,60,95),(112,190,-1,.20,16,16,40)]),
"Berg 13b zweiter Grat":(-3.36,[(90,640),(140,590),(172,557),(186,566),(204,584),(226,592),(246,612),(262,634),(300,655),(334,684),(372,716),(420,746),(480,800)],[(174,400,1,.62,15,60,95)]),
"Berg 14 Vorderberg Mitte":(-4.0,[(440,800),(536,727),(566,703),(588,686),(620,662),(652,640),(682,622),(700,611),(716,608),(730,613),(744,617),(760,612),(776,608),(790,603),(803,613),(824,626),(846,644),(870,664),(894,688),(914,706),(990,768)],[(580,760,-1,.85,20,95,120),(690,792,-1,1.0,12,45,70),(792,915,1,.90,20,75,95),(560,700,-1,.35,46,24,130)]),
"Berg 14b innerer Grat":(-4.36,[(520,800),(600,752),(650,715),(690,690),(722,664),(752,650),(778,668),(806,684),(850,722),(930,790)],[(600,752,-1,.26,12,40,90),(752,860,1,.16,12,24,80)]),
"Berg 15 Vorderhang rechts":(-4.6,[(800,790),(862,741),(890,721),(914,705),(936,692),(954,687),(972,677),(996,672),(1014,668),(1038,659),(1054,658),(1066,663),(1080,653),(1104,640),(1120,628),(1140,611),(1160,612),(1175,604),(1200,615),(1300,660),(1400,740)],[(1000,1172,-1,.68,22,85,105),(866,1040,-1,.55,14,60,75),(1100,1180,-1,.36,46,20,90)]),
"Berg 15b zweiter Grat":(-4.96,[(900,800),(960,752),(1010,712),(1052,684),(1080,676),(1108,654),(1132,640),(1160,628),(1190,640),(1290,720)],[(980,1165,-1,.34,14,55,95)]),
"Berg 16 vorn links":(-5.2,[(-110,505),(-30,560),(0,571),(14,585),(32,591),(50,589),(66,602),(84,618),(120,648),(200,712),(300,790)],[(-110,100,1,.34,14,54,70),(40,180,1,.10,40,16,140)]),
"Berg 17 vorn rechts":(-5.25,[(1290,770),(1360,712),(1410,680),(1440,652),(1462,640),(1480,622),(1504,609),(1530,607),(1560,600),(1650,548)],[(1400,1645,-1,.17,34,60,110)]),
}
def berg(name,y0,ridge,lit):
    rr=random.Random(name); SL=.74
    rx=[];ry=[]
    for (x0,z0),(x1,z1) in zip(ridge,ridge[1:]):        # Grat fein brechen
        n=max(1,int((x1-x0)/6))
        for i in range(n):
            t=i/n; rx.append(x0+(x1-x0)*t); ry.append(z0+(z1-z0)*t+(rr.uniform(-1.7,1.7) if i else 0))
    rx.append(ridge[-1][0]); ry.append(ridge[-1][1])
    R=lambda x: float(np.interp(x,rx,ry))
    dep=lambda x,z,o=0: y0-.28*min(max(z-R(x),0),110)/110-o
    dark0,dark1=lin("1b2326"),lin("080c0e"); lite=lin("dcd8c2"); top=min(ry)
    v=[];f=[];cs=[]
    rows=[0,5,14,30,60,110,180,340]
    for x,z in zip(rx,ry):
        for d in rows:
            zz=z+d; v.append(P(x,zz,dep(x,zz))); cs.append(mix(mix(dark0,dark1,(d/150)**.7),dark1,(zz-600)/130))
    m=len(rows)
    for i in range(len(rx)-1):
        for j in range(m-1): a=i*m+j; f.append((a,a+1,a+m+1,a+m))
    # Streifen: lange Splitter parallel zum Hang, spitz auslaufend, enden im Dunkeln
    def shard(x,off,di,L,w,b,o):
        z=R(x)+off; n=9; st=len(v)
        for k in range(n+1):
            t=k/n; px=x+di*L*t; c=z+L*SL*t+rr.uniform(-.9,.9)
            h=w*((t/.22)**.8 if t<.22 else (1-(t-.22)/.78)**.85)
            up=max(c-h*.5,R(px)+.4); lo=max(c+h*.5,up)
            br=b*(1-t)**.75*max(.03,1-max(0,c-570)/190)*(1.25-.85*min(1,max(0,c-top)/120))
            for zz,q in((up,1.0),(lo,.72)):
                bg=mix(dark0,dark1,(zz-R(px))/110); v.append(P(px,zz,dep(px,zz,o))); cs.append(mix(bg,lite,br*q))
        for k in range(n): a=st+2*k; f.append((a,a+1,a+3,a+2))
    o=.004
    for x0,x1,di,b,band,cnt,L in lit:
        for i in range(max(6,cnt//3)):                    # kaum sichtbare Struktur auf der Schattenflaeche
            o+=.0004; shard(rr.uniform(x0,x1),band+rr.uniform(0,130),di,L*rr.uniform(.8,1.9),rr.uniform(3,10),.035*rr.random(),o)
        for i in range(int(cnt*.62)):
            o+=.0004; u=rr.random()
            off=band*(-math.log(1-u*.93))*.42
            tone=b*rr.choice([.38,.55,.7,.8,.95])*math.exp(-off/(band*2.2))
            shard(rr.uniform(x0,x1),off,di,L*rr.uniform(.45,1.25),rr.uniform(3.5,7+band*.62),tone,o)
        # dunkle Kerben zwischen den Lichtstreifen
        for i in range(cnt//4):
            o+=.0004; shard(rr.uniform(x0,x1),rr.uniform(5,band*1.5),di,L*rr.uniform(.3,.75),rr.uniform(2,6.5),.0,o)
    # feine helle Gratkante, nur auf der Lichtseite
    for x0,x1,di,b,band,cnt,L in lit:
        if b<.3: continue
        xs=[x for x in rx if x0<=x<=x1]; st=len(v); o+=.001
        for x in xs:
            z=R(x); w=rr.uniform(.3,1.7); q=b*.7*max(.05,1-max(0,z-590)/170)
            for zz in(z,z+w): v.append(P(x,zz,dep(x,zz,o))); cs.append(mix(dark0,lite,q))
        for k in range(len(xs)-1): a=st+2*k; f.append((a,a+1,a+3,a+2))
    mesh(name,v,f,"Berge",MOUNT,cs)
for n_,(y_,g_,l_) in BERGE.items(): berg(n_,y_,g_,l_)

# ---------- Steinblöcke: Plattenraster und Tonwerte aus der Vorlage
def m_edge(n,k):
    """Seitenflaeche: oben hell, nach unten ins Dunkle"""
    m,nt,N,L=newmat(n); g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0])
    mr=N('ShaderNodeMapRange'); L(s.outputs['Z'],mr.inputs[0]); mr.inputs[1].default_value=-2; mr.inputs[2].default_value=3
    r=ramp(N,[(0,(.012,.014,.015,1)),(.2,(.045,.045,.042,1)),(.42,(.17,.165,.145,1)),(.65,(.42,.41,.35,1)),(1,(.68,.66,.56,1))]); L(mr.outputs[0],r.inputs[0])
    t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=14; t.inputs['Detail'].default_value=8; L(g.outputs['Position'],t.inputs['Vector'])
    r2=ramp(N,[(.3,(.75,.75,.75,1)),(.6,(1.05,1.05,1.05,1))]); L(t.outputs[0],r2.inputs[0])
    x=N('ShaderNodeVectorMath'); x.operation='MULTIPLY'; L(r.outputs[0],x.inputs[0]); L(r2.outputs[0],x.inputs[1])
    e=N('ShaderNodeEmission'); e.inputs[1].default_value=k; L(x.outputs[0],e.inputs[0]); o=N('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0]); return m
def m_beton():
    m,nt,N,L=newmat("Beton verwittert"); g=N('ShaderNodeNewGeometry'); a=N('ShaderNodeVertexColor'); a.layer_name="Col"
    b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); L(b.outputs[0],o.inputs[0]); b.inputs['Roughness'].default_value=.82; b.inputs['Specular IOR Level'].default_value=.25
    # je Platte versetzte Textur (Alphakanal = Zufallswert)
    mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(a.outputs[1],mu.inputs[0]); mu.inputs[1].default_value=37
    ad=N('ShaderNodeVectorMath'); ad.operation='ADD'; L(g.outputs['Position'],ad.inputs[0]); L(mu.outputs[0],ad.inputs[1])
    def noise(sc,de,ro,di=0):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=de; n.inputs['Roughness'].default_value=ro; n.inputs['Distortion'].default_value=di; L(ad.outputs[0],n.inputs['Vector']); return n.outputs[0]
    prev=a.outputs[0]
    def mul(src,stops):
        nonlocal prev
        r=ramp(N,stops); L(src,r.inputs[0]); x=N('ShaderNodeVectorMath'); x.operation='MULTIPLY'; L(prev,x.inputs[0]); L(r.outputs[0],x.inputs[1]); prev=x.outputs[0]
    w=lambda c:(c,c,c,1)
    mul(noise(1.3,8,.6),[(.3,w(.62)),(.7,(1.35,1.33,1.25,1))])            # grosse Flecken
    mul(noise(55,4,.7),[(.35,w(.62)),(.65,w(1.3))])                       # Korn
    mul(noise(9,12,.78,.6),[(.37,w(.25)),(.455,w(1))])                     # Abplatzungen
    # Risse: duenne Linie, wo verzerrtes Rauschen den Mittelwert kreuzt, nur stellenweise
    c=noise(2.6,10,.62,1.2); s=N('ShaderNodeMath'); s.operation='SUBTRACT'; L(c,s.inputs[0]); s.inputs[1].default_value=.5
    ab=N('ShaderNodeMath'); ab.operation='ABSOLUTE'; L(s.outputs[0],ab.inputs[0])
    mk=ramp(N,[(.47,w(.05)),(.56,w(0))]); L(noise(1.9,2,.5),mk.inputs[0]); av=N('ShaderNodeMath'); av.operation='ADD'; L(ab.outputs[0],av.inputs[0]); L(mk.outputs[0],av.inputs[1])
    mul(av.outputs[0],[(.0,w(.1)),(.011,w(1))])
    L(prev,b.inputs['Base Color']); L(prev,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.22
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.2; bp.inputs['Distance'].default_value=.02; bw=N('ShaderNodeRGBToBW'); L(prev,bw.inputs[0]); L(bw.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return m
BETON=m_beton(); EL=m_edge("Lichtkante links",.75); ER=m_edge("Lichtkante rechts",1.75)
def block(name,y,th,tl,rim=()):
    rr=random.Random(name); left=tl[0][0]<768; v=[];f=[];cs=[];lit=set()
    for i,(x0,y0,x1,y1,tone) in enumerate(tl):
        ex=x1 if left else x0; ym=(y0+y1)/2
        if not any(j!=i and abs((q[0] if left else q[2])-ex)<1.5 and q[1]<ym<q[3] for j,q in enumerate(tl)): lit.add(i)
        g=.3; dy=rr.uniform(-.01,.01); b=len(v)
        q=[P(x0+g,y1-g,y),P(x1-g,y1-g,y),P(x1-g,y0+g,y),P(x0+g,y0+g,y)]
        v+=[(a,y+dy,c) for a,_,c in q]+[(a,y+th,c) for a,_,c in q]
        f+=[tuple(b+k for k in t) for t in((0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(3,2,6,7),(4,5,1,0))]
        c=.062*tone**1.55; cs+=[(c*.75,c*.98,c*1.12,rr.random())]*8
    o=mesh(name,v,f,"Blöcke",BETON,cs); o.data.materials.append(EL if left else ER)
    for p in o.data.polygons:
        if p.index%6==(3 if left else 2) and p.index//6 in lit: p.material_index=1
    b=o.modifiers.new("Fase",'BEVEL'); b.width=.006; b.segments=2; b.limit_method='ANGLE'
    for i,(x0,yy,x1) in enumerate(rim):            # feine Lichtkante oben
        a,bb=P(x0,yy+.9,y-.012),P(x1,yy-.7,y-.012); mesh(f"{name} Oberkante {i+1}",[a,(bb[0],a[1],a[2]),bb,(a[0],a[1],bb[2])],[(0,1,2,3)],"Blöcke",EL if left else ER)
block("Block links aussen",.1,.75,[(-110,292,38,350,.6),(38,292,134,350,.95),(134,292,155,350,1),(-110,350,38,390,.5),(38,350,134,390,.45),(134,350,155,390,.7),(-110,390,38,470,.6),(38,390,110,424,.4),(110,390,155,424,.55),(38,424,110,470,.6),(110,424,155,470,.6),(-110,470,60,560,.7),(60,470,155,560,.45)])
block("Pfeiler links",.35,1.1,[(181,275,215,300,.6),(181,300,215,390,.45),(181,390,215,535,.35),(231,273,281,327,1),(231,327,281,393,.95),(231,393,281,420,.6),(231,420,281,464,.8),(231,464,281,476,.6),(231,476,281,535,.7)])
block("Hauptblock links",0,.5,[(283,73,366,143,1.25),(366,73,411,143,.55),(411,73,455,103,1.45),(411,103,455,143,.6),(455,73,497,143,.65),(497,73,586,143,1.15),(586,73,642,143,1.15),(283,143,367,213,.55),(283,213,367,300,.6),(283,300,367,393,.5),(367,143,586,393,.6),(586,143,642,173,1.2),(586,173,642,213,1.7),(586,213,642,240,.95),(586,240,642,405,1.1),
 (326,393,494,425,.4),(494,393,586,422,.9),(586,405,642,447,.8),(494,422,543,447,.75),(543,422,586,447,.8),(326,425,355,466,.6),(355,425,396,466,.7),(326,466,396,500,1),(396,425,434,466,.6),(434,425,494,466,.95),(396,466,434,534,.95),(434,466,487,534,.85),(396,534,434,578,1.25),(434,534,453,578,1),(453,534,487,578,1.15)],[(283,73,643)])
block("Haken links",.35,.45,[(652,273,684,305,.55),(684,273,735,305,.95),(720,305,735,361,1.05),(720,361,735,397,.95),(720,397,735,440,.9),(720,440,735,500,.75),(545,500,650,535,.7),(650,500,684,535,.8),(684,500,735,535,1.35)],[(652,273,736),(545,499,697)])
block("Haken innen",.62,.3,[(657,305,720,330,.6),(697,330,720,500,.55)])
block("Kern links",.62,.4,[(657,347,688,390,.5),(657,390,688,412,.6)])
block("Hauptblock rechts",0,.75,[(1072,226,1135,281,1.45),(1135,226,1169,281,.6),(1169,226,1201,249,1.3),(1169,249,1201,281,.5),(1072,281,1134,367,1.15),(1134,281,1161,320,.65),(1161,281,1197,320,.9),(1134,320,1161,367,.8),(1161,320,1197,338,1.35),(1161,338,1197,367,.8),(1197,281,1256,367,1.05),(1256,281,1339,338,.7),(1256,338,1339,423,.95),(1072,367,1197,422,.5),(1197,367,1256,480,.5),(1072,422,1197,478,.85),(1256,423,1339,490,.8),(1072,478,1197,535,.75),(1197,480,1256,535,.45),(1256,490,1339,535,.45)],[(1071,226,1201)])
block("Säule rechts",-.3,1.0,[(1354,202,1403,254,1.25),(1354,254,1403,303,.8),(1354,303,1403,350,1),(1354,350,1403,421,.7),(1354,421,1403,453,1.05),(1354,453,1403,535,1)])
block("Winkel rechts",.2,.75,[(1257,105,1356,163,.6),(1356,105,1403,123,1.2),(1356,123,1403,163,.95),(1403,105,1441,123,1.3),(1403,123,1441,163,1.1),(1441,105,1476,163,.75),(1476,105,1523,163,.9),(1257,163,1313,183,.85),(1257,183,1313,237,1.1),(1257,237,1313,282,.9),(1403,163,1523,205,.6)],[(1256,105,1523)])
block("Winkel innen",.55,.4,[(1303,150,1339,290,.75),(1339,150,1403,290,.4)])

# ---------- Kugeln und Scheiben
def ball(name,px,py,r,y,mat,c="Kugeln",drop=False):
    bpy_m=bpy.data.meshes.new(name); import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=48,radius=1)
    if drop:
        for q in bm.verts:
            if q.co.z>0: s=(1-q.co.z)**.9*.9+.0; h=math.hypot(q.co.x,q.co.y); q.co.x*=min(1,(1-q.co.z)**.5); q.co.y*=min(1,(1-q.co.z)**.5); q.co.z*=3.2
    for q in bm.faces: q.smooth=True
    bm.to_mesh(bpy_m); bm.free(); o=add(name,bpy_m,c,mat); o.location=P(px,py,y); s=r/100*(D+y)/D; o.scale=(s,)*3; return o
ball("Planet gross",455,256,135,-.75,PLANET); ball("Planet klein",1216,414,76.5,-.45,PLANET2)
ball("Mond",943,105,30.5,12,GREY); ball("Mond klein",849,62,8.5,12,GREY); ball("Tropfen",809,48,5.5,12,GREY,drop=True)
def disc(i,px,py,r,y):
    import bmesh; m=bpy.data.meshes.new(f"Scheibe {i}"); bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=True,segments=64,radius1=r/100*(D+y)/D,radius2=r/100*(D+y)/D,depth=.16); bm.to_mesh(m); bm.free()
    o=add(f"Scheibe {i}",m,"Kugeln",DISC); o.location=P(px,py,y); o.rotation_euler=(math.pi/2,0,0)
    b=o.modifiers.new("Fase",'BEVEL'); b.width=.012; b.segments=2
for i,a in enumerate([(387,110,12.5,-.1),(16,317,11,0),(307,329,8,-.1),(604,430,8,-.1),(1101,301,15,-.1),(1377,370,11,-.4),(1124,462,7,-.1),(1096,522,7,-.1),(581,24,7,-.1)]): disc(i,*a)

# ---------- Rote Linien
def bar(i,x0,y0,x1,y1,w,y):
    h=w/2; a=P(min(x0,x1)-h,max(y0,y1)+h,y); b=P(max(x0,x1)+h,min(y0,y1)-h,y); t=max(.03,w/100)
    v=[(x,yy,z) for yy in(y,y+t) for x,z in((a[0],a[2]),(b[0],a[2]),(b[0],b[2]),(a[0],b[2]))]
    mesh(f"Linie {i:02d}",v,[(0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(3,2,6,7),(4,5,1,0)],"Linien",RED)
F_=-.35; N_=-7.2
segs=[((223.5,12),(223.5,537),14,-.1),((177,53),(177,532),3.4,-.12),((108,290),(108,169),(128,169),2.4,F_),((145,169),(177,169),2.4,F_),
((-110,391),(283,391),2,F_),((432,424),(77,424),(77,516),(149,516),(149,541),2,F_),((-110,476),(1650,476),2.6,-1.95),
((664,450),(487,450),(487,580),(374,580),3.4,F_),((360,507),(873,507),(873,625),2.6,N_),((360,601),(1160,601),2.6,N_),((873,614),(972,614),2,N_),((-110,662),(149,662),2.2,N_),
((849,228),(849,472),2.6,F_),((1004,374),(1004,527),2.4,F_),((1065,303),(1037,303),(1037,581),(1120,581),1.8,N_),((1037,270),(1037,303),1.8,F_),((1037,369),(1064,369),1.8,F_),
((1276,-20),(1276,104),2.8,F_),((1222,122),(1222,280),2.6,F_),((1522,137),(1248,137),(1248,280),2.8,F_),((1147,253),(1337,253),2.8,F_),((1505,211),(1402,211),(1402,533),2.2,F_),
((1402,455),(1451,455),(1451,526),2.4,F_),((1276,535),(1276,594),2.4,N_),((1096,660),(1280,660),2.6,N_),((1310,660),(1497,660),2.6,N_)]
i=0
for s in segs:
    *pts,w,y=s
    for a,b in zip(pts,pts[1:]): bar(i,*a,*b,w,y); i+=1
# dunkler Doppelstrich
o=bpy.data.objects["Linie 00"]
# Treppe
def T(t,side):
    a,b=((1153,592),(1310,655)) if side==0 else ((1282,592),(1481,655)); return P(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,-7.2-1.2*t)
for i,(t0,t1) in enumerate([(0,.16),(.21,.38),(.44,.64),(.71,1)]):
    q=[T(t0,0),T(t0,1),T(t1,1),T(t1,0)]; v=q+[(x,y,z-.045) for x,y,z in q]
    mesh(f"Stufe {i+1}",v,[(3,2,1,0),(4,5,6,7),(3,7,6,2),(0,1,5,4),(1,2,6,5),(3,0,4,7)],"Linien",DISC)

# ---------- Licht, Kamera, Render
def light(n,t,loc,e,size,color,target=None):
    from mathutils import Vector
    l=bpy.data.lights.new(n,t); l.energy=e; l.color=color
    if t=='AREA': l.size=size
    elif t=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=add(n,l,"Licht und Kamera"); o.location=loc
    if target: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
warm=(1,.97,.88)
light("Hauptlicht oben",'AREA',(-1.5,-5.5,11),1500,3.5,warm,(-1.5,0,0))
light("Gegenlicht Mitte",'POINT',(.6,1.2,3.2),420,.8,warm)
light("Fuellicht",'AREA',(0,-17,2),45,8,(.8,.92,1),(0,0,0))
w=bpy.data.worlds.new("Welt"); scene.world=w
if not w.node_tree: w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND') if any(n.type=='BACKGROUND' for n in w.node_tree.nodes) else None
if bg: bg.inputs[0].default_value=(.03,.035,.04,1); bg.inputs[1].default_value=.6
cd=bpy.data.cameras.new("Kamera"); cd.sensor_width=36; cd.lens=36*D/15.36; cd.clip_end=200
cam=add("Kamera",cd,"Licht und Kamera"); cam.location=(0,-D,0); cam.rotation_euler=(math.pi/2,0,0); scene.camera=cam
r=scene.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=250   # 3840 x 1920 (4K-Breite)
scene.cycles.samples=128; scene.cycles.use_denoising=True; scene.cycles.transparent_max_bounces=160; scene.cycles.max_bounces=5
scene.view_settings.view_transform='Standard'; scene.view_settings.look='None'
for win in (bpy.context.window_manager.windows if bpy.context.window_manager else []):
    for ar in win.screen.areas:
        if ar.type=='VIEW_3D': ar.spaces[0].region_3d.view_perspective='CAMERA'

# ---------- Zweite Szene: gleiche Objekte, eigene Kamera und Aufloesung fuer 21:9-Monitore
BW=1640                                              # sichtbare Breite in Bildpixeln (Vorlage: 1536)
cd2=bpy.data.cameras.new("Kamera Ultrawide"); cd2.sensor_width=36; cd2.lens=36*D/(BW/100); cd2.clip_end=200; cd2.shift_y=.025
cam2=add("Kamera Ultrawide",cd2,"Licht und Kamera"); cam2.location=cam.location; cam2.rotation_euler=cam.rotation_euler
uw=bpy.data.scenes.new("Ultrawide 3440x1440")
for c_ in cols.values(): uw.collection.children.link(c_)
uw.world=scene.world; uw.camera=cam2
uw.render.engine='CYCLES'; uw.render.resolution_x,uw.render.resolution_y,uw.render.resolution_percentage=3440,1440,100
for k_ in("samples","use_denoising","transparent_max_bounces","max_bounces"): setattr(uw.cycles,k_,getattr(scene.cycles,k_))
uw.view_settings.view_transform='Standard'; uw.view_settings.look='None'
