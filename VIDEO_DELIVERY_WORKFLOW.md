# Reusable 3D Animation Production & Delivery Workflow

This file records the default workflow for future 3D animation requests in this project. Use it as the starting point so the user does not need to repeat delivery instructions every time.

## Core expectation

Deliver a **finished, playable video**, not just a Blender project, Python script, rendered still, or preview. The editable scene and source files are supporting deliverables. Never describe a still image or an unrendered project as a completed animation video.

The user wants a **variety of distinct 3D animations**. Each new brief should get its own visual direction, camera treatment, palette, motion language, scene design, and pacing. Do not keep reusing the CPU-to-GPU scene, dark graphite stage, lime cubes, or its composition unless the new brief calls for those elements.

## Production workflow

1. **Understand the brief and make a creative direction.**
   - Identify the subject, purpose, audience, platform/aspect ratio, target duration, and any required actions or story beats.
   - Choose a visual style that serves that brief. Possible directions include cinematic realism, clean product visualization, stylized/low-poly, abstract motion graphics, technical/scientific visualization, mechanical/industrial animation, architectural/environmental scenes, character animation, simulations, or seamless loops.
   - Bring variety across projects. Do not default every project to the same palette, camera, lighting, composition, or object style.
   - Respect explicit constraints. Do not add text, logos, narration, music, or sound effects unless requested. Treat the old CPU/GPU brief's style constraints as specific to that animation, not global rules.

2. **Plan before building.**
   - Translate the brief into a short sequence of timed beats or a storyboard.
   - Decide camera movement, framing, focal length/depth of field, lighting, materials, environment, animation curves, and transitions.
   - Keep the scene legible and intentional; avoid unnecessary visual clutter.
   - Use sensible defaults when details are missing. Ask only when an essential creative or delivery constraint cannot reasonably be inferred.

3. **Build an editable Blender project.**
   - Prefer a self-contained, parameterized Blender Python script with comments and key scene settings grouped near the top.
   - Save the editable Blender project file and the scene-generation script.
   - Keep object names, collections, materials, animation timing, and parameters understandable.
   - Use the Blender/Eevee version available in the production environment; make scripts version-aware where practical.
   - Keep final delivery settings distinct from temporary preview/test settings.

4. **Preview and quality-check.**
   - Render representative frames at the beginning, middle, key action beats, and end.
   - Inspect composition, animation continuity, clipping, collisions, object visibility, lighting, flicker, and the final hold.
   - Fix issues before the final render. A good still frame does not prove the full animation works.
   - If the scene is too expensive to render, optimize geometry, samples, effects, resolution, or render settings. Do not silently substitute a low-quality proxy for the requested final.

5. **Render an actual video.**
   - Default target, unless the user specifies otherwise: MP4 (H.264), 1920x1080, 30 fps, with the requested duration and aspect ratio.
   - Render the complete timeline. Prefer a genuine frame-by-frame render. Use frame interpolation only when appropriate for the motion and quality, and disclose it.
   - Do not stop at a PNG sequence or preview. Encode the finished video to MP4.
   - If compute limits force a compromise (resolution, samples, frame rate, interpolation, or visual quality), be transparent and choose the best practical result. Never claim a 1080p render if it is actually upscaled from a lower-resolution source.
   - Preserve the editable Blender scene at the intended final settings even when a faster preview/render configuration is used.

6. **Validate the output.**
   - Check that the MP4 exists, has video, opens/decodes, and has the intended duration, dimensions, frame rate, and frame count using tools such as ffprobe.
   - Inspect the encoded result at multiple points, including the start, middle, and end.
   - Confirm the final frame is not accidentally cut off and that the video plays to the intended end.
   - Do not say "uploaded" or "ready" until the upload and remote verification have succeeded.

7. **Publish and hand off.**
   - Upload the playable MP4 to the user's public GitHub repository when connected/authorized.
   - Include the Blender project file, scene script, render script if useful, README, and a small number of useful preview stills.
   - Put a prominent **Watch / Play MP4** link at the top of the README.
   - Verify the MP4 is present on GitHub and provide the direct repository video page plus a raw MP4 link when useful.
   - Also provide the editable source/project link. Clearly distinguish the video from the project file.
   - Give the user the playable video link first. Keep the handoff simple.

## Suggested project structure

- README.md — overview and prominent video link
- video/ or project root — final playable MP4
- project_name.blend — editable Blender project
- project_name.py — self-contained scene-generation script
- render_project_name.py — optional final render script
- previews/ — selected stills for quick inspection

Use a distinct descriptive project name for each new animation. Keep earlier projects intact unless the user asks to revise or replace them.

## Important communication rules

- State what is complete and what is not.
- Never imply rendering is happening in the background unless an actual render process has been started and checked.
- Do not make the user chase a project file when they asked for a video.
- If a render is incomplete, say so plainly and give the most useful real output available.
- Ask for the user's changes/next brief and create a different visual treatment when appropriate.
