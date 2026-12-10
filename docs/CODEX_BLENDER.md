# Collaborate with Codex on a local Blender project

This guide describes a practical workflow for using Codex to help build **your own** Blender project. Codex works on project files and scripts in the selected local folder. Blender remains the 3D application that opens `.blend` files and runs `bpy` scripts.

## What connects to what

```text
Codex desktop / editor
  -> project folder, notes, Python scripts, terminal, screenshots
Blender
  -> opens the .blend and runs Blender Python (bpy)
Optional Computer Use
  -> sees and operates Blender's visible desktop UI when enabled
```

Opening a folder in Codex does not by itself install a Blender plug-in or make `bpy` available to ordinary system Python. To change a Blender scene, run the generated script inside Blender or with Blender's own executable. Computer Use can operate the visible Blender interface on supported setups, but scripted scene edits are often easier to repeat and review.

## Set up a local project

1. Create a project folder and start a new Blender scene. Save a checkpoint such as `project_working_001.blend`.
2. Put references, source notes, scripts, and the `.blend` in a clearly organized folder. Exclude private or unlicensed images from any shared repository.
3. Open the project folder as a local project in Codex desktop, or open the folder in your coding editor and use its Codex integration if available. Grant access only to the folder you intend Codex to work in.
4. Start with a short project brief: subject, goal, Blender version, reference-image paths, confirmed measurements, uncertain measurements, current file, and what the next single stage should achieve.
5. Ask Codex to inspect the current `.blend` or scene through an available Blender/Python route before requesting edits. If direct inspection is unavailable, ask it to create a small Blender Python inspection script, run it in Blender, and share the report or screenshots. Have it report the proposed plan before editing a scene that already contains work.

## A reliable script-and-preview loop

1. Ask for a small, incremental change, with geometry kept editable. Do not remove existing objects or run destructive operations unless you explicitly authorize them.
2. Have Codex write a new versioned `.py` script under `scripts/`. Keep scene parameters together near the top of the script and name provisional values clearly.
3. Save a new `.blend` checkpoint before running a substantial edit. Run the script in Blender's **Scripting** workspace or through Blender's own background Python mode.
4. Review the Outliner, viewport, camera view, Blender console, and any generated log. Share exact errors and a screenshot when something is wrong.
5. Ask for corrections against the current saved file and preserve the previous checkpoint. Do not make a multi-stage rebuild when one small correction will answer the question.
6. Use low-resolution stills or a short animation preview before a high-quality render.

Example request:

> Inspect `project_working_003.blend` and the reference images in `references/`. Keep all existing objects. Propose a plan for the next stage, identifying measured facts and uncertain proportions. Then create one editable blockout script that adds a collection and named parameter controls. Do not render or delete anything yet.

For later stages, specify the exact input `.blend`, desired output checkpoint, scene or collection names, objects allowed to change, constraints, and preview you want. Treat each generated script as code to review; save work before running it.

## Direct Blender connection through a community MCP add-on (optional)

If you want Codex to inspect and change an already-open Blender session through structured tools, use a Blender MCP add-on/server. Blender does not ship with this repository's phone controller as an MCP server, and these Blender bridges are separate, community-maintained software. Their install steps, permissions, supported Blender versions, and configuration format vary. One example with Codex client setup notes is [3d-mcp/blender-mcp](https://github.com/3d-mcp/blender-mcp); review its current setup and security notes before installing, and compare alternatives yourself.

General connection sequence:

1. Choose a maintained Blender MCP project and read its current documentation and source. Check required Blender versions, network binding, code execution tools, dependencies, and update history.
2. Install its Blender add-on and companion MCP server exactly as that project's instructions specify. Keep the Blender add-on and companion server versions compatible.
3. In Blender, open the project you intend Codex to work on and start the add-on's local bridge/server.
4. In Codex desktop, open **Settings → MCP servers → Add server**. Enter the command or URL and any arguments/environment values specified by the MCP project's Codex instructions; save and restart/reload the connection.
5. Confirm the server appears in Codex's MCP list, then ask it to perform a read-only status or scene-context request first. Only after that works, request a small reversible edit and inspect Blender's result.
6. If the project/server is trusted and the connection is needed in that folder only, use a project-scoped `.codex/config.toml` where supported. Codex documents user- and project-level MCP configuration in its [MCP guide](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).

Codex's MCP settings accept local STDIO servers or Streamable HTTP servers. The exact entry is server-specific, so do not paste a command from an unrelated Blender MCP fork. A tool that can run arbitrary Python in Blender has the same practical power as code execution in the open project: inspect its source, keep a backup, and avoid granting it control over unrelated folders or assets. MCP setup is optional; the versioned script workflow above works without it.

## Using the desktop UI (optional)

Some current Codex desktop setups offer a Computer Use capability for seeing and interacting with Windows or macOS applications. Availability depends on the installed app, enabled plugin/capability, plan, and workspace policy. If available, enable or invoke the official Computer Use capability in Codex and keep Blender visible. Ask it to perform a bounded UI task, such as selecting a camera and capturing a screenshot. Confirm consequential UI actions and save checkpoints.

Computer Use is an optional app-control feature. It is not a Blender-specific API, a substitute for `bpy`, or a way to make all desktop features available in every Codex plan. If it is missing, use versioned Python scripts and screenshots instead.

Official OpenAI background and availability information:

- [Codex updates: Computer Use and remote control for Windows](https://help.openai.com/en/articles/11391654-chatgpt-business-release-notes)
- [Manage browser and computer use in your Enterprise workspace](https://help.openai.com/en/articles/20001510-manage-browser-and-computer-use-in-your-enterprise-workspace)
- [Codex in the ChatGPT desktop app](https://help.openai.com/en/articles/20001276-moving-to-the-new-chatgpt-desktop-app)

## Optional local Python control through Blender

For repeatable project edits, make Blender Python scripts that accept configuration values and operate only on named collections or objects. Run them using Blender's built-in interpreter, not a random system Python environment:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' `
  --background 'project_working_003.blend' `
  --python 'scripts\modeling\build_stage.py'
```

Adjust the executable path, blend path, and script path for your machine and Blender installation. Use a copy or new checkpoint as input when preserving the original matters. A script should state its inputs, outputs, collections it changes, and whether it saves the file. For a novice workflow, running from Blender's Scripting workspace is easier to inspect interactively.

## Keep the handoff clear

- Keep the authoritative project file and stage scripts inside the selected project folder.
- Use descriptive version names instead of overwriting a working milestone.
- Include screenshots and exact console errors with requests for help.
- Separate verified dimensions from assumptions in notes and script parameters.
- Do not include local credentials, Android pairing state, private images, render caches, or unreviewed project files in a public repository.
- Check that generated geometry and scripts match the intended stage before committing or sharing them.
