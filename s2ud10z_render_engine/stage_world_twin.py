import json
import math
import os
from pathlib import Path
import bpy
import mathutils
import bmesh

TILES_DIR = Path("/opt/s2ud10z/tiles")
OUT_DIR = Path("/tmp/s2ud10z_blender")


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def latlon_to_xy(lat: float, lon: float, lat0: float, lon0: float):
    meters_per_lat = 111320.0
    meters_per_lon = 111320.0 * max(math.cos(math.radians(lat0)), 0.01)
    x = (lon - lon0) * meters_per_lon
    y = (lat - lat0) * meters_per_lat
    return x, y


def parse_height(tags: dict, fallback: float = 24.0) -> float:
    if not tags:
        return fallback
    for key in ("height",):
        raw = str(tags.get(key, "")).lower().replace("m", "").strip()
        try:
            val = float(raw)
            if 2.0 <= val <= 500.0:
                return val
        except ValueError:
            pass
    for key in ("building:levels",):
        try:
            levels = float(str(tags.get(key, "")).strip())
            if levels > 0:
                return max(6.0, levels * 3.5)
        except ValueError:
            pass
    return fallback


def extrude_polygon_xy(name: str, pts_xy: list, height: float, mat):
    if len(pts_xy) < 3:
        return None
    if pts_xy[0] == pts_xy[-1] and len(pts_xy) > 3:
        pts_xy = pts_xy[:-1]
    if len(pts_xy) < 3:
        return None

    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    base_verts = [bm.verts.new((x, y, 0.0)) for (x, y) in pts_xy]
    try:
        face = bm.faces.new(base_verts)
    except ValueError:
        bm.free()
        return None

    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    top_verts = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top_verts, vec=(0.0, 0.0, height))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def build_street_strip(name: str, pts_xy: list, width: float, mat):
    if len(pts_xy) < 2:
        return None
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    half_w = width * 0.5
    for i in range(len(pts_xy) - 1):
        x1, y1 = pts_xy[i]
        x2, y2 = pts_xy[i + 1]
        dx, dy = x2 - x1, y2 - y1
        seg_len = math.hypot(dx, dy)
        if seg_len < 0.25:
            continue
        nx, ny = -dy / seg_len * half_w, dx / seg_len * half_w
        v1 = bm.verts.new((x1 + nx, y1 + ny, 0.05))
        v2 = bm.verts.new((x2 + nx, y2 + ny, 0.05))
        v3 = bm.verts.new((x2 - nx, y2 - ny, 0.05))
        v4 = bm.verts.new((x1 - nx, y1 - ny, 0.05))
        try:
            bm.faces.new((v1, v2, v3, v4))
        except ValueError:
            pass

    if len(bm.faces) == 0:
        bm.free()
        bpy.data.objects.remove(obj, do_unlink=True)
        return None

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def make_material(name: str, rgba: tuple, roughness: float = 0.5, emission_rgba=None, emission_strength: float = 0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        if emission_rgba and "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emission_rgba
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def main():
    reset_scene()
    TILES_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    job_json_path = os.environ.get("S2UD10Z_JOB_JSON", "")
    chunk_id = "world_19c3b92710"
    osm_path = Path("/opt/s2ud10z/world_cache/world_19c3b92710_osm.json")
    lat0, lon0 = 40.7580, -73.9855

    if job_json_path and Path(job_json_path).exists():
        job = json.loads(Path(job_json_path).read_text(encoding="utf-8"))
        geo = job.get("geospatial", {})
        chunk_id = geo.get("chunk_id", chunk_id)
        if geo.get("osm_json"):
            osm_path = Path(geo["osm_json"])
        center = geo.get("center", {})
        lat0 = float(center.get("lat", lat0))
        lon0 = float(center.get("lon", lon0))

    osm = json.loads(osm_path.read_text(encoding="utf-8"))
    nodes = {}
    ways = []
    for el in osm.get("elements", []):
        if el.get("type") == "node":
            nodes[el["id"]] = (el["lat"], el["lon"])
        elif el.get("type") == "way":
            ways.append(el)

    mat_ground = make_material("R3D_Ground", (0.04, 0.045, 0.06, 1.0), roughness=0.85)
    mat_bldg = make_material("R3D_Building", (0.14, 0.16, 0.22, 1.0), roughness=0.45)
    mat_road = make_material(
        "R3D_Road",
        (0.08, 0.09, 0.12, 1.0),
        roughness=0.35,
        emission_rgba=(1.0, 0.42, 0.08, 1.0),
        emission_strength=0.35,
    )

    # Base ground plane
    bpy.ops.mesh.primitive_plane_add(size=600.0, location=(0.0, 0.0, 0.0))
    ground = bpy.context.active_object
    ground.name = f"{chunk_id}_ground"
    ground.data.materials.append(mat_ground)

    bldg_count = 0
    road_count = 0

    for w in ways:
        tags = w.get("tags", {})
        pts_xy = []
        for nid in w.get("nodes", []):
            if nid in nodes:
                nlat, nlon = nodes[nid]
                pts_xy.append(latlon_to_xy(nlat, nlon, lat0, lon0))
        if len(pts_xy) < 2:
            continue

        if "building" in tags:
            h = parse_height(tags, fallback=22.0 + (bldg_count % 7) * 8.0)
            if extrude_polygon_xy(f"bldg_{w['id']}", pts_xy, h, mat_bldg):
                bldg_count += 1
        elif "highway" in tags:
            if build_street_strip(f"road_{w['id']}", pts_xy, 5.5, mat_road):
                road_count += 1

    print(f"[StageWorldTwin] Extruded {bldg_count} buildings and {road_count} roads for {chunk_id}")

    # Export .glb 3D tile for Cesium / 3D streaming
    glb_path = TILES_DIR / f"{chunk_id}.glb"
    obj_path = TILES_DIR / f"{chunk_id}.obj"
    exported_glb = False
    try:
        if hasattr(bpy.ops, "export_scene") and hasattr(bpy.ops.export_scene, "gltf"):
            bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB")
            print(f"[StageWorldTwin] Exported 3D tile -> {glb_path}")
            exported_glb = True
    except Exception as exc:
        print(f"[StageWorldTwin] GLB export skipped ({exc})")
    if not exported_glb and hasattr(bpy.ops, "export_scene") and hasattr(bpy.ops.export_scene, "obj"):
        bpy.ops.export_scene.obj(filepath=str(obj_path), use_selection=False)
        print(f"[StageWorldTwin] Exported fallback OBJ tile -> {obj_path}")

    # Lighting + Camera for preview render
    bpy.ops.object.light_add(type="SUN", location=(80.0, -80.0, 160.0))
    sun = bpy.context.active_object
    sun.data.energy = 3.0

    bpy.ops.object.camera_add(location=(-130.0, -150.0, 115.0))
    cam = bpy.context.active_object
    direction = cam.location - mathutils.Vector((0.0, 0.0, 20.0))
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    scene = bpy.context.scene
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    if hasattr(scene, "view_layer") and hasattr(scene.view_layer, "cycles"):
        scene.view_layer.cycles.use_denoising = False
    scene.render.resolution_x = int(os.environ.get("S2UD10Z_W", "640"))
    scene.render.resolution_y = int(os.environ.get("S2UD10Z_H", "360"))
    scene.frame_start = 1
    scene.frame_end = 1
    scene.render.filepath = str(OUT_DIR / f"{chunk_id}_")

    bpy.ops.render.render(write_still=True)
    print(f"[StageWorldTwin] Rendered preview -> {OUT_DIR}/{chunk_id}_0001.png")


if __name__ == "__main__":
    main()
