"""Remove selected mesh objects with no vertices; leave all other objects alone."""

import bpy


removed = 0
for obj in list(bpy.context.selected_objects):
    if obj.type != "MESH" or obj.library or obj.data.library or len(obj.data.vertices) != 0:
        continue
    if obj.modifiers or obj.instance_type != "NONE" or obj.children:
        continue
    if sum(obj.name in scene.objects for scene in bpy.data.scenes) != 1:
        continue
    bpy.data.objects.remove(obj, do_unlink=True)
    removed += 1

print(f"Removed {removed} selected empty mesh object(s).")
