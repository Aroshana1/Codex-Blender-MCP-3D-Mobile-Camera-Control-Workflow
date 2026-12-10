# Case study: Nelum Kuluna in Blender

This chapter preserves the tower-specific example from the original project. It shows how the general [reference-based workflow](WORKFLOW.md) was applied to Nelum Kuluna: scene inspection and blockout, crown and shaft, exterior and podium, surroundings, morning lighting, FPV animation, and optional phone camera control. It is an example for learning from, not a requirement or template that limits a new project to a tower.

The later-stage scripts in `scripts/` belong to this particular project and expect its named scenes and checkpoints. A new Blender project should follow `WORKFLOW.md` and write its own scripts and parameters. No original `.blend` file is included here.

## How this project unfolded

The original collaboration began by inspecting the current Blender scene and planning changes before touching existing geometry. Tower work was then advanced through saved stages: blockout, crown petals, glazing and exterior details, materials, and the podium. Later passes developed the environment, trees and buildings, morning sunlight, blue sky, reflective surfaces, controlled horizon mist, and an FPV path. Low-cost image and motion previews informed corrections before longer renders. The requested flight evolved into a fast crown dive, close petal pass, shaft descent, flip, and ground-up finish.

The final workflow added a second camera that could be aimed by Android motion sensors and moved with touch controls over Wi-Fi. Debugging preserved the user's preference for Wi-Fi when USB was unreliable, and the guide records the separate Android pairing code and Blender session PIN, the ADB reconnect step, and the stuck “Enter the PIN…” symptom. That project-specific debugging informed the reusable phone guide; people should still follow its current instructions for their own handset and Android version.

This history is useful as a case study in iteration: inspect first, propose the next bounded stage, preserve checkpoints, view a preview, diagnose a specific mismatch, and only then continue. It is not a requirement that another creator copy tower dimensions, mood, animation length, or environment.

The goal is an editable visual study, not surveyed engineering documentation. Use published measurements only with a recorded source. When a dimension is uncertain, expose it as an adjustable value and label it provisional.

## What you need

- Blender 5.x. The workflow is described for Blender 5.3.
- Several wide, close, aerial, and ground-level photographs of Nelum Kuluna. Keep a note of source and reuse permission.
- FFmpeg only if you want to encode an MP4 after rendering.
- Optional: Android 11+ with Wireless debugging for the mobile camera section.

## Stage 1 — Start a clean file and organize it

1. Open Blender and choose File → New → General.
2. Save immediately as nelum_kuluna_working_001.blend in a new project folder.
3. In Scene Properties → Units choose Metric. Set Unit Scale to 1.0.
4. In the Outliner create collections named Tower, Environment, Lighting, and Cameras. Inside Tower create Shaft, Decks, Crown, Lattice, Antenna, and Podium.
5. Add an Empty object named MODEL_PARAMETERS. Store your chosen overall height and component dimensions as custom properties. Name uncertain values with a PROVISIONAL suffix or note them in the property description.
6. Keep a references folder beside the .blend. Add images as reference objects or image empties, place them in a References collection, and lock that collection against accidental selection.
7. Save another checkpoint before starting geometry.

If you have no verified overall height, begin in normalized units. For example, call the top parameter tower_height_units and use a round blockout scale. That is a modeling coordinate system, not a claim about the real tower. Once a sourced height is chosen, scale the model consistently and update the unit documentation.

## Stage 2 — Make a recognizable blockout

Work in Solid view with a single camera and plain materials.

1. Add a cylinder in the Shaft collection. In Edit Mode, make its base broad and taper the top with one or more ring loops. A smooth lathed profile is also suitable. Keep the shaft as its own mesh and record base/top radii as parameters.
2. Add the podium as a low cylinder or circular building mass. Add a wider torus or shallow cylinder for its roof edge.
3. Add simple cylindrical or toroidal masses for the observation decks at heights taken from your reference comparison. Leave their z positions adjustable.
4. Add a UV sphere for the crown envelope. Scale it into the photographed lotus silhouette. Use its radius and vertical scale as provisional parameters.
5. Add a narrow tapered cylinder above the crown for the antenna.
6. Use a side orthographic view and a long-lens camera view to compare the overall silhouette with the widest, least distorted reference. Adjust proportions before adding detail.
7. Save as nelum_kuluna_blockout_002.blend. Keep the first checkpoint.

Do not spend time on lattice, window mullions, small ledges, or environment assets until the outline reads as a tower.

## Stage 3 — Build the crown as reusable parts

The crown has overlapping petal-like forms, supporting ribs, and glazed or clad panels. The full tier count around the structure may not be proven by a few photographs, so make it a parameter.

1. Add a UV sphere, edit its vertices into one long curved petal form, and keep its object origin at the tower axis. Shape a pointed tip with proportional editing. Use the references to decide the curvature and width.
2. Place the petal on the crown envelope. Set the 3D Cursor at the tower axis and choose the 3D Cursor as the pivot point. Use Alt+D for linked duplicates and rotate them around Z to create a provisional radial ring.
3. Build a second petal tier with a vertical offset and a half-step angular offset. Keep each tier in its own collection. Adjust count and offset after checking front and oblique reference views.
4. Keep a single editable master petal per tier. If you use linked duplicates, editing the master updates the repeated parts.
5. Add a small number of ribs as Bezier curves following the petal edges and crown silhouette. Set a modest bevel depth. Duplicate or array them with the same radial pattern.
6. Add a simpler inset surface for the cladding/glazing panels. Keep those surfaces separate from the ribs so materials and panel layout remain editable.
7. Add the lower green calyx transition and the service core from distinct meshes. Add antenna platforms as separate rings.
8. Save as nelum_kuluna_crown_003.blend.

Do not pick a precise petal count because a script used it. Compare the count to available photographs and keep it adjustable until there is a crown drawing or a reliable count.

## Stage 4 — Finish the tower exterior

1. Refine the tapered shaft with enough horizontal profile rings to match the silhouette, but keep the mesh resolution modest.
2. Add deck floors, thin parapets, railings, and visible platform transitions from repeated curve or mesh components.
3. Add podium glazing as a curved surface or repeated window bays. Give it separate mullions, floor bands, entrance, and roof trim.
4. For repeated members use linked duplicates, Array modifiers, curves, or Geometry Nodes. Avoid making thousands of unique meshes.
5. Name objects by function. Keep object origins useful for radial duplication and edits.
6. Use separate materials for green shaft, green calyx, rose crown panels, ribs, glazing, and metal.
7. Save as nelum_kuluna_exterior_004.blend.

Use close-up references for detail placement, but do not infer hidden engineering connections from a single view.

## Stage 5 — Add the surroundings from scratch

Build only the parts the camera needs to see. Use your own map data if geographic accuracy matters; otherwise document the scene as approximate.

1. Create a large ground plane or shallow terrain mesh in the Environment collection.
2. Draw the lake shoreline from your chosen aerial reference with a Bezier curve. Fill a separate mesh for the water. Keep shore and road placement adjustable.
3. Make the access plaza from paving sections, seams, steps, and a clear entrance area. Add roads as separate meshes so they do not overlap the water.
4. Create a reusable building module: a box or extruded footprint, separate floors, window recesses, balcony slabs, roof parapet, and a few rooftop service shapes. Make several linked variants with different heights and widths.
5. Create a tree asset from a tapered trunk, a few branches, and clusters of leaf meshes. Make multiple linked canopy variants. Use palms only where supported by the references or as general tropical context.
6. Distribute buildings and trees in irregular groups. Vary scale and material. Leave camera corridors open and avoid placing trees inside the tower/plaza silhouette.
7. Add selected close-range details that will appear in camera: benches, bollards, lamps, planters, cars, road markings, and paving joints. Keep them in collections for easy density adjustment.
8. Save as nelum_kuluna_environment_005.blend.

A single square patch of grass repeated across the ground looks artificial. Use irregular patch boundaries, several grass/soil materials, subtle world-space texture and bump, and a few larger planting beds. Avoid scattering fine geometry across the entire city; concentrate it near the camera.

## Stage 6 — Materials and morning light

1. Use Principled materials with restrained roughness and metallic values. Rose-colored panels can be glossy, but retain visible color under a highlight. Green cladding should have broad soft reflections.
2. Make water with a dark teal base, low roughness, and subtle bump. Test it at the actual camera angle.
3. Add a Sun light. Set a low morning elevation and warm-neutral color. Rotate it to create a visible highlight on the crown and a long but readable ground shadow.
4. In World Properties use nodes. Create a gradient from a warm pale horizon to a blue upper sky. Keep the top of the sky blue to match the sunlight; avoid making the entire environment orange.
5. Add soft clouds with a noise mask or a cloud texture. Keep cloud contrast low enough that the tower remains the focus.
6. Add a world-visible sun disc only if its direction matches the Sun light.
7. Add a large volume mesh with Volume Scatter for distant haze. Use a distance mask so the near tower and plaza stay clear and density rises toward the horizon. Expose start distance, full-mist distance, height range, and density as settings.
8. Save as nelum_kuluna_morning_light_006.blend.

Check both the wide ground view and the crown close-up. Lower exposure or sun energy if reflections clip to white. In the viewport use Rendered shading to see the sky and volumetric mist; Solid shading is faster but does not show the volume.

## Stage 7 — Create and animate the FPV camera

1. Add a camera in Cameras. Use a wide lens suitable for an action-camera view and keep depth of field subtle or disabled for broad environmental readability.
2. At frame 1 set a site approach pose and insert Location/Rotation keyframes.
3. Add poses for the shaft climb, crown orbit, petal close pass, vertical drop, flip, and ground-up finale. Choose poses from references and the desired motion, not from another project's camera coordinates.
4. For a 46-second delivery at 24 fps, set the timeline to frames 1–1,104. Change duration and frame end together if you choose a different length.
5. In the Graph Editor adjust Bezier handles for smooth acceleration and braking. Avoid sudden keyframe direction changes. Scrub for framing, speed, and horizon roll.
6. For a flip, rotate around the camera's local viewing axis over a short interval while maintaining a clear position path. Review the interpolated frames closely.
7. Keep the camera object and its data editable. Save a camera checkpoint before tuning motion blur.
8. Enable motion blur only after camera movement reads well. Start with a short shutter (around 0.3–0.5 frames) and compare a still and a short motion preview.
9. Save as nelum_kuluna_fpv_007.blend.

No sampled clearance check proves collision avoidance. This is a visual camera path, not a real drone flight plan.

## Stage 8 — Preview, render, and encode

1. Make low-cost stills at the opening, shaft, crown, orbit, and finale. Check the sky, mist falloff, highlight detail, ground texture, and whether environment props enter frame cleanly.
2. Render a short motion preview with the intended motion blur.
3. Choose Eevee for quick iteration or Cycles for a slower path-traced result. Record render samples, denoising, resolution, frame range, and color management.
4. Render a numbered PNG sequence into a new folder. Write progress to a file and skip valid existing frames so an interrupted render can resume.
5. For 46 seconds at 24 fps, expect 1,104 frames. At 1920x1080, storage and render time can be substantial; estimate from a small preview before starting.
6. Encode with FFmpeg after all frames complete:

    ffmpeg -framerate 24 -start_number 1 -i "renders/%04d.png" -frames:v 1104 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart Nelum_Kuluna_FPV_46s_1080p.mp4

7. Check with ffprobe for resolution, frame rate, frame count, and duration. Decode the result once and play it through before deleting any source frames.
8. Save the final Blender file with relative paths where practical.

## Stage 9 — Control a new scene from an Android phone

This workflow works in the scene you just created. It does not depend on a prepared tower file.

1. Save your new .blend in a project folder.
2. Copy the repository's phone_camera folder next to that .blend. The folder must contain controller.html, server.py, phone_camera_control.py, and launch_controller.py.
3. Ensure the official Android Platform Tools are installed under phone_camera/platform-tools/adb.exe.
4. On Android enable Wireless debugging and pair the phone and PC on the same Wi-Fi. Follow docs/PHONE_CAMERA.md for the separate pairing and main connection ports.
5. In Blender's Text Editor open phone_camera/launch_controller.py and run it. The N sidebar adds a Phone Camera panel. Click Start Phone Camera.
6. If the scene has no PHONE_CAMERA, the controller creates a 28 mm camera and makes it active. You can also add and frame your own camera named PHONE_CAMERA.
7. Note the temporary PIN shown in Blender. On the phone open Chrome at http://localhost:8765, enter the PIN, tap Connect, Enable phone aim, then Recenter aim.
8. Tilt the phone to aim and use the touch pad to walk or fly. Walk stays at a fixed 1.7 m world height; Fly allows vertical movement. Press Key pose at the current Blender frame to record a location/orientation keyframe.
9. Save the .blend under a new version name. Do not run timeline playback while driving the camera.

Phone rotation controls aim only; it does not track the person's physical position. The computer displays Blender's view; the page does not stream video back to the phone. The camera does not automatically avoid objects or follow terrain.

For clean reconnection, keep the PC and phone on the same trusted Wi-Fi. If Wireless debugging turns off, enable it and run the reconnect helper. Turn Wireless debugging off when you are finished if you do not need it.

## Suggested final collection layout

    01_Tower
      Shaft / Decks / Crown / Lattice / Antenna / Podium
    02_Environment
      Terrain / Lake / Roads / Buildings / Trees / Street furniture
    03_Lighting
      Sun / World / Clouds / Mist volume
    04_Cameras
      FPV camera / Optional PHONE_CAMERA

## Notes on accuracy

- Separate sourced dimensions from visual estimates and keep uncertain ones adjustable.
- Crown tier count and hidden support geometry may not be established by the available photographs.
- City blocks, lake edge, roads, trees, and props are approximate unless you use cited map data.
- Material color depends on exposure and sun direction. Match references under consistent lighting.
- The provided scripts in scripts/ are examples from one particular saved project and expect named scenes from it. The from-scratch steps above do not require those scripts or any supplied .blend file.
