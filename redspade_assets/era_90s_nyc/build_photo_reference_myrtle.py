import bpy, bmesh, math, mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0015.png"

bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

for cname in ("Myrtle_Av_Station_Hero", "Myrtle_Broadway_Landmarks", "Myrtle_Broadway_Verbatim", "Myrtle_Broadway_Hyperreal", "Hyper_Street_Live", "Photo_Myrtle_Stage", "Photo_Ref_Myrtle"):
    old = bpy.data.collections.get(cname)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)

col = bpy.data.collections.new("Photo_Ref_Myrtle")
scene.collection.children.link(col)

def make_weathered_mat(name, c1, c2, met=0.4, r0=0.25, r1=0.75, scale=28.0, bump_s=0.35, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.68
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = c1
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = c2
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = r0
    mr.inputs["To Max"].default_value = r1
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_s
    bp.inputs["Distance"].default_value = 0.03
    bsdf.inputs["Metallic"].default_value = met
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def make_emit_mat(name, rgba, strength=3.0, rough=0.15):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = strength
    return m

m_asp   = make_weathered_mat("Ref_Wet_Asphalt", (0.025, 0.028, 0.034, 1), (0.06, 0.065, 0.075, 1), met=0.15, r0=0.08, r1=0.35, scale=45.0, bump_s=0.22, coat=0.85)
m_swk   = make_weathered_mat("Ref_Concrete", (0.20, 0.21, 0.23, 1), (0.30, 0.31, 0.33, 1), met=0.0, r0=0.55, r1=0.88, scale=22.0, bump_s=0.25)
m_cw    = make_weathered_mat("Ref_Crosswalk", (0.68, 0.70, 0.72, 1), (0.86, 0.88, 0.90, 1), met=0.0, r0=0.45, r1=0.78, scale=30.0, bump_s=0.18)
m_girder= make_weathered_mat("Ref_Seafoam_Rust_Steel", (0.14, 0.24, 0.21, 1), (0.24, 0.11, 0.07, 1), met=0.55, r0=0.42, r1=0.82, scale=18.0, bump_s=0.42)
m_iron  = make_weathered_mat("Ref_Dark_Truss_Iron", (0.07, 0.08, 0.09, 1), (0.16, 0.12, 0.10, 1), met=0.72, r0=0.38, r1=0.76, scale=26.0, bump_s=0.35)
m_r32   = make_weathered_mat("Ref_R32_Fluted_Steel", (0.68, 0.72, 0.76, 1), (0.85, 0.88, 0.92, 1), met=0.95, r0=0.14, r1=0.28, scale=95.0, bump_s=0.14, coat=0.35)
m_brick = make_weathered_mat("Ref_Tenement_Brick", (0.28, 0.11, 0.08, 1), (0.42, 0.16, 0.11, 1), met=0.02, r0=0.55, r1=0.88, scale=36.0, bump_s=0.38)
m_gate  = make_weathered_mat("Ref_Rollgate_Steel", (0.22, 0.24, 0.26, 1), (0.34, 0.36, 0.38, 1), met=0.65, r0=0.35, r1=0.65, scale=60.0, bump_s=0.30)
m_yel_b = make_weathered_mat("Ref_Hazard_Yellow", (0.88, 0.64, 0.04, 1), (0.62, 0.42, 0.03, 1), met=0.25, r0=0.32, r1=0.68, scale=24.0, bump_s=0.26)
m_car_s = make_weathered_mat("Ref_Car_Silver", (0.68, 0.71, 0.75, 1), (0.82, 0.85, 0.88, 1), met=0.65, r0=0.16, r1=0.30, coat=0.9)
m_car_b = make_weathered_mat("Ref_Car_Navy", (0.06, 0.12, 0.26, 1), (0.10, 0.18, 0.36, 1), met=0.60, r0=0.16, r1=0.30, coat=0.9)
m_car_k = make_weathered_mat("Ref_Car_Black", (0.03, 0.035, 0.045, 1), (0.07, 0.08, 0.10, 1), met=0.55, r0=0.14, r1=0.28, coat=0.9)
m_ped   = make_weathered_mat("Ref_Ped_Dark", (0.07, 0.08, 0.11, 1), (0.16, 0.18, 0.22, 1), met=0.0, r0=0.60, r1=0.88)

m_win_t = make_emit_mat("Ref_Train_Window", (1.0, 0.90, 0.68, 1), strength=3.4)
m_win_s = make_emit_mat("Ref_Shop_Window", (1.0, 0.84, 0.56, 1), strength=2.8)
m_sod   = make_emit_mat("Ref_Sodium_Glow", (1.0, 0.64, 0.22, 1), strength=4.2)
m_spr   = make_emit_mat("Ref_Safety_Spring", (0.95, 0.38, 0.04, 1), strength=1.8)
m_hd    = make_emit_mat("Ref_Headlight", (0.92, 0.96, 1.0, 1), strength=9.5)
m_tl    = make_emit_mat("Ref_Taillight", (0.96, 0.06, 0.04, 1), strength=4.5)
m_awn_y = make_emit_mat("Ref_Awning_Yellow", (0.94, 0.72, 0.08, 1), strength=1.1)

for o in bpy.data.objects:
    if o.type == "MESH" and any(k in o.name.lower() for k in ("road", "street", "ground")):
        o.data.materials.clear()
        o.data.materials.append(m_asp)

def box(n, sz, loc, m, rot=(0,0,0), bev=0.015):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(n, me)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(m)
    col.objects.link(ob)
    return ob

def cyl(n, r, h, loc, m, rot=(0,0,0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=r, radius2=r, depth=h)
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(n, me)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(m)
    col.objects.link(ob)
    return ob

def strut(n, p1, p2, thick, m):
    v1, v2 = mathutils.Vector(p1), mathutils.Vector(p2)
    mid = (v1 + v2) * 0.5
    diff = v2 - v1
    rot = diff.to_track_quat("Z", "Y").to_euler()
    return box(n, (thick, thick, diff.length), mid, m, rot, bev=0.005)

def car(n, x, y, z, bm, yaw=0.0):
    box(f"{n}_B", (1.84, 4.1, 0.58), (x, y, z+0.46), bm, (0,0,yaw), 0.05)
    box(f"{n}_C", (1.56, 2.0, 0.52), (x, y-0.1, z+0.98), m_iron, (0,0,yaw), 0.04)
    box(f"{n}_R", (1.54, 1.9, 0.08), (x, y-0.1, z+1.26), bm, (0,0,yaw), 0.02)
    for wx in (-0.88, 0.88):
        for wy in (-1.3, 1.3):
            cyl(f"{n}_W_{wx:.1f}_{wy:.1f}", 0.34, 0.22, (x+wx, y+wy, z+0.34), m_iron, (0, math.radians(90), yaw))
    for hx in (-0.58, 0.58):
        box(f"{n}_HL_{hx:.1f}", (0.28, 0.10, 0.14), (x+hx, y-2.06, z+0.52), m_hd, (0,0,yaw), 0.01)
        box(f"{n}_TL_{hx:.1f}", (0.28, 0.10, 0.14), (x+hx, y+2.06, z+0.54), m_tl, (0,0,yaw), 0.01)

def person(n, x, y, z, yaw=0.0):
    box(f"{n}_L1", (0.14, 0.16, 0.74), (x-0.09, y, z+0.37), m_ped, (0,0,yaw), 0.02)
    box(f"{n}_L2", (0.14, 0.16, 0.74), (x+0.09, y, z+0.37), m_ped, (0,0,yaw), 0.02)
    box(f"{n}_T",  (0.42, 0.24, 0.68), (x, y, z+1.06), m_ped, (0,0,yaw), 0.03)
    cyl(f"{n}_H",  0.13, 0.24, (x, y, z+1.54), m_ped, (0,0,yaw))

# 1. Wet street, sidewalks, crosswalk stripes & manhole covers
box("SW_Corner_L", (14.0, 12.0, 0.16), (-12.5, -10.5, 0.08), m_swk)
box("SW_Far_Row",  (32.0, 4.5, 0.16),  (2.0, 5.5, 0.08), m_swk)
for i in range(9):
    box(f"CW_Bar_{i}", (0.45, 3.6, 0.025), (-5.2 + i * 1.15, -7.2, 0.012), m_cw, bev=0.005)
for mx, my in [(-2.4, -7.1), (0.8, -8.3), (3.6, -6.5)]:
    cyl(f"Manhole_{mx:.1f}", 0.42, 0.03, (mx, my, 0.015), m_iron)

# 2. Yellow-bumpered viaduct steel columns + diagonal gusset bracing
for cx, cy in [(3.8, -6.4), (-6.8, -5.8), (3.8, 2.8), (-6.8, 2.8)]:
    box(f"Col_Boot_{cx:.1f}_{cy:.1f}", (0.95, 0.95, 2.15), (cx, cy, 1.08), m_yel_b, bev=0.04)
    box(f"Col_Shaft_{cx:.1f}_{cy:.1f}", (0.68, 0.68, 7.6), (cx, cy, 4.8), m_iron, bev=0.02)
strut("Col_Brace_1", (3.8, -6.4, 5.4), (5.6, -4.2, 8.2), 0.16, m_iron)
strut("Col_Brace_2", (3.8, -6.4, 5.4), (2.2, -4.2, 8.2), 0.16, m_iron)

# 3. Left tenement brick wall + exterior conduit pipes
box("Left_Tenement", (5.0, 18.0, 13.5), (-11.2, -3.5, 6.75), m_brick, bev=0.03)
for pz in (3.6, 3.95, 4.3):
    strut(f"Conduit_H_{pz:.2f}", (-8.6, -11.5, pz), (-8.6, -4.2, pz + 0.5), 0.11, m_girder)
    strut(f"Conduit_D_{pz:.2f}", (-8.6, -11.5, pz), (-8.6, -12.6, 0.2), 0.11, m_girder)

# 4. Exposed mezzanine wire-mesh landing, warm sodium cage & open stairs
box("Mezz_Landing", (5.2, 4.2, 0.35), (-5.8, -3.6, 5.4), m_iron)
box("Mezz_Glow_Core", (4.2, 3.2, 2.2), (-5.8, -3.6, 6.6), m_sod, bev=0.02)
for gx in (-7.8, -6.8, -5.8, -4.8, -3.8):
    strut(f"Cage_Bar_{gx:.1f}", (gx, -5.2, 5.5), (gx, -5.2, 7.8), 0.06, m_iron)
for s in range(11):
    t = s / 10.0
    box(f"Mezz_Stair_{s}", (1.6, 0.36, 0.12), (-3.2 + t * 3.4, -2.8 + t * 2.2, 2.6 + t * 2.8), m_iron, bev=0.005)
strut("Stair_Stringer", (-3.2, -3.5, 2.6), (0.2, -1.3, 5.4), 0.18, m_iron)

# 5. Far-side storefronts with glowing windows, roll-down gates & yellow awnings
for idx, (sx, sw, has_gate) in enumerate([(-5.2, 3.4, False), (-1.4, 3.4, False), (2.2, 3.2, False), (5.5, 3.2, True), (8.8, 3.0, False)]):
    box(f"Shop_Upper_{idx}", (sw, 4.5, 4.2), (sx, 5.4, 4.2), m_brick, bev=0.02)
    if has_gate:
        box(f"Shop_Gate_{idx}", (sw - 0.2, 0.14, 2.2), (sx, 3.12, 1.25), m_gate, bev=0.01)
        box(f"Shop_Awn_{idx}",  (sw, 0.55, 0.55), (sx, 2.95, 2.55), m_awn_y, bev=0.01)
    else:
        box(f"Shop_Win_{idx}",  (sw - 0.3, 0.12, 2.1), (sx, 3.12, 1.25), m_win_s, bev=0.01)

# 6. Weathered seafoam/rust plate girder + R32 stainless cars with orange safety springs
box("Plate_Girder_Front", (34.0, 0.65, 2.35), (-1.0, -3.2, 7.9), m_girder, bev=0.02)
for rx in range(-15, 15, 3):
    box(f"Girder_Rib_{rx}", (0.14, 0.78, 2.32), (rx, -3.2, 7.9), m_girder, bev=0.005)

for c_idx, cx in enumerate([-8.2, 4.4]):
    box(f"R32_Body_{c_idx}", (11.8, 2.6, 2.75), (cx, -1.8, 10.45), m_r32, bev=0.05)
    for rib_z in (9.4, 9.7, 10.0, 11.4, 11.65):
        box(f"R32_Flute_{c_idx}_{rib_z:.2f}", (11.75, 2.66, 0.06), (cx, -1.8, rib_z), m_r32, bev=0.005)
    for wx in (-4.4, -2.2, 0.0, 2.2, 4.4):
        box(f"R32_Win_{c_idx}_{wx:.1f}", (1.35, 0.08, 0.92), (cx + wx, -3.11, 10.65), m_win_t, bev=0.01)
# Signature orange inter-car safety springs between the two R32 cars
for sy_off in (-2.7, -0.9):
    cyl(f"R32_Spring_{sy_off:.1f}", 0.10, 2.35, (-1.9, sy_off, 10.35), m_spr)

# 7. Open-lattice steel truss of the discontinued upper Myrtle Ave El
for tx in (-4.0, 4.0):
    box(f"Upper_Chord_Bot_{tx:.1f}", (0.38, 32.0, 0.42), (tx, 0.0, 13.0), m_iron)
    box(f"Upper_Chord_Top_{tx:.1f}", (0.38, 32.0, 0.42), (tx, 0.0, 15.6), m_iron)
    for ty in range(-12, 13, 4):
        strut(f"Truss_V_{tx:.1f}_{ty}", (tx, ty, 13.0), (tx, ty, 15.6), 0.18, m_iron)
        strut(f"Truss_D1_{tx:.1f}_{ty}", (tx, ty, 13.0), (tx, ty + 4, 15.6), 0.14, m_iron)
        strut(f"Truss_D2_{tx:.1f}_{ty}", (tx, ty + 4, 13.0), (tx, ty, 15.6), 0.14, m_iron)
for ty in range(-12, 13, 4):
    strut(f"Cross_Beam_{ty}", (-4.0, ty, 13.0), (4.0, ty, 13.0), 0.24, m_iron)

# 8. Street traffic with headlights + crosswalk pedestrians
car("SUV_Silver", -6.2, -3.4, 0.0, m_car_s, yaw=math.radians(82))
car("Sedan_Navy", -2.2, -4.6, 0.0, m_car_b, yaw=math.radians(-92))
car("SUV_Gold",    1.6, -3.2, 0.0, m_car_s, yaw=math.radians(86))
car("SUV_Right",   6.6, -9.2, 0.0, m_car_k, yaw=math.radians(24))

person("Ped_Corner_1", -7.8, -8.4, 0.16, 0.4)
person("Ped_Corner_2", -7.3, -8.8, 0.16, 0.2)
person("Ped_Cross_1",  -5.4, -6.8, 0.0,  1.2)
person("Ped_Cross_2",  -3.6, -7.2, 0.0,  1.3)
person("Ped_Mid_1",     1.2, -6.2, 0.0, -1.4)

# 9. Camera matched to the diagonal elevated-corner perspective of the reference photo
cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", bpy.data.cameras.new("CAM_TEASER_BR0ADWAY"))
    scene.collection.objects.link(cam)
cam.location = (-8.8, -15.2, 4.9)
cam.rotation_euler = (mathutils.Vector((0.2, 0.5, 6.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 18.0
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
