# Blender Scripts Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish the existing Blender architecture scripts as usable, tested source files.

**Architecture:** Keep one standalone script per operation so users can run it from Blender's Scripting workspace. Use Blender's Python API directly and document which operations change the scene.

**Tech Stack:** Python, Blender 4.3.2.

**Spec:** `docs/superpowers/specs/2026-12-12-public-repositories-design.md`

## Global Constraints

- Keep the repository public and MIT licensed.
- Describe observed adoption and contributions honestly.
- Support running scripts directly in Blender's Scripting workspace.

## Review Focus

- No selection: scale and rename scripts should exit without changing objects.
- Mixed selections: applying transforms should skip unsupported object types safely.
- Scene cleanup: should remove only data explicitly described in the README.
- Camera setup: should not create a duplicate camera on repeated runs.
- Cycles setup: should work with Blender 4.3.2's current denoising API.

---

### Task 1: Publish and repair scripts

**Files:** `scripts/*.py`, `README.md`, `blender-arch-tools.zip`

**Interfaces:** Five standalone scripts: `apply_scale.py`, `batch_rename.py`, `cleanup_scene.py`, `camera_setup.py`, `set_cycles.py`.

- [x] Extract the scripts from the archive and identify operations that need repair.
- [x] Implement safe behavior for scale, rename, scene cleanup, camera setup, and Cycles configuration.
- [x] Run representative headless Blender checks for empty and populated scenes, repeated runs, and renderer settings.
- [x] Replace the README's feature and installation claims with precise usage instructions and limits.
- [x] Commit the design, plan, scripts, and README.

### Task 2: Publish

**Files:** Git branch `main`.

**Interfaces:** Public GitHub repository `ritiksh22/blender-arch-tools`.

- [x] Confirm the remote has not changed since cloning.
- [ ] Push the verified commit to `main` (blocked: GitHub returned HTTP 403).
- [ ] Read back the published files and commit.
