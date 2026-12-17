WORK TRANSFER — VERSION B

Project: /home/user/projects/blender/work_transfer_vB.blend
Builder: /home/user/projects/blender/work_flow_animation.py
Preview (mid-action): /home/user/projects/blender/preview_vB_frame_200_v2.png
Preview (final): /home/user/projects/blender/preview_vB_final.png
PNG sequence folder: /home/user/projects/blender/render_vB/

Animation settings
- Eevee renderer (version-aware Eevee engine selection)
- 1920 x 1080, 30 fps, frames 1-420 (14 seconds)
- PNG image sequence
- 60 luminous green work cubes in 12 groups of 5
- Six transfer lanes across the graphics chip; 60 pads activate and stay lit
- All cubes continue past the chip and clear the frame
- Slow dolly-only camera move, shallow depth of field, dark graphite stage

Build or rebuild the scene:
  /home/user/.local/bin/blender -b --python /home/user/projects/blender/work_flow_animation.py

Render the full PNG sequence (can take a long time on this CPU-only Box):
  /home/user/.local/bin/blender -b /home/user/projects/blender/work_transfer_vB.blend -t 4 -s 1 -e 420 -a

The full scene is saved with 1920x1080 output and a 64-sample Eevee setting.
For a quicker test render, reduce EEVEE_SAMPLES in the script and/or set a lower
resolution percentage in the Render properties before rendering.
