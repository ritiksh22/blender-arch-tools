# Blender Arch Tools

Small, open-source Blender scripts for repetitive architectural modelling and visualization tasks. This is an early-stage project for students, educators, and independent designers; it is not yet a full architectural add-on.

## Requirements

- Blender 4.3.x (tested with 4.3.2)
- A saved copy of your `.blend` file before running scripts that change objects

## Run a script

1. Clone this repository or download its source files.
2. Open your model in Blender and switch to **Object Mode**.
3. Select the objects you want to change, when the script calls for a selection.
4. In the **Scripting** workspace, open a file from [`scripts/`](scripts/) and click **Run Script**.
5. Read the result in Blender's system console. Save your model after checking the result.

The scripts run individually; they do not need installation as an add-on. The tracked `blender-arch-tools.zip` is an older snapshot. Use the `scripts/` directory for the current version.

## Available scripts

| Script | What it does | Scope |
| --- | --- | --- |
| [`apply_scale.py`](scripts/apply_scale.py) | Applies scale while keeping object dimensions and restores the selection. Shared object data is copied first so linked duplicates are unaffected. | Selected editable mesh, curve, text, surface, metaball, and lattice objects **without modifiers or instances**. |
| [`batch_rename.py`](scripts/batch_rename.py) | Renames selected objects `Building_1`, `Building_2`, etc., in name order. | Selected editable objects; Blender may add a suffix if a name is already taken. |
| [`cleanup_scene.py`](scripts/cleanup_scene.py) | Deletes mesh objects with zero vertices. | **Only selected empty mesh objects** without modifiers, instances, children, or links to another scene; other objects and orphaned data remain. |
| [`camera_setup.py`](scripts/camera_setup.py) | Creates a 35 mm camera at `(10, -10, 10)` aimed at the origin if the scene has no active camera. | Current scene; running twice will not create another camera. |
| [`set_cycles.py`](scripts/set_cycles.py) | Sets Cycles to 64 samples and enables denoising on every view layer. | Current scene and its view layers; rendering hardware is not changed. |

## Verify

The integration checks run inside Blender and use temporary test scenes:

```sh
blender -b --python-exit-code 1 --python tests/test_scripts.py
```

## Related guide

See [SketchUp to Blender Workflow](https://github.com/ritiksh22/sketchup-blender-workflow) for model transfer and troubleshooting notes. These scripts are optional after import.

## Roadmap

Geometry validation, drawing generation, material management, and more parametric tools are future goals. They are not implemented yet.

## Contributing

Bug reports and focused pull requests are welcome. Please include your Blender version, a minimal example scene or reproduction steps, and the expected result. Do not include private client models or licensed assets without permission.

Licensed under [MIT](LICENSE).
