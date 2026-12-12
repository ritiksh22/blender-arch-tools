# Public repository improvements

## Intent

Make the author's existing Blender architecture work usable and reviewable for open-source users and for a Claude for Open Source application. The application must describe observed contributions and adoption honestly.

## Scope

- `blender-arch-tools`: publish the five existing scripts as normal source files, implement the two placeholders (scene cleanup and camera setup), fix API issues found in Blender 4.3.2, and document safe usage and limitations.
- `sketchup-blender-workflow`: replace the outline with a practical import and verification guide covering units, materials, and common failures; link the companion scripts where relevant.
- Run Blender in background mode to verify script behavior and perform link and documentation checks.

## Constraints

Keep both repositories public and MIT licensed. Avoid fabricated contributor counts, usage, eligibility claims, or evidence of past work. Keep scripts simple to run from Blender's Scripting workspace, matching the current README.

## Approaches

1. Improve the two existing repositories. Chosen by the author because this consolidates existing work and gives visitors usable material at its established locations.
2. Create a separate repository. Deferred until there is a distinct project that benefits from its own versioning and maintenance.

## Decisions left to implementation

Choose safe defaults for destructive scene operations, ensure scripts run against Blender 4.3.2, and keep the SketchUp guide accurate about options that vary by export format and software edition.
