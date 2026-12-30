"""Optional, declarative face controls. No Blender import: also used by pack tools.

Coordinates refer to glTF's local XYZ. The third travel value is the visor
slope: an eye moving outwards follows the glass back along local Z.
"""
import json
import struct
from pathlib import Path


def pair(stem):
    return [stem + side for side in 'LR']


# style, travel XYZ, eyelid floor/ceiling and relative luminous intensity cap,
# brows, smile arcs, cheeks, follow-through joints (order follows the rig).
PROFILES = {
    'pip': ('receiver', [.084, .047, .115], [.105, 1.21, 1.18],
            [], pair('Crescent'), pair('Flush'), []),
    'forge': ('treads', [.051, .028, 0], [.13, 1.17, 1.22],
              pair('Forge_Brow_'), [], [], ['Forge_Digit_D', 'Forge_Digit_U']),
    'luma': ('foil', [.052, .043, .15], [.12, 1.19, 1.20],
             [], [], [], ['Remex', 'Remex.001']),
    'beat': ('sync', [.045, .028, .08], [.132, 1.19, 1.24],
             [], ['Smile -1', 'Smile 1'], [], ['Uh-oh -1', 'Uh-oh 1']),
    'ink': ('sneak', [.068, .041, .105], [.128, 1.21, 1.15],
            ['Ink_Brow-1', 'Ink_Brow1'], [], [],
            [f'Ink_Arm{side}_{section}' for side in (-1, 1) for section in (3, 4, 5)]),
    'fold': ('crest', [.046, .032, .142], [.12, 1.18, 1.14],
             pair('Brow'), [], [], ['Plume0', 'Plume2']),
    'mochi': ('shell', [.049, .028, .214], [.128, 1.16, 1.14],
              [], [], pair('Peach'), ['Sniff', 'DigL', 'DigR']),
    'nova': ('aperture', [.098, .092, 0], [.52, 1.22, 1.26],
             [], [], [], [f'Nova_Shuttle_{n}' for n in range(2, 6)]),
    'mio': ('fluke', [.049, .053, 0], [.11, 1.19, 1.14],
            ['Mio_Brow_R', 'Mio_Brow_L'], [], [], ['Mio_Fork']),
    'zip': ('brake', [.052, .029, .09], [.12, 1.16, 1.21],
            ['Zip_Brow_R', 'Zip_Brow_L'], [], [], ['Zip_Aerial_R', 'Zip_Aerial_L']),
    'helio': ('orbits', [.019, .012, 0], [.12, 1.11, 1.14],
              [], [], [], pair('Helio_Whisker')),
}


def describe(code, eyes, secondary, model=None):
    """Identify authored eye shapes from the actual sampled tracks, not labels."""
    if code not in PROFILES or not eyes:
        return None
    style, travel, gain, brows, smiles, cheeks, detail = PROFILES[code]
    nodes = dict(brows=brows, smiles=smiles, cheeks=cheeks, detail=detail)
    if model is None:
        model = Path(__file__).resolve().parents[1] / 'characters' / code / (code + '.glb')
    authored = []
    if Path(model).is_file():
        with Path(model).open('rb') as f:
            size = struct.unpack_from('<I', f.read(20), 12)[0]
            doc = json.loads(f.read(size))
        surfaces = set(eyes + smiles)
        if style == 'sync':
            surfaces.update(detail)
        if style == 'aperture':
            surfaces.add('Nova_Retina')
        for clip in doc.get('animations', ()):
            key = clip['name'].removeprefix(code.upper() + '_').lower()
            if key != 'arrival' and any(doc['nodes'][c['target']['node']]['name'] in surfaces
                                        for c in clip['channels']):
                authored.append(key)
    else:
        # A rig may be described before its first export: opt out of additive
        # eye animation entirely on active shots until the GLB is available.
        from collection_v3 import EXTRA
        authored = ['idle', 'working', 'thinking', 'tool_running', 'waiting',
                    'approval_enter', 'approval_hold', 'approved', 'success',
                    'failed', 'offline', 'sleep', *EXTRA]
    return dict(style=style, travel=travel, gain=gain, nodes=nodes, authoredEyes=authored)
