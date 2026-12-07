import bpy
import bmesh
import math
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_rink = bpy.data.collections.new("Bushwick_Rink_Shell")
col_dj = bpy.data.collections.new("DJ_Booth_RonG")
col_gates = bpy.data.collections.new("Action_Survey_Gates")
for c in (col_rink, col_dj, col_gates):
    scene.collection.children.link(c)

def make_mat(name, color, roughness=0.5, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m

mat_wood = make_mat("Rink_Glossy_Maple", (0.28, 0.15, 0.06), roughness=0.14)
mat_wall = make_mat("Bushwick_Brick_Interior", (0.06, 0.045, 0.05), roughness=0.85)
mat_dasher = make_mat("Dasher_Board_Dark", (0.04, 0.04, 0.06), roughness=0.35)
mat_neon_amber = make_mat("Neon_Sodium_Amber", (1.0, 0.45, 0.08), emission=(1.0, 0.45, 0.08), emission_strength=8.0)
mat_neon_cyan = make_mat("Neon_Gate_Cyan", (0.1, 0.85, 1.0), emission=(0.1, 0.85, 1.0), emission_strength=7.0)
mat_neon_magenta = make_mat("Neon_Rink_Magenta", (0.95, 0.15, 0.55), emission=(0.95, 0.15, 0.55), emission_strength=6.0)
mat_chrome = make_mat("Disco_Chrome", (0.85, 0.88, 0.92), roughness=0.08, metallic=1.0)
mat_dj_gear = make_mat("DJ_Console_Black", (0.03, 0.03, 0.035), roughness=0.3, metallic=0.6)

# 1. Rink Floor & Warehouse Shell
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
floor = bpy.context.active_object
floor.name = "Bushwick_Maple_Floor"
floor.scale = (56.0, 32.0, 1.0)
floor.data.materials.append(mat_wood)
col_rink.objects.link(floor)
scene.collection.objects.unlink(floor)

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 6.0))
shell = bpy.context.active_object
shell.name = "Warehouse_Shell"
shell.scale = (62.0, 38.0, 12.0)
shell.data.materials.append(mat_wall)
col_rink.objects.link(shell)
scene.collection.objects.unlink(shell)

# 2. Oval Dasher Board + Neon Trim
dasher_curve = bpy.data.curves.new("Rink_Dasher_Wall", type="CURVE")
dasher_curve.dimensions = "3D"
dasher_curve.bevel_depth = 0.45
dasher_curve.extrude = 0.55
spline = dasher_curve.splines.new("POLY")
steps = 48
spline.points.add(steps)
for i in range(steps + 1):
    ang = (2.0 * math.pi * i) / steps
    spline.points[i].co = (23.0 * math.cos(ang), 12.5 * math.sin(ang), 0.55, 1.0)
dasher_obj = bpy.data.objects.new("Rink_Dasher_Wall", dasher_curve)
dasher_obj.data.materials.append(mat_dasher)
col_rink.objects.link(dasher_obj)

neon_curve = dasher_curve.copy()
neon_curve.name = "Rink_Dasher_Neon"
neon_curve.bevel_depth = 0.08
neon_curve.extrude = 0.0
neon_obj = bpy.data.objects.new("Rink_Dasher_Neon", neon_curve)
neon_obj.location.z = 0.58
neon_obj.data.materials.append(mat_neon_magenta)
col_rink.objects.link(neon_obj)

# 3. Elevated DJ Booth (North Curve, y = +14.8)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 14.8, 0.9))
booth = bpy.context.active_object
booth.name = "DJ_Booth_Riser"
booth.scale = (7.5, 2.8, 1.8)
booth.data.materials.append(mat_dj_gear)
col_dj.objects.link(booth)
scene.collection.objects.unlink(booth)

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 13.8, 2.25))
table = bpy.context.active_object
table.name = "DJ_Turntable_Console"
table.scale = (4.2, 1.0, 0.9)
table.data.materials.append(mat_dj_gear)
col_dj.objects.link(table)
scene.collection.objects.unlink(table)

for side, sx in [("Left", -4.8), ("Right", 4.8)]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx, 14.5, 2.2))
    spk = bpy.context.active_object
    spk.name = f"Speaker_Stack_{side}"
    spk.scale = (1.5, 1.4, 3.6)
    spk.data.materials.append(mat_dj_gear)
    col_dj.objects.link(spk)
    scene.collection.objects.unlink(spk)

# Ron G Avatar Anchor Empty
dj_mark = bpy.data.objects.new("ANCHOR_DJ_RonG", None)
dj_mark.empty_display_type = "ARROWS"
dj_mark.empty_display_size = 1.4
dj_mark.location = (0.0, 15.0, 1.8)
col_dj.objects.link(dj_mark)

# 4. Mid-Rink Action-Survey Choice Gates (South Straightaway, y = -8.5)
for label, gy, mat_gate in [("Gate_A_Left", -6.2, mat_neon_cyan), ("Gate_B_Right", -10.5, mat_neon_amber)]:
    g_curve = bpy.data.curves.new(label, type="CURVE")
    g_curve.dimensions = "3D"
    g_curve.bevel_depth = 0.12
    gs = g_curve.splines.new("POLY")
    gs.points.add(3)
    gs.points[0].co = (0.0, gy - 1.4, 0.0, 1.0)
    gs.points[1].co = (0.0, gy - 1.4, 3.2, 1.0)
    gs.points[2].co = (0.0, gy + 1.4, 3.2, 1.0)
    gs.points[3].co = (0.0, gy + 1.4, 0.0, 1.0)
    g_obj = bpy.data.objects.new(label, g_curve)
    g_obj.data.materials.append(mat_gate)
    col_gates.objects.link(g_obj)

# 5. Disco Ball + Rink Lighting
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.1, location=(0, 0, 8.2))
disco = bpy.context.active_object
disco.name = "Bushwick_Disco_Ball"
disco.data.materials.append(mat_chrome)
col_rink.objects.link(disco)
scene.collection.objects.unlink(disco)

lights = [
    ("DJ_Spot_Warm", "SPOT", (0.0, 10.5, 7.5), (1.0, 0.52, 0.16), 4500.0, (math.radians(55), 0.0, 0.0)),
    ("Rink_Fill_Magenta", "POINT", (-12.0, -2.0, 6.5), (0.95, 0.2, 0.65), 2200.0, (0.0, 0.0, 0.0)),
    ("Rink_Fill_Cyan", "POINT", (12.0, -2.0, 6.5), (0.15, 0.85, 1.0), 2200.0, (0.0, 0.0, 0.0)),
]
for name, ltype, loc, col, energy, rot in lights:
    ld = bpy.data.lights.new(name, type=ltype)
    ld.color = col
    ld.energy = energy
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = rot
    scene.collection.objects.link(lo)

# 6. Teaser Camera (Low-Angle Skater POV looking across the maple floor toward DJ Booth & Gates)
cam_data = bpy.data.cameras.new("Rink_Teaser_Cam_01")
cam_data.lens = 24.0
cam_obj = bpy.data.objects.new("Rink_Teaser_Cam_01", cam_data)
cam_obj.location = (-16.5, -9.5, 1.55)
cam_obj.rotation_euler = (math.radians(84), 0.0, math.radians(-36))
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

# Fast CPU Cycles settings baked in
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 640
scene.render.resolution_y = 360

out_blend = Path.home() / "redspade_assets/era_90s_nyc/stages/00_bushwick_rink_teaser.blend"
out_blend.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
print("SUCCESS: Built Bushwick Roller Rink Teaser Stage ->", out_blend)
