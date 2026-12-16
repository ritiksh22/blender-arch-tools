# Blender Arch Tools

Open-source Blender tools for architectural modelling and visualization. The add-on joins room creation, geometry checks, and an object schedule in one 3D View panel. Five standalone scripts remain available for smaller tasks. The project is aimed at students, educators, and independent designers.

## Requirements

- Blender 4.3.x (tested with 4.3.2)
- A saved copy of your `.blend` file before changing a project

## Install the add-on

1. Download [`blender_arch_tools-0.2.0.zip`](releases/blender_arch_tools-0.2.0.zip). Use this add-on ZIP; the older `blender-arch-tools.zip` at the repository root is a historical scripts snapshot.
2. In Blender Preferences, choose **Install from Disk** from the Add-ons or Get Extensions area and select the ZIP.
3. Enable **Blender Arch Tools** in the Add-ons list.
4. In the 3D View, press `N` and open the **Arch Tools** sidebar tab. Use **Object Mode** for its operators.

The add-on uses Blender's bundled Python and needs no external packages. Source lives in [`blender_arch_tools/`](blender_arch_tools/).

## Add-on workflow

### Create Room Shell

**Create Room Shell** opens a dimension dialog. Width and depth are *outer* dimensions in Blender units (BU). The default room is 6 × 5 BU, with 3 BU high walls, 0.2 BU wall thickness, a centered 0.9 × 2.1 BU opening on the front (negative Y) wall, and a 0.15 BU floor slab. The room starts at the 3D cursor.

The operator creates a new collection with a root Empty and seven closed mesh parts: floor slab, two side walls, a back wall, and three front wall pieces around the opening. It selects the root so the other tools can work on the entire room. Invalid dimensions are rejected before any scene objects are added. The opening is empty space; the add-on does not create a door. Use Blender's **Adjust Last Operation** panel immediately after creation to change parameters; generated rooms do not update automatically later.

### Audit Selected Geometry

Select mesh objects or a parent such as the generated room root, then click **Audit Selected Geometry**. The add-on inspects selected meshes and mesh descendants once each. It checks evaluated geometry for empty meshes, loose vertices, non-manifold edges, and zero-area faces, and checks object scale for unapplied values. It creates a new **Arch Tools Audit** Text datablock each time; open it in Blender's Text Editor to read the findings. The audit does not edit meshes. An open architectural surface may intentionally have boundary edges, so review findings in context.

### Export Object Schedule

Select meshes or a parent and click **Export Object Schedule**. Choose a CSV file path. Each row contains the object name, generated architecture role if present, evaluated world-aligned bounding box width/depth/height in **Blender units**, and material names. Parent transforms and modifiers are included in the measured bounds. A rotated element may have a larger axis-aligned box than its own dimensions. This CSV is an object inventory; it does not calculate floor area, material quantities, volume, or cost.

## Standalone scripts

To run a script without installing the add-on, open a `.py` file from [`scripts/`](scripts/) in Blender's **Scripting** workspace, switch to Object Mode, select any target objects, and click **Run Script**. Read the result in Blender's system console.

| Script | What it does | Scope |
| --- | --- | --- |
| [`apply_scale.py`](scripts/apply_scale.py) | Applies scale while keeping object dimensions and restores the selection. Shared object data is copied first so linked duplicates are unaffected. | Selected editable mesh, curve, text, surface, metaball, and lattice objects **without modifiers or instances**. |
| [`batch_rename.py`](scripts/batch_rename.py) | Renames selected objects `Building_1`, `Building_2`, etc., in name order. | Selected editable objects; Blender may add a suffix if a name is already taken. |
| [`cleanup_scene.py`](scripts/cleanup_scene.py) | Deletes mesh objects with zero vertices. | **Only selected empty mesh objects** without modifiers, instances, children, or links to another scene; other objects and orphaned data remain. |
| [`camera_setup.py`](scripts/camera_setup.py) | Creates a 35 mm camera at `(10, -10, 10)` aimed at the origin if the scene has no active camera. | Current scene; running twice will not create another camera. |
| [`set_cycles.py`](scripts/set_cycles.py) | Sets Cycles to 64 samples and enables denoising on every view layer. | Current scene and its view layers; rendering hardware is not changed. |

## Verify

The integration checks run in background Blender using temporary test scenes:

```sh
blender -b --python-exit-code 1 --python tests/test_addon.py
blender -b --python-exit-code 1 --python tests/test_scripts.py
```

## Related projects and roadmap

- [SketchUp to Blender Workflow](https://github.com/ritiksh22/sketchup-blender-workflow) covers model transfer and troubleshooting. This add-on can audit and inventory imported meshes after their scale and materials are verified.
- [Arch Plan Kit](https://github.com/ritiksh22/arch-plan-kit) checks simple 2D room-plan JSON and renders SVG previews without Blender. It does not import plans into this add-on.
- [Blender Scene Check](https://github.com/ritiksh22/blender-scene-check) produces JSON model QA reports for automated Blender runs. It is separate from the in-editor audit here.

Construction drawings, BIM semantics, editable room parameters after creation, and cost estimation are future work. They are not implemented yet.

## Contributing

Bug reports and focused pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, tests, and contribution ideas. Do not include private client models or licensed assets without permission.

Licensed under [MIT](LICENSE).
