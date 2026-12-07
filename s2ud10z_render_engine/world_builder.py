import hashlib
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CACHE_DIR = Path("/opt/s2ud10z/world_cache")
JOBS_DIR = Path.home() / "s2ud10z_render_engine/jobs/world"

OVERPASS_MIRRORS = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]


def latlon_to_bbox(lat: float, lon: float, radius_m: float = 200.0):
    d_lat = radius_m / 111320.0
    d_lon = radius_m / (111320.0 * max(math.cos(math.radians(lat)), 0.01))
    return (lat - d_lat, lon - d_lon, lat + d_lat, lon + d_lon)


def chunk_id_for(lat: float, lon: float, radius_m: float, style: str) -> str:
    key = f"{round(lat, 4)}_{round(lon, 4)}_{int(radius_m)}_{style}"
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    return f"world_{digest}"


def build_fallback_grid(bbox: tuple, lat: float, lon: float, radius_m: float) -> dict:
    south, west, north, east = bbox
    elements = []
    node_id = 1000
    cols, rows = 6, 6
    for r in range(rows):
        for c in range(cols):
            lat0 = south + (north - south) * (r / rows) + 0.00015
            lat1 = south + (north - south) * ((r + 0.75) / rows)
            lon0 = west + (east - west) * (c / cols) + 0.0002
            lon1 = west + (east - west) * ((c + 0.75) / cols)
            pts = [(lat0, lon0), (lat0, lon1), (lat1, lon1), (lat1, lon0), (lat0, lon0)]
            nids = []
            for plat, plon in pts:
                node_id += 1
                nids.append(node_id)
                elements.append({"type": "node", "id": node_id, "lat": plat, "lon": plon})
            height = 25 + ((r * 17 + c * 29) % 140)
            elements.append({
                "type": "way",
                "id": 50000 + r * cols + c,
                "nodes": nids,
                "tags": {"building": "yes", "height": str(height), "source": "s2ud10z_grid_fallback"},
            })
    return {
        "version": 0.6,
        "generator": "R3DPR1NT-FallbackGrid",
        "center": {"lat": lat, "lon": lon, "radius_m": radius_m},
        "elements": elements,
    }


def fetch_osm_chunk(bbox: tuple, lat: float, lon: float, radius_m: float, cache_file: Path) -> dict:
    if cache_file.exists():
        print(f"[WorldBuilder] Cache HIT -> {cache_file}")
        return json.loads(cache_file.read_text(encoding="utf-8"))

    south, west, north, east = bbox
    query = f"""
    [out:json][timeout:25];
    (
      way["building"]({south},{west},{north},{east});
      way["highway"]({south},{west},{north},{east});
    );
    out body;
    >;
    out skel qt;
    """
    payload = urllib.parse.urlencode({"data": query}).encode("utf-8")

    for mirror in OVERPASS_MIRRORS:
        print(f"[WorldBuilder] Querying {mirror} for bbox={bbox}...")
        try:
            req = urllib.request.Request(
                mirror,
                data=payload,
                headers={"User-Agent": "R3DPR1NT-WorldBuilder/1.0"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                osm_data = json.loads(resp.read().decode("utf-8"))
            if osm_data.get("elements"):
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(json.dumps(osm_data), encoding="utf-8")
                print(f"[WorldBuilder] Cached {len(osm_data['elements'])} elements -> {cache_file}")
                return osm_data
        except Exception as exc:
            print(f"[WorldBuilder] Mirror failed ({mirror}): {exc}")
            time.sleep(1)

    print("[WorldBuilder] Overpass unreachable/timed out; building deterministic fallback chunk grid.")
    osm_data = build_fallback_grid(bbox, lat, lon, radius_m)
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(osm_data), encoding="utf-8")
    return osm_data


def build_world_job(lat: float, lon: float, radius_m: float = 200.0, style: str = "90s_nyc_cyber"):
    cid = chunk_id_for(lat, lon, radius_m, style)
    bbox = latlon_to_bbox(lat, lon, radius_m)
    osm_cache = CACHE_DIR / f"{cid}_osm.json"
    osm_data = fetch_osm_chunk(bbox, lat, lon, radius_m, osm_cache)

    JOBS_DIR.mkdir(parents=True, exist_ok=True)
    job_path = JOBS_DIR / f"{cid}.json"

    template_path = Path.home() / "s2ud10z_render_engine/jobs/movies/feature_template.json"
    job = json.loads(template_path.read_text(encoding="utf-8")) if template_path.exists() else {}

    job["job_id"] = cid
    job["media_type"] = "movie"
    job["geospatial"] = {
        "chunk_id": cid,
        "center": {"lat": lat, "lon": lon},
        "radius_m": radius_m,
        "bbox": {"south": bbox[0], "west": bbox[1], "north": bbox[2], "east": bbox[3]},
        "osm_json": str(osm_cache),
        "element_count": len(osm_data.get("elements", [])),
        "style_preset": style,
    }
    job.setdefault("comfyui", {})["prompt_style"] = (
        f"R3DPR1NT digital twin, {style}, lat {lat:.4f} lon {lon:.4f}, "
        "cinematic 3D architecture, volumetric street lighting"
    )

    job_path.write_text(json.dumps(job, indent=2), encoding="utf-8")
    print(f"[WorldBuilder] Ready -> {job_path} (elements: {job['geospatial']['element_count']})")
    return job_path


if __name__ == "__main__":
    lat = float(sys.argv[1]) if len(sys.argv) > 1 else 40.7580
    lon = float(sys.argv[2]) if len(sys.argv) > 2 else -73.9855
    radius = float(sys.argv[3]) if len(sys.argv) > 3 else 200.0
    style = sys.argv[4] if len(sys.argv) > 4 else "90s_nyc_cyber"
    build_world_job(lat, lon, radius, style)
