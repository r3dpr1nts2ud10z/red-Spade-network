import bpy
import bmesh
import math
import mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0006.png"

print("[1/3] Opening 01_myrtle_broadway_stage.blend...", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

col_landmark = bpy.data.collections.get("Myrtle_Broadway_Landmarks")
if col_landmark:
    for o in list(col_landmark.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    col_landmark = bpy.data.collections.new("Myrtle_Broadway_Landmarks")
    scene.collection.children.link(col_landmark)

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

mat_steel = make_mat("NYC_Subway_Steel", (0.62, 0.66, 0.72, 1.0), roughness=0.26, metallic=0.82)
mat_train_blue = make_mat("NYC_Subway_Stripe", (0.04, 0.16, 0.42, 1.0), roughness=0.35, metallic=0.3)
mat_win_glow = make_mat("NYC_Train_Window", (1.0, 0.88, 0.62, 1.0), roughness=0.15, emission=(1.0, 0.86, 0.56, 1.0), emission_strength=2.4)
mat_headlight = make_mat("NYC_Train_Headlight", (1.0, 0.96, 0.84, 1.0), roughness=0.1, emission=(1.0, 0.95, 0.80, 1.0), emission_strength=5.5)
mat_plat_deck = make_mat("MTA_Platform_Deck", (0.14, 0.13, 0.15, 1.0), roughness=0.65)
mat_safety_yellow = make_mat("MTA_Safety_Yellow", (0.96, 0.76, 0.06, 1.0), roughness=0.4, emission=(0.96, 0.76, 0.06, 1.0), emission_strength=0.25)
mat_mta_green = make_mat("MTA_Forest_Green", (0.04, 0.24, 0.22, 1.0), roughness=0.42, metallic=0.15)
mat_popeyes_orange = make_mat("Popeyes_Orange", (0.95, 0.34, 0.04, 1.0), roughness=0.32, emission=(0.95, 0.34, 0.04, 1.0), emission_strength=1.4)
mat_popeyes_red = make_mat("Popeyes_Red", (0.78, 0.07, 0.08, 1.0), roughness=0.35, emission=(0.78, 0.07, 0.08, 1.0), emission_strength=0.8)
mat_store_glass = make_mat("Storefront_Warm_Glass", (1.0, 0.82, 0.52, 1.0), roughness=0.15, emission=(1.0, 0.80, 0.48, 1.0), emission_strength=1.8)
mat_sign_white = make_mat("Sign_White_Glow", (0.98, 0.98, 1.0, 1.0), roughness=0.25, emission=(1, 1, 1, 1), emission_strength=1.6)
mat_commuter_coat = make_mat("Commuter_Coat", (0.16, 0.20, 0.28, 1.0), roughness=0.55)
mat_commuter_gold = make_mat("Commuter_Gold", (0.88, 0.58, 0.12, 1.0), roughness=0.5)
mat_commuter_crimson = make_mat("Commuter_Crimson", (0.72, 0.14, 0.22, 1.0), roughness=0.5)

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
    col_landmark.objects.link(obj)
    return obj

def add_person(name, loc, coat_mat, yaw=0.0):
    px, py, pz = loc
    add_box(f"{name}_Legs", (0.34, 0.22, 0.78), (px, py, pz + 0.39), mat_train_blue, (0, 0, yaw))
    add_box(f"{name}_Torso", (0.44, 0.26, 0.62), (px, py, pz + 1.08), coat_mat, (0, 0, yaw))
    add_box(f"{name}_Head", (0.24, 0.24, 0.25), (px, py, pz + 1.54), mat_commuter_gold, (0, 0, yaw))

print("[2/3] Building elevated J/M/Z platform, 3-car stainless subway train, commuters & Popeyes...", flush=True)
# 1. Elevated platform & canopy above viaduct (viaduct top ~ z = 9.7)
add_box("MTA_Upper_Platform", (44.0, 3.2, 0.35), (0.0, 2.4, 9.85), mat_plat_deck)
add_box("MTA_Platform_Safety_Edge", (44.0, 0.28, 0.08), (0.0, 0.92, 10.04), mat_safety_yellow)
add_box("MTA_Upper_Canopy_Roof", (36.0, 3.6, 0.25), (0.0, 2.6, 12.65), mat_mta_green)
for px in (-14.0, -4.5, 4.5, 14.0):
    add_box(f"MTA_Upper_Post_{px:.1f}", (0.24, 0.24, 2.7), (px, 3.3, 11.3), mat_mta_green)

# 2. People waiting on the actual elevated platform
platform_riders = [
    (-9.5, 2.1, 10.02, mat_commuter_coat, -1.57),
    (-6.2, 2.5, 10.02, mat_commuter_gold, -1.4),
    (-1.8, 1.9, 10.02, mat_commuter_crimson, -1.65),
    (3.4, 2.3, 10.02, mat_commuter_coat, -1.5),
    (8.1, 2.0, 10.02, mat_commuter_gold, -1.7),
]
for idx, (rx, ry, rz, rmat, ryaw) in enumerate(platform_riders):
    add_person(f"Platform_Rider_{idx:02d}", (rx, ry, rz), rmat, ryaw)

# 3. 3-car elevated J/M/Z stainless-steel train pulling into Myrtle-Broadway
car_centers = [-13.5, -1.5, 10.5]
for c_idx, cx in enumerate(car_centers):
    add_box(f"JMZ_Car_{c_idx}_Body", (11.2, 2.35, 2.55), (cx, -0.75, 11.05), mat_steel)
    add_box(f"JMZ_Car_{c_idx}_Stripe", (11.24, 2.38, 0.28), (cx, -0.75, 10.35), mat_train_blue)
    add_box(f"JMZ_Car_{c_idx}_Roof", (11.0, 2.15, 0.25), (cx, -0.75, 12.42), mat_steel)
    # Glowing passenger windows along street-facing side
    for wx_off in (-4.0, -2.0, 0.0, 2.0, 4.0):
        add_box(f"JMZ_Car_{c_idx}_Win_{wx_off:.1f}", (1.15, 0.08, 0.78), (cx + wx_off, -1.94, 11.28), mat_win_glow)

# Lead car headlights & orange J/M route bullet on front cab
add_box("JMZ_Headlight_L", (0.12, 0.26, 0.26), (-19.12, -1.35, 10.55), mat_headlight)
add_box("JMZ_Headlight_R", (0.12, 0.26, 0.26), (-19.12, -0.15, 10.55), mat_headlight)
add_box("JMZ_Front_Route_Disc", (0.12, 0.45, 0.45), (-19.12, -0.75, 11.85), mat_popeyes_orange)

# 4. Corner Popeyes Louisiana Kitchen on Myrtle & Broadway
px_c, py_c = -4.2, -5.2
add_box("Popeyes_Building", (6.4, 5.2, 4.6), (px_c, py_c, 2.3), mat_popeyes_red)
add_box("Popeyes_Fascia_Band", (6.55, 5.35, 0.95), (px_c, py_c, 3.65), mat_popeyes_orange)
add_box("Popeyes_Storefront_Window", (5.4, 0.14, 2.1), (px_c, py_c - 2.62, 1.35), mat_store_glass)
add_box("Popeyes_Side_Window", (0.14, 4.0, 2.1), (px_c + 3.22, py_c, 1.35), mat_store_glass)

pop_txt = bpy.data.curves.new(type="FONT", name="Popeyes_Sign_Text")
pop_txt.body = "POPEYES"
pop_txt.size = 0.62
pop_txt.extrude = 0.03
pop_obj = bpy.data.objects.new("Popeyes_Sign_Text", pop_txt)
pop_obj.location = (px_c - 2.1, py_c - 2.74, 3.45)
pop_obj.rotation_euler = (math.radians(90), 0.0, 0.0)
pop_obj.data.materials.append(mat_sign_white)
col_landmark.objects.link(pop_obj)

# Reposition BR0ADWAY cast stand-ins onto open sidewalk in front of station & Popeyes
cast_spots = [
    ("BR0ADWAY_Cast_01", (-8.8, -10.4, 0.0), -0.45),
    ("BR0ADWAY_Cast_02", (-6.4, -9.6, 0.0), -0.65),
    ("BR0ADWAY_Cast_03", (-3.8, -9.8, 0.0), -0.85),
]
for cname, cloc, cyaw in cast_spots:
    cobj = bpy.data.objects.get(cname)
    if cobj:
        cobj.location = cloc
        cobj.rotation_euler = (0.0, 0.0, cyaw)

# Frame CAM_TEASER_BR0ADWAY to capture street-level Myrtle Av Station + Popeyes + elevated J/M/Z train above
cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cdata = bpy.data.cameras.new("CAM_TEASER_BR0ADWAY")
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", cdata)
    scene.collection.objects.link(cam)
cam.location = (-16.8, -19.5, 3.1)
direction = mathutils.Vector((-5.2, -3.5, 5.4)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 22.0
scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))

print("[3/3] Rendering 01_myrtle_broadway_0006.png...", flush=True)
out_img.parent.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 800
scene.render.resolution_y = 450
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE: Rendered full Myrtle-Broadway street + elevated train cut ->", out_img, flush=True)
