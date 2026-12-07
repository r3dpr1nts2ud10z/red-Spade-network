import bpy, bmesh, math, mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0013.png"

bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

old = bpy.data.collections.get("Hyper_Street_Live")
if old:
    for o in list(old.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(old)

col = bpy.data.collections.new("Hyper_Street_Live")
scene.collection.children.link(col)

def mat(name, rgba, met=0.0, rough=0.45, em=(0,0,0,1), em_s=0.0):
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

m_asp = mat("Wet_Asphalt_HR", (0.03, 0.035, 0.045, 1), met=0.1, rough=0.22)
m_swk = mat("Sidewalk_HR", (0.25, 0.26, 0.28, 1), rough=0.72)
m_cw  = mat("Crosswalk_HR", (0.85, 0.87, 0.90, 1), rough=0.55)
m_brk = mat("Brick_HR", (0.42, 0.14, 0.10, 1), rough=0.75)
m_gl  = mat("Glass_Warm_HR", (0.96, 0.80, 0.48, 1), rough=0.08, em=(1,0.82,0.45,1), em_s=1.8)
m_r32 = mat("R32_Steel_HR", (0.78, 0.81, 0.85, 1), met=0.92, rough=0.20)
m_lst = mat("L_Steel_HR", (0.64, 0.68, 0.74, 1), met=0.88, rough=0.26)
m_hd  = mat("Headlight_HR", (1,0.95,0.78,1), em=(1,0.95,0.78,1), em_s=7.0)
m_tl  = mat("Taillight_HR", (0.95,0.06,0.05,1), em=(0.95,0.06,0.05,1), em_s=3.0)
m_sb  = mat("Sign_Blk_HR", (0.02,0.02,0.025,1), rough=0.35)
m_sw  = mat("Sign_Wht_HR", (0.98,0.99,1,1), em=(1,1,1,1), em_s=1.3)
m_pc  = mat("Ped_Coat_HR", (0.12,0.14,0.18,1), rough=0.65)
m_pg  = mat("Ped_Gold_HR", (0.88,0.58,0.10,1), rough=0.65)
m_ps  = mat("Ped_Skin_HR", (0.58,0.40,0.28,1), rough=0.45)

for o in bpy.data.objects:
    if o.type == "MESH" and any(k in o.name.lower() for k in ("road", "street", "ground")):
        o.data.materials.clear()
        o.data.materials.append(m_asp)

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

def lbl(n, txt, sz, loc, rot, m):
    fd = bpy.data.curves.new(type="FONT", name=n)
    fd.body = txt
    fd.size = sz
    fd.extrude = 0.02
    ob = bpy.data.objects.new(n, fd)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(m)
    col.objects.link(ob)

def person(n, x, y, z, cm, am, yaw=0.0):
    box(f"{n}_L", (0.34,0.24,0.72), (x,y,z+0.36), m_pc, (0,0,yaw))
    box(f"{n}_T", (0.44,0.28,0.68), (x,y,z+1.06), cm, (0,0,yaw))
    box(f"{n}_S", (0.46,0.30,0.14), (x,y,z+1.24), am, (0,0,yaw))
    box(f"{n}_H", (0.30,0.28,0.32), (x,y,z+1.56), m_ps, (0,0,yaw))

def car(n, x, y, z, bm, yaw=0.0):
    box(f"{n}_C", (1.85,3.9,0.62), (x,y,z+0.42), bm, (0,0,yaw))
    box(f"{n}_W", (1.62,2.05,0.56), (x,y-0.15,z+0.98), m_sb, (0,0,yaw))
    for hx in (-0.56, 0.56):
        box(f"{n}_HL_{hx:.2f}", (0.28,0.12,0.16), (x+hx,y-1.96,z+0.52), m_hd, (0,0,yaw))
        box(f"{n}_TL_{hx:.2f}", (0.28,0.12,0.14), (x+hx,y+1.96,z+0.54), m_tl, (0,0,yaw))

# Sidewalks, crosswalks & bus sign
box("SW_S", (26.0, 3.6, 0.16), (-6.5, -8.8, 0.08), m_swk)
for sy in (-7.4, -6.7, -6.0, -5.3, -4.6):
    box(f"CW_{sy:.1f}", (3.4, 0.34, 0.03), (-1.2, sy, 0.015), m_cw)
box("Bus_Pole", (0.10, 0.10, 2.85), (-1.6, -7.4, 1.425), m_sb)
box("Bus_Sign", (0.08, 0.56, 0.72), (-1.6, -7.4, 2.65), m_sb)
lbl("Bus_Txt", "B46\nBUS", 0.16, (-1.66, -7.18, 2.75), (math.radians(90), 0, math.radians(-90)), m_sw)

# Cars under Broadway
car("Car1", -3.8, -11.2, 0.0, m_sw, 0.05)
car("Car2",  0.8,  -9.6, 0.0, m_sb, math.pi)
car("Car3",  2.6,  -6.8, 0.0, mat("Car_Blue_HR", (0.10,0.30,0.65,1), rough=0.25), 0.12)

# Window shoppers & commuters
person("Shop1", -4.4, -7.95, 0.16, m_pg, m_pc, 0.1)
person("Shop2", -2.6, -8.05, 0.16, m_pc, m_pg, -0.2)
person("Shop3", -8.6, -7.95, 0.16, m_pg, m_pc, 0.0)
person("Plat1", -8.5, -3.20, 9.38, m_pc, m_pg, 1.57)
person("Plat2",  4.5,  3.20, 9.38, m_pg, m_pc, -1.55)

# Brick uppers & glass windows on storefront row
box("Brk_Pop", (-3.8, -5.2, 5.5), (5.6, 4.8, 2.2), m_brk)
box("Gl_Pop",  (-3.8, -7.64, 1.35), (4.5, 0.12, 1.85), m_gl)
box("Brk_Chk", (-8.8, -5.2, 5.5), (4.4, 4.8, 2.2), m_brk)
box("Gl_Chk",  (-8.8, -7.64, 1.35), (3.5, 0.12, 1.85), m_gl)

# R32 J train (with slant cab + rollsign) & rush-hour L train
for i, cx in enumerate([-12.5, -0.8, 10.9]):
    box(f"R32_C_{i}", (11.2, 2.42, 2.65), (cx, -0.75, 10.45), m_r32)
    for wx in (-4.0, -2.0, 0.0, 2.0, 4.0):
        box(f"R32_W_{i}_{wx:.1f}", (1.12, 0.08, 0.85), (cx+wx, -1.97, 10.65), m_gl)
box("R32_Slant_Nose", (0.65, 2.42, 2.65), (-18.25, -0.75, 10.45), m_r32, (0, math.radians(6), 0))
lbl("R32_J_Sign", "J", 0.34, (-18.45, -0.85, 10.80), (math.radians(90), 0, math.radians(-90)), m_sw)
for hy in (-1.25, -0.96, -0.54, -0.25):
    box(f"R32_HL_{hy:.2f}", (0.14, 0.22, 0.20), (-18.40, hy, 9.75), m_hd)

for i, lx in enumerate([2.5, 14.2]):
    box(f"L_C_{i}", (11.2, 2.42, 2.65), (lx, 0.85, 10.45), m_lst)
    for wx in (-4.0, -2.0, 0.0, 2.0, 4.0):
        box(f"L_W_{i}_{wx:.1f}", (1.12, 0.08, 0.85), (lx+wx, 2.07, 10.65), m_gl)
lbl("L_Sign", "L", 0.34, (-3.35, 0.75, 10.80), (math.radians(90), 0, math.radians(-90)), m_sw)
for hy in (0.45, 1.25):
    box(f"L_HL_{hy:.2f}", (0.14, 0.22, 0.20), (-3.35, hy, 9.75), m_hd)

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE:", out_img, flush=True)
