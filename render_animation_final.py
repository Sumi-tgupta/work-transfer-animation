import bpy, os, time
scene = bpy.context.scene
out_dir = "/home/user/projects/blender/final_frames"
os.makedirs(out_dir, exist_ok=True)
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
scene.render.fps = 10
scene.render.fps_base = 1.0
scene.eevee.taa_render_samples = 1
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.use_file_extension = True
scene.render.use_compositing = True
scene.camera.data.dof.use_dof = True
print("START_FINAL_RENDER_10FPS_SOURCE", flush=True)
t0 = time.time()
sample_index = 0
for frame in range(3, 421, 3):
    sample_index += 1
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(out_dir, f"frame_{sample_index:04d}")
    bpy.ops.render.render(write_still=True)
    print(f"SOURCE_FRAME_COMPLETE {sample_index}/140 original_frame={frame} elapsed={time.time()-t0:.1f}s", flush=True)
print("FINAL_SOURCE_RENDER_COMPLETE", flush=True)
