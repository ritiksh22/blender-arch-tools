"""Create and aim a scene camera only when the scene has none."""

import bpy
from mathutils import Vector


scene = bpy.context.scene
if scene.camera is None:
    camera_data = bpy.data.cameras.new("Architecture Camera")
    camera = bpy.data.objects.new("Architecture Camera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = (10.0, -10.0, 10.0)
    direction = Vector((0.0, 0.0, 0.0)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera_data.lens = 35.0
    camera_data.clip_end = 1000.0
    scene.camera = camera
    print("Created Architecture Camera aimed at the origin.")
else:
    print(f"Using existing scene camera: {scene.camera.name}.")
