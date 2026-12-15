# Architecture Toolkit Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a Blender add-on that generates room shells, audits selected geometry, and exports an object schedule.

**Architecture:** `blender_arch_tools` contains focused room, selection, audit, schedule, and UI modules. Existing scripts remain standalone. Background Blender integration tests verify the user-facing behavior.

**Tech Stack:** Blender 4.3.2 Python API, Python standard library CSV and unittest.

**Spec:** `docs/superpowers/specs/2026-12-16-architecture-toolkit-design.md`

## Global Constraints

- No external Python dependencies or edits to existing scene objects during room creation.
- Measurements are in Blender units; schedule dimensions use evaluated world-aligned bounding boxes.
- Geometry audit adds a Text datablock and does not change mesh objects.

## Review Focus

- Invalid dimensions leave the scene unchanged.
- Door opening dimensions and wall corner joins match input values.
- Selected Empty roots include mesh children once in audit and schedule.
- Modifiers and parent transforms affect reported dimensions and audit geometry.
- CSV path handling, names with commas, and empty selection produce clear outcomes.

---

### Task 1: Room generator

**Files:** `blender_arch_tools/room.py`, `tests/test_addon.py`

**Interface:** `create_room(scene, location, width, depth, height, wall_thickness, door_width, door_height, slab_thickness) -> bpy.types.Object`.

- [ ] Write and run failing Blender tests for room part count, outer bounds, centered door gap, and invalid dimensions.
- [ ] Build closed box meshes and add them under a new root and collection.
- [ ] Run the tests until they pass.

### Task 2: Geometry audit and selection

**Files:** `blender_arch_tools/selection.py`, `blender_arch_tools/audit.py`, `tests/test_addon.py`

**Interfaces:** `mesh_objects_from_selection(selected) -> list`; `inspect_object(obj, depsgraph) -> list[str]`; `write_report(objects, depsgraph) -> bpy.types.Text`.

- [ ] Write and run failing tests for root selection, empty evaluated geometry, open edges, and unapplied scale.
- [ ] Implement read-only inspection and new Text report creation.
- [ ] Run the tests until they pass.

### Task 3: Schedule and interface

**Files:** `blender_arch_tools/schedule.py`, `blender_arch_tools/__init__.py`, `tests/test_addon.py`, `README.md`.

**Interfaces:** `schedule_rows(objects, depsgraph) -> list[dict]`; `write_csv(filepath, rows) -> None`; Blender operators `arch_tools.make_room`, `arch_tools.audit`, `arch_tools.export_schedule`.

- [ ] Write and run failing tests for CSV escaping, dimensions, root selection, and operator registration.
- [ ] Implement CSV output and Sidebar operators/panel.
- [ ] Document installation, workflow, safety, and limitations.
- [ ] Run all Blender tests and check Markdown links.
- [ ] Commit on a feature branch, review the diff, and publish verified changes.
