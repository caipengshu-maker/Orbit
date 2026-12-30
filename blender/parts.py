"""Small manufacturing tools for the magnetic, marine and monowheel rigs.

All mesh sections are specified in metres, in parent space. The control empties
never get joined; a baked draw group therefore has exactly one pivot and finish.
"""
from math import cos, sin, pi, copysign, tau
import bpy
from studio import MATS


def ease(t, start=0, end=1):
    t = max(0., min(1., (t-start)/(end-start)))
    return t*t*(3-2*t)


def arch(t, at, width):
    return ease(1-abs(t-at)/width)


def gate(t, a, b, c, d):
    return ease(t,a,b)*(1-ease(t,c,d))


def solid(parent, mat, name, points, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    mesh.materials.append(MATS[mat])
    for face in mesh.polygons:
        face.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    return obj


def canopy(parent, mat, profile, power=.82, name="Radome", n=48):
    """Loft sections along -Y: y, half-width, half-height, optional z and x."""
    vertices, faces = [], []
    def corner(v):
        return copysign(abs(v)**power, v)
    for k, row in enumerate(profile):
        y, w, h, z, x = (*row, 0, 0)[:5]
        for j in range(n):
            a = j*tau/n
            vertices.append((x+w*corner(cos(a)), y, z+h*corner(sin(a))))
            if k:
                a, b = (k-1)*n+j, (k-1)*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
    faces += [tuple(reversed(range(n))), tuple(range(len(vertices)-n,len(vertices)))]
    return solid(parent, mat, name, vertices, faces)


def rolled(parent, mat, name, profile, n=48):
    """Continuous turned cross-section in XY, (radius, z) counterclockwise."""
    points, faces = [], []
    m = len(profile)
    for i in range(n):
        a = i*tau/n
        for j,(radius,z) in enumerate(profile):
            points.append((radius*cos(a), radius*sin(a), z))
            u,v = i*m+j, i*m+(j+1)%m
            faces.append((u,(u+m)%(n*m),(v+m)%(n*m),v))
    return solid(parent, mat, name, points, faces)


def compact(root):
    """Keep moving joints intact; batch only like-coated static siblings.

    Convert the bevel + weighted-normal stack before joining. This avoids
    changing the effective radii on differently sized housings at export.
    """
    groups = {}
    for obj in root.children_recursive:
        if obj.type in {'MESH','CURVE'} and not obj.children and len(obj.data.materials)==1:
            groups.setdefault((obj.parent,obj.data.materials[0]),[]).append(obj)
    ctx = bpy.context
    bpy.ops.object.select_all(action='DESELECT')
    for members in groups.values():
        if len(members) > 1:
            for obj in members:
                obj.select_set(True)
    if not ctx.selected_objects:
        return
    ctx.view_layer.objects.active = ctx.selected_objects[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.select_all(action='DESELECT')
    for (parent,mat), members in groups.items():
        if len(members) > 1:
            for obj in members:
                obj.select_set(True)
            ctx.view_layer.objects.active = members[0]
            bpy.ops.object.join()
            members[0].name = parent.name + "_" + mat.name
            members[0].select_set(False)
