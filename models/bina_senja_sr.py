# =====================================================================
#  Bina model kapcai sport "Senja SR" (rekaan) dalam Blender, guna kod.
#  Diilhamkan dari gaya kapcai sport moden: fairing tajam, hitam + jalur
#  ungu, lampu LED berbentuk V, rim sport 5 batang. TIADA logo/nama jenama.
#
#  Jalankan:  blender --background --python bina_senja_sr.py
#        atau python dengan modul bpy:  python bina_senja_sr.py
#  Hasil:     senja-sr.blend (boleh buka & ubah dalam Blender)
#             senja-sr.glb   (yang game guna)
#
#  PERATURAN (sama macam nota Blender dalam chat):
#   - 1 unit = 1 meter. Panjang moto ~1.95 m, roda diameter ~0.58 m
#   - Depan moto menghala -Y. Atas = +Z. Kiri penunggang = +X, kanan = -X
#   - Origin (titik 0,0,0) atas lantai, di tengah antara dua roda
#   - Objek dinamakan supaya kod game boleh kawal:
#       roda_depan, roda_belakang (berpusing), handle (belok),
#       tongkat (tongkat sisi), badan (semua bahagian tetap)
#   - Nama MATERIAL = "peranan" dalam game (paint, stripe, dark, ...).
#     Game tukar material ikut nama ni, jadi warna cat dari bengkel tetap jalan.
# =====================================================================
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------- mula dengan scene kosong ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection

# ---------- material ikut peranan ----------
def mat(name, rgb, metal=0.0, rough=0.5, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = 3.0
    return m
M = {
  'paint':  mat('paint',  (0.02,0.02,0.025), 0.3, 0.25),   # cat utama (bengkel boleh tukar)
  'stripe': mat('stripe', (0.33,0.06,0.62),  0.3, 0.3),    # jalur ungu
  'dark':   mat('dark',   (0.03,0.03,0.035), 0.2, 0.6),
  'metal':  mat('metal',  (0.35,0.36,0.38),  0.8, 0.4),
  'chrome': mat('chrome', (0.8,0.8,0.82),    1.0, 0.1),
  'tire':   mat('tire',   (0.02,0.02,0.02),  0.0, 0.9),
  'rim':    mat('rim',    (0.05,0.05,0.06),  0.6, 0.35),
  'seat':   mat('seat',   (0.015,0.015,0.015),0.0,0.6),
  'glass':  mat('glass',  (0.02,0.05,0.12),  0.1, 0.05),
  'gold':   mat('gold',   (0.8,0.55,0.15),   1.0, 0.3),
  'head':   mat('head',   (0.9,0.95,1.0),    0.0, 0.2, emit=(0.85,0.92,1.0)),
  'tail':   mat('tail',   (0.4,0.02,0.02),   0.0, 0.3, emit=(1.0,0.08,0.05)),
  'plate':  mat('plate',  (0.05,0.05,0.05),  0.0, 0.5),
}

# ---------- fungsi bantuan bentuk ----------
def new_obj(name, bm, material):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(M[material])
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    return ob

def prism(name, pts, width, material, x=0.0, taper=None):
    """Bentuk sisi (titik Y,Z) ditarik (extrude) ke kiri-kanan sebanyak 'width'.
       Macam potong kuih guna acuan: acuan = bentuk sisi, ketebalan = width.
       taper=(y0, y1, skala) : kecilkan lebar secara beransur dari y0 ke y1."""
    bm = bmesh.new()
    def w_at(y):
        if not taper: return 1.0
        y0, y1, s = taper
        t = min(1, max(0, (y - y0) / (y1 - y0)))
        return 1 + (s - 1) * t
    L = [bm.verts.new((x + width/2*w_at(y), y, z)) for (y, z) in pts]
    R = [bm.verts.new((x - width/2*w_at(y), y, z)) for (y, z) in pts]
    bm.faces.new(L); bm.faces.new(list(reversed(R)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((L[i], R[i], R[j], L[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, material)

def box(name, size, loc, material, rot=(0,0,0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.rotate(bm, matrix=Matrix.Rotation(rot[0],3,'X') @ Matrix.Rotation(rot[1],3,'Y') @ Matrix.Rotation(rot[2],3,'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return new_obj(name, bm, material)

def rod(name, a, b, r, material, seg=8):
    """Batang bulat dari titik a ke titik b."""
    a, b = Vector(a), Vector(b); d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
    q = Vector((0,0,1)).rotation_difference(d.normalized())
    bmesh.ops.rotate(bm, matrix=q.to_matrix(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(a + b) / 2, verts=bm.verts)
    return new_obj(name, bm, material)

def disc(name, r, depth, loc, material, seg=24):
    """Silinder pendek yang paksinya ikut X (macam roda/cakera brek)."""
    return rod(name, (loc[0]-depth/2, loc[1], loc[2]), (loc[0]+depth/2, loc[1], loc[2]), r, material, seg)

def torus_x(name, major, minor, loc, material, seg=(28, 8)):
    bm = bmesh.new()
    for i in range(seg[0]):
        for j in range(seg[1]):
            pass
    # bina torus sendiri (paksi X): bulatan besar di satah YZ
    rings = []
    for i in range(seg[0]):
        a = i / seg[0] * 2 * math.pi
        cy, cz = math.cos(a), math.sin(a)
        ring = []
        for j in range(seg[1]):
            b = j / seg[1] * 2 * math.pi
            rr = major + minor * math.cos(b)
            ring.append(bm.verts.new((loc[0] + minor * math.sin(b), loc[1] + rr * cy, loc[2] + rr * cz)))
        rings.append(ring)
    for i in range(seg[0]):
        for j in range(seg[1]):
            i2, j2 = (i + 1) % seg[0], (j + 1) % seg[1]
            bm.faces.new((rings[i][j], rings[i2][j], rings[i2][j2], rings[i][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, material)

def arc(name, center, r, a0, a1, width, thick, material, n=10):
    """Jalur melengkung (fender) atas roda. Sudut dalam darjah, 0 = depan (-Y), 90 = atas."""
    bm = bmesh.new(); cy, cz = center
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        dy, dz = -math.cos(a), math.sin(a)
        pts.append(((cy + dy*r, cz + dz*r), (cy + dy*(r+thick), cz + dz*(r+thick))))
    vs = []
    for (pi, po) in pts:
        vs.append([bm.verts.new((sx*width/2, p[0], p[1])) for sx in (1, -1) for p in (pi, po)])
    for i in range(n):
        a, b = vs[i], vs[i+1]
        for (k0, k1) in ((0, 1), (1, 3), (3, 2), (2, 0)):
            bm.faces.new((a[k0], a[k1], b[k1], b[k0]))
    bm.faces.new(vs[0]); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, material)

def join(name, objs, origin=None):
    """Cantum beberapa objek jadi satu (satu objek boleh ada banyak material)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name; ob.data.name = name
    if origin is not None:   # pindah titik origin (contoh: ke tengah roda supaya boleh berpusing)
        o = Vector(origin)
        ob.data.transform(Matrix.Translation(-o)); ob.location = o
    return ob

def bevel(ob, w=0.008):
    m = ob.modifiers.new('bevel', 'BEVEL'); m.width = w; m.segments = 1; m.limit_method = 'ANGLE'

# =====================================================================
#  UKURAN UTAMA (meter)
# =====================================================================
FY, RY, WZ = -0.64, 0.62, 0.29     # Y roda depan, Y roda belakang, tinggi paksi roda
HEAD = Vector((0, -0.44, 0.86))    # kepala stereng (tempat fork bersambung dengan rangka)

# =====================================================================
#  RODA: tayar + rim 5 batang (gaya "Y") + hab + cakera brek
# =====================================================================
def wheel(name, y, disc_side):
    parts = [torus_x(name+'_tayar', 0.243, 0.05, (0, y, WZ), 'tire')]
    parts.append(torus_x(name+'_rim', 0.205, 0.014, (0, y, WZ), 'rim', (28, 6)))
    parts.append(disc(name+'_hab', 0.045, 0.12, (0, y, WZ), 'rim', 12))
    for k in range(5):                       # 5 batang, setiap satu bercabang dua (Y)
        a = k / 5 * 2 * math.pi
        for off in (-0.12, 0.12):
            a2 = a + off
            p0 = (0, y + math.cos(a)*0.05, WZ + math.sin(a)*0.05)
            p1 = (0, y + math.cos(a2)*0.198, WZ + math.sin(a2)*0.198)
            parts.append(rod(name+'_batang', p0, p1, 0.011, 'rim', 6))
    parts.append(disc(name+'_cakera', 0.13 if disc_side > 0 else 0.11, 0.006, (disc_side*0.07, y, WZ), 'chrome', 24))
    return join(name, parts, origin=(0, y, WZ))

roda_depan = wheel('roda_depan', FY, +1)      # cakera depan sebelah kiri
roda_belakang = wheel('roda_belakang', RY, -1) # cakera belakang sebelah kanan

# =====================================================================
#  BAHAGIAN DEPAN YANG BELOK (handle): fork, hendal, meter, cermin, fender
# =====================================================================
hp = []
for sx in (1, -1):
    hp.append(rod('fork_bawah', (sx*0.075, FY+0.02, WZ+0.02), (sx*0.075, -0.52, 0.62), 0.024, 'metal'))   # tiub bawah
    hp.append(rod('fork_atas', (sx*0.075, -0.52, 0.62), (sx*0.075, HEAD.y+0.03, HEAD.z+0.05), 0.019, 'chrome'))
hp.append(box('caliper', (0.03, 0.07, 0.09), (0.095, FY+0.09, WZ+0.08), 'gold'))   # caliper brek emas
hp.append(arc('fender_depan', (FY, WZ), 0.30, 25, 115, 0.13, 0.012, 'paint'))
hp.append(box('mahkota', (0.2, 0.06, 0.04), (0, HEAD.y+0.04, HEAD.z+0.08), 'dark'))
hp.append(rod('hendal', (0.34, -0.35, 1.0), (-0.34, -0.35, 1.0), 0.013, 'dark'))
for sx in (1, -1):
    hp.append(rod('grip', (sx*0.26, -0.35, 1.0), (sx*0.36, -0.35, 1.0), 0.019, 'seat'))
    hp.append(rod('cermin_batang', (sx*0.22, -0.36, 1.0), (sx*0.30, -0.38, 1.13), 0.007, 'dark'))
    hp.append(box('cermin', (0.12, 0.02, 0.06), (sx*0.33, -0.385, 1.15), 'dark', (0.1, 0, sx*0.35)))
hp.append(box('meter', (0.17, 0.03, 0.09), (0, -0.40, 1.05), 'glass', (-0.6, 0, 0)))
handle_mesh = join('handle_bahagian', hp)

# Empty "handle" di kepala stereng, condong ikut sudut fork (rake).
# Game pusing objek ni ikut paksi dia sendiri = belok macam moto sebenar.
rake = math.atan2(HEAD.y - FY, HEAD.z - WZ)   # sudut fork dari tegak
handle = bpy.data.objects.new('handle', None); col.objects.link(handle)
handle.empty_display_type = 'ARROWS'; handle.empty_display_size = 0.15
handle.location = HEAD; handle.rotation_euler = (rake, 0, 0)
bpy.context.view_layer.update()
for ch in (handle_mesh, roda_depan):
    mw = ch.matrix_world.copy(); ch.parent = handle; ch.matrix_world = mw   # roda depan ikut belok

# =====================================================================
#  BADAN (bahagian tetap)
# =====================================================================
body = []
# Fairing depan (kepala lampu): hidung tajam, mengecil ke depan
cowl = prism('fairing_depan', [(-0.66,0.86),(-0.52,1.00),(-0.34,1.04),(-0.27,0.95),(-0.34,0.76),(-0.52,0.73)], 0.36, 'paint', taper=(-0.40,-0.66,0.45))
bevel(cowl); body.append(cowl)
# Lampu LED depan berbentuk V (dua jalur bercahaya)
for sx in (1, -1):
    body.append(box('lampu_led', (0.11, 0.02, 0.022), (sx*0.055, -0.655, 0.875), 'head', (0, 0, sx*0.35)))
body.append(prism('lampu_tengah', [(-0.665,0.84),(-0.64,0.80),(-0.60,0.80),(-0.62,0.84)], 0.12, 'head'))
# Visor (cermin depan kecil) atas fairing
body.append(prism('visor', [(-0.50,1.00),(-0.40,1.10),(-0.36,1.09),(-0.42,1.02)], 0.20, 'glass'))
# Penutup depan / perisai (bentuk V underbone)
shroud_pts = [(-0.42,0.80),(-0.30,0.96),(-0.18,0.82),(-0.02,0.52),(0.08,0.42),(-0.08,0.33),(-0.28,0.46),(-0.40,0.64)]
shroud = prism('perisai', shroud_pts, 0.30, 'paint'); bevel(shroud); body.append(shroud)
# Jalur ungu di sisi perisai (sedikit lebih lebar, jadi nampak macam pelekat)
body.append(prism('jalur_depan', [(-0.36,0.84),(-0.27,0.90),(-0.06,0.52),(-0.16,0.50)], 0.308, 'stripe'))
body.append(prism('jalur_depan2', [(-0.38,0.66),(-0.30,0.70),(-0.14,0.44),(-0.22,0.42)], 0.308, 'stripe'))
# Lantai underbone
body.append(box('lantai', (0.22, 0.34, 0.06), (0, 0.02, 0.35), 'dark'))
# Badan belakang (bawah seat): naik ke ekor tajam
rear_pts = [(0.02,0.52),(0.12,0.72),(0.40,0.79),(0.70,0.86),(0.97,0.99),(0.95,0.91),(0.72,0.73),(0.42,0.57),(0.15,0.45)]
rear = prism('badan_belakang', rear_pts, 0.27, 'paint', taper=(0.6,0.97,0.55)); bevel(rear); body.append(rear)
body.append(prism('jalur_belakang', [(0.20,0.70),(0.55,0.78),(0.80,0.86),(0.62,0.74),(0.30,0.63)], 0.278, 'stripe', taper=(0.6,0.97,0.55)))
# Seat: atas badan belakang, sedikit melengkung
seat = prism('seat', [(0.06,0.74),(0.12,0.835),(0.40,0.865),(0.62,0.895),(0.80,0.965),(0.84,0.945),(0.70,0.865),(0.40,0.795),(0.12,0.725)], 0.25, 'seat', taper=(0.55,0.84,0.6))
bevel(seat, 0.012); body.append(seat)
# Lampu belakang di bawah ekor
body.append(prism('lampu_belakang', [(0.90,0.935),(0.975,0.985),(0.97,0.955),(0.90,0.915)], 0.13, 'tail'))
# Penyangkut plat + plat nombor (menghala ke belakang +Y)
# Penyangkut plat: bersambung dari bawah ekor, turun ke belakang
body.append(prism('penyangkut_plat', [(0.84,0.91),(0.94,0.92),(1.05,0.75),(1.05,0.69),(1.00,0.69),(0.90,0.84)], 0.12, 'dark'))
body.append(box('plat', (0.2, 0.006, 0.11), (0, 1.056, 0.70), 'plate'))
# Enjin: blok + kepala silinder condong ke depan + penutup sisi bulat
body.append(box('enjin_blok', (0.24, 0.28, 0.22), (0, 0.10, 0.30), 'metal'))
body.append(box('enjin_kepala', (0.18, 0.16, 0.14), (0, -0.07, 0.38), 'metal', (-0.9, 0, 0)))
body.append(disc('penutup_enjin', 0.11, 0.04, (0.13, 0.12, 0.29), 'dark', 16))
body.append(disc('penutup_enjin2', 0.09, 0.04, (-0.13, 0.10, 0.30), 'metal', 16))
# Swingarm (lengan belakang) kiri & kanan
for sx in (1, -1):
    body.append(rod('swingarm', (sx*0.1, 0.18, 0.34), (sx*0.1, RY, WZ), 0.025, 'dark'))
body.append(box('penutup_rantai', (0.03, 0.42, 0.06), (0.135, 0.40, 0.33), 'dark', (0.12, 0, 0)))
body.append(box('caliper_belakang', (0.03, 0.08, 0.07), (-0.095, RY-0.12, WZ+0.06), 'gold'))
body.append(rod('absorber', (0, 0.22, 0.42), (0, 0.38, 0.66), 0.03, 'chrome'))   # absorber tunggal (monoshock)
# Fender belakang (hugger)
body.append(arc('hugger', (RY, WZ), 0.30, 60, 150, 0.12, 0.01, 'dark'))
# Ekzos hitam sebelah kanan (-X), hujung chrome
body.append(rod('paip_ekzos1', (-0.05, -0.12, 0.30), (-0.12, -0.02, 0.16), 0.022, 'dark'))
body.append(rod('paip_ekzos2', (-0.12, -0.02, 0.16), (-0.16, 0.30, 0.22), 0.022, 'dark'))
body.append(rod('ekzos', (-0.17, 0.30, 0.25), (-0.18, 0.76, 0.40), 0.06, 'dark', 12))
body.append(rod('hujung_ekzos', (-0.18, 0.76, 0.40), (-0.18, 0.80, 0.415), 0.04, 'chrome', 12))
# Pemijak kaki depan & belakang
for sx in (1, -1):
    body.append(rod('pijak', (sx*0.10, 0.02, 0.30), (sx*0.24, 0.02, 0.30), 0.015, 'dark'))
    body.append(rod('pijak_blkg', (sx*0.12, 0.42, 0.40), (sx*0.22, 0.44, 0.40), 0.013, 'dark'))
badan = join('badan', body)
for o in [badan]:
    for m in o.modifiers: pass

# Tongkat sisi (sebelah kiri, +X): game sorok bila ditunggang
tongkat = rod('tongkat', (0.11, 0.05, 0.28), (0.30, 0.12, 0.01), 0.013, 'dark')

# Rata (flat shading) gaya low-poly
for ob in [badan, handle_mesh, roda_depan, roda_belakang, tongkat]:
    for p in ob.data.polygons: p.use_smooth = False

# ---------- kamera & cahaya untuk gambar contoh (tak masuk game) ----------
scene.render.engine = 'CYCLES'; scene.cycles.samples = 24; scene.cycles.device = 'CPU'
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
world = bpy.data.worlds.new('langit'); scene.world = world
world.use_nodes = True; world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.42, 0.5, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
sun = bpy.data.objects.new('matahari', bpy.data.lights.new('matahari', 'SUN')); col.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(50), 0, math.radians(140))
ground = box('lantai_gambar', (6, 6, 0.01), (0, 0, -0.005), 'dark'); ground.name = 'lantai_gambar'
cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); col.objects.link(cam)
scene.camera = cam; cam.data.lens = 45

def shot(path, loc, look=(0, 0.05, 0.55)):
    cam.location = loc
    cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

import sys
if '--gambar' in sys.argv:
    shot(os.path.join(OUT, 'pratonton-sisi.png'), (3.6, -1.4, 1.0))
    shot(os.path.join(OUT, 'pratonton-depan.png'), (1.4, -3.4, 1.2))

# ---------- simpan .blend & eksport .glb ----------
bpy.data.objects.remove(ground, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'senja-sr.blend'))
bpy.ops.object.select_all(action='DESELECT')
for ob in [badan, handle, handle_mesh, roda_depan, roda_belakang, tongkat]: ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'senja-sr.glb'), export_format='GLB',
                          use_selection=True, export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False)
tris = sum(len(p.vertices) - 2 for ob in [badan, handle_mesh, roda_depan, roda_belakang, tongkat] for p in ob.data.polygons)
print('SIAP: segi tiga (anggaran) =', tris)
