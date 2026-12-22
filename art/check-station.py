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

# Export the light anchors in texture coordinates, including the tilt of A-01.
import json
from math import pi

def project(t, u, v, z, group):
    obj = next(o for o in scene.objects if o.name.startswith(group+' |') and o.type=='MESH')
    p = obj.matrix_world @ Vector((u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),z))
    q = world_to_camera_view(scene, scene.camera, p)
    return [round(q.x,8),round(1-q.y,8)]

lights = [project(0,0,.4,7.66,'33')]
doors, strips = [], []
for side in [-1,1]:
    group='06' if side<0 else '07'
    def dock(a,u,z):
        return project(-side*.532,side*6.52+a*1.25,2.88+u*1.29,z,group)
    for i in [1,5,9,14]:
        lights.append(project(pi/2+side*(i+.5)*.13,9.19,0,2.83 if i==1 else 2.35,'04' if side<0 else '05'))
    for i in [3,7,10,13,16]:
        lights.append(project(pi/2+side*(i+.5)*.13,10.035,0,2.63,'16'))
    for k in [-1,1]:
        arc=.534 if k<0 else .382
        lights.append(project(pi/2+side*(2.21+arc*1.012),10.139,0,k*1.009,'11'))
    doors.extend(dock(edge*1.512,-.749,.543) for edge in [-1,1])
    strips.append([[dock(edge*1.568,-2.433+j*.32,-.883) for edge in [-1,1]] for j in range(8)])
print('ANCHORS',json.dumps(dict(lights=lights,doorLamps=doors,strips=strips)))
