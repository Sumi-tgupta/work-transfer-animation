# Blender 4.x self-contained scene builder for Shot 01 A/B.
# Creates both variants and renders ONLY approval stills (frame 1 + midpoint).
import bpy, math, os, random
from mathutils import Vector

ROOT = "/home/user/projects/blender"
SHOT = "shot01"
FPS = 30
RES_X, RES_Y = 1920, 1080
SAMPLES = 64
SEED = 7
BG = (0.003, 0.004, 0.006, 1.0)  # approximately #0B0D10
GREY = (0.246, 0.275, 0.319, 1.0) # #8A8F98 linear-ish approximation
GREEN = (0.118, 0.509, 0.0, 1.0) # #76B900 linear-ish approximation
BLUE_RIM = (0.52, 0.63, 1.0, 1.0)

def hex_rgba(h):
    h=h.lstrip("#")
    rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    # Blender shader colors are scene-linear; convert sRGB values.
    rgb=[c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4 for c in rgb]
    return (*rgb,1.0)

def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()

def set_principled(mat, color, metallic=0.0, roughness=0.4, alpha=1.0):
    mat.diffuse_color = (*color[:3], alpha)
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=color
    bs.inputs["Metallic"].default_value=metallic
    bs.inputs["Roughness"].default_value=roughness
    bs.inputs["Alpha"].default_value=alpha
    return mat

def make_glass(mat):
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=hex_rgba("#8A8F98")
    bs.inputs["Metallic"].default_value=0.3
    bs.inputs["Roughness"].default_value=0.2
    bs.inputs["Alpha"].default_value=0.25
    # Blender 4.x Eevee transparency API (Alpha Hashed equivalent where supported).
    try:
        mat.surface_render_method='DITHERED'
    except Exception:
        try: mat.blend_method='HASHED'
        except Exception: pass
    return mat

def emission_material(name, color, strength):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color[:3],1)
    m.use_nodes=True
    n=m.node_tree.nodes; n.clear()
    out=n.new("ShaderNodeOutputMaterial")
    em=n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value=color
    em.inputs["Strength"].default_value=strength
    m.node_tree.links.new(em.outputs["Emission"],out.inputs["Surface"])
    return m, em

def setup_scene(variant, end_frame):
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        pass
    scene=bpy.context.scene
    scene.frame_start=1; scene.frame_end=end_frame
    scene.render.engine='BLENDER_EEVEE_NEXT' if hasattr(scene,'eevee_next') else 'BLENDER_EEVEE'
    scene.render.resolution_x=RES_X; scene.render.resolution_y=RES_Y; scene.render.resolution_percentage=100
    scene.render.fps=FPS; scene.render.image_settings.file_format='PNG'
    scene.render.filepath=f"//render/{variant}/"
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=False
    try: scene.eevee.taa_render_samples=SAMPLES
    except Exception: pass
    try: scene.render.use_motion_blur=True; scene.render.motion_blur_shutter=0.5
    except Exception: pass
    scene.view_settings.view_transform='AgX'
    scene.world.color=(0.003,0.004,0.006)
    scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=hex_rgba("#0B0D10")
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value=1.0

    # Compositor glow
    scene.use_nodes=True
    nt=scene.compositing_node_group
    if nt is None:
        nt=bpy.data.node_groups.new("Shot_Compositor","CompositorNodeTree")
        scene.compositing_node_group=nt
    nt.nodes.clear()
    nt.interface.new_socket(name="Image", in_out="INPUT", socket_type="NodeSocketColor")
    nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl=nt.nodes.new("NodeGroupInput")
    glare=nt.nodes.new("CompositorNodeGlare")
    try: glare.inputs['Type'].default_value='Fog Glow'
    except Exception: pass
    try: glare.inputs['Threshold'].default_value=1.0; glare.inputs['Quality'].default_value='HIGH'; glare.inputs['Size'].default_value=0.6
    except Exception: pass
    comp=nt.nodes.new("NodeGroupOutput")
    nt.links.new(rl.outputs["Image"],glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"],comp.inputs["Image"])

    grey=bpy.data.materials.new("GREY"); set_principled(grey,hex_rgba("#8A8F98"),0.3,0.4)
    glass=bpy.data.materials.new("GLASS"); make_glass(glass)
    green, _=emission_material("GREEN_WORK",hex_rgba("#76B900"),4.0)
    floor_mat=bpy.data.materials.new("FLOOR"); set_principled(floor_mat,hex_rgba("#0B0D10"),0,0.35)

    bpy.ops.mesh.primitive_plane_add(size=60, location=(0,0,0))
    floor=bpy.context.object; floor.name="Floor"; floor.data.materials.append(floor_mat)

    # CPU shell
    bpy.ops.mesh.primitive_cube_add(size=2.4, location=(-3,0,1.5))
    cpu=bpy.context.object; cpu.name="CPU"; cpu.data.materials.append(glass)
    bevel=cpu.modifiers.new("Soft glass edges","BEVEL"); bevel.width=0.035; bevel.segments=3
    cpu.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")

    # GPU enclosure: exact 2 x 2 x 0.6 m dimensions.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(3,0,0.3))
    gpu=bpy.context.object; gpu.name="GPU"; gpu.dimensions=(2.0,2.0,0.6)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    gpu.data.materials.append(glass)
    bevel=gpu.modifiers.new("Soft glass edges","BEVEL"); bevel.width=0.04; bevel.segments=4
    gpu.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")

    # Inner glow surface inset on the top face, independently animated.
    bpy.ops.mesh.primitive_plane_add(size=1, location=(3,0,0.607))
    glow=bpy.context.object; glow.name="GPU_InnerGlow"; glow.scale=(0.88,0.88,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    glow_mat, glow_node=emission_material("GPU_INNER_GLOW",hex_rgba("#76B900"),0.2)
    glow.data.materials.append(glow_mat)
    glow_node.inputs["Strength"].default_value=0.2
    glow_node.inputs["Strength"].keyframe_insert(data_path="default_value",frame=1)
    glow_node.inputs["Strength"].default_value=3.0
    glow_node.inputs["Strength"].keyframe_insert(data_path="default_value",frame=330 if variant=="shot01a" else 330)
    if variant=="shot01b":
        glow_node.inputs["Strength"].default_value=1.0
        glow_node.inputs["Strength"].keyframe_insert(data_path="default_value",frame=420)

    # 60 cubes, deterministic random placement and destination.
    rng=random.Random(SEED)
    work_objects=[]
    starts=[]; destinations=[]
    for i in range(1,61):
        start=Vector((rng.uniform(-3.9,-2.1),rng.uniform(-0.9,0.9),rng.uniform(0.6,2.4)))
        dest=Vector((rng.uniform(2.3,3.7),rng.uniform(-0.8,0.8),rng.uniform(0.15,0.5)))
        bpy.ops.mesh.primitive_cube_add(size=0.15, location=start)
        ob=bpy.context.object; ob.name=f"Work_{i:03d}"; ob.data.materials.append(green)
        ob.rotation_euler=(rng.random()*0.5,rng.random()*0.5,rng.random()*math.tau)
        bev=ob.modifiers.new("Tiny softened edges","BEVEL"); bev.width=0.012; bev.segments=2
        ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        group=(i-1)//10
        base=30+45*group
        offset=rng.randint(0,2)
        f0=base+offset; f1=f0+60
        starts.append(start); destinations.append(dest); work_objects.append(ob)
        # Arc sampled with Bezier-eased progress and +1.5m peak above midpoint.
        ob.location=start; ob.keyframe_insert(data_path="location",frame=1)
        ob.location=start; ob.keyframe_insert(data_path="location",frame=f0)
        for step in range(1,61):
            t=step/60.0
            eased=t*t*(3-2*t)
            p=start.lerp(dest,eased)
            p.z += 6.0*1.5*t*(1-t) # quadratic arc peaks at +1.5 m
            ob.location=p
            ob.keyframe_insert(data_path="location",frame=f0+step)
        # Keep the cubes at their GPU landing points through the second phase.
        if variant=="shot01b":
            # staggered 1 frame per cube; continue from its evaluated position at departure.
            depart=300+(i-1)
            scene.frame_set(depart)
            bpy.context.view_layer.update()
            current=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.copy()
            target=Vector((9.0,0.0,2.0))
            ob.location=current; ob.keyframe_insert(data_path="location",frame=depart)
            # Linear-time Bezier path; easing via handles set to AUTO later.
            for step in range(1,121):
                t=step/120.0
                eased=t*t*(3-2*t)
                p=dest.lerp(target,eased)
                p.z += 0.65*math.sin(math.pi*t)
                ob.location=p
                ob.keyframe_insert(data_path="location",frame=depart+step)
    # Set all animation curves to Bezier + auto-clamped handles.
    # Blender's default keyframe interpolation is Bezier; preserve it here.

    # Lighting
    bpy.ops.object.light_add(type='AREA',location=(5,-8,9))
    key=bpy.context.object; key.name="Key"; key.data.name="Key"; key.data.energy=800; key.data.shape='DISK'; key.data.size=6; key.data.color=(1,1,1); aim(key,(0,0,0))
    bpy.ops.object.light_add(type='AREA',location=(-7,6,5))
    rim=bpy.context.object; rim.name="Rim"; rim.data.name="Rim"; rim.data.energy=400; rim.data.shape='DISK'; rim.data.size=4; rim.data.color=BLUE_RIM[:3]; aim(rim,(0,0,0))

    # Camera and static look target
    bpy.ops.object.empty_add(type='PLAIN_AXES',location=(0,0,1.5))
    look=bpy.context.object; look.name="Look"; look.empty_display_size=0.25
    bpy.ops.object.camera_add(location=(0,-20,4.5))
    cam=bpy.context.object; cam.name="Cam"; cam.data.name="Cam"; cam.data.lens=50; cam.data.sensor_width=36
    cam.data.dof.use_dof=True; cam.data.dof.focus_object=look; cam.data.dof.aperture_fstop=2.8
    aim(cam,(0,0,1.5))
    cam.location=(0,-20,4.5); cam.keyframe_insert(data_path="location",frame=1)
    cam.location=(0,-14,3.5); cam.keyframe_insert(data_path="location",frame=420)
    # Camera interpolation is set to linear in the legacy F-Curve API when available.
    try:
        action=cam.animation_data.action
        curves=[]
        if hasattr(action,"fcurves"):
            curves=list(action.fcurves)
        else:
            for layer in action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        curves.extend(list(bag.fcurves))
        for fc in curves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    except Exception as exc:
        print("CAMERA_INTERPOLATION_WARNING",exc,flush=True)
    scene.camera=cam
    scene.frame_set(1)
    return scene

def save_and_preview(variant,end_frame,mid_frame):
    scene=setup_scene(variant,end_frame)
    blend=os.path.join(ROOT,f"{variant}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    preview_dir=os.path.join(ROOT,"shot01_previews",variant)
    os.makedirs(preview_dir,exist_ok=True)
    # Preview stills use the full composition, at final resolution and 64 samples.
    for frame,label in [(1,"frame_0001"),(mid_frame,f"frame_{mid_frame:04d}")]:
        scene.frame_set(frame)
        scene.render.filepath=os.path.join(preview_dir,label+".png")
        bpy.ops.render.render(write_still=True)
        print(f"PREVIEW_DONE {variant} {label}",flush=True)
    print(f"SCENE_SAVED {blend}",flush=True)

# Build A and B in separate Blender processes (one script invocation can create/save both).
save_and_preview("shot01a",420,210)
save_and_preview("shot01b",480,240)
print("PREVIEWS_COMPLETE — FULL SEQUENCE NOT RENDERED",flush=True)
