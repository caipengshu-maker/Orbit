"""Save a camera, Cycles lights and a clean artist's viewport with each Orbit rig."""
from math import sin, cos
import bpy
from mathutils import Vector

# Bounds include the celebration jump and the outstretched approval pose.
# Coordinates are in Blender space. Lens angles match the companion.
FRAMES = {
    'pip':   ((0, .033, 1.714), .410, .215, 4.20),
    'forge': ((.055, -.031, 1.283), .360, .215, 3.36),
    'luma':  ((0, .028, 1.789), .220, .140, 5.07),
    'beat':  ((0, -.028, 1.445), .310, .215, 3.43),
}


def prepare(scene, code):
    from studio import lights
    if code in FRAMES:
        point, yaw, pitch, span = FRAMES[code]
    else:
        from studio import bbox
        from collection_v3 import VIEWS
        point, extent = bbox()
        yaw, pitch = VIEWS[code][:2]
        span = max(extent)*1.44
    target = Vector(point)
    scene.name = 'Orbit · ' + code.upper()
    lights(scene, target, span)
    camera = scene.camera
    camera.name = 'Orbit · Portrait'
    camera.location = target + Vector((sin(yaw)*cos(pitch), -cos(yaw)*cos(pitch), sin(pitch))) * 10
    camera.rotation_euler = (target-camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.passepartout_alpha = .86
    rig = bpy.data.collections.new('Orbit · Studio')
    scene.collection.children.link(rig)
    for obj in list(scene.objects):
        if obj.type in ('CAMERA', 'LIGHT'):
            for group in list(obj.users_collection):
                group.objects.unlink(obj)
            rig.objects.link(obj)
        obj.select_set(False)
    bpy.context.view_layer.objects.active = None
    scene.render.resolution_x = scene.render.resolution_y = 1440
    scene.render.filepath = '//renders/' + code + '-'
    scene.cycles.samples = 32
    scene.frame_set(1)
    for area in bpy.context.screen.areas:
        if area.type != 'VIEW_3D':
            continue
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.shading.type = 'MATERIAL'
        space.shading.studio_light = 'studio.exr'
        space.shading.studiolight_background_alpha = 0
        view = space.region_3d
        view.view_location = target
        view.view_rotation = camera.rotation_euler.to_quaternion()
        view.view_distance = span * 1.35
        view.view_perspective = 'CAMERA'
        view.view_camera_zoom = 1
