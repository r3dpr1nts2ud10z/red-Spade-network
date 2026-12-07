import bpy
import bmesh
import math
import mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0010.png"

print("[1/4] Opening 01_myrtle_broadway_stage.blend...", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

# Clean previous generated landmark collections so we build cleanly from verbatim specs
for cname in ("Myrtle_Av_Station_Hero", "Myrtle_Broadway_Landmarks", "Myrtle_Broadway_Verbatim"):
    old_col = bpy.data.collections.get(cname)
    if old_col:
        for o in list(old_col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old_col)

col = bpy.data.collections.new("Myrtle_Broadway_Verbatim")
scene.collection.children.link(col)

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

# Authentic Myrtle-Broadway Material Palette
mat_steel_r42 = make_mat("R42_Stainless_Steel", (0.72, 0.75, 0.79, 1.0), roughness=0.22, metallic=0.88)
mat_steel_dark = make_mat("Viaduct_Riveted_Steel", (0.14, 0.17, 0.16, 1.0), roughness=0.58, metallic=0.45)
mat_el_seafoam = make_mat("Abandoned_El_Seafoam", (0.28, 0.42, 0.36, 1.0), roughness=0.65, metallic=0.25)
mat_el_yellow_girder = make_mat("Viaduct_Arch_Yellow", (0.78, 0.58, 0.10, 1.0), roughness=0.55, metallic=0.3)
mat_mezz_terracotta = make_mat("Mezzanine_Terracotta", (0.56, 0.22, 0.20, 1.0), roughness=0.52)
mat_tower_brick = make_mat("Interlocking_Tower_Brick", (0.48, 0.24, 0.18, 1.0), roughness=0.68)
mat_mta_green = make_mat("MTA_Forest_Green", (0.05, 0.24, 0.20, 1.0), roughness=0.42, metallic=0.2)
mat_globe_green = make_mat("MTA_Entrance_Globe", (0.04, 0.55, 0.24, 1.0), roughness=0.25, emission=(0.04, 0.55, 0.24, 1.0), emission_strength=0.6)
mat_j_brown = make_mat("MTA_J_Route_Brown", (0.62, 0.32, 0.12, 1.0), roughness=0.3, emission=(0.62, 0.32, 0.12, 1.0), emission_strength=0.9)
mat_jmz_orange = make_mat("MTA_JMZ_Orange", (0.95, 0.35, 0.05, 1.0), roughness=0.3, emission=(0.95, 0.35, 0.05, 1.0), emission_strength=0.7)
mat_headlight = make_mat("R42_Headlight_Glow", (1.0, 0.95, 0.80, 1.0), roughness=0.1, emission=(1.0, 0.95, 0.80, 1.0), emission_strength=6.5)
mat_win_warm = make_mat("Warm_Interior_Window", (1.0, 0.85, 0.55, 1.0), roughness=0.15, emission=(1.0, 0.84, 0.52, 1.0), emission_strength=2.2)
mat_popeyes_orange = make_mat("Popeyes_Orange", (0.95, 0.36, 0.04, 1.0), roughness=0.35, emission=(0.95, 0.36, 0.04, 1.0), emission_strength=1.1)
mat_checkers_red = make_mat("Checkers_Red", (0.76, 0.06, 0.08, 1.0), roughness=0.35, emission=(0.76, 0.06, 0.08, 1.0), emission_strength=0.8)
mat_dunkin_pink = make_mat("Dunkin_Orange_Pink", (0.92, 0.28, 0.14, 1.0), roughness=0.38, emission=(0.92, 0.28, 0.14, 1.0), emission_strength=0.7)
mat_deli_red = make_mat("BigBoyz_Deli_Red", (0.68, 0.10, 0.10, 1.0), roughness=0.4, emission=(0.68, 0.10, 0.10, 1.0), emission_strength=0.6)
mat_safety_yellow = make_mat("Platform_Tactile_Yellow", (0.94, 0.74, 0.08, 1.0), roughness=0.45)
mat_sign_black = make_mat("Sign_Black", (0.02, 0.02, 0.025, 1.0), roughness=0.35)
mat_sign_white = make_mat("Sign_White", (0.96, 0.97, 0.99, 1.0), roughness=0.25, emission=(1, 1, 1, 1), emission_strength=1.2)
mat_asphalt = make_mat("Myrtle_Wet_Asphalt", (0.045, 0.05, 0.06, 1.0), roughness=0.18)

for obj in bpy.data.objects:
    if obj.type == "MESH" and any(k in obj.name.lower() for k in ("road", "street", "ground")):
        obj.data.materials.clear()
        obj.data.materials.append(mat_asphalt)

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
    col.objects.link(obj)
    return obj

def add_sphere(name, radius, loc, mat):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=radius)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

def add_label(name, text, size, loc, rot, mat):
    fdata = bpy.data.curves.new(type="FONT", name=name)
    fdata.body = text
    fdata.size = size
    fdata.extrude = 0.02
    fobj = bpy.data.objects.new(name, fdata)
    fobj.location = loc
    fobj.rotation_euler = rot
    fobj.data.materials.append(mat)
    col.objects.link(fobj)
    return fobj

print("[2/4] Building street-level storefronts, Myrtle Av Station + green globe, & elevated mezzanine...", flush=True)
# 1. SOUTH-EAST CORNER (Popeyes + Checkers + Dunkin' Donuts row from image_15d247.jpg)
add_box("Popeyes_Corner_Body", (5.6, 4.8, 4.4), (-3.8, -5.2, 2.2), mat_popeyes_orange)
add_box("Popeyes_Win_Front", (4.6, 0.14, 1.9), (-3.8, -7.62, 1.3), mat_win_warm)
add_label("Popeyes_Label", "POPEYES", 0.54, (-5.6, -7.72, 3.45), (math.radians(90), 0, 0), mat_sign_white)

add_box("Checkers_Mid_Body", (4.4, 4.8, 4.4), (-8.8, -5.2, 2.2), mat_checkers_red)
add_box("Checkers_Win_Front", (3.6, 0.14, 1.9), (-8.8, -7.62, 1.3), mat_win_warm)
add_label("Checkers_Label", "Checkers", 0.48, (-10.2, -7.72, 3.45), (math.radians(90), 0, 0), mat_sign_white)

add_box("Dunkin_West_Body", (4.4, 4.8, 4.4), (-13.2, -5.2, 2.2), mat_dunkin_pink)
add_box("Dunkin_Win_Front", (3.6, 0.14, 1.9), (-13.2, -7.62, 1.3), mat_win_warm)
add_label("Dunkin_Label", "DUNKIN'", 0.46, (-14.6, -7.72, 3.45), (math.radians(90), 0, 0), mat_sign_white)

# 2. ACROSS THE STREET: Myrtle Av (J Z M) Entrance Canopy, Green Globe & Big Boyz Deli (image_15dd0b.jpg)
sx, sy = 3.2, 4.5
for i in range(9):
    add_box(f"North_Stair_{i}", (2.4, 0.42, 0.26), (sx, sy - 3.2 + i * 0.36, 0.13 + i * 0.26), mat_steel_dark)
add_box("North_Canopy_Roof", (3.4, 3.0, 0.34), (sx, sy + 0.6, 4.25), mat_mta_green)
add_box("North_Sign_Board", (2.6, 0.14, 0.80), (sx, sy - 0.85, 3.55), mat_sign_black)
add_label("North_Sign_Text", "Myrtle Av\nStation", 0.25, (sx - 1.15, sy - 0.95, 3.60), (math.radians(90), 0, 0), mat_sign_white)
add_sphere("MTA_Green_Entrance_Globe", 0.26, (sx + 1.45, sy - 0.90, 3.55), mat_globe_green)

# Big Boyz Deli / Juice Bar right beside the station stairs
add_box("BigBoyz_Deli_Body", (4.6, 4.4, 4.2), (7.6, 5.2, 2.1), mat_deli_red)
add_box("BigBoyz_Deli_Win", (3.6, 0.14, 2.1), (7.6, 2.98, 1.35), mat_win_warm)
add_label("BigBoyz_Label", "BIG BOYZ DELI", 0.34, (6.0, 2.88, 3.45), (math.radians(90), 0, 0), mat_sign_white)

# 3. RED / TERRACOTTA ELEVATED MEZZANINE BRIDGE OVER THE INTERSECTION (image_15e4f1.jpg / image_15e835.jpg)
add_box("Mezzanine_Bridge_Body", (12.5, 4.2, 2.85), (-1.5, 1.8, 6.85), mat_mezz_terracotta)
for mx in (-5.8, -3.6, -1.4, 0.8, 3.0):
    add_box(f"Mezz_Win_{mx:.1f}", (1.1, 0.12, 1.35), (mx, -0.32, 6.95), mat_win_warm)
    add_box(f"Mezz_Win_N_{mx:.1f}", (1.1, 0.12, 1.35), (mx, 3.92, 6.95), mat_win_warm)

# Weathered yellow-painted elevated support columns
for cx, cy in [(-7.5, -2.2), (1.8, -2.2), (-7.5, 3.5), (1.8, 3.5)]:
    add_box(f"Yellow_Steel_Col_{cx}_{cy}", (0.75, 0.75, 8.6), (cx, cy, 4.3), mat_el_yellow_girder)

print("[3/4] Building active J/M/Z platforms, R42 stainless J train, & abandoned overhead Myrtle El...", flush=True)
# 4. ACTIVE ELEVATED TRACKS, YELLOW TACTILE PLATFORMS & R42 STAINLESS J TRAIN (image_15e12b.jpg / image_163b46.jpg)
add_box("Active_Track_Deck", (54.0, 7.6, 0.55), (0.0, 0.0, 8.75), mat_steel_dark)
add_box("Active_Platform_S", (46.0, 2.4, 0.35), (0.0, -2.8, 9.2), mat_steel_dark)
add_box("Active_Tactile_S", (46.0, 0.32, 0.08), (0.0, -1.68, 9.4), mat_safety_yellow)
add_box("Active_Platform_N", (46.0, 2.4, 0.35), (0.0, 2.8, 9.2), mat_steel_dark)
add_box("Active_Tactile_N", (46.0, 0.32, 0.08), (0.0, 1.68, 9.4), mat_safety_yellow)

# 3-car R42-style fluted stainless J train with dual headlights, storm door & brown J circle
for c_idx, cx in enumerate([-13.0, -1.2, 10.6]):
    add_box(f"R42_Car_{c_idx}_Body", (11.2, 2.45, 2.65), (cx, -0.35, 10.45), mat_steel_r42)
    add_box(f"R42_Car_{c_idx}_Roof", (11.0, 2.25, 0.28), (cx, -0.35, 11.88), mat_steel_r42)
    for wx in (-4.0, -2.0, 0.0, 2.0, 4.0):
        add_box(f"R42_Car_{c_idx}_SideWin_{wx:.1f}", (1.1, 0.08, 0.85), (cx + wx, -1.59, 10.65), mat_win_warm)

# Lead R42 cab face details (dual headlights, storm door, brown J route disc)
cab_x = -18.64
add_box("R42_Cab_StormDoor", (0.12, 0.72, 2.15), (cab_x, -0.35, 10.35), mat_steel_dark)
add_box("R42_Cab_StormWin", (0.14, 0.50, 0.78), (cab_x - 0.01, -0.35, 10.95), mat_win_warm)
add_box("R42_Cab_LeftWin", (0.14, 0.65, 0.85), (cab_x - 0.01, -1.08, 10.95), mat_win_warm)
add_box("R42_Cab_RightWin", (0.14, 0.65, 0.85), (cab_x - 0.01, 0.38, 10.95), mat_win_warm)
add_box("R42_J_Route_Disc", (0.15, 0.46, 0.46), (cab_x - 0.02, 0.38, 10.95), mat_j_brown)
add_label("R42_J_Letter", "J", 0.32, (cab_x - 0.11, 0.28, 10.82), (math.radians(90), 0, math.radians(-90)), mat_sign_white)
for hy in (-1.18, -0.92, 0.22, 0.48):
    add_box(f"R42_Headlight_{hy:.2f}", (0.15, 0.18, 0.18), (cab_x - 0.02, hy, 9.75), mat_headlight)

# 5. ABANDONED OVERHEAD DISCONTINUED MYRTLE AVE EL + INTERLOCKING TOWER (image_15e8ae.jpg / image_163f84.png)
add_box("Abandoned_El_Girder_W", (3.2, 34.0, 2.2), (2.2, 0.0, 14.4), mat_el_seafoam)
add_box("Abandoned_El_Girder_E", (3.2, 34.0, 2.2), (5.8, 0.0, 14.4), mat_el_seafoam)
add_box("Abandoned_El_Deck", (6.8, 34.0, 0.45), (4.0, 0.0, 13.3), mat_steel_dark)
# Graffiti tags along the abandoned seafoam plate girder
for gy, gcol in [(-6.5, mat_sign_white), (-2.0, mat_jmz_orange), (3.5, mat_sign_white), (8.0, mat_globe_green)]:
    add_box(f"Abandoned_El_Graff_{gy:.1f}", (0.12, 2.8, 1.1), (0.56, gy, 14.4), gcol)

# Weathered brick/wood signal & interlocking tower perched above the tracks
add_box("Interlocking_Tower_Body", (4.6, 5.4, 3.4), (4.2, -5.2, 16.4), mat_tower_brick)
add_box("Interlocking_Tower_Roof", (5.4, 6.2, 0.45), (4.2, -5.2, 18.25), mat_steel_dark)
for twy in (-6.8, -5.2, -3.6):
    add_box(f"Tower_Win_{twy:.1f}", (0.14, 0.95, 1.25), (1.88, twy, 16.7), mat_win_warm)

# Lighting across street intersection, mezzanine & upper abandoned El
for lname, lloc, lenergy, lsize, lcol in [
    ("Intersection_Street_Key", (-6.0, -10.5, 5.5), 2600.0, 8.0, (1.0, 0.82, 0.62)),
    ("North_Station_Key", (3.5, -1.5, 5.5), 2200.0, 7.0, (0.85, 0.95, 1.0)),
    ("Upper_Train_Tower_Key", (-9.0, -11.0, 16.5), 3400.0, 12.0, (0.95, 0.96, 1.0)),
]:
    old = bpy.data.objects.get(lname)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    ldata = bpy.data.lights.new(lname, type="AREA")
    ldata.energy = lenergy
    ldata.size = lsize
    ldata.color = lcol
    lobj = bpy.data.objects.new(lname, ldata)
    lobj.location = lloc
    scene.collection.objects.link(lobj)

# Frame CAM_TEASER_BR0ADWAY cleanly from the open avenue crosswalk capturing street + mezzanine + R42 J train + abandoned El tower
cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cdata = bpy.data.cameras.new("CAM_TEASER_BR0ADWAY")
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", cdata)
    scene.collection.objects.link(cam)
cam.location = (-10.5, -13.2, 3.2)
direction = mathutils.Vector((-1.5, -1.0, 8.2)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 16.0
scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))

print("[4/4] Rendering 01_myrtle_broadway_0010.png...", flush=True)
out_img.parent.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 10
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE: Verbatim Myrtle-Broadway multi-level cut ->", out_img, flush=True)
