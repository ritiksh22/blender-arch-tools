"""Export a basic object inventory using evaluated world bounding boxes."""

import csv
from pathlib import Path

from mathutils import Vector


FIELDS = ("name", "role", "width_bu", "depth_bu", "height_bu", "materials")


def schedule_rows(objects, depsgraph):
    """Return one inventory row per mesh object, sorted by object name."""
    rows = []
    for obj in sorted(objects, key=lambda item: item.name):
        if obj.type != "MESH":
            raise TypeError("Object schedule accepts mesh objects only.")
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        try:
            materials = ";".join(dict.fromkeys(material.name for material in mesh.materials if material))
            if mesh.vertices:
                points = [evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box]
                dimensions = [max(point[axis] for point in points) - min(point[axis] for point in points) for axis in range(3)]
            else:
                dimensions = [0.0, 0.0, 0.0]
        finally:
            evaluated.to_mesh_clear()
        rows.append({
            "name": obj.name,
            "role": obj.get("architecture_role", ""),
            "width_bu": dimensions[0],
            "depth_bu": dimensions[1],
            "height_bu": dimensions[2],
            "materials": materials,
        })
    return rows


def write_csv(filepath, rows):
    """Write a schedule to the user-selected CSV path."""
    with Path(filepath).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                **row,
                "width_bu": f"{row['width_bu']:.6f}",
                "depth_bu": f"{row['depth_bu']:.6f}",
                "height_bu": f"{row['height_bu']:.6f}",
            })
