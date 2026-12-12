"""Rename selected editable objects Building_1, Building_2, and so on."""

import bpy


objects = sorted(
    (obj for obj in bpy.context.selected_objects if not obj.library),
    key=lambda obj: obj.name,
)
for index, obj in enumerate(objects, start=1):
    obj.name = f"Building_{index}"

print(f"Renamed {len(objects)} object(s).")
