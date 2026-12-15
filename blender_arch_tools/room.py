"""Create a simple architectural room shell without changing existing objects."""

import math

import bpy


_BOX_FACES = (
    (3, 2, 1, 0),  # bottom
    (4, 5, 6, 7),  # top
    (0, 1, 5, 4),  # front
    (1, 2, 6, 5),  # right
    (2, 3, 7, 6),  # back
    (3, 0, 4, 7),  # left
)


def _box(collection, root, name, role, center, size):
    half_x, half_y, half_z = (value / 2 for value in size)
    vertices = [
        (-half_x, -half_y, -half_z),
        (half_x, -half_y, -half_z),
        (half_x, half_y, -half_z),
        (-half_x, half_y, -half_z),
        (-half_x, -half_y, half_z),
        (half_x, -half_y, half_z),
        (half_x, half_y, half_z),
        (-half_x, half_y, half_z),
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], _BOX_FACES)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.parent = root
    obj.location = center
    obj["architecture_role"] = role
    return obj


def create_room(
    scene,
    location,
    width,
    depth,
    height,
    wall_thickness,
    door_width,
    door_height,
    slab_thickness,
):
    """Add a seven-part room shell and return its root Empty.

    Width and depth are outer dimensions. The centered door opens on the
    negative-Y wall. All dimensions are Blender units.
    """
    values = (width, depth, height, wall_thickness, door_width, door_height, slab_thickness)
    if not all(math.isfinite(value) and value > 0 for value in values):
        raise ValueError("All room dimensions must be positive, finite numbers.")
    if width <= 2 * wall_thickness or depth <= 2 * wall_thickness:
        raise ValueError("Room width and depth must exceed twice the wall thickness.")
    if door_width >= width - 2 * wall_thickness or door_height >= height:
        raise ValueError("Door width and height must fit inside the front wall.")

    collection = bpy.data.collections.new("Arch Room")
    scene.collection.children.link(collection)
    root = bpy.data.objects.new("Arch Room", None)
    collection.objects.link(root)
    root.empty_display_type = "CUBE"
    root.empty_display_size = 0.5
    root.location = location
    root["arch_toolkit_room"] = True
    root["width_bu"] = width
    root["depth_bu"] = depth
    root["height_bu"] = height
    root["wall_thickness_bu"] = wall_thickness
    root["door_width_bu"] = door_width
    root["door_height_bu"] = door_height
    root["slab_thickness_bu"] = slab_thickness

    half_width = width / 2
    half_depth = depth / 2
    wall_half = wall_thickness / 2
    side_x = half_width - wall_half
    front_y = -half_depth + wall_half
    back_y = half_depth - wall_half
    front_inner_half = half_width - wall_thickness
    gap_half = door_width / 2
    side_segment_width = front_inner_half - gap_half
    side_segment_center = (front_inner_half + gap_half) / 2

    _box(collection, root, "Floor Slab", "floor", (0, 0, -slab_thickness / 2), (width, depth, slab_thickness))
    _box(collection, root, "Left Wall", "left_wall", (-side_x, 0, height / 2), (wall_thickness, depth, height))
    _box(collection, root, "Right Wall", "right_wall", (side_x, 0, height / 2), (wall_thickness, depth, height))
    _box(collection, root, "Back Wall", "back_wall", (0, back_y, height / 2), (width - 2 * wall_thickness, wall_thickness, height))
    _box(collection, root, "Front Left", "front_left", (-side_segment_center, front_y, height / 2), (side_segment_width, wall_thickness, height))
    _box(collection, root, "Front Right", "front_right", (side_segment_center, front_y, height / 2), (side_segment_width, wall_thickness, height))
    _box(collection, root, "Front Lintel", "front_lintel", (0, front_y, (height + door_height) / 2), (door_width, wall_thickness, height - door_height))
    return root
