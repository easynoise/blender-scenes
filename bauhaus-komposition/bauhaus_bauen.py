# Bauhaus-Komposition - schwebende Grundformen vor einer Wand, komplett per Python aufgebaut (Blender 5.x)
# x/z-Angaben sind Bildpixel der Vorlage (1536 x 768), h ist der Abstand zur Wand (1.0 = 100 Pixel).
# Alle Koerper teilen sich ein Material. Ihre Farben stehen als Eigenschaften "oben"/"unten"/"deck" am Objekt
# (Object Properties > Custom Properties) und lassen sich dort aendern. Licht und Schatten sind echt.
import bpy, math
import numpy as np
from mathutils import Vector
W,H=1536,768
def P(x,z,h=0.0): return ((x-W/2)/100,-h,(H/2-z)/100)
def lin(c):
    if isinstance(c,str): c=[int(c[i:i+2],16) for i in(0,2,4)]
    return [(x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c]
scene=bpy.data.scenes.new("Bauhaus-Komposition")
if bpy.context.window: bpy.context.window.scene=scene
cols={}
def col(n):
    if n not in cols: cols[n]=bpy.data.collections.new(n); scene.collection.children.link(cols[n])
    return cols[n]
def neu(n):
    m=bpy.data.materials.new(n)
    if not m.node_tree: m.use_nodes=True
    m.node_tree.nodes.clear(); return m,m.node_tree.nodes.new,m.node_tree.links.new
def m_koerper(n,rau,spec,coat=0):
    m,N,L=neu(n); b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); t=N('ShaderNodeTexCoord'); s=N('ShaderNodeSeparateXYZ'); x=N('ShaderNodeMix'); x.data_type='RGBA'
    A=[]
    for k in("unten","oben","deck"):
        a=N('ShaderNodeAttribute'); a.attribute_type='OBJECT'; a.attribute_name=k; A.append(a)
    L(t.outputs['Generated'],s.inputs[0]); L(s.outputs[2],x.inputs[0]); L(A[0].outputs['Color'],x.inputs[6]); L(A[1].outputs['Color'],x.inputs[7]); L(x.outputs[2],b.inputs['Base Color']); L(A[2].outputs['Fac'],b.inputs['Alpha'])
    b.inputs['Roughness'].default_value=rau; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.04; L(b.outputs[0],o.inputs[0]); return m
MATT=m_koerper("Matt",.6,.12); GLANZ=m_koerper("Kugel glaenzend",.45,.1,1.0); SEIDE=m_koerper("Kugel seidenmatt",.42,.35)
zahl=0
def fertig(o,c,m,oben,unten,deck=1.0):
    col(c).objects.link(o); o.data.materials.append(m); o["oben"]=lin(oben); o["unten"]=lin(unten or oben); o["deck"]=float(deck); return o
def glatt(p,n=14,zu=False):
    """Catmull-Rom durch die Punkte"""
    q=[np.array(a,float) for a in p]; q=[q[-1]]+q+[q[0],q[1]] if zu else [2*q[0]-q[1]]+q+[2*q[-1]-q[-2]]; r=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for k in range(n): t=k/n; r.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not zu: r.append(q[-2])
    return [tuple(a) for a in r]
def weich(p,grad=5,n=70):
    """ruhiger Bogen: Polynom durch die Punkte (Ausgleich statt exakter Treffer)"""
    q=np.array(p,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t/=t[-1]; g=min(grad,len(q)-1); w=np.ones(len(q)); w[[0,-1]]=6; u=np.linspace(0,1,n)
    return list(zip(np.polyval(np.polyfit(t,q[:,0],g,w=w),u),np.polyval(np.polyfit(t,q[:,1],g,w=w),u)))
def bogen(cx,cz,rx,a0=0,a1=360,rz=None,n=96): rz=rz or rx; return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*k/n)),cz-rz*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)]
def platte(name,p,h,oben,unten=None,d=.07,deck=1.0,c="Platten",fase=.008,loch=None):
    """Flache Platte aus einem Umriss, Vorderseite auf Hoehe h; loch = zweiter Umriss (Ring)"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=d/2-fase; cu.bevel_depth=fase; cu.bevel_resolution=1; cu.offset=-fase
    for q in [p]+([loch] if loch else []):
        s=cu.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True
        for i,(x,z) in enumerate(q): s.points[i].co=((x-W/2)/100,(H/2-z)/100,0,1)
    t=bpy.data.objects.new(name,cu); scene.collection.objects.link(t); dg=bpy.context.evaluated_depsgraph_get() if bpy.context.scene==scene else None
    if dg is None: bpy.context.window.scene=scene; dg=bpy.context.evaluated_depsgraph_get()
    dg.update(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); me.name=name; bpy.data.objects.remove(t); bpy.data.curves.remove(cu)
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); co=np.stack([co[:,0],-(h-d/2)-co[:,2],co[:,1]],1); me.vertices.foreach_set("co",co.ravel()); me.update()
    lo,hi=co.min(0),co.max(0); me.use_auto_texspace=False; me.texspace_location=[float(v) for v in (lo+hi)/2]; me.texspace_size=[float(max(v,.001)) for v in (hi-lo)/2]     # Verlauf laeuft je Platte von unten nach oben
    return fertig(bpy.data.objects.new(name,me),c,MATT,oben,unten,deck)
def scheibe(x,z,r,h,oben,unten=None,d=.07,rz=None,deck=1.0,c="Scheiben"):
    global zahl; zahl+=1; return platte(f"Scheibe {zahl:03d}",bogen(x,z,r,rz=rz,n=max(28,int(r*1.6)))[:-1],h,oben,unten,d,deck,c,min(.008,r/900))
def kugel(x,z,r,h,oben,unten=None,m=None,name=None):
    global zahl; zahl+=1; n=name or f"Kugel {zahl:03d}"; R=r/100; ns,nr_=96,48; v=[(0,0,R)]; f=[]
    for i in range(1,nr_):
        a=math.pi*i/nr_
        for k in range(ns): b=2*math.pi*k/ns; v.append((R*math.sin(a)*math.cos(b),R*math.sin(a)*math.sin(b),R*math.cos(a)))
    v.append((0,0,-R)); e=len(v)-1
    for k in range(ns):
        k1=(k+1)%ns; f.append((0,1+k,1+k1)); f.append((e,e-ns+k1,e-ns+k))
        for i in range(nr_-2): a=1+i*ns; f.append((a+k,a+ns+k,a+ns+k1,a+k1))
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.polygons.foreach_set("use_smooth",[True]*len(f)); o=bpy.data.objects.new(n,me); o.location=P(x,z,h); return fertig(o,"Kugeln",m or GLANZ,oben,unten)
def stab(p,w,c,h=.5,c2=None,cn="Staebe",h1=None,w1=None,deck=1.0):
    """Rundstab entlang der Punkte; w->w1 Breite in Pixeln, h->h1 Hoehe"""
    global zahl; zahl+=1; cu=bpy.data.curves.new(f"Stab {zahl:03d}",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=.005; cu.bevel_resolution=2; cu.use_fill_caps=True
    s=cu.splines.new('POLY'); s.points.add(len(p)-1); n=len(p)-1
    for i,(x,z) in enumerate(p): s.points[i].co=(*P(x,z,h+((h1 if h1 is not None else h)-h)*i/n),1); s.points[i].radius=w+((w1 if w1 is not None else w)-w)*i/n
    return fertig(bpy.data.objects.new(cu.name,cu),cn,MATT,c,c2,deck)
def ring(x,z,r,w,c,h,a0=0,a1=360): return stab(bogen(x,z,r,a0,a1),w,c,h)

SW="050808"; CR,CR2="f6e8c8","d8bf90"; TE="4f9094"; HB="86b8c0"; RO="e4240f"; OR="ea6a30"; DR="7c120c"
# ---------- Wand: Farbverlauf an freien Stellen der Vorlage abgelesen
WP=[(-500,0,"050807"),(-500,768,"040706"),(-200,0,"0a100e"),(-200,768,"070b0a"),(5,5,"101815"),(200,5,"24302d"),(400,8,"3c4d4a"),(600,8,"4f6562"),(760,8,"5a7370"),(900,10,"58706c"),(1050,10,"49605c"),(1250,8,"2c3b38"),(1400,8,"1a2422"),(1530,8,"0c1210"),(1740,0,"070b0a"),(2040,0,"040706"),(20,150,"17201e"),(20,300,"1b2524"),(20,440,"1b2424"),(60,600,"0c1110"),(20,740,"0a0f0e"),(140,60,"25312e"),(250,200,"2f3c3b"),(480,150,"4a6260"),(760,120,"5b7674"),(950,60,"58716e"),(890,150,"56706d"),(1060,150,"4a625f"),(1240,140,"374a47"),(1340,120,"2b3a38"),(1500,150,"161e1d"),(1500,350,"1e2928"),(1420,300,"283534"),(1240,300,"2c3a39"),(1060,300,"334443"),(1240,470,"2a3736"),(1520,560,"1f2a29"),(1250,650,"1a2323"),(1120,740,"1a2424"),(900,740,"182222"),(740,740,"1d2928"),(620,730,"1b2626"),(300,700,"0c1111"),(400,620,"0c1111"),(1500,740,"0d1312"),(1740,768,"060a09"),(1740,400,"0c1211"),(2040,768,"030504"),(-200,400,"0e1413")]
def wand():
    nx,nz=150,60; X=np.linspace(-500,2036,nx); Z=np.linspace(-120,888,nz); XX,ZZ=np.meshgrid(X,Z); w=np.zeros_like(XX); C=np.zeros(XX.shape+(3,))
    for x,z,c in WP: g=np.exp(-((XX-x)**2+(ZZ-z)**2)/(2*95**2))+1e-9/(((XX-x)**2+(ZZ-z)**2)/1e4+1)**2; w+=g; C+=g[...,None]*np.sqrt(lin(c))
    C=(C/w[...,None])**2*(1.0,1.05,1.12); v=[P(x,z,0) for z in Z for x in X]; f=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(nz-1) for i in range(nx-1)]
    me=bpy.data.meshes.new("Wand"); me.from_pydata(v,[],f); a=me.color_attributes.new("Col",'FLOAT_COLOR','POINT'); a.data.foreach_set("color",np.concatenate([C.reshape(-1,3),np.ones((nx*nz,1))],1).astype(np.float32).ravel())
    m,N,L=neu("Wand"); b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); t=N('ShaderNodeVertexColor'); t.layer_name="Col"; L(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8; b.inputs['Specular IOR Level'].default_value=0; L(b.outputs[0],o.inputs[0])
    ob=bpy.data.objects.new("Wand",me); ob.visible_glossy=False; me.materials.append(m); col("Wand").objects.link(ob)
wand()

# ---------- links: Petrolform, Boegen
platte("Petrolform",glatt([(220,102),(250,91),(280,85),(327,82),(380,84),(420,90),(462,102)])+[(462,330)]+glatt([(410,330),(411,280),(405,245),(388,207),(360,176),(325,156),(300,153)])+[(288,150),(286.5,142),(283,133),(277,124.5),(270,117),(261,111),(250,106.5),(238,104),(226,103.2)],.10,"5c9998","30575a",.03,fase=.002)
platte("Petrolform Kante",[(455,100),(462,103),(462,330),(455,330)],.13,"4e7f8a","2f5560",.04)
platte("Dunkle Scheibe",bogen(310,255,101,97,-90),.05,"2a3636","1b2424",.02,fase=.002)
stab(weich([(218,102),(180,126),(125,176),(88,236),(70,310),(79,384),(90,428),(120,471),(165,524),(210,556),(275,580),(325,578)]),3.4,"62a0a4",.35,"2c5458",w1=1.2)
stab(weich([(238,146),(175,167),(125,220),(101,280),(101,325),(118,384),(145,414),(170,444),(202,462)]),1.7,"5c9aa0",.3,"35666e",w1=1)
stab(weich([(252,147),(290,152),(340,182),(375,230),(388,277)]),2.88,SW,.3); stab(weich([(295,162),(330,187),(353,225)]),2.16,SW,.3); stab([(388,257),(410,265)],1.68,SW,.3)
stab([(186,607),(186,290)],2.2,"5e93a2",.3,"33565e"); stab([(187,606),(743,606)],1.4,"5a6868",.3); scheibe(186.5,281,10,.34,"a8927a")
stab([(210,305),(210,320)],1.92,SW,.3); stab([(210,351),(210,384)],1.92,SW,.3); ring(208,335.5,15.5,1.5,"d8ccb0",.34); scheibe(208,335.5,5,.34,"a8a08e")
scheibe(187,423,9.5,.33,SW); ring(187,423,9,1.4,"efe2c0",.35); scheibe(187,423,6,.37,CR,CR2)
stab([(280,384),(280,281.5),(345,281.5)],2.16,SW,.3); stab([(382,253.5),(520,253.5)],2.2,"b4dadd",.32); stab([(454,-60),(454,300)],2.2,"d4693a",.4); ring(453.5,24,10.5,1.4,CR,.46); scheibe(453.5,24,9.5,.42,"26312f"); scheibe(453.5,24,8,.47,"fff6e2")
scheibe(293,410.5,64.5,.5,"fbefd0","d9c08c",.1); ring(294.5,426,16.5,1.6,"e88a4c",.51); stab([(295,170),(295,409)],1.9,"e0391f",.75); scheibe(293,247,28,.55,"e8301a","d81c0c"); stab([(219,251.5),(243,251.5)],2.16,SW,.4); stab([(242,251.5),(267,251.5)],1.9,RO,.4)
scheibe(294.5,162,9,.76,"e2cfa8"); scheibe(245,149.5,7,.34,CR); scheibe(294.5,345.5,6.5,.8,"d81f10"); scheibe(353.5,254.5,28,.5,"f8ebcb","ecd9ae")
scheibe(384,362,25,.35,"4c8488","417478"); stab([(354,386),(437,386)],1.4,"6fa8ae",.3); stab([(382,384),(382,505)],2,"7fb4c4",.3); scheibe(380.5,419.5,20,.45,"f4e6c2","e6d3a8")
platte("Dunkelrot 1",[(430,355),(463,355),(467,404),(418,398)],.3,"8a0f08","4a0a08",.04); platte("Dunkelrot 2",[(405,409),(440,386),(464,394),(458,437)],.28,"4a1614","3a100e",.03); stab(glatt([(434,431),(415,456),(407,500)]),1.6,"8a1c14",.3)
scheibe(478,449,47,.4,"4f868a","3f7074"); scheibe(120,471,6,.4,"b81e10")
# ---------- Balken
stab([(152,524),(152,566)],1.6,"6a120e",.2); stab([(152,566),(152,659),(210,659)],1.92,SW,.2); stab([(152,566),(210,566)],1.68,SW,.2); stab([(210,500),(210,660)],2,"d44c22",.62)
platte("Klinge oben",[(20,520.5),(29,515.5),(208,516),(208,520.5)],.62,"fdf0d8",None,.05,c="Balken",fase=.004); platte("Klinge unten",[(19,520.5),(208,520.5),(208,523),(21,523)],.6,"f07a3c",None,.05,c="Balken",fase=.003)
def balken(n,x0,x1,z0,z1,h,a,b=None,d=.14): return platte(n,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],h,a,b,d,c="Balken",fase=.006)
balken("Balken oben 1",210,561,499,516,.62,"e9d8ae","dcc897"); balken("Balken oben orange",561,666,499,516,.62,"ee8238","e27428"); balken("Balken oben 2",666,860,499,516,.62,"eedeb6","e0cd9e"); balken("Balken unten",210,955,517,539.5,.62,"eedeb4","d9c18c"); balken("Balken rechts",955,1266,527,540,.62,"f2e4c2","dcc898")
stab([(210,541),(935,541)],2.6,"e2521f",.66)
# ---------- rotes Band
aussen=glatt([(201,429),(207,384),(235,345),(280,305),(340,282.5),(410,276.5),(500,285),(600,315),(690,362),(706,372)],10)+glatt([(682,384),(600,466),(525,529),(465,569),(425,580),(380,582),(320,574),(260,541),(220,491),(201,429)],10)[:-1]
innen=glatt([(212,449),(209,414),(218,384),(245,340),(290,304),(345,291),(400,298),(450,322),(488,362),(512,419),(505,469),(480,504),(440,536),(400,556),(350,566),(300,559),(260,536),(228,499)],10,True)
platte("Glasrand dunkel",glatt([(682,384),(665,414),(580,516),(530,553),(480,572),(430,580)])+glatt([(465,569),(525,529),(600,466),(682,384)])[:-1],.68,"6a2420","c85a1c",.03,.9)
platte("Rotes Band",aussen,.95,"e41e08","760200",.09,1,"Band",.008,innen)
platte("Rotes Band rechts",[(700,366),(768,419),(853,481),(872,494),(853,494),(768,436),(682,384)],1.0,"ea2a14","dc200e",.09,1,"Band")
platte("Glassichel",glatt([(452,322),(470,335),(490,360),(503,384),(513,412)])+glatt([(512,420),(490,420),(484,388),(470,358),(452,332)]),.9,"85787a","6f5f64",.03,1,"Band",.003)
stab(aussen[:91],1.7,"ff7048",.97,"f04a26",cn="Band"); stab(glatt([(690,376),(600,466),(525,529),(465,569),(425,580),(380,582),(320,574),(260,541),(220,491),(201,429)],10),1.8,"b01208",.96,"ff5a3c",cn="Band"); stab(innen+innen[:1],1.5,"d8200f",.97,"ff4a2c",cn="Band")
kugel(492,453,35,1.35,"f47a58","e2532f",SEIDE); kugel(592,420.5,13.5,1.2,"98cac8","76aeb0",SEIDE); scheibe(561.5,368.5,11,1.02,"ff7014","f25c08"); stab([(522,433.5),(592,433.5)],1.4,"f04a28",1.0); stab([(520,453.5),(560,453.5)],1.4,"f04a28",1.0); stab([(629,430),(782,430)],2.2,"86b4c4",.6)
# ---------- Mitte: grosse Scheiben, Segel, Kugel
scheibe(609.5,208.5,119.5,.45,"fff8e4","dec18a",.12); scheibe(530,251,12,.48,"ecd8b0",None,.05); stab([(530,262),(530,300)],2,"6aa0a0",.47)
kugel(626,217,56.5,1.15,"08606e","053640",name="Petrolkugel")
scheibe(859,436,154,.34,"427a7e","2f5a5e",.06,188); scheibe(851,443,153,.5,"f8ecd0","dfc48e",.12,186)
platte("Segel",[(811,192)]+glatt([(809,196),(806,215),(798,238),(768,282),(730,322),(690,362)])+[(700,384),(730,400),(811,401)],.72,"ff9f48","f28630",.08)
platte("Halbscheibe",[p for p in bogen(803,212,17,70,300)]+[(806,216)],.74,"f67822","ea641a",.05)
platte("Glas orange",glatt([(900,500),(940,470),(1001,455),(996,500),(968,560),(940,586),(905,556),(880,528)],zu=True),.52,"e8996c","d87a50",.01,.45,fase=.001)
scheibe(802,401.5,30.5,.85,"15242d","101c24"); scheibe(971,430.5,39.5,.85,"ff6a0a","f45602",.09); platte("Kappe",bogen(971,430.5,39,36,144),.86,"ff9258",None,.01,fase=.001); scheibe(890,488,37.5,1.2,"17262f","101b23",.12)
for q in [(752.5,250,9,"ee6a20"),(740.5,220,4,"b8d0cc"),(768,203,4.5,"f0eee0")]: scheibe(*q[:3],.3,q[3])
for x,z,r,c in [(827,295.5,7,"5f939a"),(863,297,4.5,"e6d2ae"),(943.5,333.5,4.5,"9fc4c8"),(854,369,2.2,"241c18"),(864,377,2.6,"241c18"),(845.5,362.5,1.3,"5a2a1c"),(874,384,2.6,"241c18"),(957.5,361,1.7,"7a3a26"),(964,366,1.3,"d08a60")]: scheibe(x,z,r,.57,c)
# ---------- rechts oben: Balken, Linien
balken("Oberer Balken",660,1383,170.6,177.2,1.8,"fff4dc","f0ddb8",.08); platte("Spitze",[(611,173.5),(662,171.5),(662,177.5),(611,176.5)],1.8,"8a5a48","2a1614",.06,c="Balken",fase=.003)
platte("Rote Klinge",glatt([(664,178),(768,179),(900,180),(1015,188.5)])+glatt([(1010,190),(900,191),(768,190.5),(700,186)]),1.1,"9c140a","6a0a06",.05,c="Balken",fase=.004)
stab(weich([(900,182),(960,182.5),(1030,190),(1100,209),(1163,239)]),2.4,"d42414",.9,"e84a20"); stab(weich([(874,184),(930,205),(980,239),(1015,278),(1048,336)]),2.4,"e8842c",.9,"f06414")
stab([(836,404),(836,112),(946,112)],2.16,SW,.62); stab([(878,124.5),(946,124.5)],1.8,"c8d4d0",.45); scheibe(955.5,118.5,13,.6,"efe6cc"); ring(955.5,118.5,11,.8,"5a5a50",.605); scheibe(955.5,118.5,10.3,.62,"fff6e2")
ring(1010.5,58.5,3.4,1.2,SW,.4); stab([(1012,62),(1012,430)],2.40,SW,.3); scheibe(1030.5,102,2.4,.4,"333c3c"); stab([(1029,104),(1029,410)],2.40,SW,.3)
stab([(1122,31),(1094.5,31),(1094.5,431)],2.28,SW,.3); stab([(1126,-60),(1126,499),(1000,499)],2.28,SW,.28); stab([(1126,459),(1126,478)],2,"8a1c14",.3); stab([(1122,34.5),(1289,34.5)],2,"5a9ea6",.4); stab([(1288.5,34),(1288.5,258)],2.3,"eadfc4",.4,"c0a880"); stab([(1288.5,262),(1288.5,342)],1.8,"a8281a",.4); scheibe(1288.5,261.5,5,.45,"b41c10")
stab([(1000,190.5),(1388,190.5)],2,"5a1210",.5); stab([(1388,190),(1388,240),(891,240)],2.88,SW,.5); stab(weich([(960,247),(1000,232),(1060,225.5),(1120,228),(1165,238)]),3,SW,.5); scheibe(927.5,237,6.5,.56,CR,CR2)
stab([(891,452),(891,241)],2.2,"5c9ea4",.7); stab([(891,524),(891,564)],2,"5c9ea4",.7); stab([(891,564),(835,564)],1.92,SW,.7); ring(829,563.5,5.3,1.3,SW,.7)
stab([(874,355),(1264,355)],1.8,"c06a54",.7); stab([(768,403),(928,403)],1.8,"d8301c",.9)
stab([(1094,351),(1069,351)]+glatt([(1069,351),(1050,384),(1018,444),(978,493)]),2.88,SW,.4,w1=3.4); stab(glatt([(1090,353),(1076,384),(1040,444),(980,494)]),2.88,SW,.4,w1=3.4)
stab(weich([(1056,356),(1064,384),(1072,439),(1063,514),(1030,589)]),2.4,"d8301c",.8); stab(glatt([(1030,589),(980,570),(925,547),(890,520)]),2.4,"c82414",.8)
stab([(1187,-60),(1187,235)],2.2,"dc5a24",.55); stab([(1187,320),(1187,375)],2.4,"dc5a24",.55); scheibe(1186.5,47.5,18.5,.85,"f4ead4"); scheibe(1186.5,47.5,17,.87,"f8442a","ee3a1e")
kugel(1188,279,48.5,1.0,"ffa648","f58a28",name="Orange Kugel hell"); scheibe(1187.5,398,26,.6,"f8ecce","ecdbb4"); stab([(1212,402),(1239,402)],1.8,"d8ccb0",.4)
stab([(1011,431),(1072,431)],1.8,"5a98a4",.5); stab([(1070,431),(1108,431)],1.8,"a8382a",.5); stab([(1160,431),(1270,431)],2,"5a98a4",.5); stab([(1268,431),(1330,431)],2,"c8381f",.5); scheibe(1331,431.5,3.6,.53,"c8301c"); scheibe(1133.5,430,29.5,.6,"5f9e9d","548f90")
# ---------- rechts unten
platte("D-Form",[(952,541)]+glatt([(1008,541),(1047,558),(1077,588),(1086,624),(1078,660),(1060,683),(1037,697),(1015,701)])+[(952,701)],.3,"8aa29c","b8ccc5",.08)
platte("D-Form rot",[(952,669)]+[(1073,669)]+glatt([(1073,669),(1060,683),(1037,697),(1015,701)])+[(952,701)],.312,"d8230f",None,.05,fase=.003)
scheibe(1000,617.5,6.5,.4,"dcb48c"); scheibe(1016.5,617,3,.38,"1a1c1c"); scheibe(1122,558.5,21,.4,"c81a0c","dc2210")
balken("Roter Stab",905,1306,501.8,507.2,.95,"e42a18","c81c10",.05); scheibe(1318,504,12,.9,CR,"ecd8ae")
stab(weich([(933,581),(978,592),(1043,597.5),(1118,590),(1193,564),(1268,521),(1368,439),(1428,384),(1463,352)],6),3.6,"f6ead0",1.0); stab([(1462.5,345),(1462.5,540)],3.6,"f6ead0",1.0); stab([(1462.5,540),(1462.5,576)],3.8,"c0200f",1.0)
kugel(1366.5,622,95,1.15,"ff8408","b83000",name="Grosse Kugel"); ring(1366,620.5,110,3.4,"a84a24",.9,38,110); ring(1366,620.5,110,3.8,"f2dcb0",.9,110,270); ring(1366,620.5,110,3,"2c5c64",.9,-90,38)
stab([(465,560),(465,622),(850,622)],2,"b01c12",.3); kugel(585.5,620,29,.75,"ff8204","e85400"); scheibe(666,620,12,.5,"335e60","2a5254",deck=.8)
kugel(458.5,684.5,29.5,.7,"ead09a","cfae74",SEIDE); ring(457.5,672,59,1.7,"4a8a96",.4,-205,25); stab(weich([(410,583),(415,625),(438,661)]),1.4,"4a1612",.2); 
kb=[]                                                                                # dunkler Bogen auf der beigen Kugel
for x,z in glatt([(432,670),(445,680),(459,684),(473,680),(486,670)]): kb.append((x,z,.7+math.sqrt(max(0,.295**2-((x-458.5)/100)**2-((z-684.5)/100)**2))))
for a,b in zip(kb,kb[1:]): stab([a[:2],b[:2]],1.6,"2a2a26",a[2],h1=b[2])

# ---------- Licht, Kameras, Render
def leuchte(n,o,c="Licht und Kamera"): o=bpy.data.objects.new(n,o); col(c).objects.link(o); return o
s=bpy.data.lights.new("Hauptlicht",'SUN'); s.energy=4.15; s.angle=.42; s.color=(1,.985,.93); d=Vector((-.16,-.66,.73)); so=leuchte("Hauptlicht",s); so.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); so.location=d*9; so.visible_glossy=False
m,N,L=neu("Softbox"); e=N('ShaderNodeEmission'); e.inputs[1].default_value=4.5; o=N('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0])   # nur in den Kugeln sichtbar
me=bpy.data.meshes.new("Softbox"); a,b=27,21; me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0)],[],[(0,1,2,3)]); me.materials.append(m); sb=leuchte("Softbox (nur Spiegelung)",me); sb.location=(-3,-7,40)
sb.visible_camera=sb.visible_diffuse=sb.visible_shadow=sb.visible_transmission=False
w=bpy.data.worlds.new("Welt Bauhaus"); scene.world=w
if not w.node_tree: w.use_nodes=True
bg=next((n for n in w.node_tree.nodes if n.type=='BACKGROUND'),None)
if bg: bg.inputs[0].default_value=(1,.9,.76,1); bg.inputs[1].default_value=.13
w.cycles_visibility.glossy=False
def kamera(n,breite):
    c=bpy.data.cameras.new(n); c.type='ORTHO'; c.ortho_scale=breite/100; c.clip_end=200; o=leuchte(n,c); o.location=(0,-20,0); o.rotation_euler=(math.pi/2,0,0); return o
cam=kamera("Kamera",1536); cam2=kamera("Kamera Ultrawide",1835)
uw=bpy.data.scenes.new("Bauhaus Ultrawide 3440x1440")
for c_ in cols.values(): uw.collection.children.link(c_)
uw.world=w
for s,c,(rx,ry,pc) in((scene,cam,(1536,768,250)),(uw,cam2,(3440,1440,100))):
    s.camera=c; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=rx,ry,pc
    s.cycles.samples=512; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=32
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
for win in (bpy.context.window_manager.windows if bpy.context.window_manager else []):
    for ar in win.screen.areas:
        if ar.type=='VIEW_3D': ar.spaces[0].region_3d.view_perspective='CAMERA'
