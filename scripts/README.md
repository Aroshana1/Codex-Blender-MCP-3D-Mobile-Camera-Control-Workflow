# Script examples

These scripts preserve work from the Nelum Kuluna project. They show techniques and stage organization, but they are **not a generic subject generator** and are not required by `docs/WORKFLOW.md`.

Many scripts assert specific scene names, object names, frame ranges, collections, or prior `.blend` checkpoints. Those project files are intentionally not included. Read the script's header and configuration first; do not assume that running it against a blank or unrelated scene will work. Some stages create a new scene or output beside the script. Work from a copy and inspect any save path before executing.

| Folder | Example content |
| --- | --- |
| `modeling/` | Tower blockout, crown petals, glazing, exterior, and materials |
| `environment/` | Tower surroundings, atmosphere, vegetation/buildings, horizon, and morning light |
| `animation/` | Tower FPV timing, animation extensions, and render sequences |
| `phone_camera/` | Legacy script that prepared the tower's separate phone camera |

The reusable Android phone controller is in the top-level `phone_camera/` folder and is independent of the tower scripts. See `docs/PHONE_CAMERA.md`.

For a new subject, use the generic modeling workflow to create your own parameterized scripts and checkpoints. Keep names, measurements, and inputs specific to the project you are building.
