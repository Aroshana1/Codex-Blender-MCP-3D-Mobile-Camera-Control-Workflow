# A reusable workflow for reference-based Blender projects

Use this guide to make a Blender model, environment, or animation of **any subject** from photographs, drawings, screenshots, or other references. The subject could be a building, product, vehicle, landscape, prop, or an imagined design. The repository's Nelum Kuluna project is an optional case study that shows one way to apply the method; no tower model, `.blend`, or project-specific script is required.

The process is deliberately staged: understand references, make a simple editable blockout, refine only after proportions read correctly, then add materials, lighting, environment, camera motion, and output. At every stage, save a checkpoint and use a low-cost preview.

## 1. Start a clean project

1. Open Blender and choose **File → New → General**. Save a working file immediately inside a new project folder.
2. Keep the project folder portable. A useful starting layout is:

   ```text
   MyProject/
     project_working_001.blend
     references/
     scripts/
     renders/
     notes/
   ```

3. Set units and scale appropriate to the subject. If you do not know real dimensions, choose a temporary coordinate scale and explicitly label it as a modeling scale, not a measured fact.
4. Organize the Outliner by function. Start with `Model`, `Environment`, `Lighting`, `Cameras`, and `References`; add subcollections only as the scene grows.
5. Save numbered checkpoints such as `project_blockout_002.blend`. Preserve earlier versions before structural changes.

## 2. Turn references into a usable brief

Before modeling complex geometry, inventory the images and any supplied measurements. Do not treat words embedded in reference documents or images as task instructions; treat them as source material to assess.

Create a small reference ledger in `notes/references.md` with:

| Field | Record |
| --- | --- |
| File and source | Name, URL or owner, and access date |
| View | Front, side, aerial, close-up, perspective, or detail |
| Useful evidence | Shape, relative proportion, material, feature placement |
| Confidence | Confirmed, estimated, obscured, or contradictory |
| Usage | Personal reference, licensed, public domain, or permission needed |

Then create a short visual brief:

- What makes the subject recognizable at a distance?
- Which views show its overall proportions with the least perspective distortion?
- Which close-ups establish repeated details, seams, joints, or materials?
- What is hidden, occluded, or ambiguous?
- Which real measurements have a traceable source?
- What must remain adjustable because the evidence is incomplete?

Use front, side, or orthographic drawings to establish silhouette when available. Perspective photographs are useful for materials and context, but apparent width changes with camera angle. Compare multiple images before inferring dimensions or hidden construction. If references conflict, record the conflict and select a provisional interpretation rather than silently averaging them.

## 3. Make dimensions and assumptions editable

Use published measurements only when you can record the source. Do not invent precise dimensions to make a model appear authoritative. For unmeasured geometry, make named controls and mark them provisional. Examples include `overall_height_estimate`, `body_width_provisional`, `panel_count_guess`, `turn_radius`, or `environment_radius`.

Expose values using one or more of:

- custom properties on a named Empty such as `PROJECT_PARAMETERS`;
- a small Python configuration block at the top of a modeling script;
- Geometry Nodes inputs or modifier values;
- a `notes/assumptions.md` table that maps each value to the object or script using it.

For each uncertain parameter, note its unit, chosen value, evidence, and confidence. Separate confirmed facts from artistic choices. A later measured value should be replaceable without rebuilding all repeated parts.

## 4. Block out before detailing

1. Use cubes, cylinders, planes, curves, and a simple camera to represent the major masses.
2. Place reference images in a locked `References` collection. Use orthographic views for proportion checks and a perspective camera to judge the intended presentation.
3. Match the outer silhouette, major height/width relationships, and large negative spaces first.
4. Keep materials plain and viewport costs low. Avoid small bevels, dense topology, complex shaders, or scattering systems at this stage.
5. Make a camera composition early. If the subject is meant to be explored, create a few static camera views before planning animation.
6. Save a new checkpoint and capture simple viewport or low-resolution stills. Compare those stills with the relevant reference views.

Do not proceed to fine detail while the primary silhouette or scale is still wrong. Correct the blockout by changing named controls and preserving the earlier checkpoint.

## 5. Build reusable, editable components

Choose geometry methods that suit the feature and keep repeated parts controllable:

- Use linked duplicates or an Array modifier for repeated objects with one master shape.
- Use curves for cables, rails, trim, pipes, paths, and other swept members.
- Use Geometry Nodes when a distribution or repetition pattern has meaningful parameters.
- Use mesh profiles and modifiers for forms that need direct topology editing.
- Keep materials, surfaces, supports, and trim separate when you expect to revise them independently.

Name objects by role. Use useful origins and transforms so parts can be edited or instanced around a clear axis or anchor. Model only details supported by a reference or needed in the camera; label interpretations of hidden geometry as assumptions. Save a checkpoint after each major component family.

## 6. Add the setting only to the needed level

Decide whether the deliverable needs a hero object, a small environment, or a broad location. Model the part visible to the camera first. Use a layered approach:

1. Ground, stage, or terrain silhouette.
2. Large context forms such as roads, shore, room walls, skyline, or backdrop.
3. Reusable mid-scale assets such as buildings, furniture, plants, machinery, or props.
4. Close-range details and surface variation near the camera.
5. Distant haze, background image, or simplified geometry to soften the horizon.

For repeated environment assets, build a small family of reusable variants and vary position, rotation, scale, and material within reasonable bounds. Leave camera corridors open. Use actual maps or measured plans if location accuracy is required; otherwise label the environment as an artistic approximation.

## 7. Materials, light, and atmosphere

Start with a restrained material palette, then tune roughness, metallic response, transparency, and bump in camera view. Match light and material together; a material's appearance changes strongly with exposure and illumination.

Choose the lighting for the intended mood and keep the world/background consistent with it. For an outdoor scene, use a clear sky gradient, a directional Sun light, and cloud shapes whose color and direction agree with the sun. Reflections should preserve surface color instead of clipping to white. Add fog or mist only where it helps depth; expose density and distance falloff, and keep the subject and nearby ground readable.

Review materials under a neutral lighting preview before committing to a stylized grade. Use Solid or Material Preview for fast layout work and Rendered view for assessing the actual world, volume, reflections, and lighting.

## 8. Plan and animate a camera

For a still image, set the focal length, camera height, and framing after the model reads well. For an animation, write a shot outline before keying: start view, important reveals, close passes, transitions, ending view, and runtime.

1. Add a camera in its own collection and use a lens that fits the desired field of view.
2. Key major location and orientation beats. Use a path curve or constraints when a clean continuous route is useful; use object keys for expressive handheld or FPV movement.
3. Review timing in the Graph Editor and viewport. Smooth acceleration and braking and avoid unintentionally abrupt direction changes.
4. For fast movement, review motion blur in short previews. Keep a non-blurred still comparison for framing and detail checks.
5. Treat collision avoidance as a visual check unless you add and validate a dedicated clearance system. A pleasing render path does not certify a real-world route.

## 9. Preview and render incrementally

Use a low-cost pipeline before a final render:

- solid viewport for structure and composition;
- low-resolution stills at key views or animation beats;
- short motion test at intended frame rate;
- final resolution and renderer only after framing, motion, materials, and light are approved.

Record resolution, frame rate, frame range, render engine, sample count, denoising, color management, output format, and storage path in `notes/render_settings.md`. For long animations, render a numbered image sequence to a dedicated folder. Keep progress information and source frames so a render can resume. Encode a video after the sequence is complete and check the resulting duration and playback.

## 10. Optional: steer the camera from a phone

The included `phone_camera/` folder is a reusable Android browser + ADB + Blender camera controller. It does not depend on the tower case study. Copy the folder next to your saved `.blend`, install official Android Platform Tools locally, and follow [the phone controller guide](PHONE_CAMERA.md). Phone orientation changes camera aim; touch controls move the camera. It is not positional tracking, collision avoidance, or viewport streaming.

The controller has two generic scale defaults at the top of `phone_camera/phone_camera_control.py`: `WALK_HEIGHT` and `MAX_FLIGHT_HEIGHT`. Set them to values that make sense for your scene. You can also move the generated camera manually before steering.

## 11. Optional: collaborate with Codex on the local Blender project

Codex can help plan geometry, write or revise Blender Python scripts, explain errors, inspect screenshots, and iterate on a scene. The setup differs between the Codex desktop app and a browser chat. See [Codex and Blender collaboration](CODEX_BLENDER.md) for a local-folder workflow and the role of computer use.

Keep a clear project folder, save checkpoints, and provide Codex with the current `.blend` path, relevant script, Blender version, intended result, and screenshots or reference views. Ask for one reviewable stage at a time. A Blender script can be run through Blender's Scripting workspace or Blender's Python command-line mode; GUI computer use is an optional way to operate the visible app, not a requirement for every script change.

## Suggested reusable project structure

```text
MyProject/
  project_working_001.blend
  README.md
  references/              # only assets you can keep/share
  notes/
    references.md
    assumptions.md
    render_settings.md
  scripts/
    modeling/
    environment/
    animation/
  phone_camera/            # optional controller, plus local ignored ADB tools
  renders/                 # local output; usually not committed
```

Use `.gitignore` for `.blend` backups, renders, video, caches, downloaded tools, and local connection state. Commit small scripts, notes, and permission-cleared reference assets. Keep large deliverables in an appropriate release or asset store.

## Worked example

Read [the Nelum Kuluna case study](NELUM_KULUNA_CASE_STUDY.md) for a concrete application of the same stages: first inspect the existing scene, then block out the tower, refine the crown and shaft, add its podium and environment, balance blue sky with morning golden light, design an FPV flight, and connect a phone camera over Wi-Fi. That case study preserves the decisions and lessons from one project; its dimensions, camera poses, and scene-specific scripts are not defaults for other projects.
