"""Expand a selection of objects to unique mesh descendants."""


def mesh_objects_from_selection(selected):
    """Return selected mesh objects and mesh children of selected roots."""
    pending = list(selected)
    seen = set()
    meshes = []
    while pending:
        obj = pending.pop()
        identity = obj.as_pointer()
        if identity in seen:
            continue
        seen.add(identity)
        pending.extend(obj.children)
        if obj.type == "MESH":
            meshes.append(obj)
    return sorted(meshes, key=lambda obj: obj.name)
