"""Build the Maizen Studios Relay 09 Master 9:16 TikTok Template (.blend) in Blender 4.2 LTS.

Run with:
    blender --background --python scripts/build_master_template.py
"""

import math
from pathlib import Path
import bpy
from mathutils import Euler, Vector

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAFE_ZONE_PNG = PROJECT_ROOT / "templates" / "tiktok_safe_zone_1080x1920.png"
OUT_BLEND = PROJECT_ROOT / "templates" / "maizen_tiktok_master.blend"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name: str, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_collection(obj, col):
    for existing in list(obj.users_collection):
        existing.objects.unlink(obj)
    col.objects.link(obj)


def make_material(
    name: str,
    base_color=(0.15, 0.17, 0.2, 1.0),
    metallic=0.0,
    roughness=0.55,
    emission_color=None,
    emission_strength=0.0,
    transmission=0.0,
):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        return mat
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if transmission > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission_color is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_box(name, location, scale, col, mat, bevel=0.02, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        mod = obj.modifiers.new(name="Bevel", type="BEVEL")
        mod.width = bevel
        mod.segments = 2
    obj.data.materials.append(mat)
    link_to_collection(obj, col)
    return obj


def add_cylinder(name, location, radius, depth, col, mat, vertices=24, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    link_to_collection(obj, col)
    return obj


def add_uv_sphere(name, location, radius, col, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=radius, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    link_to_collection(obj, col)
    return obj


def aim_object_at(obj, target_pos):
    direction = Vector(target_pos) - obj.location
    rot_quat = direction.to_track_quat("-Z", "Y")
    obj.rotation_euler = rot_quat.to_euler()


def configure_render_and_world(scene):
    # Blender 4.2 LTS EEVEE Next + 9:16 TikTok vertical setup
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 1080  # 45 seconds at 24 fps

    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.audio_codec = "AAC"

    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 32
    if hasattr(scene.eevee, "taa_samples"):
        scene.eevee.taa_samples = 16
    if hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = True
    if hasattr(scene.eevee, "volumetric_tile_size"):
        scene.eevee.volumetric_tile_size = "4"
    if hasattr(scene.eevee, "volumetric_samples"):
        scene.eevee.volumetric_samples = 64

    # Color Management: AgX Punchy look
    scene.view_settings.view_transform = "AgX"
    for look_name in ("AgX - Punchy", "AgX - Medium High Contrast", "None"):
        try:
            scene.view_settings.look = look_name
            break
        except TypeError:
            continue
    scene.view_settings.exposure = 0.25

    # Moody dark abyssal world + subtle volumetric fog for light shafts
    world = bpy.data.worlds.new("Relay09_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.008, 0.016, 0.026, 1.0)
    bg.inputs["Strength"].default_value = 0.25

    vol = nt.nodes.new("ShaderNodeVolumeScatter")
    vol.inputs["Color"].default_value = (0.45, 0.65, 0.80, 1.0)
    vol.inputs["Density"].default_value = 0.018
    vol.inputs["Anisotropy"].default_value = 0.55

    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])


def configure_compositor(scene):
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()

    rl = nt.nodes.new("CompositorNodeRLayers")
    rl.location = (-400, 0)

    glare = nt.nodes.new("CompositorNodeGlare")
    glare.location = (-120, 0)
    glare.glare_type = "FOG_GLOW"
    glare.quality = "MEDIUM"
    glare.threshold = 1.1
    glare.mix = -0.35
    glare.size = 7

    # Subtle cinematic vignette
    mask = nt.nodes.new("CompositorNodeEllipseMask")
    mask.location = (-400, -280)
    mask.width = 0.82
    mask.height = 0.88

    blur = nt.nodes.new("CompositorNodeBlur")
    blur.location = (-160, -280)
    blur.filter_type = "GAUSS"
    blur.use_relative = True
    blur.factor_x = 30.0
    blur.factor_y = 30.0

    mix = nt.nodes.new("CompositorNodeMixRGB")
    mix.location = (160, 0)
    mix.blend_type = "MULTIPLY"
    mix.inputs["Fac"].default_value = 0.35

    comp = nt.nodes.new("CompositorNodeComposite")
    comp.location = (420, 0)

    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    nt.links.new(mask.outputs["Mask"], blur.inputs["Image"])
    nt.links.new(glare.outputs["Image"], mix.inputs[1])
    nt.links.new(blur.outputs["Image"], mix.inputs[2])
    nt.links.new(mix.outputs["Image"], comp.inputs["Image"])


def build_materials():
    return {
        "wall": make_material("MAT_Booth_Wall", (0.075, 0.095, 0.115, 1.0), metallic=0.35, roughness=0.68),
        "wall_trim": make_material("MAT_Booth_Trim", (0.04, 0.05, 0.065, 1.0), metallic=0.65, roughness=0.42),
        "floor": make_material("MAT_Booth_Floor", (0.055, 0.065, 0.075, 1.0), metallic=0.55, roughness=0.50),
        "desk": make_material("MAT_Console_Desk", (0.10, 0.11, 0.125, 1.0), metallic=0.45, roughness=0.48),
        "crt_case": make_material("MAT_CRT_Housing", (0.16, 0.155, 0.14, 1.0), metallic=0.1, roughness=0.60),
        "crt_amber": make_material(
            "MAT_CRT_AmberGlow",
            (0.95, 0.50, 0.12, 1.0),
            roughness=0.18,
            emission_color=(1.0, 0.52, 0.10, 1.0),
            emission_strength=4.5,
        ),
        "door": make_material("MAT_Airlock_Steel", (0.11, 0.13, 0.145, 1.0), metallic=0.75, roughness=0.42),
        "door_stripe": make_material("MAT_Hazard_Yellow", (0.75, 0.52, 0.05, 1.0), metallic=0.1, roughness=0.55),
        "frosted_glass": make_material(
            "MAT_Airlock_FrostedGlass",
            (0.20, 0.32, 0.34, 1.0),
            roughness=0.42,
            emission_color=(0.08, 0.18, 0.20, 1.0),
            emission_strength=0.6,
        ),
        "airlock_bulb_red": make_material(
            "MAT_Airlock_Bulb",
            (1.0, 0.10, 0.10, 1.0),
            roughness=0.2,
            emission_color=(1.0, 0.12, 0.08, 1.0),
            emission_strength=9.0,
        ),
        "day14_glow": make_material(
            "MAT_Day14_LED",
            (0.95, 0.12, 0.10, 1.0),
            roughness=0.25,
            emission_color=(1.0, 0.14, 0.10, 1.0),
            emission_strength=6.0,
        ),
        "lamp_bulb": make_material(
            "MAT_Overhead_Bulb",
            (1.0, 0.85, 0.60, 1.0),
            roughness=0.1,
            emission_color=(1.0, 0.72, 0.38, 1.0),
            emission_strength=10.0,
        ),
        "tape_red": make_material("MAT_Prop_RedAccent", (0.65, 0.09, 0.09, 1.0), roughness=0.45),
        "mug": make_material("MAT_Prop_Mug", (0.78, 0.76, 0.70, 1.0), roughness=0.32),
        "milo_suit": make_material("MAT_Milo_Suit", (0.68, 0.42, 0.16, 1.0), metallic=0.05, roughness=0.62),
        "milo_helmet": make_material("MAT_Milo_Helmet", (0.72, 0.70, 0.64, 1.0), metallic=0.15, roughness=0.36),
        "milo_visor": make_material("MAT_Milo_Visor", (0.02, 0.03, 0.04, 1.0), metallic=0.25, roughness=0.08),
        "milo_eyes": make_material(
            "MAT_Milo_VisorEyes",
            (1.0, 0.80, 0.35, 1.0),
            roughness=0.1,
            emission_color=(1.0, 0.74, 0.28, 1.0),
            emission_strength=8.5,
        ),
        "rec_led": make_material(
            "MAT_Rec_LED",
            (1.0, 0.08, 0.08, 1.0),
            roughness=0.2,
            emission_color=(1.0, 0.08, 0.08, 1.0),
            emission_strength=12.0,
        ),
    }


def build_booth_set(col_set, mats):
    # Room interior: X in [-2.1, 2.1], Y in [-2.6, 2.6], Z in [0.0, 3.3]
    add_box("Booth_Floor", (0, 0, -0.05), (4.4, 5.4, 0.10), col_set, mats["floor"], bevel=0.005)
    add_box("Booth_Ceiling", (0, 0, 3.35), (4.4, 5.4, 0.12), col_set, mats["wall_trim"], bevel=0.01)
    add_box("Booth_BackWall", (0, 2.65, 1.65), (4.4, 0.15, 3.3), col_set, mats["wall"], bevel=0.01)
    add_box("Booth_FrontWall", (0, -2.65, 1.65), (4.4, 0.15, 3.3), col_set, mats["wall"], bevel=0.01)
    add_box("Booth_LeftWall", (-2.15, 0, 1.65), (0.15, 5.4, 3.3), col_set, mats["wall"], bevel=0.01)
    add_box("Booth_RightWall", (2.15, 0, 1.65), (0.15, 5.4, 3.3), col_set, mats["wall"], bevel=0.01)

    # Structural ceiling/wall ribs for stylized depth & crisp silhouette
    for y_rib in (-1.6, 0.0, 1.6):
        add_box(f"Rib_Ceiling_{y_rib:+.1f}", (0, y_rib, 3.20), (4.2, 0.14, 0.18), col_set, mats["wall_trim"], bevel=0.015)
        add_box(f"Rib_Left_{y_rib:+.1f}", (-2.02, y_rib, 1.65), (0.12, 0.16, 3.2), col_set, mats["wall_trim"], bevel=0.015)
        add_box(f"Rib_Right_{y_rib:+.1f}", (2.02, y_rib, 1.65), (0.12, 0.16, 3.2), col_set, mats["wall_trim"], bevel=0.015)

    # Airlock Door B (back wall, slightly left-of-center for strong 9:16 composition)
    door_x = -0.35
    add_box("AirlockB_Frame", (door_x, 2.52, 1.18), (1.36, 0.22, 2.36), col_set, mats["wall_trim"], bevel=0.025)
    add_box("AirlockB_DoorSlab", (door_x, 2.50, 1.15), (1.16, 0.14, 2.24), col_set, mats["door"], bevel=0.02)
    add_box("AirlockB_StripeLow", (door_x, 2.42, 0.28), (1.06, 0.02, 0.10), col_set, mats["door_stripe"], bevel=0.004)
    # Narrow frosted vertical viewport window (for Ep 1 handprint / silhouette reveals!)
    add_box("AirlockB_WindowFrame", (door_x, 2.42, 1.56), (0.34, 0.05, 0.62), col_set, mats["wall_trim"], bevel=0.01)
    add_box("AirlockB_FrostedGlass", (door_x, 2.41, 1.56), (0.26, 0.02, 0.54), col_set, mats["frosted_glass"], bevel=0.002)
    # Iconic Airlock B Status Light above the door
    add_box("AirlockB_LightHousing", (door_x, 2.46, 2.50), (0.30, 0.14, 0.14), col_set, mats["wall_trim"], bevel=0.015)
    add_uv_sphere("AirlockB_StatusBulb", (door_x, 2.37, 2.50), 0.055, col_set, mats["airlock_bulb_red"], scale=(1.4, 0.8, 0.8))

    # Wall-Mounted Running Easter Egg Clock: "DAY 14" (faces -Y toward camera, well inside safe zone)
    clock_x, clock_y, clock_z = 0.62, 2.52, 2.15
    add_box("Clock_Housing", (clock_x, clock_y, clock_z), (0.78, 0.10, 0.28), col_set, mats["wall_trim"], bevel=0.015)
    bpy.ops.object.text_add(location=(clock_x, clock_y - 0.06, clock_z - 0.055), rotation=(math.radians(90), 0, 0))
    txt = bpy.context.active_object
    txt.name = "Clock_Text_DAY14"
    txt.data.body = "DAY 14"
    txt.data.align_x = "CENTER"
    txt.data.size = 0.15
    txt.data.extrude = 0.012
    txt.data.materials.append(mats["day14_glow"])
    link_to_collection(txt, col_set)

    # Main Console Desk (foreground-midground, angled slightly so Milo & Airlock B both read cleanly)
    add_box("Console_DeskTop", (0.25, 0.35, 0.78), (1.90, 0.85, 0.08), col_set, mats["desk"], bevel=0.018)
    add_box("Console_DeskLeftLeg", (-0.60, 0.35, 0.38), (0.14, 0.72, 0.76), col_set, mats["wall_trim"], bevel=0.012)
    add_box("Console_DeskRightLeg", (1.10, 0.35, 0.38), (0.14, 0.72, 0.76), col_set, mats["wall_trim"], bevel=0.012)
    add_box("Console_ControlSlope", (0.25, 0.18, 0.86), (1.65, 0.28, 0.10), col_set, mats["wall_trim"], bevel=0.015, rotation=(math.radians(18), 0, 0))

    # Retro CRT Monitor (left-center of desk, angled toward Milo)
    crt_rot = (0, 0, math.radians(-14))
    add_box("CRT_Body", (0.55, 0.56, 1.06), (0.52, 0.44, 0.46), col_set, mats["crt_case"], bevel=0.03, rotation=crt_rot)
    add_box("CRT_Screen", (0.51, 0.35, 1.07), (0.41, 0.04, 0.34), col_set, mats["crt_amber"], bevel=0.012, rotation=crt_rot)

    # Cassette Tape Deck (right of CRT — ready for Ep 2!)
    add_box("TapeDeck_Body", (-0.25, 0.50, 0.90), (0.44, 0.32, 0.16), col_set, mats["wall_trim"], bevel=0.015, rotation=(0, 0, math.radians(10)))
    add_uv_sphere("TapeDeck_RecLED", (-0.10, 0.34, 0.92), 0.016, col_set, mats["rec_led"])

    # Signature Chipped Coffee Mug (ready for Ep 3!)
    add_cylinder("Prop_CoffeeMug_01", (0.95, 0.15, 0.885), 0.055, 0.13, col_set, mats["mug"], vertices=20)

    # Overhead Cage Lamp (centered over console/Milo)
    add_cylinder("Lamp_Cord", (0.15, 0.30, 2.95), 0.012, 0.65, col_set, mats["wall_trim"], vertices=12)
    add_cylinder("Lamp_Shade", (0.15, 0.30, 2.58), 0.24, 0.16, col_set, mats["wall_trim"], vertices=20)
    add_uv_sphere("Lamp_Bulb", (0.15, 0.30, 2.49), 0.065, col_set, mats["lamp_bulb"])


def build_milo_proxy(col_chars, mats):
    """Build a clean stylized Milo starter character (chunky EVA helmet + glowing visor eyes)."""
    root = bpy.data.objects.new("Milo_Root", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.35
    root.location = (0.28, -0.32, 0.0)
    root.rotation_euler = (0, 0, math.radians(15))
    col_chars.objects.link(root)

    # Stool
    stool = add_cylinder("Milo_Stool", (0.28, -0.32, 0.28), 0.24, 0.56, col_chars, mats["wall_trim"], vertices=20)
    stool.parent = root
    stool.matrix_parent_inverse = root.matrix_world.inverted()

    # Stylized Torso
    torso = add_box("Milo_Torso", (0.28, -0.32, 0.86), (0.44, 0.30, 0.54), col_chars, mats["milo_suit"], bevel=0.07)
    torso.parent = root
    torso.matrix_parent_inverse = root.matrix_world.inverted()

    # Shoulders / Backpack tank
    pack = add_box("Milo_Backpack", (0.28, -0.50, 0.90), (0.34, 0.18, 0.42), col_chars, mats["milo_helmet"], bevel=0.05)
    pack.parent = torso
    pack.matrix_parent_inverse = torso.matrix_world.inverted()

    # Head pivot (build neutral at 0 deg facing -Y toward camera, parent parts, then pose 3/4!)
    head_pivot = bpy.data.objects.new("Milo_Head_CTRL", None)
    head_pivot.empty_display_type = "SPHERE"
    head_pivot.empty_display_size = 0.26
    head_pivot.location = (0.28, -0.30, 1.32)
    head_pivot.rotation_euler = (0, 0, 0)
    col_chars.objects.link(head_pivot)
    bpy.context.view_layer.update()
    head_pivot.parent = torso
    head_pivot.matrix_parent_inverse = torso.matrix_world.inverted()

    helmet = add_uv_sphere("Milo_Helmet", (0.28, -0.30, 1.34), 0.22, col_chars, mats["milo_helmet"], scale=(1.0, 1.05, 0.96))
    visor = add_uv_sphere("Milo_Visor", (0.28, -0.43, 1.34), 0.165, col_chars, mats["milo_visor"], scale=(1.04, 0.65, 0.72))
    eye_l = add_uv_sphere("Milo_Eye_L", (0.215, -0.535, 1.355), 0.025, col_chars, mats["milo_eyes"], scale=(1.1, 0.4, 1.35))
    eye_r = add_uv_sphere("Milo_Eye_R", (0.345, -0.535, 1.355), 0.025, col_chars, mats["milo_eyes"], scale=(1.1, 0.4, 1.35))

    bpy.context.view_layer.update()
    for part in (helmet, visor, eye_l, eye_r):
        part.parent = head_pivot
        part.matrix_parent_inverse = head_pivot.matrix_world.inverted()

    # Pose Milo looking 3/4 toward camera with a subtle curious tilt
    head_pivot.rotation_euler = (math.radians(-4), math.radians(5), math.radians(24))


def add_light(name, light_type, location, energy, color, col, target=None, size=0.5, spot_size_deg=65, spot_blend=0.45):
    data = bpy.data.lights.new(name=name, type=light_type)
    data.energy = energy
    data.color = color
    if light_type == "SPOT":
        data.spot_size = math.radians(spot_size_deg)
        data.spot_blend = spot_blend
        data.shadow_soft_size = size
    elif light_type == "AREA":
        data.size = size
    elif light_type == "POINT":
        data.shadow_soft_size = size

    obj = bpy.data.objects.new(name=name, object_data=data)
    obj.location = location
    if target is not None:
        aim_object_at(obj, target)
    col.objects.link(obj)
    return obj


def build_lighting_presets(scene):
    col_root = get_or_create_collection("03_Lighting_Presets")

    # Preset 1: Normal Cozy-Eerie Shift (Warm overhead + amber CRT bounce + cold rim + subtle door graze)
    col_norm = get_or_create_collection("Light_01_Normal", col_root)
    add_light("Key_OverheadSpot", "SPOT", (0.15, 0.30, 2.42), 280.0, (1.0, 0.72, 0.40), col_norm, target=(0.25, 0.05, 0.85), size=0.18, spot_size_deg=72, spot_blend=0.55)
    add_light("Fill_CRT_Bounce", "AREA", (0.48, 0.25, 1.08), 42.0, (1.0, 0.50, 0.14), col_norm, target=(0.25, -0.30, 1.25), size=0.45)
    add_light("Rim_AirlockCold", "SPOT", (-0.35, 1.85, 2.65), 140.0, (0.26, 0.62, 0.90), col_norm, target=(-0.35, 2.45, 1.35), size=0.28, spot_size_deg=76, spot_blend=0.65)
    add_light("Fill_MiloFrontCool", "AREA", (-0.60, -1.65, 1.65), 18.0, (0.35, 0.55, 0.82), col_norm, target=(0.28, -0.30, 1.28), size=0.75)
    add_light("Accent_BulbRed", "POINT", (-0.35, 2.22, 2.48), 26.0, (1.0, 0.12, 0.08), col_norm, size=0.12)

    # Preset 2: Emergency Red Alert (Disabled by default — 1 click to switch mood!)
    col_red = get_or_create_collection("Light_02_AlertRed", col_root)
    add_light("Alert_RedOverhead", "SPOT", (0.15, 0.30, 2.42), 340.0, (1.0, 0.08, 0.06), col_red, target=(0.25, 0.0, 0.90), size=0.15, spot_size_deg=78, spot_blend=0.45)
    add_light("Alert_RimCyan", "AREA", (1.60, 0.80, 1.60), 30.0, (0.18, 0.45, 0.75), col_red, target=(0.28, -0.30, 1.25), size=0.7)

    # Preset 3: Ep 1 Airlock Green Flood (Disabled by default — eerie emerald spill!)
    col_green = get_or_create_collection("Light_03_AirlockGreen", col_root)
    add_light("Green_AirlockFlood", "SPOT", (-0.35, 2.30, 2.45), 420.0, (0.12, 1.0, 0.45), col_green, target=(0.25, -0.25, 1.15), size=0.20, spot_size_deg=75, spot_blend=0.50)
    add_light("Green_CRT_Dim", "AREA", (0.48, 0.25, 1.08), 14.0, (1.0, 0.48, 0.14), col_green, target=(0.25, -0.30, 1.25), size=0.4)

    # Exclude Presets 2 & 3 from View Layer by default so Preset 1 is active cleanly
    vl_root = scene.view_layers[0].layer_collection.children["03_Lighting_Presets"]
    vl_root.children["Light_02_AlertRed"].exclude = True
    vl_root.children["Light_03_AirlockGreen"].exclude = True


def create_camera(name, location, target, lens_mm, col, safe_zone_img=None):
    cam_data = bpy.data.cameras.new(name=name)
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    cam_data.passepartout_alpha = 0.82

    if safe_zone_img is not None:
        cam_data.show_background_images = True
        bg = cam_data.background_images.new()
        bg.image = safe_zone_img
        bg.alpha = 0.42
        bg.display_depth = "FRONT"
        bg.frame_method = "FIT"

    cam_obj = bpy.data.objects.new(name=name, object_data=cam_data)
    cam_obj.location = location
    aim_object_at(cam_obj, target)
    col.objects.link(cam_obj)
    return cam_obj


def build_cameras(scene):
    col_cams = get_or_create_collection("00_Cameras")

    safe_img = None
    if SAFE_ZONE_PNG.exists():
        safe_img = bpy.data.images.load(str(SAFE_ZONE_PNG))
        safe_img.pack()

    # Main hero 9:16 framing: Airlock B + DAY 14 in upper safe zone, Milo 3/4 + console in mid safe zone!
    cam_main = create_camera(
        "CAM_Main_Hero",
        location=(0.88, -2.28, 1.56),
        target=(0.05, 0.85, 1.38),
        lens_mm=28.0,
        col=col_cams,
        safe_zone_img=safe_img,
    )
    create_camera(
        "CAM_CloseUp_Airlock",
        location=(0.10, 0.35, 1.65),
        target=(-0.35, 2.45, 1.85),
        lens_mm=45.0,
        col=col_cams,
        safe_zone_img=safe_img,
    )
    create_camera(
        "CAM_CloseUp_Desk",
        location=(-0.55, -0.65, 1.38),
        target=(0.28, 0.42, 0.92),
        lens_mm=42.0,
        col=col_cams,
        safe_zone_img=safe_img,
    )
    scene.camera = cam_main


def main():
    reset_scene()
    scene = bpy.context.scene
    configure_render_and_world(scene)
    configure_compositor(scene)

    mats = build_materials()
    col_set = get_or_create_collection("01_Set_Relay09_Booth")
    col_chars = get_or_create_collection("02_Characters")
    build_booth_set(col_set, mats)
    build_milo_proxy(col_chars, mats)
    build_lighting_presets(scene)
    get_or_create_collection("04_Episode_Props")
    build_cameras(scene)

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"Successfully saved Maizen Studios master template to: {OUT_BLEND}")


if __name__ == "__main__":
    main()
