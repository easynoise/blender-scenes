# Glutstadt - schwarze Skyline mit Glut zwischen den Tuermen, komplett per Python aufgebaut (Blender 5.x)
# Jedes Gebaeude ist eine eigene Platte in echter Tiefe (y). Umrisse von Hand nach der Vorlage gezeichnet, die Grautoene
# daraus gemessen. Die Glut kommt aus Leuchtstreifen, die hinter den Oberkanten der vorderen Bauten liegen.
import bpy, math
import numpy as np
from mathutils import Vector
# ---------- Platten: (Bildteil, Umriss, Tiefe y, Radius). Umriss: (x0,x1,oben,unten) oder Punkte.
# Pixel in doppelter Vorlagengroesse; der Bildteil 0/1/2 verschiebt um je 1024
PL=[
# weit hinten
(0,[(626,268),(655,243),(655,560),(626,560)],7,2),(0,(800,840,210,620),6.5,8),(0,(900,938,336,720),6.5,8),(0,(932,985,430,720),6.8,8),(0,(988,1019,550,700),5,3),(0,(559,562,370,480),6.9,1),
(0,[(384,268),(470,345),(470,760),(384,760)],5.5,5),(0,(500,606,460,840),5,12),(0,(610,702,508,780),4.8,12),(0,(716,772,505,820),5,10),(0,(755,785,565,820),5.2,8),(0,(887,908,560,830),4.6,8),
(0,[(285,527),(319,555),(319,910),(285,910)],5,3),(0,[(330,540),(377,516),(377,720),(330,720)],5.7,4),(0,(204,225,608,910),5.6,2),(0,(235,263,620,910),5.9,2),(0,(262,277,620,910),5.8,2),
(1,(16,64,162,680),5,9),(1,(128,209,270,720),5.5,10),(1,(130,194,360,720),5.2,8),(1,(66,83,432,600),5.6,3),(1,[(96,396),(117,420),(117,455),(100,472),(94,600),(84,600),(84,480),(96,462)],5.65,2),
(1,[(218,12),(278,66),(278,690),(218,690)],5.0,3),(1,(280,305,255,690),5.25,2),(1,(304,336,162,560),5.1,6),(1,[(337,100),(406,100),(408,165),(500,245),(500,660),(337,660)],5.6,10),(1,(403,406,28,190),5.62,1),
(1,[(508,75),(538,78),(598,130),(598,520),(508,520)],6,2),(1,(507,511,-80,520),5.9,1),(1,(340,426,396,680),4.8,8),(1,(290,344,527,680),4.2,8),(1,(396,470,602,830),4.0,10),
(1,(626,631,350,720),6.2,1),(1,(648,658,442,720),6,2),(1,(660,666,495,720),6.1,1),(1,(668,692,548,720),6.15,4),(1,(612,628,597,730),5.9,2),(1,(694,698,272,770),6.2,1),
(1,(708,757,497,780),4.2,10),(1,(782,826,356,560),5,9),(1,[(872,258),(912,223),(912,590),(872,590)],5.2,2),(1,[(908,330),(966,276),(966,620),(908,620)],4.9,3),(1,(968,1099,333,640),5.6,3),(1,(822,888,430,640),4.7,8),(1,(774,826,528,830),4.0,8),(1,(824,912,602,840),4.2,10),(1,(826,888,748,840),4.05,8),
(1,(932,1020,597,720),4.0,10),(1,(935,1008,668,950),3.5,8),(1,(1018,1099,428,770),5.3,8),
(2,(25,76,155,350),5.8,10),(2,(78,160,275,670),5.2,8),(2,(157,176,217,670),5.4,2),(2,[(195,90),(236,53),(236,620),(195,620)],5,3),(2,(181,215,518,680),4.9,10),(2,(55,121,450,770),4.3,10),(2,(232,271,449,600),4.6,8),
(2,(287,310,376,570),5,3),(2,[(334,450),(357,421),(357,570),(334,570)],5.1,2),(2,[(358,466),(378,488),(378,570),(358,570)],5.15,2),(2,(377,395,483,640),4.8,5),(2,(390,434,521,640),4.6,3),
(2,[(562,204),(600,168),(600,750),(562,750)],4.8,2),(2,[(680,552),(702,536),(702,800),(680,800)],4.6,2),(2,(538,552,632,750),4.9,2),(2,(603,632,573,800),5.4,2),(2,(640,655,704,800),4.7,2),
(2,(762,780,672,870),6.6,8),(2,(797,812,655,870),6.7,4),(2,(812,828,628,870),6.5,3),(2,(834,850,623,870),6.4,4),(2,(858,868,672,870),6.6,2),(2,(966,1000,730,870),6.7,8),
# Mitte
(0,(830,887,129,940),3.5,14),(0,(910,978,560,960),4,10),(0,(980,1064,650,980),3.8,6),(0,(364,442,670,850),4.6,12),(0,(442,476,720,850),4.7,10),(0,(320,416,692,915),4.2,10),
(0,(403,616,817,903),3,16),(0,(580,746,745,915),3.6,10),(0,(620,695,735,760),3.7,4),(0,(750,840,856,915),3.4,22),
(1,(478,600,483,790),3.6,12),(1,[(60,577),(154,577),(154,700),(163,710),(215,710),(215,1090),(-30,1090),(-30,900),(60,830)],3.1,10),(1,(206,374,660,1090),2.6,12),(1,(340,405,660,1090),2.7,12),(1,(365,430,632,940),3.3,10),
(1,(638,677,711,780),3.5,5),(1,[(488,755),(814,755),(814,800),(832,820),(970,820),(970,960),(488,960)],3.0,14),(1,(430,500,823,865),3.05,10),(1,(82,148,804,1020),2.3,10),(1,(8,48,889,965),2.2,12),
(1,(1002,1167,746,965),3.0,12),(2,(132,206,650,945),3.9,8),(2,(205,244,563,945),3.6,10),(2,[(243,560),(360,560),(360,1120),(178,1120),(178,948),(230,948),(243,934)],2.75,10),(2,[(244,562),(312,562),(312,880),(300,893),(244,893)],2.68,10),
(2,(360,436,618,940),3.6,10),(2,(398,434,710,880),3.55,14),(2,[(436,400),(523,310),(523,722),(535,735),(612,735),(624,748),(624,950),(436,950)],3.0,8),(2,(437,489,398,945),2.95,4),(2,(438,461,865,945),2.85,12),
(2,(624,702,772,830),3.4,3),(2,(704,759,716,830),3.3,10),(2,(757,778,732,830),3.35,6),(2,(497,797,815,870),2.8,12),(2,(780,1900,845,900),3.1,3),
(2,[(500,852),(826,852),(836,862),(836,882),(848,890),(868,890),(884,890),(1900,890),(1900,1130),(500,1130)],2.6,10),(2,(684,836,853,918),2.55,10),(2,(782,1900,958,1130),2.45,14),(2,(360,502,924,1130),2.4,6),(2,(428,456,1050,1130),2.2,12),(2,(684,736,990,1090),2.1,10),
# dunkle Rueckwand hinter den Sockeln
(0,(-800,1054,913,1100),3.75,1),(1,(-10,2924,932,1340),3.78,1),
(0,(744,832,812,930),3.74,1),(0,(400,620,880,930),3.3,1),(1,(425,500,845,960),3.76,1),
# Sockel links
(0,[(-800,908),(96,908),(108,920),(108,956),(120,968),(304,968),(318,954),(318,936),(332,922),(545,922),(552,908),(826,908),(840,924),(930,924),(930,1100),(-800,1100)],2.9,8),
(0,[(-800,984),(340,984),(355,970),(355,948),(368,935),(588,935),(600,948),(600,976),(612,988),(930,988),(930,1280),(-800,1280)],2.6,8),
(0,[(-800,1010),(735,1010),(748,1024),(748,1150),(770,1180),(770,1230),(785,1232),(785,1330),(-800,1330)],2.4,10),
(0,[(-800,1152),(225,1152),(240,1126),(400,1126),(400,1330),(-800,1330)],2.25,6),(0,[(-800,1190),(180,1190),(196,1166),(400,1166),(400,1330),(-800,1330)],2.1,6),
(0,(375,473,966,1330),1.8,14),(0,(805,868,1019,1262),2.2,12),(0,(528,693,1074,1210),2.0,12),(0,(688,744,1160,1330),1.9,12),(0,(620,686,1168,1330),1.6,12),
(0,[(413,1170),(634,1170),(634,1290),(646,1303),(850,1303),(850,1345),(413,1345)],1.3,12),(0,(-800,490,1286,1323),.6,14),(0,(800,1380,1272,1335),.8,12),
(0,(918,986,873,1262),1.9,12),(0,[(988,966),(1119,966),(1129,976),(1129,1030),(1174,1030),(1184,1042),(1184,1262),(988,1262)],1.8,10),(0,(780,1384,1252,1290),1.7,6),
(1,[(90,1015),(168,1015),(182,1030),(182,1068),(195,1080),(362,1080),(362,1330),(90,1330)],2.0,8),(1,(178,271,1206,1290),1.2,16),(1,(297,362,1150,1330),1.5,12),(1,(356,432,1055,1330),1.7,10),
(1,(442,650,870,1330),2.4,4),(1,(370,576,1133,1330),1.9,6),(1,(498,546,898,1160),2.15,8),(1,[(574,888),(612,930),(612,1330),(574,1330)],1.8,3),
# Sockel rechts
(1,[(700,985),(775,985),(795,1008),(1040,1008),(1040,1345),(700,1345)],2.3,8),(1,(706,746,985,1345),2.2,8),(1,(843,947,837,1100),1.9,12),(1,(1000,1100,1008,1100),2.15,10),
(2,[(-30,985),(8,985),(22,970),(24,948),(142,948),(153,958),(153,1100),(-30,1100)],2.0,8),
(1,[(845,1075),(1384,1075),(1394,1086),(1394,1170),(1394,1345),(945,1345),(845,1245)],1.4,10),(2,[(470,1118),(488,1094),(1900,1094),(1900,1150),(470,1150)],1.7,5),(2,(372,1900,1118,1170),1.5,3),
(1,(914,2924,1150,1215),1.0,8),(1,(914,1676,1204,1256),.95,10),(2,(655,1900,1204,1302),.85,14),(1,(945,2924,1300,1352),1.05,3),(1,(930,1192,1262,1302),.6,12),(2,(183,540,1262,1302),.6,12),
(1,(722,748,1240,1345),.8,10),(1,(763,829,1241,1350),.7,12),
(0,[(522,1318),(1664,1318),(1664,852),(1676,840),(1718,840),(1729,852),(1729,1352),(510,1352),(510,1330)],.4,12),
]
GRAU=[(42,4),(55,4),(37,25),(35,30),(34,6),(22,27),(24,4),(27,4),(24,4),(14,4),(6,4),(28,4),(29,4),(16,4),(16,4),(14,4),(18,4),(35,12),(38,4),(37,4),(35,9),(39,4),(102,9),(30,4),(114,22),(102,4),(135,95),(135,36),(135,20),(65,4),(42,13),(25,4),(63,4),(24,4),(25,4),(15,4),(8,4),(91,4),(60,9),(60,4),(79,4),(87,9),(67,4),(91,16),(54,4),(41,4),(25,34),(42,4),(48,4),(24,4),(58,33),(52,4),(50,4),(135,4),(24,4),(65,4),(36,4),(56,4),(26,4),(14,4),(10,4),(6,4),(61,7),(40,4),(13,7),(18,18),(53,8),(31,4),(20,27),(46,52),(31,4),(35,4),(17,4),(78,4),(29,4),(19,4),(19,4),(26,4),(31,4),(20,6),(16,4),(7,7),(9,7),(62,8),(28,4),(51,4),(52,4),(26,4),(26,16),(44,7),(28,4),(20,5),(6,40),(31,4),(9,5),(11,5),(51,4),(88,33),(12,5),(6,4),(101,4),(111,4),(34,4),(67,4),(72,43),(48,18),(45,16),(84,17),(47,4),(43,29),(6,4),(19,4),(12,4),(37,4),(6,88),(6,4),(6,5),(6,37),(8,4),(17,4),(26,4),(26,4),(10,21),(14,10),(36,4),(18,4),(27,4),(10,4),(17,4),(39,4),(18,18),(24,6),(44,7),(41,4),(11,4),(15,4),(67,4),(19,4),(18,4),(15,4),(19,4),(34,4),(32,4),(12,11),(19,4),(73,4),(40,20),(60,18),(19,5),(6,4),(33,14),(38,4),(34,14),(30,8),(6,4),(19,10),(20,11),(10,4),(28,7),(29,20)]
HIMMEL=[(5,5,'020305'),(100,5,'030406'),(200,5,'060709'),(300,5,'090c0d'),(400,5,'0f1214'),(500,5,'1e2123'),(600,3,'3c4141'),(665,15,'5c615f'),(800,5,'7b807d'),(900,5,'5f6462'),(1000,5,'303536'),(1100,5,'14181a'),(1200,5,'0b0e0f'),(1300,5,'07090a'),(1400,5,'040507'),(1530,5,'020305'),(5,100,'060708'),(100,100,'0a0b0d'),(180,60,'0b0c0e'),(250,60,'0e1011'),(360,60,'16191b'),(5,200,'0e0e0c'),(80,200,'13100c'),(5,270,'1c120a'),(60,262,'271508'),(120,240,'2c1608'),(160,205,'1d130b'),(230,160,'131210'),(850,60,'838683'),(860,125,'616361'),(800,120,'6f736e'),(940,60,'616462'),(1180,60,'16191b'),(1280,60,'0f1112'),(1400,60,'090a0c'),(1530,100,'060809'),(1380,120,'0f1011'),(1530,180,'0d0d0c'),(1450,180,'100f0e'),(1530,262,'241408'),(1470,240,'1d120a'),(1400,190,'12110e'),(880,150,'4f5351'),(880,190,'383836'),(880,240,'27201b'),(880,290,'2d2e2f'),(1000,90,'4d504f'),(1010,50,'3e4242'),(590,50,'4e5250'),(550,30,'363939'),(595,110,'565957'),(490,70,'323536'),(470,40,'222627'),(480,130,'333636'),(590,20,'414544'),(1090,30,'1d2022'),(1080,110,'343839'),(1220,60,'121517'),(300,60,'111315')]
W,H,D=1536,768,20.0
def P(x,z,y=0.0): s=(D+y)/D/100; return ((x-W/2)*s,y,(H/2-z)*s)          # Bildpixel (1536 x 768) in Tiefe y -> Raum
def lin(c):
    if isinstance(c,str): c=[int(c[i:i+2],16) for i in(0,2,4)]
    return [(x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c]
def lin2(c,g=.6):                                                                # Toene, die an einer aufgehellten Vorlage abgelesen wurden
    if isinstance(c,str): c=[int(c[i:i+2],16) for i in(0,2,4)]
    return lin([255*(x/255)**(1/g) for x in c])
scene=bpy.data.scenes.new("Glutstadt")
if bpy.context.window: bpy.context.window.scene=scene
cols={}
def col(n):
    if n not in cols: cols[n]=bpy.data.collections.new(n); scene.collection.children.link(cols[n])
    return cols[n]
def neu(n):
    m=bpy.data.materials.new(n)
    if not m.node_tree: m.use_nodes=True
    m.node_tree.nodes.clear(); return m,m.node_tree.nodes.new,m.node_tree.links.new
def m_platte():
    m,N,L=neu("Gebaeude"); b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); t=N('ShaderNodeTexCoord'); s=N('ShaderNodeSeparateXYZ'); x=N('ShaderNodeMix'); x.data_type='RGBA'; A=[]
    for k in("unten","oben"): a=N('ShaderNodeAttribute'); a.attribute_type='OBJECT'; a.attribute_name=k; A.append(a)
    L(t.outputs['Generated'],s.inputs[0]); L(s.outputs[2],x.inputs[0]); L(A[0].outputs['Color'],x.inputs[6]); L(A[1].outputs['Color'],x.inputs[7]); L(x.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.55; b.inputs['Specular IOR Level'].default_value=.12; L(b.outputs[0],o.inputs[0]); return m
def m_kante():
    m,N,L=neu("Lichtkante"); b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); g=N('ShaderNodeNewGeometry'); v=N('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; v.inputs[1].default_value=(.36,0,.93); r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.0; r.inputs[2].default_value=.7; r.inputs[3].default_value=.012; r.inputs[4].default_value=.36; L(g.outputs['Normal'],v.inputs[0]); L(v.outputs['Value'],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.4; b.inputs['Specular IOR Level'].default_value=.15; L(b.outputs[0],o.inputs[0]); return m
def m_leucht(n,c,k):
    m,N,L=neu(n); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=k; o=N('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0]); return m
def m_bild():
    m,N,L=neu("Himmel und Boegen"); a=N('ShaderNodeVertexColor'); a.layer_name="Col"; e=N('ShaderNodeEmission'); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); o=N('ShaderNodeOutputMaterial')
    g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=260; n.inputs['Detail'].default_value=1; L(g.outputs['Position'],n.inputs['Vector'])   # feines Korn gegen Streifen
    r=N('ShaderNodeMapRange'); L(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.25; r.inputs[2].default_value=.75; r.inputs[3].default_value=.93; r.inputs[4].default_value=1.07
    s=N('ShaderNodeVectorMath'); s.operation='SCALE'; L(a.outputs[0],s.inputs[0]); L(r.outputs[0],s.inputs['Scale']); L(s.outputs[0],e.inputs[0]); L(a.outputs[1],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
PLATTE,KANTE,BILD=m_platte(),m_kante(),m_bild()
def rund(p,r,n=5):
    """Ecken eines Umrisses abrunden (Radius r)"""
    q=[]; N=len(p)
    for i in range(N):
        a,b,c=np.array(p[i-1],float),np.array(p[i],float),np.array(p[(i+1)%N],float); u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); k=min(r,lu*.48,lv*.48); A,B=b+u/lu*k,b+v/lv*k
        for j in range(n+1): t=j/n; q.append(tuple((1-t)**2*A+2*t*(1-t)*b+t*t*B))
    return q
def innen(p,x,z):
    r=False
    for (x0,z0),(x1,z1) in zip(p,p[1:]+p[:1]):
        if (z0>z)!=(z1>z) and x<(x1-x0)*(z-z0)/(z1-z0)+x0: r=not r
    return r
def umriss(p,cn,name,y,mat,oben=None,unten=None,d=.22,fase=.012):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=max(d/2-fase,0); cu.bevel_depth=fase; cu.bevel_resolution=1; cu.offset=-fase
    q=[P(x,z,y) for x,z in p]; s=cu.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True
    for i,v in enumerate(q): s.points[i].co=(v[0],v[2],0,1)
    t=bpy.data.objects.new(name,cu); scene.collection.objects.link(t); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); me.name=name; bpy.data.objects.remove(t); bpy.data.curves.remove(cu)
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); co=np.stack([co[:,0],y+d/2-co[:,2],co[:,1]],1); me.vertices.foreach_set("co",co.ravel()); me.update()
    lo,hi=co.min(0),co.max(0); me.use_auto_texspace=False; me.texspace_location=[float(v) for v in (lo+hi)/2]; me.texspace_size=[float(max(v,.001)) for v in (hi-lo)/2]     # Verlauf laeuft je Platte von unten nach oben
    me.materials.clear(); me.materials.append(mat)
    if mat is PLATTE:
        me.materials.append(KANTE); no=np.empty(len(me.polygons)*3,np.float32); me.polygons.foreach_get("normal",no); no=np.abs(no.reshape(-1,3)); me.polygons.foreach_set("material_index",((no[:,1]>.2)&(no[:,1]<.97)).astype(np.int32))
    o=bpy.data.objects.new(name,me); col(cn).objects.link(o)
    if oben: o["oben"]=oben; o["unten"]=unten
    return o
def punkte(b,p):
    if isinstance(p,tuple): x0,x1,z0,z1=p; p=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    return [((x+1024*b)/2,z/2) for x,z in p]
FORM=[(punkte(b,p),y) for b,p,y,r in PL]
def vorn(x,z):                                                              # Tiefe der vordersten Platte an dieser Bildstelle
    t=[y for p,y in FORM if innen(p,x,z)]; return min(t) if t else 8.0
def albedo(g): c=np.array(lin((g,g,g)))/.92*(.94,1.0,1.05); return [float(v) for v in c]
for i,((b,p,y,r),(g1,g2)) in enumerate(zip(PL,GRAU)):
    q=FORM[i][0]; br=max(a[0] for a in q)-min(a[0] for a in q); umriss(rund(q,r/2),"Hintergrund" if y>=4 else "Mitte" if y>=2.7 else "Sockel",f"Bau {i+1:03d}",y,PLATTE,albedo(g1),albedo(g2),.22,min(.012,br/600))

# ---------- Himmel und grosse Boegen
def bild(name,v,f,c,cn="Himmel"):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); a=me.color_attributes.new("Col",'FLOAT_COLOR','POINT'); a.data.foreach_set("color",np.asarray(c,np.float32).ravel()); me.materials.append(BILD); o=bpy.data.objects.new(name,me); col(cn).objects.link(o); return o
HM=[(x,z,lin(c)) for x,z,c in HIMMEL]+[(x,z,lin2(c)) for x,z,c in [(-250,0,"05070a"),(1790,0,"05070a"),(-250,200,"0c0d0d"),(1790,200,"0b0c0c"),(-250,270,"2e1a08"),(1790,262,"2a1808"),(-250,450,"8a430a"),(1790,418,"7a420c"),(0,452,"ea7a14"),(80,450,"f98a18"),(150,452,"f08a1c"),(0,415,"a8560e"),(90,410,"a05510"),(170,400,"5a3614"),(0,370,"4a2f12"),(120,350,"352a1e"),(240,400,"8a5010"),(1410,418,"f09a24"),(1530,420,"e08a1c"),(1460,395,"9a5a14"),(1530,390,"7a4a16"),(1400,370,"5a4020"),(1530,345,"3a2c1c"),(1330,350,"4a3a28"),(1250,330,"2c2a28"),(840,345,"8a5418"),(800,368,"e08a1c"),(850,370,"f09a20"),(850,280,"4c4438"),(850,230,"4a4a46"),(700,300,"2a2c2e"),(400,300,"26282a"),(330,250,"1c1f22"),(1080,300,"1f2224"),(1180,250,"1c2022")]]
HM+=[(x+(-1 if x<9 else 1)*62*k,z,[v*.84**k for v in c]) for x,z,c in HM for k in(1,2,3) if -1<x<9 or 1525<x<1535]            # Himmel seitlich weiterfuehren (21:9)
nx,nz=150,70; X=np.linspace(-420,1956,nx); Z=np.linspace(-60,560,nz); XX,ZZ=np.meshgrid(X,Z); w=np.zeros_like(XX); C=np.zeros(XX.shape+(3,))
for x,z,c in HM: g=np.exp(-((XX-x)**2/60**2+(ZZ-z)**2/36**2)/2)+1e-8/(((XX-x)**2+(ZZ-z)**2)/1e4+.5)**2; w+=g; C+=g[...,None]*np.sqrt(c)
C=(C/w[...,None])**2; bild("Himmel",[P(x,z,9.5) for z in Z for x in X],[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(nz-1) for i in range(nx-1)],np.concatenate([C.reshape(-1,3),np.ones((nx*nz,1))],1))
def kurve(p,x):
    a=np.array(p,float); xs,zs=a[:,0],a[:,1]; m=np.gradient(zs,xs); i=np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2); h=xs[i+1]-xs[i]; t=np.clip((x-xs[i])/h,0,1)
    return (2*t**3-3*t**2+1)*zs[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*zs[i+1]+(t**3-t*t)*h*m[i+1]
def segel(name,b,ob,un,farben,y,dx=6):
    """Flaeche zwischen zwei Kurven; farben: [(x,Farbe,Deckung)] entlang x"""
    x0,x1=max(ob[0][0],un[0][0]),min(ob[-1][0],un[-1][0]); x=np.linspace(x0,x1,int((x1-x0)/dx)+2); o,u=kurve(ob,x),np.maximum(kurve(un,x),kurve(ob,x)+.05); xs=[f[0] for f in farben]; c=np.stack([np.interp(x,xs,[k[j] for k in([*lin2(f[1],.76),f[2]] for f in farben)]) for j in range(4)],-1); v=[];n=len(x)
    for zz in(o,u): v+=[P((a+1024*b)/2,z/2,y) for a,z in zip(x,zz)]
    bild(name,v,[(i,i+n,i+n+1,i+1) for i in range(n-1)],np.concatenate([c,c]),"Boegen")
segel("Bogen links dunkel",0,[(-800,600),(-400,590),(0,566),(150,549),(300,492),(400,440),(480,386),(620,290),(740,170),(850,50)],[(-800,1000),(-400,900),(0,745),(150,672),(250,605),(380,500),(500,415),(620,325),(740,240),(850,170)],[(-800,"0c0a08",.9),(0,"33291c",.92),(200,"2f2a22",.92),(400,"24272a",.8),(620,"1f2326",.6),(850,"33373a",.0)],9.0)
segel("Bogen links dunkel 2",0,[(-400,890),(0,745),(150,672),(250,605),(380,500),(500,415)],[(-400,960),(0,790),(100,728),(205,662),(380,560),(500,470)],[(-400,"150e06",.8),(0,"3a2810",.75),(250,"2a2117",.75),(500,"24272a",.3)],8.9)
segel("Bogen links hell",0,[(-400,960),(0,790),(100,728),(205,662),(300,610)],[(-400,1000),(0,826),(100,786),(205,738),(300,700)],[(-400,"30200f",.7),(0,"8a6a48",.9),(100,"6a5844",.9),(205,"564c40",.85),(300,"3a3835",.5)],8.8)
segel("Bogen rechts dunkel",2,[(240,322),(330,392),(430,462),(560,545),(700,625),(860,685),(1024,725),(1500,800)],[(240,325),(330,500),(430,600),(560,700),(700,745),(860,790),(1024,800),(1500,850)],[(240,"26292b",.7),(560,"272726",.85),(800,"3a2f22",.7),(1024,"4a351c",.6),(1500,"1a1208",.6)],9.0)
segel("Bogen rechts mittel",2,[(865,698),(940,715),(1024,728),(1500,800)],[(865,700),(940,745),(1024,772),(1500,840)],[(865,"6a5238",.8),(1024,"5a4630",.8),(1500,"20180e",.7)],8.9)
segel("Bogen rechts",2,[(300,180),(420,272),(540,335),(640,388),(760,455),(880,510),(1024,549),(1500,620)],[(300,181),(360,300),(430,388),(560,478),(700,572),(860,650),(1024,697),(1500,770)],[(300,"5a6265",.95),(430,"4a5255",.95),(600,"3e4649",.96),(800,"454c4e",.96),(1024,"484b4b",.96),(1500,"1c1c1b",.95)],8.8)
segel("Bogen rechts Spitze",2,[(605,276),(660,335),(700,378),(765,452)],[(605,367),(660,405),(700,428),(765,454)],[(605,"23292d",1),(765,"30373b",1)],8.7)

# ---------- Glut: unsichtbare Lichtstreifen + schmale sichtbare Glutkante
GL,GR,GS,RS=m_leucht("Glutlicht",(1,.36,.035),170),m_leucht("Glutlicht rot",(1,.06,.015),40),m_leucht("Glutkante",lin("ffb42c"),1.0),m_leucht("Glutkante rot",lin("f03a1c"),1.0)
def quader(name,x0,x1,z0,z1,y,m,cn,dy=.03):
    v=[P(x,z,yy) for yy in(y,y+dy) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))]; f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(m); o=bpy.data.objects.new(name,me); col(cn).objects.link(o); return o
VG=[(0,"ffc23a",1),(.05,"ffa31c",.97),(.14,"f4850f",.86),(.3,"c4600a",.6),(.52,"8a3f08",.32),(.78,"4a2206",.1),(1,"200e04",0)]; VR=[(0,"ff5a34",1),(.1,"f03a1c",.8),(.3,"a01c0a",.45),(.6,"500c04",.18),(1,"200402",0)]
def schein(u,v,z,T,k,rot):
    """weicher Schein auf dem Bau dahinter: Karte mit Farbverlauf, laeuft an freien Enden rund aus"""
    y=T-.02; h=min(46*k,75); 
    while h>8 and T<8 and vorn((u+v)/2,z-h+1)!=T: h-=2
    fr=all(T<8 and vorn(e,z-3)==T for e in(u-3,v+3))
    if fr: u-=9; v+=9; h*=.62
    frei=[T<8 and vorn(e,z-3)==T for e in(u-3,v+3)]; b=min(.5*(v-u),22); nx,nz=24,28; V=[];C=[]
    for j in range(nz+1):
        t=(j/nz)**1.5
        for i in range(nx+1):
            x=u+(v-u)*i/nx; f=1.0
            if frei[0]: f*=min(1,(x-u)/b)
            if frei[1]: f*=min(1,(v-x)/b)
            f=f*f*(3-2*f); q=min(1,t/max(.35+.65*f,.01)); g=VR if rot else VG; xs=[a[0] for a in g]; c=[np.interp(q,xs,[lin(a[1])[m] for a in g]) for m in range(3)]; V.append(P(x,z+1-t*h,y)); C.append([*c,np.interp(q,xs,[a[2] for a in g])*f])
    bild("Glutschein",V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)],C,"Glut")
def glut(b,x0,x1,z,y,k=1.0,rot=False,senk=None):
    """Glutstreifen auf Hoehe z (oder senkrecht bis senk). Er sitzt dicht vor dem Bau, der dort zu sehen ist; wechselt der Bau, wird geteilt"""
    a0,a1=(x0+1024*b)/2,(x1+1024*b)/2
    if senk: y=vorn((a0+a1)/2,(z+senk)/4)-.16; l=quader("Glut rot",a0,a1,z/2,senk/2,y,GR,"Glut"); l.visible_camera=False; l.visible_glossy=False; quader("Glut rot Kante",a0+.7,a1-.7,z/2,senk/2,y+.02,RS,"Glut"); cols["Glut"].objects[-1].visible_glossy=False; return
    n=max(4,int((a1-a0)/2)); T=[vorn(a0+(a1-a0)*(i+.5)/n,z/2-2.5) for i in range(n)]; i=0
    while i<n:
        j=i
        while j<n and T[j]==T[i]: j+=1
        if T[i]<8 and T[i]>.9:
            u,v=a0+(a1-a0)*i/n,a0+(a1-a0)*j/n; yy=T[i]-.17
            l=quader("Glut",u,v,z/2-1.4*k,z/2,yy,GR if rot else GL,"Glut"); l.visible_camera=False; l.visible_glossy=False
            schein(u,v,z/2,T[i],k,rot)
        elif T[i]>=8: schein(a0+(a1-a0)*i/n,a0+(a1-a0)*j/n,z/2,8.3,k,rot)
        i=j
for g in [(0,-700,318,908,3.6,1.3),(0,476,582,815,3.4,1.5),(0,746,826,811,4.0,1.4),(0,888,908,814,4.2,.8),(0,628,676,902,3.35,.9),(0,985,1024,952,3.4,.5),(0,808,868,1252,2.05,1.5),(0,868,916,1248,1.95,1.5),(0,560,606,1068,2.15,.5),(0,718,746,1150,2.15,.5),(0,758,784,1232,2.0,.45),(0,784,808,1316,.7,.5),
 (1,10,62,668,4.4,.9),(1,154,206,706,3.8,1.2),(1,206,284,658,3.9,1.3),(1,344,392,652,4.4,1.0),(1,432,476,804,3.5,1.1),(1,405,428,930,3.0,.8),(1,600,706,750,4.6,1.5),(1,540,614,868,2.7,.8),(1,46,84,952,2.45,.9),(1,106,150,1012,2.15,.6),(1,192,282,1072,2.4,1.1),(1,498,572,1146,2.0,1.2),(1,890,910,556,5.0,.8),(1,986,1018,562,5.4,.8),(1,888,932,818,3.8,1.0),(1,1005,1024,745,5.0,.5),(1,778,802,1238,1.2,.5),
 (2,-4,50,743,4.9,1.0),(2,146,204,924,3.55,1.3),(2,206,240,924,3.3,1.1),(2,362,436,922,3.1,1.5),(2,461,496,918,2.8,1.0),(2,377,394,615,4.7,.5),(2,540,606,728,4.3,1.0),(2,626,682,771,4.0,.9),(2,780,1700,844,4.6,1.5),(2,742,812,1036,2.35,.5)]: glut(*g)
glut(2,287,311,555,4.7,.6,True); glut(2,334,375,553,4.7,.6,True); glut(1,440,448,900,2.3,1,True,1132); glut(1,353,358,1184,1.55,1,True,1266); glut(1,632,637,1090,1.75,1,True,1318); glut(2,43,49,480,4.4,1,True,738)
def leucht(b,x0,x1,z0,z1,y,c,k=1.0): return quader(f"Licht {c} {b}-{x0}-{z0}",(x0+1024*b)/2,(x1+1024*b)/2,z0/2,z1/2,y,farbe(c,k),"Fenster",.02)
fa={}
def farbe(c,k=1.0):
    if (c,k) not in fa: fa[(c,k)]=m_leucht("Leuchtet "+c,lin(c),k)
    return fa[(c,k)]
leucht(1,8,40,632,655,3.7,"ffb23c"); leucht(1,113,159,987,1011,1.98,"ff9e1c"); leucht(1,155,186,662,704,3.9,"e8901c"); leucht(1,368,394,628,655,3.4,"d87c14"); leucht(2,266,359,561,589,2.6,"ffc070"); leucht(2,885,901,816,842,4.5,"ffe08a"); leucht(2,540,652,1293,1298,.83,"e8921c")
for b,x0,x1 in [(1,985,1052),(2,445,498)]: leucht(b,x0,x1,1256,1260,.7,"d83a1c")

# ---------- Fenster, Knoepfe, Linien, Facetten (sitzen auf der jeweils vordersten Platte)
def fenster(b,x,z,g=7,c="ffae1e"): xx,zz=(x+1024*b)/2,z/2; quader(f"Fenster {b}-{x}-{z}",xx-g/5.5,xx+g/5.5,zz-g/5.5,zz+g/5.5,vorn(xx,zz)-.02,farbe(c),"Fenster",.02)
O2="c86a12"; WI="d8d8d0"
F=[(0,x,z,8) for z in(864,886) for x in(338,354,370,391)]+[(0,336,824,7),(0,336,838,7),(0,358,838,6),(0,336,786,5),(0,364,794,5),(0,356,750,6),(0,354,720,7),(0,368,720,7),(0,380,720,7),(0,728,761,8),(0,728,775,8),(0,728,846,8),(0,728,875,7),(0,947,607,8),(0,960,607,8),(0,953,578,4),(0,947,725,7),(0,947,645,6,"d84a1c"),(0,994,936,9),(0,1012,937,10),(0,994,896,6),(0,994,911,8,O2),(0,49,1055,9),(0,105,1055,9),(0,162,1055,7,O2),(0,233,1055,7,O2),(0,287,1055,9),(0,300,1055,9),(0,360,1055,10),(0,502,1121,9),(0,1060,1312,8),(0,401,646,7,O2),(0,522,580,5,O2),(0,537,632,5,O2),(0,572,660,5,O2),(0,557,474,4,O2)]
F+=[(0,565,z,5,O2) for z in(540,552,563,574,586,604)]+[(0,x,922,7,O2) for x in(12,34,56,76)]
F+=[(1,297,z,10) for z in(279,305,331,357)]+[(1,85,609,6),(1,95,609,5),(1,122,609,6),(1,135,604,9),(1,141,635,5),(1,286,730,6),(1,259,751,4),(1,348,745,12),(1,328,880,4),(1,330,1122,9),(1,555,806,4),(1,586,807,8),(1,597,807,8),(1,660,806,8,O2),(1,36,1311,9),(1,374,1072,6,"f0502a"),(1,384,1072,7,"f0502a"),(1,400,1072,6,"f0502a"),(1,414,1072,6,"f0502a")]
F+=[(1,x,414,5,"6a6a66") for x in(362,381,394,410)]+[(1,x,489,5,O2) for x in(388,400)]+[(1,x,527,6) for x in(362,388,398,407)]+[(1,374,563,5),(1,386,563,7),(1,400,563,4)]+[(1,x,z,7) for z in(676,690,706,722,738,752,768) for x in(452,461)]+[(1,457,648,5)]+[(1,x,618,5,"8a8a84") for x in(967,982,997)]
F+=[(2,182,277,9,WI),(2,182,305,9,WI),(2,406,1023,5),(2,591,993,8),(2,591,1048,9),(2,656,1048,9),(2,887,993,8),(2,818,1051,10),(2,838,995,6,"6a5a48"),(2,910,993,8,"4a4438"),(2,767,745,9,WI),(2,767,762,9,WI),(2,557,900,6)]+[(2,406,z,8,O2) for z in(725,742,760,778,796)]+[(2,x,868,6,"7a6a50") for x in(745,760,775,790)]
for q in F: fenster(*q)
def fleck(b,p,h,g,d=.02,r=0): q=punkte(b,p); m=q[0] if len(q)<3 else (sum(a for a,_ in q)/len(q),sum(z for _,z in q)/len(q)); y=vorn(*m)-h; a=albedo(255*(g/255)**(1/.6)); return umriss(rund(q,r) if r else q,"Details",f"Detail {b}-{int(p[0] if isinstance(p,tuple) else p[0][0])}-{int(m[1])}",y,PLATTE,a,a,d,.004)
def knopf(b,x,z,r,g=62): p=[(x+r*math.cos(a*math.pi/16),z+r*math.sin(a*math.pi/16)) for a in range(32)]; fleck(b,p,.09,g,.09)
for q in [(0,563,1231,11,70),(1,62,1070,29,62),(1,33,990,14,60),(1,329,795,12,58),(1,704,803,10,90),(2,73,898,12,52),(2,436,995,13,44)]: knopf(*q)
for b,p,h,g in [(1,[(642,1102),(670,1078),(699,1102)],.02,3),(1,[(642,1103),(699,1103),(676,1140),(655,1140)],.025,118),(1,[(642,1106),(655,1140),(670,1160),(655,1150)],.03,80),(1,[(670,1160),(699,1125),(704,1205)],.02,84),(2,[(60,456),(118,484),(60,484)],.02,4),(2,[(62,454),(118,454),(118,482)],.025,110),(1,[(576,892),(610,930),(576,930)],.02,3),
 (1,[(842,434),(858,434),(886,492),(886,512)],.02,120),(1,[(866,434),(885,434),(886,470)],.02,112),(1,[(826,440),(886,520),(886,545),(826,470)],.018,88),(1,[(512,80),(538,80),(596,133),(596,150)],.02,92),(1,[(512,402),(516,402),(590,478),(570,480),(512,425)],.02,60),(1,[(512,398),(596,476),(596,484),(512,408)],.03,165),(1,[(968,362),(1002,335),(1008,335),(968,368)],.02,130),
 (2,[(436,396),(492,342),(492,398)],.02,60),(2,[(442,396),(488,350),(488,358),(450,396)],.03,150),(2,[(24,975),(60,952),(74,952),(24,1000)],.02,26),(1,[(1002,790),(1015,790),(1015,820),(1002,820)],.0,40),(2,[(636,775),(664,775),(664,812),(650,790)],.02,8),(1,[(372,1142),(414,1142),(376,1235)],.02,52),(1,[(848,1160),(912,1160),(848,1236)],.02,26)]: fleck(b,p,h,g)
for b,x0,x1,z0,z1 in [(0,512,537,786,815),(0,8,38,870,907),(0,39,56,882,907),(0,68,98,886,907),(0,850,866,1241,1253),(1,606,628,730,751),(1,226,254,645,661),(1,256,287,647,661),(1,195,249,1065,1081),(1,270,322,1068,1081),(2,146,184,846,860),(2,160,182,911,925),(2,400,414,906,922),(2,310,332,550,557),(1,890,910,556,592),(1,987,1006,562,592)]:
    xx=(x0+x1)/4+512*b; umriss(punkte(b,(x0,x1,z0,z1)),"Details",f"Dachaufbau {b}-{x0}",vorn(xx,z1/2+2)+.12,PLATTE,albedo(26),albedo(14),.08,.004)
k=[(222+27*math.cos(a*math.pi/12),903-27*math.sin(a*math.pi/12)) for a in range(13)]; umriss(punkte(0,k),"Details","Kuppel",3.4,PLATTE,albedo(16),albedo(8),.08,.004)
def linie(b,p,c,w=1.6,h=.02):
    cu=bpy.data.curves.new(f"Linie {b}-{p[0][0]}",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=w/400; cu.bevel_resolution=1; s=cu.splines.new('POLY'); s.points.add(len(p)-1); m=p[len(p)//2]; y=vorn((m[0]+1024*b)/2,m[1]/2)-h
    for i,(x,z) in enumerate(p): s.points[i].co=(*P((x+1024*b)/2,z/2,y),1)
    cu.materials.append(farbe("%02x%02x%02x"%tuple(int(255*(int(c[i:i+2],16)/255)**(1/.6)) for i in(0,2,4)))); col("Details").objects.link(bpy.data.objects.new(cu.name,cu))
for b,p,c in [(0,[(555,476),(522,476),(522,618),(588,680)],"0c0c0c"),(0,[(684,574),(641,614),(641,642),(684,682),(686,712)],"8a6a48"),(0,[(637,735),(637,686),(646,678),(654,686)],"a86a20"),(0,[(719,604),(746,634),(746,650),(726,670)],"8a6a48"),(1,[(344,104),(372,138),(362,144),(347,136),(376,104)],"141414"),(2,[(556,900),(652,986)],"0a0a0a"),(1,[(680,760),(680,950)],"1c1c1c"),(1,[(866,610),(866,820)],"141618"),(1,[(230,1085),(230,1200)],"0a0c0e"),(1,[(432,1140),(432,1296)],"3a4044"),(1,[(420,1140),(420,1296)],"0a0c0e"),(0,[(308,716),(306,850),(262,890)],"c87a34"),(1,[(-34,884),(60,832)],"6a5038"),(0,[(990,760),(990,860)],"26292b"),(2,[(860,895),(1900,895)],"0c0d0e"),(2,[(840,1042),(1900,1042)],"08090a"),(2,[(500,1078),(780,1078)],"1c1e20"),(0,[(0,1216),(365,1216)],"2c241c"),(0,[(112,934),(222,934),(230,944),(304,944)],"3c4042"),(0,[(616,945),(630,932),(910,932)],"34383a"),(0,[(645,945),(910,945)],"2c3032")]: linie(b,p,c)

# ---------- Spiegelnder Boden, Licht, Kameras, Render
m,N,L=neu("Boden"); b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); b.inputs['Base Color'].default_value=(.002,.003,.004,1); b.inputs['Roughness'].default_value=.07; b.inputs['Specular IOR Level'].default_value=.2; L(b.outputs[0],o.inputs[0])
zb=P(0,676.5,.4)[2]; me=bpy.data.meshes.new("Boden"); me.from_pydata([(-30,-12,zb),(30,-12,zb),(30,9.5,zb),(-30,9.5,zb)],[],[(0,1,2,3)]); me.materials.append(m); col("Boden").objects.link(bpy.data.objects.new("Boden",me))
def leuchte(n,o): o=bpy.data.objects.new(n,o); col("Licht und Kamera").objects.link(o); return o
s=bpy.data.lights.new("Hauptlicht",'SUN'); s.energy=6.0; s.angle=.25; s.color=(.97,.99,1); d=Vector((.32,-.36,.90)).normalized(); so=leuchte("Hauptlicht",s); so.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); so.location=d*12; so.visible_glossy=False
w=bpy.data.worlds.new("Welt Glutstadt"); scene.world=w
if not w.node_tree: w.use_nodes=True
bg=next((n for n in w.node_tree.nodes if n.type=='BACKGROUND'),None)
if bg: bg.inputs[0].default_value=(.93,.97,1,1); bg.inputs[1].default_value=.27
w.cycles_visibility.glossy=False
def kamera(n,breite):
    c=bpy.data.cameras.new(n); c.sensor_width=36; c.lens=36*D/(breite/100); c.clip_end=200; o=leuchte(n,c); o.location=(0,-D,0); o.rotation_euler=(math.pi/2,0,0); return o
cam=kamera("Kamera",1536); cam2=kamera("Kamera Ultrawide",1835)
uw=bpy.data.scenes.new("Glutstadt Ultrawide 3440x1440")
for c_ in cols.values(): uw.collection.children.link(c_)
uw.world=w
for s,c,(rx,ry,pc) in((scene,cam,(1536,768,250)),(uw,cam2,(3440,1440,100))):
    s.camera=c; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=rx,ry,pc
    s.cycles.samples=768; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.cycles.transparent_max_bounces=32; s.cycles.sample_clamp_indirect=4
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
for win in (bpy.context.window_manager.windows if bpy.context.window_manager else []):
    for ar in win.screen.areas:
        if ar.type=='VIEW_3D': ar.spaces[0].region_3d.view_perspective='CAMERA'
