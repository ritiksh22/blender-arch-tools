# Architecture Toolkit Add-on Design

## Intent

Turn the existing collection of standalone Blender scripts into a practical architecture workflow for students and independent designers. A user should be able to make a simple room, check selected geometry, and export an object schedule without proprietary software or extra Python packages.

## Scope

- A Blender 4.3 add-on in `blender_arch_tools/` with a **View3D → Sidebar → Arch Tools** panel.
- **Room shell generator:** outer width, depth, wall height, wall thickness, centered front door width/height, and floor slab thickness. Defaults are 6, 5, 3, 0.2, 0.9, 2.1, and 0.15 Blender units respectively. It creates a new collection and root Empty at the 3D cursor. Seven mesh parts form the floor, side walls, back wall, and three front wall segments around the door. Existing objects are never edited.
- **Geometry audit:** inspect selected mesh objects and mesh descendants of selected roots. Report empty evaluated geometry, loose vertices, non-manifold edges, zero-area faces, and unapplied scale in a new Blender Text datablock. It does not alter geometry.
- **Object schedule:** export the same selected mesh set to CSV with object name, architecture role, world-aligned evaluated width/depth/height in Blender units, and material names. This is an object inventory, not a quantity takeoff.
- Keep the five standalone scripts and document the add-on as an optional, more integrated workflow.

## Constraints

- No external Python dependencies. Work in Blender 4.3.2.
- Reject invalid room dimensions before adding any scene objects.
- Do not overwrite existing Text datablocks or project files during room creation and audit. CSV export writes to the path the user chooses.
- Generated geometry must be closed boxes with outward normals. The door opening is empty space, not a door object.
- Document limitations: generated rooms do not update automatically after creation; the schedule reports axis-aligned bounding box dimensions in Blender units, not area, volume, or costs.

## Approach

Use small modules for selection expansion, room creation, audit, schedule export, and Blender UI registration. The room generator builds mesh boxes directly from Python rather than relying on current selection or mode. Background Blender integration tests exercise geometry, audit findings, CSV output, and operator registration.

## Out of scope

Automatic construction drawings, BIM semantics, wall editing after creation, cost estimation, and material libraries require separate projects and stronger specifications.
