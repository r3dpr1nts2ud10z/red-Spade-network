import bpy
import bmesh
import math
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_bldg = bpy.data.collections.new("90s_NYC_Buildings")
col_road = bpy.data.collections.new("90s_NYC_Streets")
col_rail = bpy.data.collections.new("90s_NYC_Elevated_JMZ")
for c in (col_bldg, col_road, col_rail):
    scene.collection.children.link(c)

mat_brick = bpy.data.materials.new("NYC_90s_Brick")
mat_brick.use_nodes = True
mat_brick.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.15, 0.085, 0.075, 1.0)
mat_brick.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.84

mat_asphalt = bpy.data.materials.new("NYC_90s_WetAsphalt")
mat_asphalt.use_nodes = True
mat_asphalt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.035, 0.04, 1.0)
mat_asphalt.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.18

mat_steel = bpy.data.materials.new("NYC_90s_ElSteel")
mat_steel.use_nodes = True
mat_steel.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.09, 0.12, 0.10, 1.0)
mat_steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.75

bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -0.05))
ground = bpy.context.active_object
ground.name = "Brooklyn_Ground"
ground.data.materials.append(mat_asphalt)

roads = [
    ("Broadway_Ave", [(-160, -110, 0.02), (160, 110, 0.02)], 7.5),
    ("Myrtle_Ave_West", [(-160, 20, 0.02), (0, 25, 0.02)], 5.5),
    ("Myrtle_Ave_East", [(0, 25, 0.02), (160, 45, 0.02)], 5.5),
    ("Cross_St_01", [(-80, -140, 0.02), (-50, 140, 0.02)], 4.5),
    ("Cross_St_02", [(45, -140, 0.02), (75, 140, 0.02)], 4.5),
]
for name, pts, width in roads:
    curve = bpy.data.curves.new(name, type="CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = width
    spline = curve.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        spline.points[i].co = (p[0], p[1], p[2], 1.0)
    obj = bpy.data.objects.new(name, curve)
    obj.data.materials.append(mat_asphalt)
    col_road.objects.link(obj)

rail_pts = [(-160, -110, 9.5), (0, 0, 9.5), (160, 110, 9.5)]
rail_curve = bpy.data.curves.new("Elevated_JMZ_Viaduct", type="CURVE")
rail_curve.dimensions = "3D"
rail_curve.bevel_depth = 2.2
spline = rail_curve.splines.new("POLY")
spline.points.add(len(rail_pts) - 1)
for i, p in enumerate(rail_pts):
    spline.points[i].co = (p[0], p[1], p[2], 1.0)
rail_obj = bpy.data.objects.new("Elevated_JMZ_Viaduct", rail_curve)
rail_obj.data.materials.append(mat_steel)
col_rail.objects.link(rail_obj)

for idx, t in enumerate([-0.7, -0.35, 0.0, 0.35, 0.7]):
    x = 160.0 * t
    y = 110.0 * t
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.9, 0.9, 9.5), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(x, y, 4.75), verts=bm.verts)
    m = bpy.data.meshes.new(f"El_Column_{idx}")
    bm.to_mesh(m)
    bm.free()
    col_obj = bpy.data.objects.new(f"El_Column_{idx}", m)
    col_obj.data.materials.append(mat_steel)
    col_rail.objects.link(col_obj)

bldg_spots = [
    (-95, -35, 26, 22, 14),
    (-25, -45, 24, 20, 17),
    (35, -35, 28, 22, 11),
    (95, -15, 26, 24, 20),
    (-105, 65, 25, 22, 14),
    (-35, 75, 24, 20, 17),
    (25, 75, 26, 22, 14),
    (95, 70, 28, 24, 17),
]
for idx, (bx, by, sx, sy, h) in enumerate(bldg_spots):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, h), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(bx, by, h / 2.0), verts=bm.verts)
    m = bpy.data.meshes.new(f"NYC_Block_{idx:02d}")
    bm.to_mesh(m)
    bm.free()
    bobj = bpy.data.objects.new(f"NYC_Block_{idx:02d}", m)
    bobj.data.materials.append(mat_brick)
    col_bldg.objects.link(bobj)

for idx, pos in enumerate([(-65, -45, 7.2), (-10, -6, 7.2), (45, 32, 7.2), (-20, 38, 7.2)]):
    ldata = bpy.data.lights.new(name=f"SodiumLamp_{idx}", type="POINT")
    ldata.color = (1.0, 0.48, 0.12)
    ldata.energy = 3200.0
    ldata.shadow_soft_size = 1.1
    lobj = bpy.data.objects.new(name=f"SodiumLamp_{idx}", object_data=ldata)
    lobj.location = pos
    scene.collection.objects.link(lobj)

cam_data = bpy.data.cameras.new("Myrtle_Cam_01")
cam_data.lens = 26.0
cam_obj = bpy.data.objects.new("Myrtle_Cam_01", cam_data)
cam_obj.location = (-52.0, -38.0, 2.2)
cam_obj.rotation_euler = (math.radians(82), 0.0, math.radians(-52))
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

out_blend = Path.home() / "redspade_assets/era_90s_nyc/stages/01_myrtle_broadway_stage.blend"
out_blend.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
print(f"SUCCESS: Built {len(bldg_spots)} blocks + elevated J/M/Z viaduct -> {out_blend}")
