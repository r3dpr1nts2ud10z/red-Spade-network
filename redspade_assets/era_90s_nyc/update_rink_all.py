import bpy
import bmesh
import json
from pathlib import Path

print("[1/4] Opening 00_bushwick_rink_teaser.blend...", flush=True)
blend_path = Path.home() / "redspade_assets/era_90s_nyc/stages/00_bushwick_rink_teaser.blend"
bpy.ops.wm.open_mainfile(filepath=str(blend_path))
scene = bpy.context.scene

# Lap-to-token economy parameters
laps_completed = 3
base_tokens_per_lap = 10
survey_gate_bonus = 5
gates_hit = 2
token_balance = (laps_completed * base_tokens_per_lap) + (gates_hit * survey_gate_bonus)
payout_usd_est = round(token_balance * 0.05, 2)

scene["lap_count"] = laps_completed
scene["tokens_per_lap"] = base_tokens_per_lap
scene["gates_hit"] = gates_hit
scene["survey_gate_bonus"] = survey_gate_bonus
scene["token_balance"] = token_balance
scene["payout_usd_est"] = payout_usd_est
scene["audio_dj_resident"] = "RON_G"

print("[2/4] Building DJ booth turntables & Ron G stand-in...", flush=True)
col_dj = bpy.data.collections.get("DJ_Booth_RonG")
col_skaters = bpy.data.collections.get("Graff_R0QQ_Skaters")

mat_vinyl = bpy.data.materials.get("Vinyl_Platter_Mat") or bpy.data.materials.new("Vinyl_Platter_Mat")
mat_vinyl.use_nodes = True
mat_vinyl.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1.0)
mat_vinyl.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25

mat_dj = bpy.data.materials.get("RonG_DJ_Silhouette") or bpy.data.materials.new("RonG_DJ_Silhouette")
mat_dj.use_nodes = True
mat_dj.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.12, 0.14, 1.0)
mat_dj.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5

for side, px in [("A", -1.1), ("B", 1.1)]:
    pname = f"Turntable_Platter_{side}"
    if pname not in bpy.data.objects:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.45, depth=0.06, location=(px, 13.8, 2.75))
        platter = bpy.context.active_object
        platter.name = pname
        platter.data.materials.append(mat_vinyl)
        col_dj.objects.link(platter)
        scene.collection.objects.unlink(platter)

if "RonG_DJ_Avatar" not in bpy.data.objects:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.56, 0.32, 0.85), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0.0, 0.0, 0.425), verts=bm.verts)
    ret_h = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.22)
    for v in ret_h["verts"]:
        v.co.z += 1.08
    m = bpy.data.meshes.new("RonG_DJ_Avatar")
    bm.to_mesh(m)
    bm.free()
    dj_obj = bpy.data.objects.new("RonG_DJ_Avatar", m)
    dj_obj.location = (0.0, 15.0, 1.8)
    dj_obj.data.materials.append(mat_dj)
    col_dj.objects.link(dj_obj)

print("[3/4] Adding skates to Graff R0QQ skaters...", flush=True)
if col_skaters:
    for sk in list(col_skaters.objects):
        if sk.name.startswith("GraffR0QQ_Skater_") and not sk.name.endswith("_Skate"):
            for side_tag, sx_off in [("L", -0.14), ("R", 0.14)]:
                sname = f"{sk.name}_Skate_{side_tag}"
                if sname not in bpy.data.objects:
                    bm = bmesh.new()
                    bmesh.ops.create_cube(bm, size=1.0)
                    bmesh.ops.scale(bm, vec=(0.14, 0.28, 0.14), verts=bm.verts)
                    bmesh.ops.translate(bm, vec=(sx_off, 0.0, 0.07), verts=bm.verts)
                    sm = bpy.data.meshes.new(sname)
                    bm.to_mesh(sm)
                    bm.free()
                    s_obj = bpy.data.objects.new(sname, sm)
                    s_obj.parent = sk
                    s_obj.data.materials.append(mat_vinyl)
                    col_skaters.objects.link(s_obj)

print("[4/4] Saving blend & lap telemetry...", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

telem_dir = Path.home() / "redspade_assets/era_90s_nyc/telemetry"
telem_dir.mkdir(parents=True, exist_ok=True)
state = {
    "studio": "R3DPR1NT S2UD10Z",
    "mode": "GRAFF_R0QQ",
    "teaser_for": "BR0ADWAY",
    "resident_dj": "Ron G",
    "lap_count": laps_completed,
    "tokens_per_lap": base_tokens_per_lap,
    "gates_hit": gates_hit,
    "survey_gate_bonus": survey_gate_bonus,
    "token_balance": token_balance,
    "payout_usd_est": payout_usd_est,
}
(telem_dir / "rink_lap_state.json").write_text(json.dumps(state, indent=2))
print("DONE: Lap tokens =", token_balance, "| Saved ->", blend_path, flush=True)
