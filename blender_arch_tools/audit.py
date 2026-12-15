"""Read-only geometry checks for architectural models."""

import bmesh
import bpy


def inspect_object(obj, depsgraph):
    """Return plain-language findings for one evaluated mesh object."""
    if obj.type != "MESH":
        raise TypeError("Geometry audit accepts mesh objects only.")

    issues = []
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        if len(mesh.vertices) == 0:
            issues.append("empty evaluated mesh")
        else:
            editable = bmesh.new()
            try:
                editable.from_mesh(mesh)
                loose = sum(not vertex.link_edges for vertex in editable.verts)
                non_manifold = sum(not edge.is_manifold for edge in editable.edges)
                zero_area = sum(face.calc_area() <= 1e-9 for face in editable.faces)
                if loose:
                    issues.append(f"loose vertices: {loose}")
                if non_manifold:
                    issues.append(f"non-manifold edges: {non_manifold}")
                if zero_area:
                    issues.append(f"zero-area faces: {zero_area}")
            finally:
                editable.free()
    finally:
        evaluated.to_mesh_clear()

    if any(abs(value - 1.0) > 1e-6 for value in obj.scale):
        issues.append("unapplied scale")
    return issues


def write_report(objects, depsgraph):
    """Write findings to a new Text datablock, preserving earlier reports."""
    report = bpy.data.texts.new("Arch Tools Audit")
    lines = ["Blender Arch Tools geometry audit", f"Mesh objects: {len(objects)}", ""]
    if not objects:
        lines.append("No mesh objects selected.")
    for obj in sorted(objects, key=lambda item: item.name):
        findings = inspect_object(obj, depsgraph)
        lines.append(f"{obj.name}: {', '.join(findings) if findings else 'OK'}")
    report.write("\n".join(lines) + "\n")
    return report
