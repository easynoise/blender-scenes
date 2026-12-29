# Wuerfelfeld mit gluehenden Fugen - baut die Szene komplett per Python auf (Blender 5.x)
# Die Kamera wurde aus den Fluchtlinien der Vorlage (1536 x 768) zurueckgerechnet, die Wuerfel aus ihren Eckpunkten.
import bpy, math, random
import numpy as np
W,H=1536,768; F=1418.59; CZ=14.0
M=np.array([[0.664307, 0.747454, 0.002965], [0.364924, -0.320863, -0.874], [-0.652324, 0.581687, -0.485916]])     # Zeilen: Kamera rechts, unten, vorn (in Weltkoordinaten)
C=np.array([0,0,CZ])
# Name: (x0,x1,y0,y1,z oben,z unten oder None)
WUERFEL={
"M":(-9.22, -6.70, 16.19, 18.07, 1.60, 0.02),
"K":(-11.82, -9.66, 15.59, 17.66, 2.00, -0.39),
"J":(-14.19, -12.19, 16.34, 18.23, 1.70, None),
"C":(-17.65, -15.69, 13.34, 15.16, 2.40, -2.38),
"C2":(-19.69, -17.52, 16.38, 18.84, 1.50, None),
"P1":(-14.34, -12.11, 20.90, 22.60, 2.00, -0.13),
"P2":(-16.22, -14.88, 21.33, 23.20, 1.70, None),
"Q":(-12.55, -10.75, 23.22, 25.25, 2.40, 1.18),
"S1":(-15.28, -13.13, 28.85, 32.04, 1.50, None),
"S2":(-18.16, -16.52, 26.82, 28.84, 1.00, None),
"S3":(-15.33, -13.17, 32.29, 34.33, 1.40, None),
"S4":(-13.09, -11.08, 30.11, 32.11, 1.00, None),
"T1":(-8.96, -7.78, 20.12, 21.58, 1.00, None),
"T2":(-9.81, -8.52, 26.45, 27.56, 0.60, None),
"U1":(-23.73, -21.96, 21.68, 24.04, 0.90, 0.05),
"U2":(-16.96, -15.82, 17.16, 18.50, 0.00, None),
"V1":(-14.13, -12.50, 14.36, 16.29, -0.40, None),
"V2":(-11.53, -9.51, 8.95, 10.73, 1.30, None),
"V3":(-10.80, -9.55, 11.96, 13.36, 0.20, None),
"V4":(-9.54, -7.89, 12.23, 13.68, 0.00, None),
"V5":(-6.22, -4.02, 15.86, 16.47, 0.90, None),
"V6":(-6.56, -4.13, 17.81, 20.02, 0.00, None),
"V7":(-7.42, -5.54, 20.46, 21.49, -0.20, None),
"V8":(-7.62, -5.19, 22.47, 24.32, 0.60, None),
"W1":(-30.25, -28.05, 24.51, 27.52, 2.90, 1.09),
"W2":(-26.23, -25.61, 25.76, 27.87, 2.40, -0.13),
"W3":(-27.82, -25.82, 28.53, 31.05, 3.80, None),
"L1":(-25.10, -23.10, 9.30, 11.24, 1.20, -0.71),
"L2":(-18.98, -17.36, 9.96, 11.59, 0.70, -1.6),
"L3":(-17.36, -15.66, 11.20, 13.06, 1.20, -0.6),
"L4":(-31.22, -28.10, 12.76, 14.68, 3.00, -0.52),
"L5":(-36.67, -33.75, 14.69, 17.09, 4.60, 1.49),
"L6":(-20.12, -19.21, 6.26, 7.93, 0.90, -0.93),
"L7":(-16.68, -15.32, 9.60, 11.16, 0.00, -1.26),
"L8":(-16.26, -15.22, 4.38, 6.78, 0.90, 0.07),
"L9":(-23.19, -21.26, 13.86, 15.37, 0.40, None),
"L10":(-21.14, -19.42, 13.85, 15.39, 0.30, None),
"L11":(-27.77, -26.21, 14.73, 16.65, 1.10, -0.61),
"L12":(-32.42, -27.95, 16.98, 19.31, 0.80, None),
"L13":(-24.87, -22.58, 7.03, 8.97, -0.10, None),
"L14":(-25.70, -22.32, 5.67, 6.81, 0.10, None),
"L15":(-33.00, -31.75, 10.98, 13.03, 2.80, -1.1),
"L16":(-26.59, -25.72, 4.65, 6.66, 1.90, 0.26),
"L17":(-29.44, -28.13, 5.64, 7.29, 3.40, 1.4)}
rr=random.Random(11)
def un(px,pz,z):
    d=M.T@np.array([(px-W/2)/F,(pz-H/2)/F,1]); return C+d*((z-CZ)/d[2])
def pr(x,y,z):
    q=M@(np.array([x,y,z])-C); return (W/2+F*q[0]/q[2],H/2+F*q[1]/q[2]) if q[2]>.5 else (1e6,1e6)
def aus_pixel(N,L,R,z,zu):                              # Wuerfel aus drei Eckpunkten der Oberseite
    n,l,r=un(*N,z),un(*L,z),un(*R,z); return (l[0],n[0],n[1],r[1],z,zu)
WUERFEL.update({
 "G1":aus_pixel((-60,567),(-105,480),(150,497),.9,-2.3),
 "G2":aus_pixel((55,87),(20,40),(170,65),3.3,-1.2),
 "G4":aus_pixel((512,-10),(470,-45),(600,-35),5.0,1.9),
 "G5":aus_pixel((607,-10),(556,-50),(698,-35),5.3,1.2),
 "G3":aus_pixel((392,-30),(375,-45),(468,-52),5.4,1.4),
 "H1":aus_pixel((1010,-20),(985,-30),(1052,-34),6.2,None),
 "H2":aus_pixel((1128,-14),(1078,-32),(1160,-26),6.4,None),
 "H3":aus_pixel((1180,-30),(1166,-36),(1206,-42),6.6,None),
 "H4":aus_pixel((1235,-40),(1212,-50),(1268,-56),6.6,None)})

g=WUERFEL["G2"]; WUERFEL["G2b"]=(g[0]-.3,g[1]+.18,g[2]-.18,g[3]+.18,8.0,3.42)
scene=bpy.data.scenes.new("Wuerfelfeld")
if bpy.context.window: bpy.context.window.scene=scene
cols={}
def col(n):
    if n not in cols: cols[n]=bpy.data.collections.new(n); scene.collection.children.link(cols[n])
    return cols[n]
FOG=(.105,.245,.235)
def material(name,bau):
    """Material mit Dunst: weit hinten rechts blendet alles in die Nebelfarbe ueber"""
    m=bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear(); N,L=nt.nodes.new,nt.links.new
    sh=bau(N,L); cd=N('ShaderNodeCameraData'); tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Window'],sp.inputs[0])
    def mr(v,a,b,c=0,d=1):
        x=N('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP'; L(v,x.inputs[0]); x.inputs[1].default_value=a; x.inputs[2].default_value=b; x.inputs[3].default_value=c; x.inputs[4].default_value=d; return x.outputs[0]
    def mul(a,b): x=N('ShaderNodeMath'); x.operation='MULTIPLY'; L(a,x.inputs[0]); L(b,x.inputs[1]); return x.outputs[0]
    fac=mul(mr(cd.outputs['View Distance'],25,60),mr(sp.outputs['X'],.24,.78,.08,1))
    lp=N('ShaderNodeLightPath'); fac=mul(fac,lp.outputs['Is Camera Ray'])
    e=N('ShaderNodeEmission'); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.45; cr.color_ramp.elements[0].color=(.018,.055,.060,1); cr.color_ramp.elements[1].position=.92; cr.color_ramp.elements[1].color=FOG+(1,)
    L(sp.outputs['X'],cr.inputs[0]); L(cr.outputs[0],e.inputs[0])
    x=N('ShaderNodeMixShader'); L(fac,x.inputs[0]); L(sh,x.inputs[1]); L(e.outputs[0],x.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); return m
def b_metall(N,L):
    b=N('ShaderNodeBsdfPrincipled'); g=N('ShaderNodeNewGeometry')
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.3; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.65; L(g.outputs['Position'],n.inputs['Vector'])
    a=N('ShaderNodeVertexColor'); a.layer_name="Col"
    r=N('ShaderNodeMapRange'); L(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.33; r.inputs[4].default_value=.39; L(r.outputs[0],b.inputs['Roughness'])
    s=N('ShaderNodeVectorMath'); s.operation='SCALE'; s.inputs[0].default_value=(.034,.062,.066); L(a.outputs[0],s.inputs['Scale']); L(s.outputs[0],b.inputs['Base Color'])
    b.inputs['Metallic'].default_value=.45; b.inputs['Specular IOR Level'].default_value=.55; return b.outputs[0]
def b_glut(N,L):                                        # Boden der Gruben: gelb-orange Glut mit Streifen
    g=N('ShaderNodeNewGeometry'); a=N('ShaderNodeVertexColor'); a.layer_name="Col"
    mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.1,4.2,1); L(g.outputs['Position'],mp.inputs[0])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.5; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.7; n.inputs['Distortion'].default_value=.15; L(mp.outputs[0],n.inputs['Vector'])
    m=N('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; L(n.outputs[0],m.inputs[0]); m.inputs[1].default_value=.52; L(a.outputs[0],m.inputs[2])
    r=N('ShaderNodeValToRGB'); el=r.color_ramp.elements; st=[(.14,(.035,.003,.001)),(.36,(.42,.030,.002)),(.58,(1,.17,.006)),(.84,(1,.62,.07))]
    while len(el)<4: el.new(.5)
    for e_,(p,c) in zip(el,st): e_.position=p; e_.color=c+(1,)
    sb=N('ShaderNodeMath'); sb.operation='SUBTRACT'; L(m.outputs[0],sb.inputs[0]); sb.inputs[1].default_value=.16; L(sb.outputs[0],r.inputs[0])
    e=N('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=1.25; return e.outputs[0]
def leucht(c,s):
    def f(N,L): e=N('ShaderNodeEmission'); e.inputs[0].default_value=c+(1,); e.inputs[1].default_value=s; return e.outputs[0]
    return f
METALL=material("Metall petrol",b_metall); GLUT=material("Glut",b_glut); ROT=material("Fuge rot",leucht((1,.018,.004),.72)); ORANGE=material("Fuge orange",leucht((1,.13,.012),.85)); FUNKE=material("Kratzer",leucht((1,.30,.08),.55)); SILBER=material("Lichtkante",leucht((.42,.62,.60),.8))

class Netz:                                             # sammelt Quader in einem Mesh
    def __init__(s): s.v=[];s.f=[];s.c=[]
    def quader(s,x0,x1,y0,y1,z0,z1,hell=1.0,ecken=None):
        b=len(s.v); s.v+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        s.f+=[tuple(b+i for i in q) for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]; s.c+=(ecken*2 if ecken else [hell]*8)
    def flaeche(s,p,hell=1.0): b=len(s.v); s.v+=p; s.f.append(tuple(range(b,b+len(p)))); s.c+=[hell]*len(p)
    def fertig(s,name,c,m,fase=0):
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,q)) for q in s.v],[],s.f); me.update()
        a=me.color_attributes.new("Col",'FLOAT_COLOR','POINT'); a.data.foreach_set("color",np.array([(q,q,q,1) for q in s.c],dtype=np.float32).ravel())
        o=bpy.data.objects.new(name,me); col(c).objects.link(o); me.materials.append(m)
        if fase: b=o.modifiers.new("Fase",'BEVEL'); b.width=fase; b.segments=3; b.limit_method='ANGLE'; b.harden_normals=False
        return o
TIEF=-2.7; G=.035                                       # Grundtiefe, halbe Fugenbreite
# ---------- Hauptwuerfel. Fugen: Name -> [(Abstand von oben, Dicke, Material)]
NAHT={"K":[(.95,.075,ROT)],"V1":[(.16,.05,ROT),(.75,.07,ROT)],"L1":[(1.93,.05,ROT)],"L4":[(.04,.03,ORANGE)],"L5":[(3.13,.05,ROT)],"L3":[(.10,.03,ROT),(1.0,.015,ORANGE)],"S1":[(.36,.03,ORANGE)],"S3":[(.3,.03,ORANGE)],
 "T1":[(.30,.035,ORANGE)],"T2":[(.26,.03,ORANGE)],"L7":[(1.0,.03,ROT)],"L6":[(1.25,.03,ROT)],"L15":[(3.6,.03,ROT)],"L16":[(1.6,.05,ROT)],"L17":[(1.95,.04,ORANGE)],"L11":[(.12,.02,ORANGE)],"W1":[(1.75,.03,ROT)],"W2":[(.05,.03,ROT)],
 "W3":[(1.2,.03,ROT)],"G1":[(1.45,.04,ROT),(2.3,.03,ROT)],"G2":[(2.0,.02,ROT),(3.0,.02,ORANGE)],"U2":[(.35,.05,ROT)],"C":[(2.6,.02,ORANGE)],"L2":[(1.0,.02,ORANGE)],"H2":[(4.2,.05,ORANGE)],"H3":[(3.4,.04,ORANGE)],"V7":[(.12,.03,ROT)],"V6":[(.1,.03,ROT)],"G5":[(2.2,.03,ROT)],"G4":[(1.5,.03,ROT)],"H1":[(3.5,.03,ORANGE)],"H4":[(2.8,.03,ORANGE)],"G2b":[(1.5,.03,ORANGE)],"M":[(1.60,.05,ORANGE)]}
DECKEL={"Q":(.22,.10),"S1":(.20,.07),"T1":(.18,.10),"T2":(.2,.10),"V3":(.16,.07),"U2":(.2,.16),"S3":(.16,.06)}      # aufgesetzte Platte: Hoehe, Rand
SCHWEBT={"G2","G2b","G3","G4","G5","M"}
KANTE={"P1":("N",.045,ROT),"M":("L",.10,ROT),"L15":("L",.06,ROT),"L4":("L",.03,ORANGE),"L1":("N",.03,ROT),"W2":("L",.03,ROT),"L11":("L",.035,ROT),"L2":("L",.03,ORANGE),"L13":("L",.02,ROT),"H1":("L",.035,ORANGE),"L7":("L",.05,ROT),"W1":("L",.04,ROT),"L5":("R",.02,ORANGE),"W3":("L",.03,ROT)}
def hell(z): return 1.0
leuchten={id(m):(Netz(),m,n) for m,n in((ROT,"Fugen rot"),(ORANGE,"Fugen orange"),(SILBER,"Kanten hell"))}
def L_(m): return leuchten[id(m)][0]
for n,(x0,x1,y0,y1,z,zu) in WUERFEL.items():
    t=Netz(); u=(zu if zu is not None and (n in SCHWEBT) else TIEF); a0,a1,b0,b1=x0+G,x1-G,y0+G,y1-G; oben=z
    if n in DECKEL:
        h,r=DECKEL[n]; t.quader(a0+r*.3,a1-r*.3,b0+r*.3,b1-r*.3,z-h+.03,z); t.quader(a0+r,a1-r,b0+r,b1-r,z-h-.03,z-h+.05,.5); oben=z-h-.02
    for ab,d,m in NAHT.get(n,[]):
        zz=z-ab
        if zz-d<u or zz>=oben: 
            if zz<=u+.01: L_(m).quader(a0-.02,a1+.02,b0-.02,b1+.02,zz-d,zz)
            continue
        t.quader(a0,a1,b0,b1,zz,oben); L_(m).quader(a0+.015,a1-.015,b0+.015,b1-.015,zz-d-.01,zz+.01); oben=zz-d
    t.quader(a0,a1,b0,b1,u,oben)
    t.fertig("Wuerfel "+n,"Hauptwuerfel",METALL,.035)
    if n in KANTE:
        e,d,m=KANTE[n]; ex,ey={"N":(x1-G,y0+G),"L":(x0-d*.2,y0),"R":(x1,y1)}[e]
        L_(m).quader(ex-d*.5,ex+d*.5,ey-d*.5,ey+d*.5,max(u,TIEF),z-.03)

# ---------- Glutgruben: Bereiche im Bild, in denen der Boden tief liegt und glueht
GRUBEN=[([(118,352),(218,316),(330,300),(356,306),(275,335),(290,378),(150,402)],-1.0,.30),([(362,556),(472,510),(532,632),(430,684),(362,604)],-1.5,.22),([(398,112),(500,88),(548,142),(440,160)],-.6,.30),
 ([(598,206),(650,196),(665,226),(604,248)],-.7,.2),([(815,494),(920,468),(920,506),(850,548),(786,512)],-1.4,.32),([(733,618),(846,556),(846,592),(760,646)],-1.9,.10),([(962,150),(1004,138),(1004,182),(962,188)],-.5,.36),
 ([(1146,634),(1312,688),(1302,750),(1138,744)],-.9,.05),([(1186,480),(1240,456),(1302,488),(1282,512),(1200,512)],-1.1,.12),([(5,744),(212,676),(246,745),(120,775),(5,775)],-1.3,.14),([(186,650),(362,592),(372,612),(230,682)],-1.4,.08),([(545,655),(600,645),(600,700),(560,700)],-1.4,.08)]
def innen(p,poly):
    r=False; j=len(poly)-1
    for i in range(len(poly)):
        (xi,yi),(xj,yj)=poly[i],poly[j]
        if (yi>p[1])!=(yj>p[1]) and p[0]<(xj-xi)*(p[1]-yi)/(yj-yi)+xi: r=not r
        j=i
    return r
BEL=[(v[0],v[1],v[2],v[3],v[4]) for k,v in WUERFEL.items() if k not in("G3","G4","G5","G2b")]
def drin(x0,x1,y0,y1): return [b for b in BEL if min(x1,b[1])-max(x0,b[0])>.02 and min(y1,b[3])-max(y0,b[2])>.02]
def sichtbar(x0,x1,y0,y1):
    for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1),((x0+x1)/2,(y0+y1)/2)):
        a,b=pr(x,y,0)
        if -260<a<W+260 and -150<b<H+260: return True
    return False
fuell=Netz(); glut=Netz(); funken=Netz(); flaechen=[]
HELL=[(165,345),(412,545),(432,122),(618,214),(900,482),(836,574),(985,160),(1235,668),(1275,495),(60,748),(285,620),(562,672)]
def glutwert(x,y,g):
    k=GRUBEN.index(g); p=pr(x,y,g[1]); d=math.hypot(p[0]-HELL[k][0],(p[1]-HELL[k][1])*1.35); r=max(60,math.dist(g[0][0],g[0][2])*.62)
    return g[2]*.7+.66*max(0,1-d/r)**.75-.04
RECHT=[]                                               # Gruben als achsparallele Rechtecke im Boden
for p,z,h in GRUBEN:
    q=[un(a,b,t) for a,b in p for t in(z,-.1)]; xs=sorted(k[0] for k in q); ys=sorted(k[1] for k in q); RECHT.append((xs[1],xs[-2],ys[1],ys[-2]))
def ausschneiden(r,k=0):
    """Rechteck minus alle Gruben -> Restrechtecke"""
    for i in range(k,len(RECHT)):
        a=RECHT[i]; x0,x1,y0,y1=r
        if min(x1,a[1])-max(x0,a[0])>.01 and min(y1,a[3])-max(y0,a[2])>.01:
            o=[]
            if y1>a[3]: o.append((x0,x1,a[3],y1))
            if y0<a[2]: o.append((x0,x1,y0,a[2]))
            u,v=max(y0,a[2]),min(y1,a[3])
            if x0<a[0]: o.append((x0,a[0],u,v))
            if x1>a[1]: o.append((a[1],x1,u,v))
            return [t for q in o for t in ausschneiden(q,i+1)]
    return [r]
for g,r in zip(GRUBEN,RECHT):                           # gekachelter Glutboden
    nx,ny=max(1,round((r[1]-r[0])/.62)),max(1,round((r[3]-r[2])/.62)); dx,dy=(r[1]-r[0])/nx,(r[3]-r[2])/ny
    for a in range(nx):
        for b in range(ny):
            x0,x1,y0,y1=r[0]+a*dx,r[0]+(a+1)*dx,r[2]+b*dy,r[2]+(b+1)*dy; k=rr.uniform(-.09,.09)
            glut.quader(x0+.022,x1-.022,y0+.022,y1-.022,TIEF,g[1]+rr.choice([-.12,-.06,0,0,.06]),ecken=[glutwert(x,y,g)+k for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
def zelle(x0,x1,y0,y1,tiefe):
    if tiefe==0:
        t=ausschneiden((x0,x1,y0,y1))
        if t!=[(x0,x1,y0,y1)]:
            for q in t:
                if q[1]-q[0]>.08 and q[3]-q[2]>.08: zelle(*q,2)
            return
    if not sichtbar(x0,x1,y0,y1): return
    b=drin(x0,x1,y0,y1); a=pr((x0+x1)/2,(y0+y1)/2,0); z=rr.choice([-.42,-.30,-.18,-.10,-.04,0,.05,.12])
    if tiefe<1 and rr.random()<(.75 if b else .45) or (tiefe==1 and rr.random()<.12): return teile(x0,x1,y0,y1,tiefe)
    if b: z=min([z]+[q[4]-.22 for q in b])               # steckt der Wuerfel darin, bleibt die Platte darunter
    elif a[0]<720 and a[1]<70: z=rr.uniform(2.2,5.5)
    elif a[0]<60 and a[1]<420: z=rr.uniform(1.5,3)
    elif a[0]>1250 and a[1]<200 and rr.random()<.22: z=rr.uniform(.5,1.3)
    elif 720<a[0]<1290 and a[1]<60: z=rr.uniform(3.5,6.5)
    fuell.quader(x0+G,x1-G,y0+G,y1-G,TIEF,z,rr.uniform(.75,1.2)); flaechen.append((x0,x1,y0,y1,z,len(b)))
    if not b and rr.random()<.14: i=.14; fuell.quader(x0+i,x1-i,y0+i,y1-i,z-.02,z+rr.uniform(.05,.14),1)
def teile(x0,x1,y0,y1,tiefe):
    mx,my=(x0+x1)/2,(y0+y1)/2
    if tiefe==0 and rr.random()<.5:
        for q in((x0,mx,y0,y1),(mx,x1,y0,y1)) if rr.random()<.5 else ((x0,x1,y0,my),(x0,x1,my,y1)): zelle(*q,1)
    else:
        for q in((x0,mx,y0,my),(mx,x1,y0,my),(x0,mx,my,y1),(mx,x1,my,y1)): zelle(*q,tiefe+1)
x=-86
while x<6:
    sx=2.4; y=-2
    while y<112:
        zelle(x,x+sx,y,y+2.4,0); y+=2.4
    x+=sx
fuell.fertig("Fuellplatten","Boden",METALL,.03); glut.fertig("Glutboden","Boden",GLUT,.02)
gr=Netz(); gr.flaeche([(-120,-10,TIEF),(20,-10,TIEF),(20,130,TIEF),(-120,130,TIEF)]); gr.fertig("Untergrund rot","Boden",material("Untergrund",leucht((1,.03,.004),.30)))

# ---------- Leuchtende Fugen zwischen Bodenplatten, Kratzer und Funken
for x0,x1,y0,y1,z,_ in flaechen:
    if not _ and rr.random()<.24: L_(ROT if rr.random()<.6 else ORANGE).quader(x1-.03,x1+.012,y0+.05,y1-.05,z-.055,z-.02)
    if not _ and rr.random()<.20: L_(ROT if rr.random()<.6 else ORANGE).quader(x0+.05,x1-.05,y0-.012,y0+.03,z-.055,z-.02)
def kratzer(x0,x1,y0,y1,z,zu,k):
    for _ in range(k):
        a=rr.random(); w=rr.uniform(.004,.013); l=rr.uniform(.12,.75)*(x1-x0)*.6
        if a<.62:                                       # Oberseite
            px,py=rr.uniform(x0+.1,x1-.1),rr.uniform(y0+.1,y1-.1); e=.004
            if rr.random()<.9: q=min(px+l,x1-.08); funken.flaeche([(px,py-w*.3,z+e),(q,py-w,z+e),(q,py+w,z+e),(px,py+w*.3,z+e)])
            else: q=min(py+l,y1-.08); funken.flaeche([(px-w*.3,py,z+e),(px+w*.3,py,z+e),(px+w,q,z+e),(px-w,q,z+e)])
        else:                                           # Seitenflaechen
            h=rr.uniform(max(zu,z-2.2)+.1,z-.1); r=rr.random()<.5; e=.004
            if a<.82:
                py=rr.uniform(y0+.1,y1-.1); X=x1-G+e
                if r: q=min(py+l,y1-.1); funken.flaeche([(X,py,h-w*.4),(X,q,h-w),(X,q,h+w),(X,py,h+w*.4)])
                else: funken.flaeche([(X,py-w*.7,h),(X,py+w*.7,h),(X,py+w*.2,min(h+l*.8,z-.06)),(X,py-w*.2,min(h+l*.8,z-.06))])
            else:
                px=rr.uniform(x0+.1,x1-.1); Y=y0+G-e; q=min(px+l,x1-.1); funken.flaeche([(px,Y,h-w*.4),(q,Y,h-w),(q,Y,h+w),(px,Y,h+w*.4)])
for n,(x0,x1,y0,y1,z,zu) in WUERFEL.items(): kratzer(x0,x1,y0,y1,z,zu if zu is not None else -.3,rr.choice([2,3,4,5]))
for x0,x1,y0,y1,z,_ in flaechen:
    if not _ and x1-x0>1 and rr.random()<.6: kratzer(x0,x1,y0,y1,z,z-.3,rr.choice([1,1,2,3]))
funken.fertig("Kratzer","Leuchten",FUNKE)
for n_,m,name in leuchten.values(): n_.fertig(name,"Leuchten",m)

# ---------- Licht
from mathutils import Vector, Matrix
def licht(n,t,loc,e,c,gr=1,ziel=None):
    l=bpy.data.lights.new(n,t); l.energy=e; l.color=c; o=bpy.data.objects.new(n,l); col("Licht und Kamera").objects.link(o); o.location=[float(q) for q in loc]
    if t=='AREA': l.size=gr
    else: l.shadow_soft_size=gr
    if ziel is not None: o.rotation_euler=(Vector(ziel)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
licht("Nebellicht hinten rechts",'AREA',(-46,100,42),36000,(.50,.95,.89),38,(-14,24,0))
licht("Aufheller oben",'AREA',(-6,14,30),2600,(.42,.88,1),16,(-16,14,0))
for i,(p,z,h) in enumerate(GRUBEN):
    c=np.mean(np.array(p),axis=0); q=un(c[0],c[1],z); licht(f"Glut {i+1:02d}",'POINT',(q[0],q[1],z+.55),[330,300,270,100,300,120,230,170,230,90,120,40][i],(1,.15,.012),.95)
w=bpy.data.worlds.new("Welt Wuerfelfeld"); scene.world=w
if not w.node_tree: w.use_nodes=True
bg=next((n for n in w.node_tree.nodes if n.type=='BACKGROUND'),None)
if bg: bg.inputs[0].default_value=(.35,.75,.75,1); bg.inputs[1].default_value=.035

# ---------- Kameras und Render
def kamera(n,breite,shift=0):
    c=bpy.data.cameras.new(n); c.sensor_width=36; c.lens=36*F/breite; c.clip_end=400; c.shift_y=shift; o=bpy.data.objects.new(n,c); col("Licht und Kamera").objects.link(o)
    r,u,v=M[0],-M[1],-M[2]; o.matrix_world=Matrix(((r[0],u[0],v[0],0),(r[1],u[1],v[1],0),(r[2],u[2],v[2],CZ),(0,0,0,1))); return o
cam=kamera("Kamera",1536); cam2=kamera("Kamera Ultrawide",1700)
uw=bpy.data.scenes.new("Wuerfelfeld Ultrawide 3440x1440")
for c_ in cols.values(): uw.collection.children.link(c_)
uw.world=w
for s,c,(rx,ry,pc) in((scene,cam,(1536,768,250)),(uw,cam2,(3440,1440,100))):
    s.camera=c; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=rx,ry,pc
    s.cycles.samples=512; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.cycles.sample_clamp_indirect=4
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
for win in (bpy.context.window_manager.windows if bpy.context.window_manager else []):
    for ar in win.screen.areas:
        if ar.type=='VIEW_3D': ar.spaces[0].region_3d.view_perspective='CAMERA'
