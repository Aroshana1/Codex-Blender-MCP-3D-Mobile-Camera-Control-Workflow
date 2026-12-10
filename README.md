# Blender Reference Workflow: model any subject, with a Nelum Kuluna case study

An incremental workflow for creating **your own Blender project from image references**. Choose any subject, keep unknowns adjustable, build editable geometry, and preview in stages. The repository also preserves the Nelum Kuluna tower as a worked example, includes a reusable Android phone camera controller, and explains how to collaborate with Codex on local Blender files and scripts.

The guide does not require the author's `.blend` file or restrict your subject to the tower. This repository contains documentation and scripts. It excludes reference photos, rendered frames, finished videos, and large `.blend` files. Keep those in your own project or distribute them separately with permission. The tower's surrounding city and landscape are artistic approximations, not surveyed Colombo geometry.

## Start here

1. Start with [the reusable workflow](docs/WORKFLOW.md) and choose any subject you want to model.
2. See the [Nelum Kuluna case study](docs/NELUM_KULUNA_CASE_STUDY.md) for an example of applying the process to the tower.
3. Read [Codex and Blender collaboration](docs/CODEX_BLENDER.md) for the local project, script, and optional desktop-control loop.
4. Use [the phone camera guide](docs/PHONE_CAMERA.md) for Android sensor and touch control over Wi-Fi.

5. Scripts in `scripts/` are tower-specific examples and expect that project's scenes. They are not dependencies for the reusable guide.

## Contents

    docs/                         Reusable workflow, case study, Codex, phone, upload
    scripts/modeling/             Nelum Kuluna tower example scripts
    scripts/environment/          Tower case study environment and lighting
    scripts/animation/            Tower case study FPV and rendering scripts
    scripts/phone_camera/         Legacy tower camera-preparation example
    scripts/README.md              Scope and prerequisites for script examples
    phone_camera/                 Generic browser page, local bridge, Blender controls
    Open_Phone_Camera.cmd         Opens a project beside this controller folder

## Accuracy and rights

The reusable workflow separates verified dimensions from assumptions, and keeps uncertain values adjustable. The case study marks crown petal count, shoreline, surrounding buildings, roads, and vegetation as provisional unless supported by drawings or map data.

The supplied reference photos are not bundled. Include only images you own or have permission to redistribute, and identify each source.

## Phone connection in brief

Chrome reads phone orientation and touch movement. Android Wireless debugging forwards the phone localhost port 8765 to a loopback-only server on the PC. The server checks browser origin and a temporary PIN, then relays input to Blender over localhost UDP. Blender applies camera updates on its main thread. No cloud service or mobile app is required. The controller is subject-neutral; adjust its walk-height and flight-height defaults for your scene.

The controller can create a camera in a blank scene and steers it on the computer. It does not stream the viewport to the handset, track the user's physical walking position, or avoid scene geometry.

## License

No license is assigned. Add one only after confirming the rights to license all included source code and assets.

