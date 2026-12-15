"""Blender Arch Tools add-on. See README for installation and scope."""

import bpy
from bpy.props import FloatProperty, StringProperty
from bpy_extras.io_utils import ExportHelper

from .audit import write_report
from .room import create_room
from .schedule import schedule_rows, write_csv
from .selection import mesh_objects_from_selection

bl_info = {
    "name": "Blender Arch Tools",
    "author": "ritiksh22 and contributors",
    "version": (0, 2, 0),
    "blender": (4, 3, 0),
    "location": "View3D > Sidebar > Arch Tools",
    "description": "Room shells, geometry audit, and object schedules",
    "category": "3D View",
}


class ARCHTOOLS_OT_make_room(bpy.types.Operator):
    """Create a room shell with a centered opening in the front wall"""

    bl_idname = "arch_tools.make_room"
    bl_label = "Create Room Shell"
    bl_options = {"REGISTER", "UNDO"}

    width: FloatProperty(name="Outer width (BU)", default=6.0, min=0.001)
    depth: FloatProperty(name="Outer depth (BU)", default=5.0, min=0.001)
    height: FloatProperty(name="Wall height (BU)", default=3.0, min=0.001)
    wall_thickness: FloatProperty(name="Wall thickness (BU)", default=0.2, min=0.001)
    door_width: FloatProperty(name="Door width (BU)", default=0.9, min=0.001)
    door_height: FloatProperty(name="Door height (BU)", default=2.1, min=0.001)
    slab_thickness: FloatProperty(name="Slab thickness (BU)", default=0.15, min=0.001)

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and context.scene is not None

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        try:
            root = create_room(
                context.scene, context.scene.cursor.location,
                self.width, self.depth, self.height, self.wall_thickness,
                self.door_width, self.door_height, self.slab_thickness,
            )
        except ValueError as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        bpy.ops.object.select_all(action="DESELECT")
        root.select_set(True)
        context.view_layer.objects.active = root
        self.report({"INFO"}, f"Created {root.name}; select it for audit or schedule.")
        return {"FINISHED"}


class ARCHTOOLS_OT_audit(bpy.types.Operator):
    """Audit selected meshes and write a new Text report"""

    bl_idname = "arch_tools.audit"
    bl_label = "Audit Selected Geometry"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and context.scene is not None

    def execute(self, context):
        meshes = mesh_objects_from_selection(context.selected_objects)
        if not meshes:
            self.report({"WARNING"}, "Select mesh objects or a parent containing meshes.")
            return {"CANCELLED"}
        report = write_report(meshes, context.evaluated_depsgraph_get())
        self.report({"INFO"}, f"Audit saved as Text: {report.name}")
        return {"FINISHED"}


class ARCHTOOLS_OT_export_schedule(bpy.types.Operator, ExportHelper):
    """Save an inventory of selected meshes and mesh descendants"""

    bl_idname = "arch_tools.export_schedule"
    bl_label = "Export Object Schedule"
    filename_ext = ".csv"
    filter_glob: StringProperty(default="*.csv", options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and context.scene is not None

    def execute(self, context):
        meshes = mesh_objects_from_selection(context.selected_objects)
        if not meshes:
            self.report({"WARNING"}, "Select mesh objects or a parent containing meshes.")
            return {"CANCELLED"}
        rows = schedule_rows(meshes, context.evaluated_depsgraph_get())
        try:
            write_csv(self.filepath, rows)
        except OSError as error:
            self.report({"ERROR"}, f"Could not write CSV: {error}")
            return {"CANCELLED"}
        self.report({"INFO"}, f"Exported {len(rows)} object(s).")
        return {"FINISHED"}


class ARCHTOOLS_PT_tools(bpy.types.Panel):
    """Architecture workflow tools in the 3D View sidebar."""

    bl_label = "Blender Arch Tools"
    bl_idname = "ARCHTOOLS_PT_tools"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Arch Tools"

    def draw(self, context):
        column = self.layout.column(align=True)
        column.operator("arch_tools.make_room", icon="MESH_CUBE")
        column.separator()
        column.operator("arch_tools.audit", icon="VIEWZOOM")
        column.operator("arch_tools.export_schedule", icon="EXPORT")


CLASSES = (
    ARCHTOOLS_OT_make_room,
    ARCHTOOLS_OT_audit,
    ARCHTOOLS_OT_export_schedule,
    ARCHTOOLS_PT_tools,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
