# Work Transfer — Version B

**[▶ Watch the 14-second animation (MP4)](./work_transfer_vB_animation.mp4)**

A dark, cinematic 3D animation showing 60 luminous green work cubes streaming from a large CPU block into a smaller graphics chip. The chip's activation pads light up as work arrives, while the cubes continue flowing past it and out of frame.

![Mid-animation frame](./preview_vB_frame_200_v2.png)

![Final frame](./preview_vB_final.png)

## Animation details

- Duration: 14 seconds
- Delivery: H.264 MP4, 1280 × 720, 30 fps
- Scene: Blender Eevee, editable 1920 × 1080 project
- 60 work cubes, launched in 12 groups of 5
- 60 chip activation pads that light independently and stay lit
- Slow dolly-only camera move, shallow depth of field, dark graphite background
- The MP4 was rendered from 640 × 360 source frames in the CPU-only render environment, then motion-interpolated to 30 fps and upscaled to 720p. The editable Blender scene remains configured at 1920 × 1080.

## Project files

- `work_transfer_vB_animation.mp4` — playable video
- `work_transfer_vB.blend` — editable Blender scene
- `work_flow_animation.py` — self-contained scene-generation script
- `render_animation_final.py` — render script used to make the MP4 source sequence
- `README_work_transfer_vB.txt` — setup and render notes
- `preview_vB_frame_200_v2.png` — mid-action still
- `preview_vB_final.png` — final-frame still
