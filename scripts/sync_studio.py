"""Maizen Studios — Automated Blender 4.2 -> HTML Studio Sync Pipeline.

Scans .blend files across templates/, assets/, and episodes/, then:
  1. Extracts scene metadata (collections, meshes, tri counts, materials, cameras, lights, actions)
  2. Exports interactive .glb models (Full Scene + isolated Characters + isolated Props)
  3. Renders EEVEE Next preview dailies (all lighting presets + cameras)
  4. Writes studio/manifest.json and studio/studio_data.js (so studio.html works even via file://)

Run with:
    ./scripts/sync_studio.sh
  or:
    /home/mphatic/development/blender/blender --background --python scripts/sync_studio.py
"""

import base64
import datetime
import json
import os
import re
from pathlib import Path
import bpy

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STUDIO_DIR = PROJECT_ROOT / "studio"
MODELS_DIR = STUDIO_DIR / "models"
RENDERS_DIR = STUDIO_DIR / "renders"
SAFE_ZONE_PNG = PROJECT_ROOT / "templates" / "tiktok_safe_zone_1080x1920.png"

SCAN_DIRS = ("templates", "assets", "episodes")
MAX_INLINE_BYTES = 6 * 1024 * 1024  # Inline up to 6 MB per asset for zero-CORS file:// loading


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def rgba_to_hex(rgba) -> str:
    r = max(0, min(255, int(round(rgba[0] * 255))))
    g = max(0, min(255, int(round(rgba[1] * 255))))
    b = max(0, min(255, int(round(rgba[2] * 255))))
    return f"#{r:02x}{g:02x}{b:02x}"


def encode_file_b64(path: Path) -> str | None:
    if not path.exists():
        return None
    if path.stat().st_size > MAX_INLINE_BYTES:
        return None
    return base64.b64encode(path.read_bytes()).decode("ascii")


def discover_blend_files() -> list[Path]:
    found = []
    for rel in SCAN_DIRS:
        base = PROJECT_ROOT / rel
        if not base.exists():
            continue
        for p in sorted(base.rglob("*.blend")):
            if p.name.startswith("."):
                continue
            found.append(p)
    return found


def extract_materials_info() -> list[dict]:
    mats = []
    for mat in bpy.data.materials:
        if mat.name.startswith("Dots Stroke"):
            continue
        info = {
            "name": mat.name,
            "baseColor": "#888888",
            "metallic": 0.0,
            "roughness": 0.5,
            "emissionColor": None,
            "emissionStrength": 0.0,
            "users": mat.users,
        }
        if mat.use_nodes and mat.node_tree:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                if "Base Color" in bsdf.inputs:
                    info["baseColor"] = rgba_to_hex(bsdf.inputs["Base Color"].default_value)
                if "Metallic" in bsdf.inputs:
                    info["metallic"] = round(float(bsdf.inputs["Metallic"].default_value), 2)
                if "Roughness" in bsdf.inputs:
                    info["roughness"] = round(float(bsdf.inputs["Roughness"].default_value), 2)
                if "Emission Strength" in bsdf.inputs:
                    es = float(bsdf.inputs["Emission Strength"].default_value)
                    info["emissionStrength"] = round(es, 2)
                    if es > 0.0 and "Emission Color" in bsdf.inputs:
                        info["emissionColor"] = rgba_to_hex(bsdf.inputs["Emission Color"].default_value)
        mats.append(info)
    return mats


def extract_scene_metadata(blend_path: Path) -> dict:
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()

    total_verts = 0
    total_tris = 0
    objects_summary = []

    for obj in scene.objects:
        entry = {
            "name": obj.name,
            "type": obj.type,
            "collections": [c.name for c in obj.users_collection],
            "materials": [m.name for m in obj.data.materials if m] if hasattr(obj.data, "materials") and obj.data else [],
            "verts": 0,
            "tris": 0,
        }
        if obj.type == "MESH":
            eval_obj = obj.evaluated_get(depsgraph)
            mesh = eval_obj.to_mesh()
            if mesh:
                mesh.calc_loop_triangles()
                entry["verts"] = len(mesh.vertices)
                entry["tris"] = len(mesh.loop_triangles)
                total_verts += entry["verts"]
                total_tris += entry["tris"]
                eval_obj.to_mesh_clear()
        objects_summary.append(entry)

    collections = [
        {"name": col.name, "objects": len(col.objects), "children": [c.name for c in col.children]}
        for col in bpy.data.collections
    ]

    cameras = [
        {
            "name": obj.name,
            "lensMm": round(float(obj.data.lens), 1),
            "active": scene.camera == obj,
        }
        for obj in scene.objects
        if obj.type == "CAMERA"
    ]

    lights = [
        {
            "name": obj.name,
            "lightType": obj.data.type,
            "energy": round(float(obj.data.energy), 1),
            "color": rgba_to_hex(obj.data.color),
            "collections": [c.name for c in obj.users_collection],
        }
        for obj in scene.objects
        if obj.type == "LIGHT"
    ]

    actions = [
        {
            "name": act.name,
            "frameRange": [int(act.frame_range[0]), int(act.frame_range[1])],
        }
        for act in bpy.data.actions
    ]

    stat = blend_path.stat()
    return {
        "id": slugify(str(blend_path.relative_to(PROJECT_ROOT).with_suffix(""))),
        "name": blend_path.stem,
        "relativePath": str(blend_path.relative_to(PROJECT_ROOT)),
        "sizeKB": round(stat.st_size / 1024.0, 1),
        "modifiedAt": datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
        "blenderVersion": ".".join(str(x) for x in bpy.app.version),
        "renderEngine": scene.render.engine,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "fps": scene.render.fps,
        "frameRange": [scene.frame_start, scene.frame_end],
        "viewTransform": scene.view_settings.view_transform,
        "look": scene.view_settings.look,
        "totalVerts": total_verts,
        "totalTris": total_tris,
        "meshCount": sum(1 for o in scene.objects if o.type == "MESH"),
        "collections": collections,
        "cameras": cameras,
        "lights": lights,
        "actions": actions,
        "materials": extract_materials_info(),
        "objects": objects_summary,
    }


def convert_fonts_to_mesh_in_memory():
    """Convert Blender FONT objects to meshes in memory so glTF 2.0 preserves 3D signs like 'DAY 14'."""
    font_objs = [o for o in bpy.context.scene.objects if o.type == "FONT"]
    if not font_objs:
        return
    bpy.ops.object.select_all(action="DESELECT")
    for obj in font_objs:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target="MESH")
        obj.select_set(False)


def export_glb(out_path: Path, objects_subset=None, include_lights=False, include_cameras=False):
    bpy.ops.object.select_all(action="DESELECT")
    use_selection = False
    if objects_subset is not None:
        use_selection = True
        valid = [o for o in objects_subset if o.name in bpy.context.view_layer.objects]
        if not valid:
            return False
        for obj in valid:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = valid[0]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=use_selection,
        export_apply=True,
        export_yup=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
        export_cameras=include_cameras,
        export_lights=include_lights,
        export_animations=True,
        export_extras=True,
    )
    return out_path.exists()


def find_layer_collection(layer_col, name: str):
    if layer_col.name == name:
        return layer_col
    for child in layer_col.children:
        found = find_layer_collection(child, name)
        if found:
            return found
    return None


def render_still(out_path: Path, cam_obj=None, samples=24, res_pct=50):
    scene = bpy.context.scene
    if cam_obj is not None:
        scene.camera = cam_obj
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_percentage = res_pct
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = samples
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    return out_path.exists()


def render_lighting_and_camera_dailies(blend_id: str) -> list[dict]:
    """Render EEVEE Next dailies for each camera and lighting preset present in the .blend file."""
    scene = bpy.context.scene
    vl = scene.view_layers[0]
    dailies = []

    hero_cam = scene.camera or next((o for o in scene.objects if o.type == "CAMERA"), None)
    if hero_cam is None:
        return dailies

    # 1. Check for structured Lighting Presets collection (e.g. 03_Lighting_Presets)
    presets_lc = find_layer_collection(vl.layer_collection, "03_Lighting_Presets")
    if presets_lc and len(presets_lc.children) > 0:
        preset_children = list(presets_lc.children)
        original_excludes = {lc.name: lc.exclude for lc in preset_children}

        airlock_mat = bpy.data.materials.get("MAT_Airlock_Bulb")
        orig_bulb_color = None
        orig_bulb_emit = None
        if airlock_mat and airlock_mat.use_nodes:
            bsdf = airlock_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                orig_bulb_color = tuple(bsdf.inputs["Base Color"].default_value)
                orig_bulb_emit = tuple(bsdf.inputs["Emission Color"].default_value)

        for lc in preset_children:
            for other in preset_children:
                other.exclude = other.name != lc.name

            # Flip Airlock bulb emissive to green when previewing AirlockGreen preset!
            if airlock_mat and airlock_mat.use_nodes:
                bsdf = airlock_mat.node_tree.nodes.get("Principled BSDF")
                if bsdf:
                    if "green" in lc.name.lower():
                        bsdf.inputs["Base Color"].default_value = (0.12, 1.0, 0.45, 1.0)
                        bsdf.inputs["Emission Color"].default_value = (0.12, 1.0, 0.45, 1.0)
                    elif orig_bulb_color and orig_bulb_emit:
                        bsdf.inputs["Base Color"].default_value = orig_bulb_color
                        bsdf.inputs["Emission Color"].default_value = orig_bulb_emit

            slug = slugify(f"{blend_id}_{lc.name}")
            out_png = RENDERS_DIR / f"{slug}.png"
            if render_still(out_png, cam_obj=hero_cam, samples=24, res_pct=50):
                label = lc.name.replace("Light_", "").replace("_", " ").strip()
                dailies.append({
                    "id": slug,
                    "title": f"{hero_cam.name} — {label}",
                    "category": "Lighting Mood",
                    "camera": hero_cam.name,
                    "preset": lc.name,
                    "relativePath": str(out_png.relative_to(PROJECT_ROOT)),
                    "sizeKB": round(out_png.stat().st_size / 1024.0, 1),
                    "inlineBase64": encode_file_b64(out_png),
                })

        # Restore original lighting preset & bulb color
        for lc in preset_children:
            lc.exclude = original_excludes[lc.name]
        if airlock_mat and airlock_mat.use_nodes and orig_bulb_color and orig_bulb_emit:
            bsdf = airlock_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = orig_bulb_color
                bsdf.inputs["Emission Color"].default_value = orig_bulb_emit
    else:
        slug = slugify(f"{blend_id}_hero")
        out_png = RENDERS_DIR / f"{slug}.png"
        if render_still(out_png, cam_obj=hero_cam, samples=24, res_pct=50):
            dailies.append({
                "id": slug,
                "title": f"{hero_cam.name} — Hero Render",
                "category": "Hero Render",
                "camera": hero_cam.name,
                "preset": "Default",
                "relativePath": str(out_png.relative_to(PROJECT_ROOT)),
                "sizeKB": round(out_png.stat().st_size / 1024.0, 1),
                "inlineBase64": encode_file_b64(out_png),
            })

    # 2. Additional alternate cameras in normal lighting
    for cam in sorted([o for o in scene.objects if o.type == "CAMERA" and o != hero_cam], key=lambda x: x.name):
        slug = slugify(f"{blend_id}_{cam.name}")
        out_png = RENDERS_DIR / f"{slug}.png"
        if render_still(out_png, cam_obj=cam, samples=20, res_pct=50):
            dailies.append({
                "id": slug,
                "title": cam.name.replace("CAM_", "").replace("_", " "),
                "category": "Camera Angle",
                "camera": cam.name,
                "preset": "Normal",
                "relativePath": str(out_png.relative_to(PROJECT_ROOT)),
                "sizeKB": round(out_png.stat().st_size / 1024.0, 1),
                "inlineBase64": encode_file_b64(out_png),
            })

    return dailies


def process_blend_file(blend_path: Path) -> dict:
    print(f"\n[SYNC] Processing {blend_path.relative_to(PROJECT_ROOT)} ...")
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))

    meta = extract_scene_metadata(blend_path)
    blend_id = meta["id"]

    # 1. Render EEVEE Next dailies before any in-memory font conversion
    dailies = render_lighting_and_camera_dailies(blend_id)

    # 2. Convert 3D text signs to mesh in memory so glTF 2.0 exports them cleanly
    convert_fonts_to_mesh_in_memory()

    models = []

    # Export A: Isolated Characters (e.g. 02_Characters -> Milo turntable!)
    char_col = next((c for c in bpy.data.collections if "character" in c.name.lower()), None)
    if char_col and len(char_col.all_objects) > 0:
        char_glb = MODELS_DIR / f"{blend_id}_characters.glb"
        if export_glb(char_glb, objects_subset=list(char_col.all_objects)):
            models.append({
                "id": f"{blend_id}_characters",
                "title": "Milo — Character Turntable" if any("milo" in o.name.lower() for o in char_col.all_objects) else f"{meta['name']} — Characters",
                "category": "Character",
                "mode": "turntable",
                "relativePath": str(char_glb.relative_to(PROJECT_ROOT)),
                "sizeKB": round(char_glb.stat().st_size / 1024.0, 1),
                "objectCount": len(char_col.all_objects),
                "inlineBase64": encode_file_b64(char_glb),
            })

    # Export B: Hero Console / Props subset if present
    prop_objs = [
        o for o in bpy.context.scene.objects
        if any(k in o.name.lower() for k in ("console", "crt", "tapedeck", "prop_", "airlockb", "clock_"))
    ]
    if prop_objs:
        props_glb = MODELS_DIR / f"{blend_id}_props.glb"
        if export_glb(props_glb, objects_subset=prop_objs):
            models.append({
                "id": f"{blend_id}_props",
                "title": "Hero Console, Airlock & Props",
                "category": "Props",
                "mode": "turntable",
                "relativePath": str(props_glb.relative_to(PROJECT_ROOT)),
                "sizeKB": round(props_glb.stat().st_size / 1024.0, 1),
                "objectCount": len(prop_objs),
                "inlineBase64": encode_file_b64(props_glb),
            })

    # Export C: Full Scene (all meshes + empties, optional cutaway toggle in studio.html!)
    scene_objs = [o for o in bpy.context.scene.objects if o.type in ("MESH", "EMPTY", "ARMATURE")]
    full_glb = MODELS_DIR / f"{blend_id}_scene.glb"
    if export_glb(full_glb, objects_subset=scene_objs, include_lights=False, include_cameras=True):
        models.append({
            "id": f"{blend_id}_scene",
            "title": f"{meta['name']} — Full 3D Scene",
            "category": "Full Scene",
            "mode": "scene",
            "relativePath": str(full_glb.relative_to(PROJECT_ROOT)),
            "sizeKB": round(full_glb.stat().st_size / 1024.0, 1),
            "objectCount": len(scene_objs),
            "inlineBase64": encode_file_b64(full_glb),
        })

    meta["models"] = models
    meta["dailies"] = dailies
    return meta


def collect_episode_docs() -> list[dict]:
    ep_dir = PROJECT_ROOT / "episodes"
    docs = []
    if not ep_dir.exists():
        return docs
    for md in sorted(ep_dir.rglob("*.md")):
        first_line = ""
        text = md.read_text(encoding="utf-8", errors="ignore")
        for line in text.splitlines():
            if line.strip().startswith("#"):
                first_line = line.lstrip("#").strip()
                break
        docs.append({
            "folder": md.parent.name,
            "title": first_line or md.parent.name,
            "relativePath": str(md.relative_to(PROJECT_ROOT)),
            "preview": "\n".join(text.splitlines()[:45]),
        })
    return docs


def main():
    STUDIO_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)

    blends = discover_blend_files()
    print(f"[SYNC] Discovered {len(blends)} .blend file(s)")

    blend_entries = []
    for bp in blends:
        blend_entries.append(process_blend_file(bp))

    manifest = {
        "studioName": "Maizen Studios",
        "seriesName": "RELAY 09",
        "syncedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "blenderBinary": bpy.app.binary_path,
        "blenderVersion": ".".join(str(x) for x in bpy.app.version),
        "safeZoneOverlay": {
            "relativePath": str(SAFE_ZONE_PNG.relative_to(PROJECT_ROOT)) if SAFE_ZONE_PNG.exists() else None,
            "inlineBase64": encode_file_b64(SAFE_ZONE_PNG) if SAFE_ZONE_PNG.exists() else None,
        },
        "blends": blend_entries,
        "episodes": collect_episode_docs(),
    }

    # Write slim manifest.json (without huge base64 strings) for clean reading/git diff
    slim = json.loads(json.dumps(manifest))
    if slim.get("safeZoneOverlay"):
        slim["safeZoneOverlay"].pop("inlineBase64", None)
    for b in slim["blends"]:
        for m in b["models"]:
            m.pop("inlineBase64", None)
        for d in b["dailies"]:
            d.pop("inlineBase64", None)

    manifest_path = STUDIO_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(slim, indent=2), encoding="utf-8")

    # Write studio_data.js with embedded base64 payloads so studio.html works even via file:// double-click!
    data_js_path = STUDIO_DIR / "studio_data.js"
    data_js_path.write_text(
        "// Auto-generated by scripts/sync_studio.py — DO NOT EDIT BY HAND\n"
        f"window.MAIZEN_STUDIO_DATA = {json.dumps(manifest)};\n",
        encoding="utf-8",
    )

    print(f"\n[SYNC] Complete!")
    print(f"  Manifest : {manifest_path}")
    print(f"  Data JS  : {data_js_path} ({round(data_js_path.stat().st_size / 1024.0, 1)} KB)")


if __name__ == "__main__":
    main()
