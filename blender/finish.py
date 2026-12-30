"""Orbit materials and contact footprints. describe() is also used outside Blender.

An anchor is expressed in glTF joint space (+Y up, +Z forward); sizes denote
the two axes of the entire soft contact, not the dimensions of the hard part.
"""


def describe(code):
    def pad(name, offset, size):
        return dict(node=name, offset=offset, size=size)

    feet = {
        'pip': [pad('Paw'+k, [0, -.1515, .051], [.91, 1.08])
                for k in ('ForeL', 'ForeR', 'HindL', 'HindR')],
        'forge': [pad('Forge_Axles', [s*.83, -.3476, t*.286], [.9, 1.42])
                  for s in (-1, 1) for t in (-1, 1)],
        'beat': [pad('Kick '+s, [0, -.3145, .079], [.97, 1.28]) for s in 'LR'],
        'ink': [pad('Ink_Arm%d_4' % (s*i), [0, -.129, .112], [.66, .83])
                for s in (-1, 1) for i in range(1, 5)],
        'fold': [pad('Perch'+s, [0, -.124, .066], [.78, 1.14]) for s in 'LR'],
        'mochi': [pad(k+s, [0, -.213, .039], [.99, 1.15])
                  for k in ('Dig', 'Heel') for s in 'LR'],
        'zip': [pad('Zip_Axle', [0, -.565, 0], [1.08, .94])]
    }
    return dict(contacts=feet.get(code, []), hover=code in ('luma', 'mio', 'nova', 'helio'))


def apply(code):
    if code in SHELLS:
        _surfaces(code)
    _occlusion()


# Metallic, roughness, glaze weight, glaze roughness, optional brushing.
# The GLB carries these values, including clearcoat and anisotropy. Swatches
# replace only the base colour so each construction keeps its own response.
RESIN = (.055, .395, .11, .32)
SATIN = (.085, .472, .062, .39)
GLAZE = (.024, .315, .325, .185)
ALLOY = (.63, .326, .043, .34, .34)
FERRO = (.47, .37, .023, .36, .26)
SOFT = (.02, .65, 0, .5)
LENS = (.23, .215, .56, .142)
PLATE = (.845, .272, .039, .26, .47)
RUBBER = (.014, .785, 0, .55)
COMMON = {
    **dict.fromkeys(('steel','titanium','Titanium','machined','Brass','bronze',
                     'Palladium','Beryllium','gold','Champagne','Gilt','Sunset'),PLATE),
    **dict.fromkeys(('dark','ink','Slate','Graphite','Bathyal','Night','Gunmetal',
                     'Edge','glass_edge'),FERRO),
    **dict.fromkeys(('lens','visor','display','mirror','Iris','Abyss','Optic',
                     'Obsidian','Navy','glass'),LENS),
    **dict.fromkeys(('pad','Sole','cloth','Seal','tread','Tread'),SOFT),
    **dict.fromkeys(('rubber','studio foam','Tyre'),RUBBER),
    'eye': (.02,.44,0,.3), 'light': (.015,.365,0,.3),
    'black': (.16,.46,0,.3), 'Bakelite': (.12,.48,.088,.3),
    'Malt': (.29,.43,.064,.32), 'pearl': (.34,.34,.19,.27),
    'Carbon': (.26,.485,.032,.34,.22), 'Lagoon': (.53,.228,.37,.125),
    'Cloud': (.24,.336,.192,.185), 'Ocean': (.35,.32,.193,.25)
}
SHELLS = {
    'pip': (SATIN,RESIN,ALLOY),
    'forge': ((.355,.411,.082,.37,.23),SATIN,(.29,.387,.135,.33)),
    'luma': ((.195,.359,.226,.26),(.145,.408,.142,.26),ALLOY),
    'beat': ((.12,.336,.169,.28),RESIN,(.18,.387,.087,.31)),
    'ink': ((.035,.513,.051,.36),(.061,.429,.075,.29),(.073,.46,.064,.28)),
    'fold': ((.21,.406,.061,.35,.29),(.3,.367,.094,.28),ALLOY),
    'mochi': (GLAZE,(.012,.369,.265,.215),(.72,.328,.081,.25,.31)),
    'nova': ((.41,.334,.178,.228),GLAZE,ALLOY),
    'mio': ((.157,.352,.218,.251),(.055,.434,.136,.31),(.285,.327,.17,.23)),
    'zip': ((.235,.326,.316,.203),(.116,.373,.217,.26),ALLOY)
}


def _surfaces(code):
    from studio import MATS, rgb
    mats={**COMMON,**dict(zip(('primary','secondary','accent'), SHELLS[code]))}
    # These fixed colours sit in moving seals; give them just enough value
    # separation to read against charcoal wallpaper. Swatches remain unchanged.
    seals={'dark':'#334357','rubber':'#272e39','tread':'#434e59','Tyre':'#212433',
           'Tread':'#3b424e','studio foam':'#303345','Night':'#2a2042','Slate':'#32435c'}
    for name,mat in MATS.items():
        bsdf=mat.node_tree.nodes['Principled BSDF'].inputs
        if name in mats:
            metal,rough,coat,haze,*grain=mats[name]
            for k,v in (('Metallic',metal),('Roughness',rough),('Coat Weight',coat),
                        ('Coat Roughness',haze),('Anisotropic',grain[0] if grain else 0)):
                bsdf[k].default_value=v
        if name in seals:
            mat.diffuse_color=rgb(seals[name])
            bsdf['Base Color'].default_value=mat.diffuse_color
        if name in ('eye','light','lilac','moonstone'):
            bsdf['Emission Strength'].default_value={'eye':1,'light':1.86,'lilac':.65,'moonstone':.93}[name]


def _occlusion():
    """Bake short-range sky visibility into the active GLB colour attribute.

    Only cast against rigid siblings. Never bake a sleeping eyelid, folded
    feather or retracted claw into its neighbour. Cycles computes its own
    occlusion so the attribute is deliberately not wired to the Blender BSDF.
    """
    import bpy
    from collections import defaultdict
    from math import cos, sin, sqrt
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    groups=defaultdict(list)
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0].name not in ('eye','light'):
            groups[o.parent].append(o)
    graph=bpy.context.evaluated_depsgraph_get()
    # Deterministic cosine-weighted hemisphere, near-field falloff.
    directions=[]
    for i in range(16):
        r=sqrt((i+.5)/16)
        directions.append(Vector((r*cos(i*2.399963),r*sin(i*2.399963),sqrt(1-r*r))))
    for members in groups.values():
        vertices,polys=[],[]
        for o in members:
            b=len(vertices)
            mesh=o.evaluated_get(graph).data
            m=o.matrix_local
            vertices.extend(m@v.co for v in mesh.vertices)
            polys.extend(tuple(b+i for i in p.vertices) for p in mesh.polygons)
        if not polys:
            continue
        cast=BVHTree.FromPolygons(vertices,polys).ray_cast
        for o in members:
            mesh=o.data
            if mesh.color_attributes or mesh.users>1:
                continue
            layer=mesh.color_attributes.new(name='Seam',type='BYTE_COLOR',domain='POINT')
            mesh.color_attributes.active_color=layer
            transform=o.matrix_local
            norm=transform.to_3x3().inverted_safe().transposed()
            for v in mesh.vertices:
                n=(norm@v.normal).normalized()
                start=transform@v.co+n*.0024
                q=n.to_track_quat('Z','Y')
                occlusion=0.
                for d in directions:
                    hit=cast(start,q@d,.155)[3]
                    if hit is not None:
                        occlusion+=(1-hit/.155)**2
                value=1-.57*occlusion/len(directions)
                layer.data[v.index].color=(value,value,value,1.)
