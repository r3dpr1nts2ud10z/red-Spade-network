import bpy, bmesh, math, mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0016.png"

bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

old = bpy.data.collections.get("Under_Viaduct_Verbatim")
if old:
    for o in list(old.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(old)

col = bpy.data.collections.new("Under_Viaduct_Verbatim")
scene.collection.children.link(col)

def make_mat(name, rgba, met=0.1, rough=0.5, em=(0,0,0,1), em_s=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = met
    bsdf.inputs["Roughness"].default_value = rough
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = em
        bsdf.inputs["Emission Strength"].default_value = em_s
    return m

m_terra   = make_mat("Verb_Mezz_Terracotta", (0.58, 0.24, 0.23, 1), rough=0.62)
m_barrier = make_mat("Verb_Concrete_Barrier", (0.36, 0.35, 0.33, 1), rough=0.88)
m_conduit = make_mat("Verb_Steel_Conduit", (0.20, 0.24, 0.23, 1), met=0.75, rough=0.42)
m_chk_wht = make_mat("Verb_Checkers_Trim", (0.90, 0.90, 0.92, 1), rough=0.35, em=(0.9,0.9,0.92,1), em_s=0.4)
m_pop_org = make_mat("Verb_Popeyes_Sign", (0.95, 0.42, 0.08, 1), rough=0.30, em=(0.95,0.42,0.08,1), em_s=0.9)
m_mta_grn = make_mat("Verb_MTA_Green", (0.04, 0.26, 0.19, 1), met=0.3, rough=0.45)
m_globe   = make_mat("Verb_Green_Globe", (0.05, 0.72, 0.30, 1), rough=0.15, em=(0.05,0.72,0.30,1), em_s=2.2)
m_red_cor = make_mat("Verb_Red_Corner_Shop", (0.52, 0.07, 0.08, 1), rough=0.45, em=(0.52,0.07,0.08,1), em_s=0.35)
m_ceiling = make_mat("Verb_Viaduct_Timber", (0.09, 0.085, 0.08, 1), met=0.25, rough=0.82)

def box(n, sz, loc, m, rot=(0,0,0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(n, me)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(m)
    col.objects.link(ob)
    return ob

# 1. Overhead under-viaduct timber/steel ceiling slab & longitudinal riveted girders
box("Viaduct_Ceiling_Slab", (34.0, 16.0, 0.45), (0.0, -3.5, 8.65), m_ceiling)
for gy in (-9.2, -5.8, -2.4, 1.0):
    box(f"Viaduct_Beam_{gy:.1f}", (34.0, 0.36, 0.65), (0.0, gy, 8.25), m_conduit)

# 2. Left corner: Checkers + Popeyes + concrete curb barrier + green street blade
box("Checkers_Corner_Body", (4.2, 4.4, 3.8), (-11.6, 2.2, 1.9), m_chk_wht)
box("Popeyes_Corner_Body",  (4.6, 4.4, 3.8), (-7.1, 2.2, 1.9), m_pop_org)
box("Curb_Concrete_Barrier",(1.35, 0.72, 0.78), (-5.8, -4.4, 0.48), m_barrier, (0, 0, math.radians(-18)))
box("Street_Sign_Blade",    (0.95, 0.06, 0.24), (-6.8, -5.2, 3.65), m_mta_grn)

# 3. Terracotta mezzanine bridge + bundled underside conduits + switchback stairs
box("Terracotta_Mezz_Bridge", (9.8, 3.6, 2.55), (-0.8, 3.4, 6.55), m_terra)
for cz in (4.95, 5.10, 5.25):
    box(f"Mezz_Conduit_{cz:.2f}", (10.4, 0.12, 0.10), (-0.6, 2.2, cz), m_conduit)

# 4. Right-hand Myrtle Av Station street staircase + green globe + red corner shop
for s in range(10):
    t = s / 9.0
    box(f"Right_Exit_Stair_{s}", (2.1, 0.38, 0.18), (4.6, -1.6 + t * 3.4, 0.25 + t * 3.1), m_conduit)
box("Right_Stair_Canopy", (2.6, 2.2, 0.28), (4.6, 0.4, 3.95), m_mta_grn)
box("Right_Stair_Globe",  (0.32, 0.32, 0.32), (5.65, -1.35, 3.35), m_globe)
box("Red_Corner_Store",   (4.4, 4.2, 3.9), (9.4, -1.2, 1.95), m_red_cor)

# 5. Street-level under-viaduct camera matching the crosswalk perspective
cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", bpy.data.cameras.new("CAM_TEASER_BR0ADWAY"))
    scene.collection.objects.link(cam)
cam.location = (-0.4, -13.6, 2.35)
cam.rotation_euler = (mathutils.Vector((-0.2, 2.5, 4.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 16.0
scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))
out_img.parent.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 640
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE:", out_img, flush=True)
