import bpy, os

variant = os.environ['SHOT_VARIANT']
start = int(os.environ['FRAME_START'])
end = int(os.environ['FRAME_END'])
root = os.getcwd()
blend = os.path.join(root, f'{variant}.blend')
outdir = os.path.join(root, 'render', variant)
os.makedirs(outdir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
scene.frame_start = start
scene.frame_end = end
scene.frame_step = 1
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.filepath = os.path.join(outdir, 'frame_')
scene.render.use_file_extension = True
scene.eevee.taa_render_samples = 64
print(f'GITHUB_RENDER_START {variant} frames={start}-{end} samples=64', flush=True)
bpy.ops.render.render(animation=True)
print(f'GITHUB_RENDER_DONE {variant} frames={start}-{end}', flush=True)
