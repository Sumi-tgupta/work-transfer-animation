# Standard Blender Scene Setup Guide

Use this as the default technical setup for new 3D animation shots in this project. Apply the user's per-shot creative brief on top of these defaults. Do not carry over the previous CPU/GPU scene's subject or visual concept unless requested.

## Scene initialization
- Blender 4.x
- Start from a new empty scene.
- Units: Metric; Unit Scale 1.
- Frame rate: 30 fps.
- Resolution: 1920 × 1080 at 100%.
- Render engine: Eevee.
- Eevee render samples: 64.
- Motion blur: enabled; shutter 0.5.
- View transform: AgX.
- Compositor: Glare node, Fog Glow, threshold 1.0, size 6, to create emissive glow.
- Output: PNG sequence to `//render/<shot_name>/`.

## World and floor
- World color: #0B0D10, strength 1.
- Floor: plane 60 × 60 m at z = 0.
- Floor material: Principled BSDF; base color #0B0D10; roughness 0.35.

## Standard materials
- GREY: Principled BSDF; base #8A8F98; metallic 0.3; roughness 0.4.
- GLASS: GREY base with alpha 0.25; blend mode Alpha Hashed; roughness 0.2. Check Blender 4.x material/render compatibility and use the closest supported Eevee transparency setting without changing the intended appearance.
- GREEN_WORK: Emission #76B900; strength 4.

## Lighting
- Area light named exactly `Key`: position (5, -8, 9), size 6 m, power 800 W, white, aimed at origin.
- Area light named exactly `Rim`: position (-7, 6, 5), size 4 m, power 400 W, color #BFD4FF, aimed at origin.

## Camera and focus
- Camera named exactly `Cam`.
- Sensor size: 36 mm.
- Depth of field enabled; f-stop 2.8.
- Focus object: Empty named exactly `Look`.
- Animation interpolation: Bezier ease-in/ease-out by default. Use Linear only when the user explicitly requests it.

## Naming and content rules
- No add-ons.
- No text or logos inside the 3D scene.
- Name every object exactly as the user specifies. Do not silently rename user-specified objects. For standard rig elements, use the names above.
- Keep the scene editable and organize objects/materials clearly.
- This setup is a technical baseline, not a fixed creative style. Different animations should have distinct subjects, visual languages, palettes, materials, camera treatments, and pacing as their briefs require.

## Mandatory preview approval gate
1. Build the complete scene and animation.
2. Render frame 1 as a still.
3. Render the middle frame as a still (use the midpoint of the actual frame range).
4. Show both stills to the user for review.
5. STOP. Do not render the full sequence until the user explicitly approves the previews.
6. If the user requests changes, make them and render updated frame-1 and midpoint stills; wait for approval again.
7. Only after explicit approval, render the full PNG sequence.
8. Encode the final playable video (normally H.264 MP4) and validate duration, resolution, frame rate, and playback. Deliver the video first, with the editable .blend and scripts as supporting files.

## Delivery expectations
- The finished playable video is the primary deliverable, not merely a .blend, script, or PNG sequence.
- Default final target: 1920 × 1080, 30 fps, unless the user specifies otherwise.
- If hardware constraints require a compromise, explain it before treating the render as final. Never claim native 1080p if the source was rendered smaller and upscaled.
- Publish the MP4 and supporting project files to the connected public GitHub repository when authorized; verify remote files before sharing links.

## Memory and reuse
This guide is stored in the project's GitHub repository so it can be consulted for future work. Project chat memory may not be enabled; do not claim persistent ChatGPT memory was changed.
