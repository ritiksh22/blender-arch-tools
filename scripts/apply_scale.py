"""Apply scale to selected editable objects without changing their dimensions."""

import bpy


selected = list(bpy.context.selected_objects)
active = bpy.context.view_layer.objects.active
applied = 0
try:
    for obj in selected:
        if obj.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META", "LATTICE"}:
            continue
        if obj.library or (obj.data and obj.data.library) or obj.modifiers or obj.instance_type != "NONE":
            continue
        if obj.data and obj.data.users > 1:
            obj.data = obj.data.copy()
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        applied += 1
finally:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in selected:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = active

print(f"Applied scale to {applied} object(s).")
