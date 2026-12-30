"""Reopen and verify shipped Orbit sources. Run in Blender, never in the artist UI.

blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P scripts/check-blends.py
"""
import hashlib
import json
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
POSES = {
    'pip': ('secret_2', .616), 'forge': ('secret_1', .49),
    'luma': ('secret_1', .58), 'beat': ('success_1', .54),
    'ink': ('secret_1', .46), 'fold': ('success_2', .62),
    'mochi': ('secret_2', .54), 'nova': ('success', .72),
    'mio': ('success', .56), 'zip': ('secret_1', .43), 'helio': ('secret_1', .59),
}
SUPPORTS = {
    'pip': ('Paw',), 'forge': ('Forge_Axles',), 'beat': ('Kick',),
    'ink': ('Ink_Arm',), 'fold': ('Perch',), 'mochi': ('Dig', 'Heel', 'Lamella', 'Hub'),
    'zip': ('Zip_Rim',),
}


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def check_scene(scene, code, manifest):
    paths = bpy.utils.blend_paths(absolute=False, packed=False)
    require(not paths and not bpy.data.libraries, 'Unexpected external files: ' + str(paths))
    require(scene.render.fps / scene.render.fps_base == 30, 'Expected 30 fps')
    require(scene.render.filepath.startswith('//'), 'Absolute render destination')
    require(scene.render.engine == 'CYCLES' and scene.render.film_transparent, 'Render settings')
    cam = scene.camera
    require(cam and cam.data.type == 'ORTHO' and cam.data.ortho_scale > 0, 'Camera')
    lights = {o.name: o.data.energy for o in scene.objects if o.type == 'LIGHT'
              and o.data.type == 'AREA' and not o.hide_render and o.data.energy > 0}
    require(len(lights) == 4, 'Expect four active area lights')
    used = set()
    for obj in scene.objects:
        if obj.type in {'MESH', 'CURVE'}:
            require(obj.material_slots, 'No material: ' + obj.name)
            for slot in obj.material_slots:
                mat = slot.material
                require(mat and mat.node_tree and mat.node_tree.nodes.get('Principled BSDF'),
                        'Missing Principled BSDF: ' + obj.name)
                used.add(mat.name)
    require(set(manifest['materials']['slots']) <= used, 'Missing palette slots')
    for name in [*manifest['anchors'].values(), *manifest['stage']['eyes'], *manifest['stage']['secondary']]:
        require(name in scene.objects, 'Missing rig node: ' + name)
    motions = manifest['motions'].copy()
    if 'arrival' in manifest['stage']:
        motions['arrival'] = manifest['stage']['arrival']
    markers = sorted((m.frame, m.name) for m in scene.timeline_markers)
    require(len(markers) == len(motions), 'Marker count')
    cursor = 1
    for frame, name in markers:
        item = motions[name]
        require(cursor == item['frame'] == frame, f'{name} marker at {frame}, expected {cursor}')
        cursor += 1 + round(item['seconds'] * 30)
    require((scene.frame_start, scene.frame_end) == (1, cursor - 1), 'Frame range')
    animated = [o.name for o in scene.objects if o.animation_data and o.animation_data.action]
    require(animated, 'No keyed animation')
    return dict(frameRange=[1, cursor - 1], fps=30, markers=len(markers), keyedObjects=len(animated),
                camera=cam.name, orthoScale=cam.data.ortho_scale, lights=lights, materials=sorted(used),
                unpackedPaths=list(paths), libraries=len(bpy.data.libraries))


def seams(scene, motions):
    def sample(frame):
        scene.frame_set(frame)
        return np.array([o.matrix_world for o in scene.objects if o.type not in {'LIGHT', 'CAMERA'}])

    def gap(a, b):
        return float(np.max(np.abs(sample(a) - sample(b))))

    loops = {k: gap(m['frame'], m['frame'] + round(m['seconds'] * 30))
             for k, m in motions.items() if m['loop']}
    enter, hold = motions['approval_enter'], motions['approval_hold']
    approval = gap(enter['frame'] + round(enter['seconds'] * 30), hold['frame'])
    require(max(*loops.values(), approval) < 1e-4, 'Endpoint mismatch')
    return dict(loops=loops, approvalEnterToHold=approval)


def contact(scene, code, motions):
    """Measure actual evaluated mesh bottoms; the rigs are rigid, with no shape keys."""
    scene.frame_set(1)
    graph = bpy.context.evaluated_depsgraph_get()
    prefixes = SUPPORTS.get(code)
    supports = [o for o in scene.objects if o.type == 'EMPTY' and prefixes and o.name.startswith(prefixes)]
    pivots = [o for o in supports if not o.name.startswith(('Lamella', 'Hub')) and
              (code != 'ink' or o.name.endswith(('_3', '_4', '_5')))]
    meshes = []
    for obj in scene.objects:
        if obj.type != 'MESH' or (prefixes and obj.parent not in supports):
            continue
        evaluated = obj.evaluated_get(graph)
        vertices = evaluated.data.vertices
        points = np.empty(3 * len(vertices), dtype='f')
        vertices.foreach_get('co', points)
        meshes.append((obj, points.reshape(-1, 3)))
    require(meshes, 'No contact geometry: ' + code)
    measured = {}
    for key in ('idle', 'approval_hold', POSES.get(code, ('success',))[0]):
        item = motions[key]
        start = item['frame']
        end = start + round(30 * item['seconds'])
        frames = sorted(set(range(start, end + 1, 4)) | {end})
        heights, positions = [], []
        for frame in frames:
            scene.frame_set(frame)
            floor = float('inf')
            for obj, points in meshes:
                row = obj.matrix_world[2]
                z = (points @ np.asarray(row[:3], dtype='f')).min() + row[3]
                floor = min(floor, float(z))
            heights.append(floor)
            if pivots:
                positions.append([tuple(p.matrix_world.translation[:2]) for p in pivots])
        info = dict(samples=len(frames), minZ=min(heights), maxZ=max(heights),
                    minFrame=frames[heights.index(min(heights))], maxFrame=frames[heights.index(max(heights))])
        if positions:
            drift = np.linalg.norm(np.array(positions) - positions[0], axis=2).max(axis=0)
            info.update(mostStablePivot=pivots[drift.argmin()].name, maxXYDistance=float(drift.min()))
        measured[key] = info
    return dict(pivotPrefixes=list(prefixes or []), meshes=len(meshes), stepFrames=4, measurements=measured)


def render(scene, code, manifest):
    motion, moment = POSES.get(code, ('approval_hold', .4))
    spec = manifest['motions'][motion]
    frame = spec['frame'] + round(moment * spec['seconds'] * scene.render.fps)
    target = ROOT / 'previews' / 'blender' / (code + '.png')
    target.parent.mkdir(parents=True, exist_ok=True)
    scene.frame_set(frame)
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 8
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 4
    scene.render.resolution_x = scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(target)
    require(bpy.ops.render.render(write_still=True) == {'FINISHED'}, 'Render failed')
    image = bpy.data.images.load(str(target), check_existing=False)
    rgba = np.empty(480 * 480 * 4, dtype='f')
    image.pixels.foreach_get(rgba)
    bpy.data.images.remove(image)
    y, x = np.where(rgba.reshape(480, 480, 4)[:, :, 3] > .02)
    require(len(x) > 2500, 'Empty render')
    bounds = [int(x.min()), int(479 - y.max()), int(x.max() + 1), int(480 - y.min())]
    require(min(bounds[:2]) > 0 and max(bounds[2:]) < 480, 'Portrait hits frame edge')
    return dict(png=target.relative_to(ROOT).as_posix(), sha256=digest(target),
                motion=motion, label=spec['label'], frame=frame, alphaBounds=bounds)


def main():
    if not bpy.app.background:
        raise RuntimeError('Run in a separate Blender background process.')
    registry = json.loads((ROOT / 'characters/registry.json').read_text('utf8'))
    report = dict(blender=bpy.app.version_string, renderer='Cycles CPU 480x480 8 spp', rigs={})
    for entry in registry['characters']:
        code = entry['id']
        manifest = json.loads((ROOT / 'characters' / entry['manifest']).read_text('utf8'))
        path = ROOT / 'blender' / (code + '.blend')
        print('Reopening', path, flush=True)
        sha = digest(path)
        result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        require(result == {'FINISHED'}, 'Cannot open ' + code)
        scene = bpy.context.scene
        details = check_scene(scene, code, manifest)
        details['maxWorldMatrixDelta'] = seams(scene, manifest['motions'])
        details['contact'] = contact(scene, code, manifest['motions'])
        details['portrait'] = render(scene, code, manifest)
        require(digest(path) == sha, '.blend changed during inspection')
        report['rigs'][code] = dict(sha256=sha, **details)
        print(code, details['portrait'], flush=True)
    output = ROOT / 'evidence/blender.json'
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    main()
