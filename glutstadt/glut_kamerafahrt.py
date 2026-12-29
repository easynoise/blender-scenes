# Kamerafahrt durch die Glutstadt. Legt in glutstadt.blend eine dritte Szene mit animierter Kamera an.
# Aufruf in der offenen Datei (Text-Editor) oder im Hintergrund:
#   blender -b glutstadt.blend -P glut_kamerafahrt.py -- speichern
#   blender -b glutstadt.blend -P glut_kamerafahrt.py -- rendern ZIELORDNER ERSTES LETZTES SAMPLES
# Die Bilder laufen im Video einmal vor und einmal zurueck, dadurch entsteht eine nahtlose Schleife.
import bpy, math, sys, time
from mathutils import Vector
NAME="Glutstadt Kamerafahrt"; BILDER=240; SEITE,NAH,HOCH=2.2,1.8,.35       # seitlicher Weg, Annaeherung, Anheben
def anlegen():
    if NAME in bpy.data.scenes: return bpy.data.scenes[NAME]
    alt=bpy.data.scenes["Glutstadt"]; sc=bpy.data.scenes.new(NAME); sc.world=alt.world
    for c in alt.collection.children: sc.collection.children.link(c)
    k=bpy.data.cameras.new("Kamera Fahrt"); k.sensor_width=36; k.lens=36*20/15.9; k.clip_end=200; o=bpy.data.objects.new("Kamera Fahrt",k); sc.collection.objects.link(o); sc.camera=o
    ziel=Vector((0,3.2,-.25)); sc.frame_start,sc.frame_end,sc.render.fps=1,BILDER,30
    for f in range(1,BILDER+1):
        t=(f-1)/(BILDER-1); s=-math.cos(math.pi*t)                          # weicher An- und Auslauf, -1 .. 1
        o.location=(SEITE*s,-20+NAH*(s+1)/2,HOCH*math.sin(math.pi*t)); o.rotation_euler=(ziel-o.location).to_track_quat('-Z','Y').to_euler(); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    for n,y0,y1 in(("Linie 1-680",.98,2.98),("Linie 1-866",2.98,4.18)):       # zwei Fugen lagen vor statt auf ihrem Bau; von vorne gleich, seitlich sichtbar
        l=bpy.data.objects[n]; k=(20+y1)/(20+y0); l.scale=(k,k,k); l.location=(0,20*(k-1),0)
    r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=3440,1440,100; y=sc.cycles
    y.samples=64; y.use_denoising=True; y.denoising_use_gpu=True; y.max_bounces=4; y.transparent_max_bounces=32; y.sample_clamp_indirect=4; y.device='GPU'; r.use_persistent_data=True
    sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; return sc
sc=anlegen(); a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if a[:1]==['speichern']: bpy.ops.wm.save_mainfile()
if a[:1]==['rendern']:
    sc.cycles.samples=int(a[4]); p=bpy.context.preferences.addons['cycles'].preferences; print('GERAET',p.compute_device_type,[d.name for d in p.devices if d.use],flush=True)
    for w in bpy.context.window_manager.windows: w.scene=sc                  # sonst wird die Animation nicht ausgewertet und die Kamera steht
    for f in range(int(a[2]),int(a[3])+1):
        t=time.time(); sc.frame_set(f); sc.render.filepath=f"{a[1]}/bild_{f:04d}.png"; bpy.ops.render.render(write_still=True,scene=sc.name); print('BILD',f,round(time.time()-t,1),[round(v,3) for v in sc.camera.matrix_world.translation],flush=True)
    print('FERTIG',flush=True)
