# Contributing to Blender Arch Tools

Blender Arch Tools is an early-stage project. Focused bug fixes, documentation corrections, and small features with reproducible Blender examples are welcome.

## Before opening an issue

Search existing issues. For a bug, include your Blender version, operating system, the tool you ran, what you expected, what happened, and the smallest `.blend` file or steps that reproduce it. Share only models and textures you have permission to publish.

## Set up

1. Install Blender 4.3.x and clone the repository.
2. Install the add-on from [`releases/blender_arch_tools-0.2.0.zip`](releases/blender_arch_tools-0.2.0.zip), or copy the `blender_arch_tools` package into your Blender add-ons folder while developing.
3. Run both integration suites before submitting a pull request:

   ```sh
   blender -b --python-exit-code 1 --python tests/test_addon.py
   blender -b --python-exit-code 1 --python tests/test_scripts.py
   ```

The tests open fresh temporary scenes. They do not need a project file. They were last verified in Blender 4.3.2.

## Project layout

- `blender_arch_tools/room.py` creates new room meshes and does not edit existing geometry.
- `blender_arch_tools/selection.py` expands selected parent objects to unique mesh descendants.
- `blender_arch_tools/audit.py` inspects evaluated meshes and writes a Text report.
- `blender_arch_tools/schedule.py` measures evaluated world-aligned bounds and writes CSV.
- `blender_arch_tools/__init__.py` registers the Sidebar panel and operators.
- `scripts/` contains older standalone utilities that work without installing the add-on.

Keep geometry changes in the room module and reporting functions read-only. Add a Blender integration test for a behavior change and check that a user's existing scene data is preserved. Update the README when a new operator or limitation affects users.

## Good first contributions

- Add a small sample model and a screenshot showing the room generator's output.
- Improve the audit report with clear explanations for each finding, backed by tests.
- Document verified export settings for a specific SketchUp edition and Blender version in the [workflow guide](https://github.com/ritiksh22/sketchup-blender-workflow).

Discuss larger work, such as editable room parameters or drawing output, in an issue before implementing it so the input and output can be agreed first. Please keep pull requests focused and explain how you tested them.
