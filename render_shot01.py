import bpy, os, time

root = os.path.dirname(os.path.abspath(__file__))
for variant, end in [('shot01a', 420), ('shot01b', 480)]:
    path = os.path.join(root, variant + '.blend')
    bpy.ops.wm.open_mainfile(filepath=path)
    scene = bpy.context.scene
    outdir = os.path.join(root, 'render', variant)
    os.makedirs(outdir, exist_ok=True)
    start = 1
    while os.path.exists(os.path.join(outdir, f'frame_{start:04d}.png')):
        start += 1
    scene.frame_start = start
    scene.frame_end = end
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.filepath = os.path.join(outdir, 'frame_')
    scene.render.use_file_extension = True
    print('START_RENDER', variant, 'frames', start, 'to', end, 'samples', scene.eevee.taa_render_samples, flush=True)
    t = time.time()
    bpy.ops.render.render(animation=True)
    print('FINISH_RENDER', variant, 'seconds', round(time.time() - t, 1), flush=True)
