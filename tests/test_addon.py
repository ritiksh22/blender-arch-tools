"""Run with: blender -b --python-exit-code 1 --python tests/test_addon.py"""

from pathlib import Path
import csv
import sys
import tempfile
import unittest

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def make_room(**overrides):
    from blender_arch_tools.room import create_room

    options = {
        "scene": bpy.context.scene,
        "location": Vector((0, 0, 0)),
        "width": 6.0,
        "depth": 5.0,
        "height": 3.0,
        "wall_thickness": 0.2,
        "door_width": 0.9,
        "door_height": 2.1,
        "slab_thickness": 0.15,
    }
    options.update(overrides)
    return create_room(**options)


def world_bounds(obj):
    points = [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]
    return (
        tuple(min(point[axis] for point in points) for axis in range(3)),
        tuple(max(point[axis] for point in points) for axis in range(3)),
    )


def generated_cube(material=None):
    mesh = bpy.data.meshes.new("Empty base")
    obj = bpy.data.objects.new("Generated cube", mesh)
    bpy.context.collection.objects.link(obj)
    group = bpy.data.node_groups.new("Cube nodes", "GeometryNodeTree")
    group.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    cube = group.nodes.new("GeometryNodeMeshCube")
    output = group.nodes.new("NodeGroupOutput")
    if material is None:
        group.links.new(cube.outputs["Mesh"], output.inputs["Geometry"])
    else:
        assign = group.nodes.new("GeometryNodeSetMaterial")
        assign.inputs["Material"].default_value = material
        group.links.new(cube.outputs["Mesh"], assign.inputs["Geometry"])
        group.links.new(assign.outputs["Geometry"], output.inputs["Geometry"])
    obj.modifiers.new("Geometry Nodes", "NODES").node_group = group
    bpy.context.view_layer.update()
    return obj


class AddonTests(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def test_room_has_seven_parts_and_outer_dimensions(self):
        root = make_room(location=Vector((2, 3, 0)))
        bpy.context.view_layer.update()
        parts = [obj for obj in root.children if obj.type == "MESH"]
        self.assertEqual(len(parts), 7)
        bounds = [world_bounds(part) for part in parts]
        self.assertEqual(tuple(round(min(low[i] for low, _ in bounds), 3) for i in range(3)), (-1.0, 0.5, -0.15))
        self.assertEqual(tuple(round(max(high[i] for _, high in bounds), 3) for i in range(3)), (5.0, 5.5, 3.0))

    def test_room_door_gap_is_centered_and_open_below_lintel(self):
        root = make_room()
        bpy.context.view_layer.update()
        roles = {obj.get("architecture_role"): obj for obj in root.children}
        left = world_bounds(roles["front_left"])
        right = world_bounds(roles["front_right"])
        lintel = world_bounds(roles["front_lintel"])
        self.assertAlmostEqual(left[1][0], -0.45, places=4)
        self.assertAlmostEqual(right[0][0], 0.45, places=4)
        self.assertAlmostEqual(lintel[0][2], 2.1, places=4)

    def test_room_parts_are_closed_meshes(self):
        import bmesh

        root = make_room()
        for obj in root.children:
            mesh = bmesh.new()
            mesh.from_mesh(obj.data)
            self.assertEqual(len(mesh.faces), 6)
            self.assertTrue(all(edge.is_manifold for edge in mesh.edges))
            mesh.free()

    def test_invalid_room_dimensions_leave_scene_unchanged(self):
        before = (len(bpy.data.objects), len(bpy.data.collections))
        with self.assertRaises(ValueError):
            make_room(wall_thickness=3.0)
        self.assertEqual((len(bpy.data.objects), len(bpy.data.collections)), before)

    def test_selection_expands_room_root_without_duplicates(self):
        from blender_arch_tools.selection import mesh_objects_from_selection

        root = make_room()
        meshes = mesh_objects_from_selection([root, root.children[0]])
        self.assertEqual(len(meshes), 7)
        self.assertEqual(len({obj.as_pointer() for obj in meshes}), 7)

    def test_audit_reports_empty_mesh_and_unapplied_scale(self):
        from blender_arch_tools.audit import inspect_object

        mesh = bpy.data.meshes.new("No geometry")
        obj = bpy.data.objects.new("Empty", mesh)
        bpy.context.collection.objects.link(obj)
        obj.scale = (2, 1, 1)
        issues = inspect_object(obj, bpy.context.evaluated_depsgraph_get())
        self.assertIn("empty evaluated mesh", issues)
        self.assertIn("unapplied scale", issues)

    def test_audit_reports_open_edges(self):
        from blender_arch_tools.audit import inspect_object

        bpy.ops.mesh.primitive_plane_add()
        issues = inspect_object(bpy.context.object, bpy.context.evaluated_depsgraph_get())
        self.assertIn("non-manifold edges: 4", issues)

    def test_audit_uses_generated_geometry(self):
        from blender_arch_tools.audit import inspect_object

        obj = generated_cube()
        issues = inspect_object(obj, bpy.context.evaluated_depsgraph_get())
        self.assertNotIn("empty evaluated mesh", issues)

    def test_audit_keeps_small_nonzero_faces_distinct_from_zero_area(self):
        from blender_arch_tools.audit import inspect_object

        mesh = bpy.data.meshes.new("Tiny triangle")
        mesh.from_pydata([(0, 0, 0), (1e-5, 0, 0), (0, 1e-5, 0)], [], [(0, 1, 2)])
        obj = bpy.data.objects.new("Tiny face", mesh)
        bpy.context.collection.objects.link(obj)
        issues = inspect_object(obj, bpy.context.evaluated_depsgraph_get())
        self.assertNotIn("zero-area faces: 1", issues)

    def test_audit_reports_truly_zero_area_face(self):
        from blender_arch_tools.audit import inspect_object

        mesh = bpy.data.meshes.new("Collinear triangle")
        mesh.from_pydata([(0, 0, 0), (1, 0, 0), (2, 0, 0)], [], [(0, 1, 2)])
        obj = bpy.data.objects.new("Flat face", mesh)
        bpy.context.collection.objects.link(obj)
        issues = inspect_object(obj, bpy.context.evaluated_depsgraph_get())
        self.assertIn("zero-area faces: 1", issues)

    def test_audit_writes_new_text_without_overwriting_notes(self):
        from blender_arch_tools.audit import write_report

        existing = bpy.data.texts.new("Arch Tools Audit")
        existing.write("My notes")
        bpy.ops.mesh.primitive_plane_add()
        report = write_report([bpy.context.object], bpy.context.evaluated_depsgraph_get())
        self.assertIsNot(report, existing)
        self.assertIn("non-manifold edges: 4", report.as_string())
        self.assertEqual(existing.as_string(), "My notes")

    def test_schedule_expands_room_root_and_reports_roles(self):
        from blender_arch_tools.schedule import schedule_rows
        from blender_arch_tools.selection import mesh_objects_from_selection

        root = make_room()
        bpy.context.view_layer.update()
        rows = schedule_rows(mesh_objects_from_selection([root]), bpy.context.evaluated_depsgraph_get())
        self.assertEqual(len(rows), 7)
        floor = next(row for row in rows if row["role"] == "floor")
        self.assertAlmostEqual(floor["width_bu"], 6.0)
        self.assertAlmostEqual(floor["depth_bu"], 5.0)
        self.assertAlmostEqual(floor["height_bu"], 0.15)

    def test_schedule_uses_evaluated_world_bounds(self):
        from blender_arch_tools.schedule import schedule_rows

        bpy.ops.mesh.primitive_cube_add()
        cube = bpy.context.object
        modifier = cube.modifiers.new("Two cubes", "ARRAY")
        modifier.count = 2
        parent = bpy.data.objects.new("Parent", None)
        bpy.context.collection.objects.link(parent)
        cube.parent = parent
        parent.scale = (2, 1, 1)
        bpy.context.view_layer.update()
        row = schedule_rows([cube], bpy.context.evaluated_depsgraph_get())[0]
        self.assertAlmostEqual(row["width_bu"], 8.0)

    def test_schedule_includes_geometry_nodes_material(self):
        from blender_arch_tools.schedule import schedule_rows

        material = bpy.data.materials.new("Concrete")
        obj = generated_cube(material)
        row = schedule_rows([obj], bpy.context.evaluated_depsgraph_get())[0]
        self.assertEqual(row["materials"], "Concrete")

    def test_schedule_csv_quotes_object_names(self):
        from blender_arch_tools.schedule import write_csv

        rows = [{"name": "Wall, north", "role": "wall", "width_bu": 4.0,
                 "depth_bu": 0.2, "height_bu": 3.0, "materials": "Brick;Plaster"}]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "schedule.csv"
            write_csv(path, rows)
            with path.open(newline="", encoding="utf-8") as file:
                parsed = list(csv.DictReader(file))
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["name"], "Wall, north")
        self.assertEqual(parsed[0]["width_bu"], "4.000000")

    def test_registered_operators_make_room_audit_and_export(self):
        import blender_arch_tools as addon

        addon.register()
        try:
            result = bpy.ops.arch_tools.make_room()
            self.assertEqual(result, {"FINISHED"})
            root = next(obj for obj in bpy.context.scene.objects if obj.get("arch_toolkit_room"))
            bpy.ops.object.select_all(action="DESELECT")
            root.select_set(True)
            bpy.context.view_layer.objects.active = root
            self.assertEqual(bpy.ops.arch_tools.audit(), {"FINISHED"})
            self.assertTrue(any(text.name.startswith("Arch Tools Audit") for text in bpy.data.texts))
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "room.csv"
                self.assertEqual(bpy.ops.arch_tools.export_schedule(filepath=str(path)), {"FINISHED"})
                with path.open(newline="", encoding="utf-8") as file:
                    self.assertEqual(len(list(csv.DictReader(file))), 7)
        finally:
            addon.unregister()

    def test_operators_reject_empty_selection_without_output(self):
        import blender_arch_tools as addon

        addon.register()
        try:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "empty.csv"
                self.assertEqual(bpy.ops.arch_tools.audit(), {"CANCELLED"})
                self.assertEqual(bpy.ops.arch_tools.export_schedule(filepath=str(path)), {"CANCELLED"})
                self.assertFalse(path.exists())
            self.assertEqual(len(bpy.data.texts), 0)
        finally:
            addon.unregister()


if __name__ == "__main__":
    unittest.main(argv=[__file__])
