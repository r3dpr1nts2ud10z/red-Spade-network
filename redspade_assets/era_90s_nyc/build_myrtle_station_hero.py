import bpy
import bmesh
import math
import mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0005.png"

print("[1/3] Opening 01_myrtle_broadway_stage.blend...", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

col_mta = bpy.data.collections.get("Myrtle_Av_Station_Hero")
if col_mta:
    for o in list(col_mta.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    col_mta = bpy.data.collections.new("Myrtle_Av_Station_Hero")
    scene.collection.children.link(col_mta)

def make_mat(name, rgba, roughness=0.45, metallic=0.0, emission=(0, 0, 0, 1), emission_strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m

mat_mta_green = make_mat("MTA_Forest_Green", (0.04, 0.24, 0.22, 1.0), roughness=0.42, metallic=0.15)
mat_sign_black = make_mat("MTA_Sign_Black", (0.02, 0.02, 0.025, 1.0), roughness=0.35)
mat_sign_white = make_mat("MTA_Sign_White", (0.95, 0.96, 0.98, 1.0), roughness=0.3, emission=(1, 1, 1, 1), emission_strength=0.35)
mat_jmz_orange = make_mat("MTA_JMZ_Orange", (0.96, 0.34, 0.04, 1.0), roughness=0.3, emission=(0.96, 0.34, 0.04, 1), emission_strength=0.45)
mat_step_tread = make_mat("MTA_Step_Tread", (0.14, 0.12, 0.13, 1.0), roughness=0.55)
mat_brass_nosing = make_mat("MTA_Brass_Nosing", (0.85, 0.56, 0.10, 1.0), roughness=0.3, metallic=0.6)
mat_brick_warm = make_mat("Broadway_Brick_Warm", (0.48, 0.14, 0.10, 1.0), roughness=0.68)
mat_wet_asphalt = make_mat("Broadway_Wet_Asphalt", (0.04, 0.045, 0.06, 1.0), roughness=0.14, metallic=0.05)

# Upgrade street surface to glossy wet-look pavement so cyan/magenta spots reflect
for obj in bpy.data.objects:
    if "road" in obj.name.lower() or "street" in obj.name.lower() or "ground" in obj.name.lower():
        obj.data.materials.clear()
        obj.data.materials.append(mat_wet_asphalt)

def add_box(name, size, loc, mat, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col_mta.objects.link(obj)
    return obj

print("[2/3] Building Myrtle Av Station (J Z M) entrance canopy, stairs & graffiti wall...", flush=True)
# Station corner anchor at (-10, -8, 0) facing street
ox, oy = -11.0, -7.5

# 1. Stepped staircase (10 treads rising toward canopy)
for i in range(10):
    tread_mat = mat_brass_nosing if i == 0 else mat_step_tread
    add_box(f"MTA_Step_{i:02d}", (2.6, 0.42, 0.24), (ox, oy - 3.6 + i * 0.36, 0.12 + i * 0.24), tread_mat)

# Side stringers & handrails
for sx in (-1.42, 1.42):
    add_box(f"MTA_Stringer_{sx:.2f}", (0.24, 4.1, 0.55), (ox + sx, oy - 1.95, 1.35), mat_mta_green, rot=(math.radians(33.5), 0.0, 0.0))

# 2. Forest-green steel columns & canopy roof
for cx in (-1.45, 1.45):
    for cy in (-0.2, 2.2):
        add_box(f"MTA_Col_{cx:.2f}_{cy:.2f}", (0.34, 0.34, 4.4), (ox + cx, oy + cy, 2.2), mat_mta_green)
        add_box(f"MTA_ColCap_{cx:.2f}_{cy:.2f}", (0.48, 0.48, 0.22), (ox + cx, oy + cy, 3.55), mat_mta_green)

add_box("MTA_Canopy_Roof", (3.8, 3.2, 0.38), (ox, oy + 1.0, 4.55), mat_mta_green)
add_box("MTA_Canopy_Trim", (4.0, 3.4, 0.14), (ox, oy + 1.0, 4.78), mat_mta_green)

# 3. Iconic black "Myrtle Av Station" sign + 3D text + orange J Z M bullets
sign_loc = (ox, oy - 0.35, 3.72)
add_box("MTA_Sign_Board", (2.75, 0.14, 0.88), sign_loc, mat_sign_black)

txt_data = bpy.data.curves.new(type="FONT", name="MTA_Sign_Text")
txt_data.body = "Myrtle Av\nStation"
txt_data.size = 0.28
txt_data.space_line = 1.05
txt_data.extrude = 0.015
txt_obj = bpy.data.objects.new("MTA_Sign_Text", txt_data)
txt_obj.location = (ox - 1.24, oy - 0.44, 3.76)
txt_obj.rotation_euler = (math.radians(90), 0.0, 0.0)
txt_obj.data.materials.append(mat_sign_white)
col_mta.objects.link(txt_obj)

for idx, letter in enumerate(["J", "Z", "M"]):
    bx = ox + 0.38 + idx * 0.34
    bz = 3.82
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.145, radius2=0.145, depth=0.04)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=mathutils.Matrix.Rotation(math.radians(90), 3, "X"), verts=bm.verts)
    dmesh = bpy.data.meshes.new(f"MTA_Disc_{letter}")
    bm.to_mesh(dmesh)
    bm.free()
    dobj = bpy.data.objects.new(f"MTA_Disc_{letter}", dmesh)
    dobj.location = (bx, oy - 0.43, bz)
    dobj.data.materials.append(mat_jmz_orange)
    col_mta.objects.link(dobj)

    ldata = bpy.data.curves.new(type="FONT", name=f"MTA_Letter_{letter}")
    ldata.body = letter
    ldata.size = 0.20
    ldata.extrude = 0.01
    lobj = bpy.data.objects.new(f"MTA_Letter_{letter}", ldata)
    lobj.location = (bx - 0.065, oy - 0.46, bz - 0.07)
    lobj.rotation_euler = (math.radians(90), 0.0, 0.0)
    lobj.data.materials.append(mat_sign_white)
    col_mta.objects.link(lobj)

# 4. Corner brick building + 90s geometric graffiti panels behind stairs
add_box("MTA_Corner_Building", (4.8, 4.8, 9.0), (ox + 3.9, oy + 1.8, 4.5), mat_brick_warm)

graff_colors = [
    make_mat("Graff_Cyan", (0.08, 0.85, 0.92, 1.0), 0.35, emission=(0.08, 0.85, 0.92, 1), emission_strength=0.4),
    make_mat("Graff_Magenta", (0.92, 0.16, 0.58, 1.0), 0.35, emission=(0.92, 0.16, 0.58, 1), emission_strength=0.4),
    make_mat("Graff_Orange", (0.98, 0.46, 0.08, 1.0), 0.35, emission=(0.98, 0.46, 0.08, 1), emission_strength=0.35),
    make_mat("Graff_Violet", (0.45, 0.22, 0.88, 1.0), 0.35, emission=(0.45, 0.22, 0.88, 1), emission_strength=0.35),
]
graff_pieces = [
    ((0.9, 0.08, 0.85), (ox + 2.4, oy - 0.62, 1.4), graff_colors[3], (0, 0.22, 0)),
    ((0.7, 0.08, 0.7), (ox + 3.3, oy - 0.63, 1.7), graff_colors[0], (0, -0.35, 0)),
    ((0.8, 0.08, 0.65), (ox + 3.9, oy - 0.64, 1.1), graff_colors[1], (0, 0.45, 0)),
    ((0.65, 0.08, 0.75), (ox + 4.6, oy - 0.63, 1.6), graff_colors[2], (0, -0.25, 0)),
]
for idx, (sz, lc, gm, rt) in enumerate(graff_pieces):
    add_box(f"MTA_Graff_Panel_{idx}", sz, lc, gm, rot=rt)

# 5. Cyan & Magenta under-viaduct spotlights for glossy floor reflection
spot_specs = [
    ("Viaduct_Spot_Cyan_01", (-3.5, -3.0, 6.2), (0.08, 0.92, 0.95), 2600.0),
    ("Viaduct_Spot_Magenta_01", (1.5, -1.5, 6.2), (0.96, 0.15, 0.68), 2600.0),
    ("Viaduct_Spot_Cyan_02", (6.5, 1.0, 6.2), (0.08, 0.92, 0.95), 2200.0),
    ("Viaduct_Spot_Warm_Sign", (ox, oy - 2.4, 5.2), (1.0, 0.82, 0.60), 1800.0),
]
for sname, sloc, scol, senergy in spot_specs:
    old_l = bpy.data.objects.get(sname)
    if old_l:
        bpy.data.objects.remove(old_l, do_unlink=True)
    ldata = bpy.data.lights.new(sname, type="SPOT")
    ldata.energy = senergy
    ldata.color = scol
    ldata.spot_size = math.radians(68)
    ldata.spot_blend = 0.45
    lobj = bpy.data.objects.new(sname, ldata)
    lobj.location = sloc
    lobj.rotation_euler = (math.radians(12), math.radians(-8), 0.0)
    col_mta.objects.link(lobj)

# Frame CAM_TEASER_BR0ADWAY cleanly on the Myrtle Av Station + viaduct alley
cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cdata = bpy.data.cameras.new("CAM_TEASER_BR0ADWAY")
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", cdata)
    scene.collection.objects.link(cam)
cam.location = (-15.5, -15.8, 2.35)
direction = mathutils.Vector((-7.2, -5.5, 2.35)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 26.0
scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))

print("[3/3] Rendering 01_myrtle_broadway_0005.png...", flush=True)
out_img.parent.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE: Rendered Myrtle Av Station hero cut ->", out_img, flush=True)
