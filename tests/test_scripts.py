"""Integration checks run with: blender -b --python-exit-code 1 --python tests/test_scripts.py"""

from pathlib import Path
import runpy
import unittest

import bpy


ROOT = Path(__file__).resolve().parents[1]


def run_script(name):
    runpy.run_path(str(ROOT / "scripts" / name), run_name="__main__")


class ScriptTests(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def test_apply_scale_keeps_dimensions(self):
        bpy.ops.mesh.primitive_cube_add()
        cube = bpy.context.object
        cube.scale = (2, 3, 4)
        bpy.context.view_layer.update()
        before = tuple(cube.dimensions)
        run_script("apply_scale.py")
        self.assertEqual(tuple(cube.scale), (1, 1, 1))
        self.assertEqual(tuple(cube.dimensions), before)

    def test_batch_rename_only_selected_objects(self):
        bpy.ops.mesh.primitive_cube_add()
        selected = bpy.context.object
        bpy.ops.mesh.primitive_cube_add(location=(3, 0, 0))
        unselected = bpy.context.object
        selected.select_set(True)
        unselected.select_set(False)
        run_script("batch_rename.py")
        self.assertEqual(selected.name, "Building_1")
        self.assertNotEqual(unselected.name, "Building_1")

    def test_apply_scale_preserves_selection(self):
        bpy.ops.mesh.primitive_cube_add()
        first = bpy.context.object
        bpy.ops.mesh.primitive_cube_add(location=(3, 0, 0))
        second = bpy.context.object
        first.select_set(True)
        second.select_set(True)
        run_script("apply_scale.py")
        self.assertEqual(set(bpy.context.selected_objects), {first, second})

    def test_apply_scale_does_not_change_unselected_shared_mesh(self):
        bpy.ops.mesh.primitive_cube_add()
        selected = bpy.context.object
        other = bpy.data.objects.new("Linked duplicate", selected.data)
        bpy.context.collection.objects.link(other)
        selected.scale = (2, 2, 2)
        bpy.context.view_layer.update()
        original_other = tuple(other.dimensions)
        run_script("apply_scale.py")
        self.assertEqual(tuple(other.dimensions), original_other)

    def test_cleanup_removes_only_selected_empty_mesh(self):
        empty_mesh = bpy.data.meshes.new("Empty mesh")
        selected = bpy.data.objects.new("Selected empty mesh", empty_mesh)
        bpy.context.collection.objects.link(selected)
        selected.select_set(True)
        other_mesh = bpy.data.meshes.new("Other empty mesh")
        other = bpy.data.objects.new("Unselected empty mesh", other_mesh)
        bpy.context.collection.objects.link(other)
        run_script("cleanup_scene.py")
        self.assertIsNone(bpy.data.objects.get("Selected empty mesh"))
        self.assertIsNotNone(bpy.data.objects.get("Unselected empty mesh"))

    def test_camera_setup_is_repeatable(self):
        run_script("camera_setup.py")
        first = bpy.context.scene.camera
        self.assertIsNotNone(first)
        self.assertEqual(first.type, "CAMERA")
        run_script("camera_setup.py")
        self.assertIs(bpy.context.scene.camera, first)
        self.assertEqual(len([obj for obj in bpy.data.objects if obj.type == "CAMERA"]), 1)

    def test_cycles_configures_samples_and_denoising(self):
        run_script("set_cycles.py")
        scene = bpy.context.scene
        self.assertEqual(scene.render.engine, "CYCLES")
        self.assertEqual(scene.cycles.samples, 64)
        self.assertTrue(bpy.context.view_layer.cycles.use_denoising)


if __name__ == "__main__":
    unittest.main(argv=[__file__])
