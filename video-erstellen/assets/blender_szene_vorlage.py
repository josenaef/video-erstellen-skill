# Vorlage für den Blender-Weg. In den Projektordner kopieren, umbenennen und anpassen.
#
# Ein Skript baut jede Einstellung (Shot) jedes Mal komplett neu auf. So ist jede Änderung wiederholbar
# und nichts hängt von einer von Hand bearbeiteten .blend-Datei ab. Blender läuft ohne Fenster:
#
#   BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
#   $BLENDER -b --factory-startup -P szene.py -- --shot held --mode still --frame 40 --scale 0.5 --out /tmp/x
#   $BLENDER -b --factory-startup -P szene.py -- --shot held --mode anim  --scale 1.0 --out /tmp/x/held
#   $BLENDER -b --factory-startup -P szene.py -- --shot held --mode track --out /tmp/x/held
#
# Modi: still (ein Bild), anim (Bildfolge <shot>_0001.png ...), track (Bildpositionen von Punkten als JSON,
# für Beschriftungen, die mit dem Objekt mitlaufen).
# --timeline build/timeline.json: Shot-Längen aus der Sprecherstimme übernehmen (Shot-id = Szenen-id).
#
# Getestet mit Blender 5.3. Masse in Metern. Alle Materialien entstehen im Skript, nichts wird geladen.

import bpy, bmesh, math, sys, os, argparse, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--shot", default="held")
ap.add_argument("--mode", default="still", choices=["still", "anim", "track"])
ap.add_argument("--frame", type=int, default=1)
ap.add_argument("--start", type=int, default=0)      # nur einen Teil der Bildfolge rendern
ap.add_argument("--end", type=int, default=0)
ap.add_argument("--scale", type=float, default=0.5)  # 0.5 für Testbilder, 1.0 für den Endrender
ap.add_argument("--samples", type=int, default=20)   # 20 reicht bei Eevee, 32 sieht gleich aus und dauert länger
ap.add_argument("--engine", default="eevee", choices=["eevee", "cycles"])
ap.add_argument("--out", default="/tmp/blender_out")
ap.add_argument("--blend", default="")               # optional: .blend zum Nachschauen speichern
ap.add_argument("--timeline", default="")
args = ap.parse_args(argv)

FPS = 24
BREITE, HOEHE = 1920, 1080
XF = 0.5        # Überblendung zwischen Shots im Schnitt (Sekunden), muss zu schnitt.json passen
HOLD = 2.2      # so lange bleibt der letzte Shot nach dem letzten Wort stehen
SHOT_SEK = {"held": 5.0, "aufbau": 6.0}   # Längen in Sekunden, falls ohne --timeline gerendert wird

def shot_frames():
    """Shot i läuft von seinem Szenenbeginn bis zum Beginn der nächsten Szene plus Überblendung."""
    if not args.timeline:
        return {k: round(v * FPS) for k, v in SHOT_SEK.items()}
    sz = json.load(open(args.timeline, encoding="utf8"))["scenes"]
    res = {}
    for i, s in enumerate(sz):
        # Auf ganze Bilder der Gesamtzeit runden, nicht pro Shot: sonst läuft das Bild der Stimme langsam davon
        a = round(s["start"] * FPS)
        b = round(sz[i + 1]["start"] * FPS) + round(XF * FPS) if i + 1 < len(sz) else round((s["end"] + HOLD) * FPS)
        res[s["id"]] = b - a
    return res

SHOT_LEN = shot_frames()
if args.shot not in SHOT_LEN:
    sys.exit(f"Unbekannter Shot {args.shot}. Bekannt: {list(SHOT_LEN)}. Die Shot-ids müssen den Szenen-ids "
             "in script.json entsprechen (SHOT_SEK, SHOTS und die Funktionen shot_<id> anpassen).")
N = SHOT_LEN[args.shot]

bpy.ops.wm.read_factory_settings(use_empty=True)   # leere Szene, nichts bleibt von früher übrig
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N

# Globaler Faktor für alle Flächenlichter. Zuerst hier drehen, wenn alles zu hell oder zu dunkel ist.
LIGHT = 0.30
# Punkte, deren Bildposition im Modus track exportiert wird: id -> (Objekt, lokaler Punkt)
TRACK = {}
MAT = {}

# ------------------------------------------------------------------ Materialien
def principled(name, color, metallic=0.0, rough=0.5, coat=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.05
    return m

def build_materials():
    # Keine Bump-Struktur auf rauem Metall: das flimmert in Eevee von Bild zu Bild.
    # Reines Metall (metallic 1.0) zeigt nur, was es spiegelt: Flächen, denen kein Licht gegenübersteht,
    # werden fast schwarz. 0.55 wirkt wie eloxiertes Blech und bleibt aus jedem Winkel lesbar.
    MAT["metall"] = principled("metall", (0.66, 0.54, 0.43), 0.55, 0.40)
    MAT["innen"] = principled("innen", (0.016, 0.014, 0.012), 0.0, 0.65)
    MAT["kante"] = principled("kante", (0.86, 0.80, 0.73), 1.0, 0.28)
    MAT["kunststoff"] = principled("kunststoff", (0.80, 0.80, 0.78), 0.0, 0.45)
    MAT["akzent"] = principled("akzent", (0.10, 0.45, 0.85), 0.0, 0.35, coat=0.5)
    MAT["glas"] = principled("glas", (0.02, 0.028, 0.035), 0.0, 0.03, coat=0.8)
    # Gedämpfter, warmer Hintergrund. Heller Hintergrund frisst weisse Schrift, zu dunkler schluckt das Produkt.
    MAT["hintergrund"] = principled("hintergrund", (0.145, 0.118, 0.10), 0.0, 0.78)

# ------------------------------------------------------------------ Geometrie-Helfer
def link(o):
    sc.collection.objects.link(o)
    return o

def empty(name, parent=None, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None))
    e.parent = parent
    e.location = loc
    return e

def box(name, x0, x1, y0, y1, z0, z1, mat, parent=None, bevel=0.0012):
    """Quader mit leicht gebrochenen Kanten. Ohne Fase wirken Kanten künstlich und fangen kein Licht."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    if bevel and min(sx, sy, sz) > bevel * 2.5:
        b = o.modifiers.new("fase", "BEVEL")
        b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    return o

def cyl(name, r, z0, z1, mat, parent=None, loc=(0, 0), seg=64):
    """Stehender Zylinder."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=abs(z1 - z0))
    for f in bm.faces:
        f.smooth = len(f.verts) == 4
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    o.location = (loc[0], loc[1], (z0 + z1) / 2)
    b = o.modifiers.new("fase", "BEVEL")
    b.width = min(0.002, r * 0.08); b.segments = 2; b.limit_method = "ANGLE"
    return o

def profile(name, pts, plane, a0, a1, mats, parent=None, thick=0.003, flip=False, bevel=0.0007):
    """Abgekantetes Blech oder Strangprofil: Linienzug pts in einer Ebene ("xy" oder "yz"), entlang der
    dritten Achse von a0 bis a1 gezogen, mit Wandstärke.
    mats = [Sichtseite, Rückseite, Schnittkante]. Helle Schnittkanten machen einen Aufschnitt lesbar.
    Erscheint die dunkle Rückseite aussen, flip=True setzen: Solidify legt das zweite Material auf die
    Seite entgegen der Flächennormalen."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if flip:
        pts = pts[::-1]
    P = (lambda p, a: (p[0], p[1], a)) if plane == "xy" else (lambda p, a: (a, p[0], p[1]))
    v0 = [bm.verts.new(P(p, a0)) for p in pts]
    v1 = [bm.verts.new(P(p, a1)) for p in pts]
    for i in range(len(pts) - 1):
        bm.faces.new((v0[i], v0[i + 1], v1[i + 1], v1[i]))
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    o.parent = parent
    s = o.modifiers.new("wand", "SOLIDIFY")
    s.thickness = thick; s.offset = -1.0; s.use_rim = True; s.use_even_offset = True
    if len(mats) >= 2:
        s.material_offset = 1
    if len(mats) >= 3:
        s.material_offset_rim = 2
    if bevel:
        b = o.modifiers.new("fase", "BEVEL")
        b.width = bevel; b.segments = 1; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50)
    return o

# ------------------------------------------------------------------ Studio, Licht, Kamera
def world(strength=0.22):
    """Schwaches Umgebungslicht mit Verlauf (unten dunkel, oben warm). Gibt Metall etwas zum Spiegeln."""
    w = bpy.data.worlds.new("welt")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.40
    ramp.color_ramp.elements[0].color = (0.03, 0.026, 0.022, 1)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (1.0, 0.92, 0.84, 1)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])

def hohlkehle(yb=5.5, R=3.0):
    """Studioboden, der rund in die Rückwand übergeht. Ohne Boden gibt es keine Schatten und das Objekt schwebt."""
    pts = [(-30.0, 0.0), (yb - R, 0.0)]
    for k in range(1, 17):
        a = math.radians(90 * k / 16)
        pts.append((yb - R + R * math.sin(a), R - R * math.cos(a)))
    pts.append((yb, 16.0))
    me = bpy.data.meshes.new("hohlkehle")
    bm = bmesh.new()
    v0 = [bm.verts.new((-40, y, z)) for y, z in pts]
    v1 = [bm.verts.new((40, y, z)) for y, z in pts]
    for i in range(len(pts) - 1):
        f = bm.faces.new((v0[i], v1[i], v1[i + 1], v0[i + 1]))
        f.smooth = True
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    me.materials.append(MAT["hintergrund"])
    return link(bpy.data.objects.new("hohlkehle", me))

def area(name, loc, target, energy, size, color=(1.0, 0.95, 0.9)):
    """Flächenlicht, das auf einen Punkt zielt. Grosse Fläche = weicher Schatten."""
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy * LIGHT; ld.color = color; ld.size = size
    try:
        ld.use_shadow_jitter = True
    except Exception:
        pass
    o = link(bpy.data.objects.new(name, ld))
    o.location = loc
    c = o.constraints.new("TRACK_TO")
    c.target = empty(name + "_ziel", loc=target); c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o

def studio(center=(0, 0, 0.3), k=1.0):
    """Grundlicht: Führung von links vorn oben, Aufhellung rechts, Kante von hinten, Lichtfleck auf der Rückwand."""
    world(0.22)
    hohlkehle()
    area("fuehrung", (-4.2, -5.0, 6.0), center, 2600 * k, 4.0)
    area("aufhellung", (5.0, -4.5, 2.2), center, 1500 * k, 5.0, color=(0.92, 0.95, 1.0))
    area("kante", (3.0, 3.6, 4.6), center, 1500 * k, 2.5)
    area("oben", (0.0, -0.5, 7.0), center, 700 * k, 5.0)
    area("seite", (5.5, 2.0, 1.6), center, 900 * k, 4.0)      # gibt den abgewandten Seitenflächen einen Glanz
    area("wandfleck", (-2.5, 0.5, 2.5), (-3.5, 5.5, 4.5), 2200, 3.0, color=(1.0, 0.9, 0.8))

def camera(lens=50, fstop=None):
    """Kamera, die immer auf ein Ziel schaut. Bewegt werden Kamera und Ziel, nie die Drehung.
    fstop setzt Schärfentiefe (z. B. 3.2 für Makro), scharf ist das Ziel."""
    cd = bpy.data.cameras.new("kamera")
    cd.lens = lens; cd.sensor_width = 36
    cam = link(bpy.data.objects.new("kamera", cd))
    sc.camera = cam
    tgt = empty("kamera_ziel")
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    if fstop:
        cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = fstop
    return cam, tgt

def key_loc(o, frame, loc):
    o.location = loc
    o.keyframe_insert("location", frame=frame)

def key_rot(o, frame, grad):
    """Drehung in Grad um (x, y, z), z. B. für ein Zahnrad oder eine Kurbel."""
    o.rotation_euler = [math.radians(g) for g in grad]
    o.keyframe_insert("rotation_euler", frame=frame)

def lade_blend(pfad, parent=None):
    """Alle Objekte aus einer .blend-Datei in die Szene holen, z. B. ein einmal importiertes CAD-Modell.
    Braucht keine Erweiterung und funktioniert darum auch mit --factory-startup.
    Gibt {Objektname: Objekt} zurück. Materialien danach im Skript zuweisen: o.data.materials.clear(); ...append(MAT[..])"""
    with bpy.data.libraries.load(pfad, link=False) as (quelle, ziel):
        ziel.objects = list(quelle.objects)
    res = {}
    for o in ziel.objects:
        if o is None or o.type in ("CAMERA", "LIGHT"):
            continue
        link(o)
        if parent is not None and o.parent is None:
            o.parent = parent
        res[o.name] = o
    return res

def set_interp(kind):
    """LINEAR für gleichmässige Kamerafahrten, BEZIER (Standard) für Teile, die weich anfahren und abbremsen."""
    try:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = kind
    except Exception as e:
        print("interp", e)

def render_settings():
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = int(BREITE * args.scale), int(HOEHE * args.scale), 100
    if args.engine == "cycles":
        # Cycles nur für einzelne Schlüsselbilder: braucht ein Vielfaches der Zeit.
        r.engine = "CYCLES"
        sc.cycles.samples = max(args.samples, 64)
        sc.cycles.use_denoising = True
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "METAL" if sys.platform == "darwin" else "OPTIX"
            prefs.get_devices()
            for d in prefs.devices:
                d.use = True
            sc.cycles.device = "GPU"
        except Exception as e:
            print("cycles gpu", e)
    else:
        r.engine = "BLENDER_EEVEE"
        ee = sc.eevee
        ee.taa_render_samples = args.samples
        for attr, val in (("use_raytracing", True), ("use_shadows", True), ("use_fast_gi", True),
                          ("clamp_surface_indirect", 4.0), ("shadow_ray_count", 2), ("shadow_step_count", 8)):
            try:
                setattr(ee, attr, val)
            except Exception as e:
                print("eevee", attr, e)
        try:
            ee.ray_tracing_options.use_denoise = True
            # Spiegelungen nur auf glatten Flächen berechnen. Ohne diese Grenze funkelt raues Metall.
            ee.ray_tracing_options.trace_max_roughness = 0.22
        except Exception as e:
            print("raytracing", e)
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception as e:
        print("farbe", e)
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    try:
        r.use_motion_blur = True
        r.motion_blur_shutter = 0.4
    except Exception as e:
        print("bewegungsunschaerfe", e)

# ------------------------------------------------------------------ Produkt (Platzhalter, ersetzen)
def produkt(z0=0.0, spreizung=0.0):
    """Beispiel: Gerät aus Sockel, Blechmantel (vorne offen, damit man hineinsieht) und Kern.
    spreizung 0 = zusammengebaut, 1 = Explosionsansicht. Gibt die Teile für die Animation zurück.
    Hier das echte Produkt aufbauen: aus CAD-Daten (STEP-Import) oder nach Referenzbildern."""
    wurzel = empty("produkt", loc=(0, 0, z0))
    sockel = box("sockel", -0.16, 0.16, -0.12, 0.12, 0.0, 0.04, MAT["kunststoff"], wurzel, bevel=0.004)
    # U-förmiger Mantel: Aussenseite Metall, Innenseite dunkel, Kante hell
    mantel = profile("mantel", [(-0.15, -0.11), (-0.15, 0.11), (0.15, 0.11), (0.15, -0.11)], "xy", 0.04, 0.34,
                     [MAT["metall"], MAT["innen"], MAT["kante"]], wurzel, thick=0.004, flip=True)
    kern = cyl("kern", 0.07, 0.05, 0.30, MAT["akzent"], wurzel)
    deckel = box("deckel", -0.16, 0.16, -0.12, 0.12, 0.34, 0.36, MAT["kunststoff"], wurzel, bevel=0.004)
    teile = {"sockel": (sockel, (0, 0, -0.10)), "mantel": (mantel, (0, 0.30, 0)),
             "kern": (kern, (0, -0.32, 0.05)), "deckel": (deckel, (0, 0, 0.26))}
    for o, weg in teile.values():
        o["heim"] = tuple(o.location)                       # zusammengebaute Lage merken
        o.location = Vector(o["heim"]) + Vector(weg) * spreizung
    return wurzel, teile

def spreizen(teile, f0, f1, von, bis, versatz=4):
    """Teile zwischen Bild f0 und f1 von Spreizung 'von' nach 'bis' fahren, leicht gestaffelt."""
    for i, (o, weg) in enumerate(teile.values()):
        heim = Vector(o["heim"])
        key_loc(o, f0 + i * versatz, heim + Vector(weg) * von)
        key_loc(o, f1 + i * versatz, heim + Vector(weg) * bis)

# ------------------------------------------------------------------ Shots (id = Szenen-id im Sprechertext)
def shot_held():
    """Produkt als Ganzes, langsame Fahrt heran."""
    studio((0, 0, 0.25))
    wurzel, teile = produkt(z0=0.0)
    cam, tgt = camera(60, fstop=5.6)
    set_interp("LINEAR")            # Kamerafahrten gleichmässig, sonst pumpt das Bild an den Shot-Grenzen
    # N = Bildzahl dieses Shots. --frame im Modus still zählt innerhalb des Shots (1 bis N), nicht im ganzen Video.
    key_loc(cam, 1, (1.45, -1.75, 0.80)); key_loc(cam, N, (1.20, -1.55, 0.70))
    key_loc(tgt, 1, (0.0, 0.0, 0.19)); key_loc(tgt, N, (0.0, 0.0, 0.19))
    set_interp("BEZIER")
    TRACK["kern"] = (teile["kern"][0], Vector((0.07, -0.02, 0.05)))     # Beispiel für eine mitlaufende Beschriftung

def shot_aufbau():
    """Explosionsansicht: Teile gleiten auseinander und stehen dann ruhig."""
    studio((0, 0, 0.35))
    wurzel, teile = produkt(z0=0.14)
    spreizen(teile, 8, 8 + round(1.6 * FPS), 0.0, 1.0)
    cam, tgt = camera(62)
    set_interp("LINEAR")
    key_loc(cam, 1, (1.9, -2.3, 1.10)); key_loc(cam, N, (1.6, -2.5, 1.00))
    key_loc(tgt, 1, (0.0, 0.0, 0.34)); key_loc(tgt, N, (0.0, 0.0, 0.34))
    set_interp("BEZIER")

SHOTS = {"held": shot_held, "aufbau": shot_aufbau}

# ------------------------------------------------------------------ Ausführen
build_materials()
if args.shot not in SHOTS:
    sys.exit(f"Für Shot {args.shot} fehlt die Funktion in SHOTS.")
SHOTS[args.shot]()
render_settings()
os.makedirs(args.out, exist_ok=True)
if args.blend:
    bpy.ops.wm.save_as_mainfile(filepath=args.blend)

if args.mode == "track":
    res = {k: [] for k in TRACK}
    for f in range(1, N + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        for k, (o, p) in TRACK.items():
            v = world_to_camera_view(sc, sc.camera, o.matrix_world @ p)
            res[k].append([round(v.x * BREITE, 1), round((1 - v.y) * HOEHE, 1)])   # Pixel, Ursprung oben links
    with open(os.path.join(args.out, f"track_{args.shot}.json"), "w") as fh:
        json.dump(res, fh)
    # dasselbe als Skript für HTML-Szenen: <script src="frames/held/track_held.js"> ergibt TRACK.held.<punkt>[bild]
    with open(os.path.join(args.out, f"track_{args.shot}.js"), "w") as fh:
        fh.write(f"window.TRACK=window.TRACK||{{}};TRACK[{json.dumps(args.shot)}]={json.dumps(res)};\n")
elif args.mode == "still":
    sc.frame_set(args.frame)
    sc.render.filepath = os.path.join(args.out, f"{args.shot}_f{args.frame:04d}.png")
    bpy.ops.render.render(write_still=True)
else:
    if args.start:
        sc.frame_start = args.start
    if args.end:
        sc.frame_end = args.end
    sc.render.filepath = os.path.join(args.out, f"{args.shot}_")
    bpy.ops.render.render(animation=True)
print("FERTIG", args.shot, args.mode, N, "Bilder")
