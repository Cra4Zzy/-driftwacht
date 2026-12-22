"""Count evaluated triangles in the saved station and sample the game lights."""
from math import cos, sin
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
counts = {}
total = 0
for instance in graph.object_instances:
    obj = instance.object
    if obj.type != 'MESH' or obj.hide_render:
        continue
    mesh = obj.data
    key = mesh.as_pointer()
    if key not in counts:
        counts[key] = len(mesh.loop_triangles)
    total += counts[key]
print('Triangles including instances', total)
print('Triangles per distinct mesh, summed', sum(counts.values()))
assert total >= 35_000_000

def project(t, u, v, z):
    p = Vector((u*cos(t)-v*sin(t), u*sin(t)+v*cos(t), z))
    q = world_to_camera_view(scene, scene.camera, p)
    print('Projected light', q.x, 1-q.y)

project(0, 0, .4, 7.66)
for side in [-1, 1]:
    project(-side*.51, side*5.96-1.568*1.209, 2.48-2.433*1.29, -.883)
