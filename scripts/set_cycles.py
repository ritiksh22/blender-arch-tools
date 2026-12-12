"""Set a moderate Cycles preview preset for the active scene."""

import bpy


scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
for view_layer in scene.view_layers:
    view_layer.cycles.use_denoising = True

print("Cycles configured: 64 samples with denoising on all view layers.")
