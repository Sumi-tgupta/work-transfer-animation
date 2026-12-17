# Work Transfer — Version B
# Self-contained Blender scene builder and animation script.
# Compatible with Blender 4.x Eevee and newer versions (including 5.3).
#
# Run:
#   blender -b --python work_flow_animation.py
#   blender -b --python work_flow_animation.py -- --render
#
# The optional --render flag renders the complete PNG sequence after building.
# All visual/timing controls are collected here.

import bpy
import math
import os
import sys
from mathutils import Vector

# ---------------------------------------------------------------------------
# PARAMETERS
# ---------------------------------------------------------------------------

FPS = 30
DURATION_SECONDS = 14
FRAME_START = 1
FRAME_END = FPS * DURATION_SECONDS

RESOLUTION_X = 1920
RESOLUTION_Y = 1080
RESOLUTION_PERCENT = 100

WORLD_HEX = "0B0D10"
METAL_HEX = "AEB5BE"
BODY_HEX = "343B44"
DARK_METAL_HEX = "171D24"
PANEL_HEX = "10161D"
GREEN_HEX = "76B900"

# Main layout (X is the flow direction).
CPU_CENTER = (-4.20, 0.00, 1.47)
CPU_SIZE = (2.80, 2.30, 2.84)
GPU_CENTER = (1.35, 0.00, 0.32)
GPU_SIZE = (3.80, 2.95, 0.60)

# Work payload: 10 columns x 6 rows = 60 cubes.
CUBE_COLUMNS = 10
CUBE_ROWS = 6
CUBE_COUNT = CUBE_COLUMNS * CUBE_ROWS
CUBE_SIZE = 0.145
SOURCE_COLUMN_SPACING = 0.165
SOURCE_ROW_SPACING = 0.195
PAD_COLUMN_SPACING = 0.315
PAD_ROW_SPACING = 0.405

# 12 groups, 5 cubes per group. Groups launch at regular intervals.
GROUP_SIZE = 5
FIRST_LAUNCH_FRAME = 30
GROUP_INTERVAL_FRAMES = 22
CUBE_INTERVAL_FRAMES = 3
FRAMES_TO_PORT = 12
FRAMES_TO_GPU_LANE = 30
FRAMES_TO_PAD = 45
FLOW_EXIT_X = 10.0
FLOW_EXIT_SPEED_PER_FRAME = 0.18

# Animation output.
OUTPUT_DIR = "/home/user/projects/blender/render_vB"
BLEND_FILE = "/home/user/projects/blender/work_transfer_vB.blend"
RENDER_ANIMATION_AFTER_BUILD = ("--render" in sys.argv)

# Camera: fixed aim, slow dolly in only.
CAMERA_START = (0.0, -23.0, 7.8)
CAMERA_END = (0.0, -21.6, 7.8)
CAMERA_TARGET = (0.0, 0.0, 0.95)
CAMERA_LENS = 60
DOF_FSTOP = 6.3

# Eevee quality settings.
EEVEE_SAMPLES = 64
USE_COMPOSITOR_GLOW = True

# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def srgb_channel_to_linear(value):
    value = value / 255.0
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4

def hex_rgb(hex_value):
    clean = hex_value.replace("#", "")
    return tuple(srgb_channel_to_linear(int(clean[i:i+2], 16)) for i in (0, 2, 4))

def set_if_present(owner, name, value):
    if owner is not None and hasattr(owner, name):
        try:
            setattr(owner, name, value)
        except Exception:
            pass

def make_surface_material(name, color_hex, metallic=0.0, roughness=0.45,
                          emission_hex=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*hex_rgb(color_hex), 1.0)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    shader = nodes.new("ShaderNodeBsdfPrincipled")
    shader.inputs["Base Color"].default_value = (*hex_rgb(color_hex), 1.0)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    coat = shader.inputs.get("Coat Weight")
    if coat:
        coat.default_value = 0.22
    if emission_hex:
        emission_color = shader.inputs.get("Emission Color") or shader.inputs.get("Emission")
        if emission_color:
            emission_color.default_value = (*hex_rgb(emission_hex), 1.0)
        strength = shader.inputs.get("Emission Strength")
        if strength:
            strength.default_value = emission_strength
    mat.node_tree.links.new(shader.outputs["BSDF"], output.inputs["Surface"])
    return mat

def make_emission_material(name, color_hex, strength=1.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*hex_rgb(color_hex), 1.0)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.name = "Glow"
    emission.inputs["Color"].default_value = (*hex_rgb(color_hex), 1.0)
    emission.inputs["Strength"].default_value = strength
    mat.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return mat

def action_fcurves(action):
    # Blender 4.x exposes Action.fcurves directly. Blender 5.3 uses layered
    # Actions; keyframe_insert still works there, so leave its default Bezier
    # interpolation untouched when the legacy collection is not present.
    try:
        return list(action.fcurves)
    except Exception:
        return []

def animate_emission_strength(mat, key_values):
    node = mat.node_tree.nodes.get("Glow")
    if node is None:
        node = next((n for n in mat.node_tree.nodes if n.type == "EMISSION"), None)
    if node is None:
        return
    strength_input = node.inputs.get("Strength")
    if strength_input is None:
        return
    for frame, strength in key_values:
        strength_input.default_value = strength
        strength_input.keyframe_insert(data_path="default_value", frame=frame)
    if mat.node_tree.animation_data and mat.node_tree.animation_data.action:
        for fc in action_fcurves(mat.node_tree.animation_data.action):
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"

def make_box(name, location, dimensions, material, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(material)
    if bevel > 0:
        modifier = obj.modifiers.new("Soft machined edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        modifier.profile = 0.5
        normal = obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
        normal.keep_sharp = True
    return obj

def make_area_light(name, location, target, color_hex, energy, size):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.name = name + "_Data"
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.data.color = hex_rgb(color_hex)
    light.rotation_euler = (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
    return light

def set_linear_animation(obj):
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in action_fcurves(obj.animation_data.action):
        for key in fc.keyframe_points:
            key.interpolation = "BEZIER"
            key.handle_left_type = "AUTO_CLAMPED"
            key.handle_right_type = "AUTO_CLAMPED"

def key_location(obj, frame, location):
    obj.location = location
    obj.keyframe_insert(data_path="location", frame=frame)

# ---------------------------------------------------------------------------
# CLEAN SCENE AND RENDER SETTINGS
# ---------------------------------------------------------------------------

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    # Remove orphaned data from the factory scene; new materials are created below.
    pass

scene = bpy.context.scene
scene.frame_start = FRAME_START
scene.frame_end = FRAME_END
scene.render.fps = FPS
scene.render.fps_base = 1.0
scene.render.resolution_x = RESOLUTION_X
scene.render.resolution_y = RESOLUTION_Y
scene.render.resolution_percentage = RESOLUTION_PERCENT
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.film_transparent = False
scene.render.filepath = OUTPUT_DIR + "/frame_"
scene.render.use_file_extension = True

# Blender 4.x uses BLENDER_EEVEE_NEXT in newer 4.x releases; 5.3 exposes BLENDER_EEVEE.
available_engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
if "BLENDER_EEVEE_NEXT" in available_engines:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
elif "BLENDER_EEVEE" in available_engines:
    scene.render.engine = "BLENDER_EEVEE"
else:
    scene.render.engine = "CYCLES"

if hasattr(scene, "eevee"):
    set_if_present(scene.eevee, "taa_render_samples", EEVEE_SAMPLES)
    set_if_present(scene.eevee, "taa_samples", EEVEE_SAMPLES)

scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0

# Dark world and dark seamless ground.
world = bpy.data.worlds.new("Midnight graphite world") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (*hex_rgb(WORLD_HEX), 1.0)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.22

# ---------------------------------------------------------------------------
# MATERIALS
# ---------------------------------------------------------------------------

mat_body = make_surface_material("Cool graphite | housing", BODY_HEX, 0.72, 0.32)
mat_metal = make_surface_material("Satin silver | machined edges", METAL_HEX, 0.78, 0.26)
mat_dark = make_surface_material("Deep graphite | recessed panels", DARK_METAL_HEX, 0.55, 0.36)
mat_panel = make_surface_material("Blackened steel | interior", PANEL_HEX, 0.38, 0.4)
mat_floor = make_surface_material("Midnight ground", WORLD_HEX, 0.0, 0.92)
mat_work = make_surface_material("WORK | luminous green", GREEN_HEX, 0.28, 0.23,
                                 emission_hex=GREEN_HEX, emission_strength=1.2)
mat_cpu_glow = make_emission_material("CPU | subtle green core light", GREEN_HEX, 0.38)
mat_cpu_core = make_emission_material("CPU | soft core panel", GREEN_HEX, 0.055)
mat_chip_edge = make_emission_material("GPU | edge illumination", GREEN_HEX, 0.03)
mat_pad_base = make_surface_material("GPU | dark socket", "252D35", 0.48, 0.34)
mat_pad_glow = make_emission_material("GPU | activated work cells", GREEN_HEX, 0.015)
mat_screw = make_surface_material("Fasteners | brushed titanium", "7D8791", 0.82, 0.23)

# ---------------------------------------------------------------------------
# STAGE
# ---------------------------------------------------------------------------

make_box("Infinite dark stage", (0.0, 0.0, -0.22), (200.0, 200.0, 0.18), mat_floor, 0.0)

# A low machined plinth ties the two components together.
make_box("CPU mounting foot", (CPU_CENTER[0], 0.0, 0.045), (3.05, 2.48, 0.14), mat_dark, 0.08)
make_box("GPU mounting foot", (GPU_CENTER[0], 0.0, 0.045), (4.05, 3.15, 0.14), mat_dark, 0.08)

# ---------------------------------------------------------------------------
# CPU: large graphite cube with an open, readable front cavity.
# ---------------------------------------------------------------------------

cpu_x, cpu_y, cpu_z = CPU_CENTER
cpu_w, cpu_d, cpu_h = CPU_SIZE
make_box("CPU | graphite outer housing", CPU_CENTER, CPU_SIZE, mat_body, 0.14)

# Recessed dark face and a machined four-sided front aperture frame.
make_box("CPU | recessed inner face", (cpu_x, -cpu_d/2 - 0.015, cpu_z),
         (2.43, 0.075, 2.43), mat_panel, 0.075)
make_box("CPU | softly energized inner core", (cpu_x, -cpu_d/2 - 0.105, cpu_z),
         (2.12, 0.018, 2.08), mat_cpu_core, 0.035)

front_y = -cpu_d/2 - 0.12
frame_w = 0.17
make_box("CPU | front frame top", (cpu_x, front_y, cpu_z + 1.32),
         (2.80, 0.16, frame_w), mat_metal, 0.045)
make_box("CPU | front frame bottom", (cpu_x, front_y, cpu_z - 1.32),
         (2.80, 0.16, frame_w), mat_metal, 0.045)
make_box("CPU | front frame left", (cpu_x - 1.32, front_y, cpu_z),
         (frame_w, 0.16, 2.80), mat_metal, 0.045)
make_box("CPU | front frame right", (cpu_x + 1.32, front_y, cpu_z),
         (frame_w, 0.16, 2.80), mat_metal, 0.045)

# Inner rails and low-intensity green guides make the chamber feel energized.
make_box("CPU | inner top rail", (cpu_x, front_y - 0.025, cpu_z + 1.12),
         (2.28, 0.035, 0.035), mat_dark, 0.012)
make_box("CPU | inner bottom rail", (cpu_x, front_y - 0.025, cpu_z - 1.12),
         (2.28, 0.035, 0.035), mat_dark, 0.012)
for side in (-1, 1):
    guide = make_box("CPU | soft green side guide",
                     (cpu_x + side*1.10, front_y - 0.055, cpu_z),
                     (0.025, 0.025, 1.85), mat_cpu_glow, 0.008)
    guide.name += " L" if side < 0 else " R"

# Four small face fasteners; purely geometric, no markings.
for sx in (-1, 1):
    for sz in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32, radius=0.055, depth=0.035,
            location=(cpu_x + sx*1.20, front_y - 0.10, cpu_z + sz*1.20),
            rotation=(math.radians(90), 0, 0))
        screw = bpy.context.object
        screw.name = "CPU | recessed titanium fastener"
        screw.data.materials.append(mat_screw)
        bevel = screw.modifiers.new("Fastener edge bevel", "BEVEL")
        bevel.width = 0.008
        bevel.segments = 2

# CPU top edge details.
make_box("CPU | top edge highlight", (cpu_x, 0.0, cpu_z + 1.425),
         (1.95, 0.035, 0.018), mat_metal, 0.008)

# ---------------------------------------------------------------------------
# GPU: compact metallic slab with 60 separately addressable work sockets.
# ---------------------------------------------------------------------------

gpu_x, gpu_y, gpu_z = GPU_CENTER
gpu_w, gpu_d, gpu_h = GPU_SIZE
make_box("Graphics chip | lower graphite slab", GPU_CENTER, GPU_SIZE, mat_body, 0.12)
make_box("Graphics chip | satin top deck",
         (gpu_x, gpu_y, gpu_z + 0.34), (3.63, 2.78, 0.12), mat_metal, 0.075)
make_box("Graphics chip | recessed work surface",
         (gpu_x, gpu_y, gpu_z + 0.414), (3.43, 2.58, 0.045), mat_dark, 0.045)

# Fine green perimeter traces. Their glow increases as work reaches the chip.
edge_z = gpu_z + 0.445
edge_parts = [
    ((gpu_x, gpu_y - 1.22, edge_z), (3.25, 0.018, 0.012)),
    ((gpu_x, gpu_y + 1.22, edge_z), (3.25, 0.018, 0.012)),
    ((gpu_x - 1.62, gpu_y, edge_z), (0.018, 2.38, 0.012)),
    ((gpu_x + 1.62, gpu_y, edge_z), (0.018, 2.38, 0.012)),
]
for idx, (loc, dims) in enumerate(edge_parts):
    make_box("GPU | luminous perimeter trace %02d" % idx, loc, dims, mat_chip_edge, 0.004)

# Six quiet routing lanes connect the incoming stream to the activation pads.
for row in range(CUBE_ROWS):
    lane_y = gpu_y - ((CUBE_ROWS - 1) * PAD_ROW_SPACING)/2 + row*PAD_ROW_SPACING
    make_box("GPU | routing trace %02d" % row,
             (gpu_x, lane_y, gpu_z + 0.445),
             (3.05, 0.012, 0.009), mat_chip_edge, 0.003)

# Create pads and glow cells in a 10 x 6 grid.
pad_records = []
pad_start_x = gpu_x - ((CUBE_COLUMNS - 1) * PAD_COLUMN_SPACING)/2
pad_start_y = gpu_y - ((CUBE_ROWS - 1) * PAD_ROW_SPACING)/2
pad_z = gpu_z + 0.46
for row in range(CUBE_ROWS):
    for col in range(CUBE_COLUMNS):
        idx = row*CUBE_COLUMNS + col
        px = pad_start_x + col*PAD_COLUMN_SPACING
        py = pad_start_y + row*PAD_ROW_SPACING
        make_box("GPU | socket %02d" % (idx+1),
                 (px, py, pad_z), (0.205, 0.205, 0.035), mat_pad_base, 0.025)
        glow = make_box("GPU | activated pad %02d" % (idx+1),
                        (px, py, pad_z + 0.022), (0.125, 0.125, 0.012), mat_pad_glow, 0.018)
        # Each pad lights permanently at the instant its cube reaches it.
        pad_records.append((idx, glow, px, py))

# ---------------------------------------------------------------------------
# WORK CUBES: 60 cubes start inside the CPU and stream across the GPU.
# Each passing cube activates one pad; the cubes then continue off-frame.
# ---------------------------------------------------------------------------

source_start_x = cpu_x - ((CUBE_COLUMNS - 1) * SOURCE_COLUMN_SPACING)/2
source_start_z = cpu_z - ((CUBE_ROWS - 1) * SOURCE_ROW_SPACING)/2
source_y = -cpu_d/2 - 0.285
lane_start_y = gpu_y - ((CUBE_ROWS - 1) * PAD_ROW_SPACING)/2
target_cube_z = gpu_z + 0.46 + 0.035 + CUBE_SIZE/2

work_cubes = []
for idx in range(CUBE_COUNT):
    row = idx // CUBE_COLUMNS
    col = idx % CUBE_COLUMNS

    src_x = source_start_x + col*SOURCE_COLUMN_SPACING
    src_z = source_start_z + row*SOURCE_ROW_SPACING
    lane_y = lane_start_y + row*PAD_ROW_SPACING

    target_x = pad_start_x + col*PAD_COLUMN_SPACING
    source = (src_x, source_y, src_z)
    port = (cpu_x + 1.57, source_y - 0.02, src_z)
    lane_entry = (gpu_x - 1.95, lane_y, max(target_cube_z + 0.48, 1.05))
    pad = (target_x, lane_y, target_cube_z)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=source)
    cube = bpy.context.object
    cube.name = "WORK cube %02d" % (idx+1)
    cube.dimensions = (CUBE_SIZE, CUBE_SIZE, CUBE_SIZE)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    cube.data.materials.append(mat_work)
    bevel = cube.modifiers.new("Soft luminous cube edges", "BEVEL")
    bevel.width = 0.018
    bevel.segments = 3
    cube.modifiers.new("Weighted face normals", "WEIGHTED_NORMAL")

    # Five cubes launch as a group, with a small internal stagger.
    group_index = idx // GROUP_SIZE
    within_group = idx % GROUP_SIZE
    launch = FIRST_LAUNCH_FRAME + group_index*GROUP_INTERVAL_FRAMES + within_group*CUBE_INTERVAL_FRAMES
    port_frame = launch + FRAMES_TO_PORT
    lane_frame = launch + FRAMES_TO_GPU_LANE
    pad_frame = launch + FRAMES_TO_PAD
    exit_frames = max(18, int((FLOW_EXIT_X - target_x) / FLOW_EXIT_SPEED_PER_FRAME))
    exit_frame = pad_frame + exit_frames

    key_location(cube, launch, source)
    key_location(cube, port_frame, port)
    key_location(cube, lane_frame, lane_entry)
    key_location(cube, pad_frame, pad)
    key_location(cube, exit_frame, (FLOW_EXIT_X, lane_y, target_cube_z))
    set_linear_animation(cube)
    work_cubes.append(cube)

    # Activate the matched GPU pad just as the cube crosses it.
    _, pad_obj, _, _ = pad_records[idx]
    pad_material = mat_pad_glow.copy()
    pad_material.name = "GPU | activated pad material %02d" % (idx+1)
    pad_obj.data.materials.clear()
    pad_obj.data.materials.append(pad_material)
    animate_emission_strength(pad_material, [
        (FRAME_START, 0.015),
        (max(FRAME_START, pad_frame-2), 0.015),
        (pad_frame, 4.2),
        (FRAME_END, 4.2),
    ])

# GPU edge/routing glow ramps up with the overall transfer.
animate_emission_strength(mat_chip_edge, [
    (FRAME_START, 0.025),
    (FIRST_LAUNCH_FRAME, 0.025),
    (FRAME_END-80, 0.85),
    (FRAME_END, 1.0),
])

# ---------------------------------------------------------------------------
# LIGHTING AND CAMERA
# ---------------------------------------------------------------------------

make_area_light("Key | cool softbox", (-4.5, -6.0, 8.0), (-1.0, 0.0, 0.6),
                "E1E8F0", 1350, 7.0)
make_area_light("Rim | cool silver", (1.2, 4.5, 7.0), (-0.5, 0.0, 0.8),
                "C9D7E5", 1700, 5.0)
make_area_light("Fill | soft frontal", (5.0, -7.0, 4.0), (0.5, 0.0, 0.8),
                "AAB8C8", 450, 6.0)
make_area_light("CPU interior | green bounce", (-4.1, -0.7, 1.55), (-4.1, -1.2, 1.55),
                GREEN_HEX, 28, 1.5)

bpy.ops.object.camera_add(location=CAMERA_START)
camera = bpy.context.object
camera.name = "Camera | slow cinematic dolly"
camera.data.lens = CAMERA_LENS
camera.data.sensor_width = 36
camera.rotation_euler = (Vector(CAMERA_TARGET) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.dof.use_dof = True
camera.data.dof.focus_distance = (Vector(CAMERA_TARGET) - camera.location).length
camera.data.dof.aperture_fstop = DOF_FSTOP
scene.camera = camera

key_location(camera, FRAME_START, CAMERA_START)
key_location(camera, FRAME_END, CAMERA_END)
set_linear_animation(camera)
# Rotation is intentionally not animated: the camera performs a gentle dolly only.

# ---------------------------------------------------------------------------
# SUBTLE COMPOSITOR GLOW
# ---------------------------------------------------------------------------

if USE_COMPOSITOR_GLOW:
    try:
        # Blender 4.x has scene.node_tree; Blender 5.3 moved the compositor
        # tree to scene.compositing_node_group.
        if hasattr(scene, "node_tree"):
            scene.use_nodes = True
            compositor_tree = scene.node_tree
        else:
            compositor_tree = bpy.data.node_groups.new(
                "Work transfer | compositor", "CompositorNodeTree")
            scene.compositing_node_group = compositor_tree
        nodes = compositor_tree.nodes
        nodes.clear()
        render_layers = nodes.new("CompositorNodeRLayers")
        glare = nodes.new("CompositorNodeGlare")
        if glare.inputs.get("Type"):
            # Blender 5.x uses a menu socket; 4.x uses glare_type.
            glare.inputs["Type"].default_value = "Fog Glow"
            glare.inputs["Quality"].default_value = "High"
            glare.inputs["Threshold"].default_value = 1.2
            glare.inputs["Size"].default_value = 0.62
            glare.inputs["Strength"].default_value = 0.78
        else:
            glare.glare_type = "FOG_GLOW"
            set_if_present(glare, "quality", "HIGH")
            set_if_present(glare, "threshold", 1.2)
            set_if_present(glare, "size", 8)
        compositor_tree.links.new(render_layers.outputs["Image"], glare.inputs["Image"])
        if hasattr(scene, "node_tree"):
            composite = nodes.new("CompositorNodeComposite")
            compositor_tree.links.new(glare.outputs["Image"], composite.inputs["Image"])
        else:
            # The Blender 5.x scene compositor takes its final image from a
            # CompositorNodeTree group output rather than a Composite node.
            compositor_tree.interface.new_socket(
                name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            group_output = nodes.new("NodeGroupOutput")
            group_output.is_active_output = True
            compositor_tree.links.new(glare.outputs["Image"], group_output.inputs["Image"])
    except Exception as exc:
        print("Compositor glow skipped:", exc)

# ---------------------------------------------------------------------------
# SAVE, SET INITIAL FRAME, AND OPTIONAL PNG SEQUENCE RENDER
# ---------------------------------------------------------------------------

os.makedirs(OUTPUT_DIR, exist_ok=True)
scene.frame_set(FRAME_START)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_FILE)
print("BUILT_SCENE:", BLEND_FILE)
print("ANIMATION:", FRAME_START, "to", FRAME_END, "|", FPS, "fps |", DURATION_SECONDS, "seconds")
print("WORK_CUBES:", len(work_cubes), "| GPU_PADS:", len(pad_records))
print("RENDER_OUTPUT:", OUTPUT_DIR)

if RENDER_ANIMATION_AFTER_BUILD:
    scene.render.filepath = OUTPUT_DIR + "/frame_"
    bpy.ops.render.render(animation=True)
    print("PNG_SEQUENCE_RENDER_COMPLETE:", OUTPUT_DIR)
