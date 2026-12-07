import bpy
import json
import math
from pathlib import Path

blend_path = Path.home() / "redspade_assets/era_90s_nyc/stages/00_bushwick_rink_teaser.blend"
bpy.ops.wm.open_mainfile(filepath=str(blend_path))
scene = bpy.context.scene

# Lap-to-token economy parameters (action-oriented alternative to static surveys)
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

# Visual HUD / Lap Marker beacon over the DJ finish line (y = 12.2, z = 3.6)
col_hud = bpy.data.collections.get("Rink_Token_HUD") or bpy.data.collections.new("Rink_Token_HUD")
if col_hud.name not in scene.collection.children:
    scene.collection.children.link(col_hud)

for obj in list(col_hud.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

mat_hud = bpy.data.materials.get("HUD_Token_Emerald") or bpy.data.materials.new("HUD_Token_Emerald")
mat_hud.use_nodes = True
bsdf = mat_hud.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.08, 0.95, 0.45, 1.0)
bsdf.inputs["Emission Color"].default_value = (0.08, 0.95, 0.45, 1.0)
bsdf.inputs["Emission Strength"].default_value = 6.5

# Compact lap-counter bar segments above the DJ booth
for i in range(min(laps_completed, 6)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.5 + i * 1.0, 14.2, 4.4))
    seg = bpy.context.active_object
    seg.name = f"Lap_Pip_{i+1:02d}"
    seg.scale = (0.72, 0.14, 0.24)
    seg.data.materials.append(mat_hud)
    col_hud.objects.link(seg)
    scene.collection.objects.unlink(seg)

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
print("SUCCESS: Lap-to-token state & HUD saved ->", token_balance, "tokens")
