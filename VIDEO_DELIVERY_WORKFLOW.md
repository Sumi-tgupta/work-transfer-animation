# Reusable 3D Animation Production & Delivery Workflow

This file records the default workflow for future 3D animation requests in this project.

## Core expectation

The primary deliverable is a **finished, playable MP4 video**. The editable Blender scene and source scripts are supporting deliverables. Never describe a still image, PNG sequence, or unrendered project as a completed animation.

The user wants a **variety of distinct 3D animations**. Each new brief should get its own visual direction, camera treatment, palette, motion language, scene design, and pacing. Do not keep reusing the CPU-to-GPU scene, dark graphite stage, lime cubes, or its composition unless the new brief calls for those elements.

## Non-negotiable delivery preferences

- **Do not show preview images, screenshots, contact sheets, or intermediate frames** unless the user specifically asks for them.
- **Do not pause for preview approval.** Proceed from the brief to the complete final render.
- Prioritize the MP4 link in the handoff; include the editable `.blend` file and source script as additional deliverables.
- Upload the finished MP4 to the user's GitHub repository when connected/authorized and provide a direct link that opens/plays it.
- Verify the MP4 actually decodes/plays before sharing it, and verify the GitHub upload remotely.
- Give honest progress updates when rendering takes time. Never call an unfinished render complete.
- Memory may be disabled in the project; treat this checked-in workflow as the reusable instruction record.

## Production workflow

1. **Understand the brief and choose a creative direction.**
   - Identify subject, purpose, audience, platform/aspect ratio, target duration, and required actions/story beats.
   - Choose a visual style that serves the brief: cinematic realism, product visualization, stylized/low-poly, abstract motion graphics, technical/scientific, industrial, architecture, character animation, simulation, or seamless loop.
   - Bring variety across projects. Do not default every project to the same palette, camera, lighting, composition, or object style.
   - Respect explicit constraints. Do not add text, logos, narration, music, or sound effects unless requested.

2. **Plan and build without a preview approval gate.**
   - Translate the brief into timed beats or a storyboard.
   - Decide camera, framing, focal length/depth of field, lighting, materials, environment, animation curves, and transitions.
   - Use sensible defaults when details are missing. Ask only when an essential creative or delivery constraint cannot reasonably be inferred.
   - Do not present preview renders to the user by default; internal technical checks may be performed silently.

3. **Build an editable Blender project.**
   - Prefer a self-contained, parameterized Blender Python script with comments and key scene settings grouped near the top.
   - Save the editable Blender project and scene-generation script.
   - Keep object names, collections, materials, animation timing, and parameters understandable.
   - Use the Blender/Eevee version available; make scripts version-aware where practical.
   - Keep final delivery settings distinct from temporary test settings.

4. **Render the complete video.**
   - Default target unless specified otherwise: MP4 (H.264), 1920x1080, 30 fps, requested duration and aspect ratio.
   - Render the complete timeline. Prefer genuine frame-by-frame rendering. Use interpolation only when appropriate and disclose it.
   - Do not stop at a PNG sequence or test render. Encode the finished video to MP4.
   - Do not silently reduce resolution, samples, frame rate, or quality. If compute limits force a compromise, explain it and choose the best practical result.
   - Preserve the editable Blender scene at intended final settings.

5. **Validate the final MP4.**
   - Confirm the MP4 exists, contains video, decodes without errors, and has intended duration, dimensions, frame rate, and frame count (for example with ffprobe and a full ffmpeg decode pass).
   - Check start, middle, and end internally without showing screenshots/previews unless requested.
   - Confirm the final frame is not cut off and playback reaches the intended end.
   - Do not say "uploaded" or "ready" until rendering, encoding, validation, and remote upload verification have succeeded.

6. **Publish and hand off.**
   - Upload the playable MP4 to the user's public GitHub repository when connected/authorized.
   - Include the editable `.blend`, source scene script, and useful render script/README.
   - Put a prominent **Watch / Play MP4** link at the top of the README.
   - Verify each uploaded file is present on GitHub and provide the direct repository video page (and raw MP4 link when useful).
   - Present the MP4 first, then the editable project and source files. Keep the handoff simple.

## Suggested project structure

- README.md — overview and prominent video link
- project_name.mp4 — final playable MP4
- project_name.blend — editable Blender project
- project_name.py — self-contained scene-generation script
- render_project_name.py — optional final render script

Use a distinct descriptive project name for each new animation. Keep earlier projects intact unless the user asks to revise or replace them.

## Communication rules

- State exactly what is complete and what is not.
- Never imply rendering is happening in the background unless an actual render process has been started and checked.
- Do not make the user chase a project file when they asked for a video.
- If a render is incomplete, say so plainly and give a truthful progress update.
- Never show previews or stop for preview approval by default.
- Ask for the user's next brief/changes when appropriate and create a different visual treatment when needed.
