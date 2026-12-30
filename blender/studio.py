"""Orbit art tools. Run with --factory-startup in a background Blender process."""
import bpy, sys, math, importlib, json, struct, hashlib, os
from math import *
from mathutils import Vector, Euler
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'characters'
MATS={}; BASE={}; POSES={}; COLORS=[]; ANCHORS={}
DUR={'idle':5.8,'working':2.8,'thinking':3.6,'tool_running':2,'waiting':3.2,'approval_enter':.7,'approval_hold':2.4,'approved':1.2,'success':1.8,'failed':1.9,'offline':4.8,'sleep':6}
SOURCE=HERE
def rgb(c):
    def inv(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return tuple(inv(v/255.) for v in bytes.fromhex(c.strip('#')))+(1.,)
def rad(r):return tuple(map(radians,r))
def material(name,color,metal=.25,rough=.32,emit=0):
    m=bpy.data.materials.new(name);MATS[name]=m;m.use_nodes=True
    m.diffuse_color=rgb(color);b=m.node_tree.nodes.get('Principled BSDF').inputs
    for k,v in [('Base Color',rgb(color)),('Metallic',metal),('Roughness',rough),('Coat Weight',.32 if rough<.38 else .05),('Coat Roughness',.18)]:b[k].default_value=v
    if emit:
        b['Emission Color'].default_value=rgb(color);b['Emission Strength'].default_value=emit
    return m
def palette(main,sub,detail,eye):
    COLORS[:]=[main,sub,detail,eye]
    material('primary',main,.16,.265);material('secondary',sub,.27,.29);material('accent',detail,.38,.255);material('eye',eye,.13,.17,2.3)
def init():
    for args in [('dark','#243041',.53,.29),('rubber','#171c26',.04,.53),('steel','#a2b3c4',.83,.25),('glass','#091628',.42,.15),('ivory','#f6f3eb',.12,.26),('light','#e8fffe',.12,.22,2.6),('amber','#ff873c',.1,.22,1.6),('black','#090e18',.36,.34),('copper','#da8855',.74,.27)]: material(*args)
def joint(name,parent=None,p=(0,0,0),r=(0,0,0)):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.empty_display_size=.07;o.parent=parent;o.location=p;o.rotation_euler=rad(r);return o
def anchors(root,head,face,body,center,height):
    for key,par,pos in [('gaze',head,face),('fx_head',head,(0,0,0)),('fx_body',body,center),('shadow',root,(0,0,0)),('status',root,(0,0,height))]:ANCHORS[key]=joint('anchor_'+key,par,pos).name

def shape(o,parent,mat,p,r,b,name):
    o.parent=parent;o.location=p;o.rotation_euler=rad(r);o.name=name or 'Panel';o.data.materials.append(MATS[mat] if isinstance(mat,str) else mat)
    for f in o.data.polygons:f.use_smooth=True
    if b:
        bev=o.modifiers.new('Rolled edge','BEVEL');bev.width=b;bev.segments=4 if b>.05 else 3;bev.harden_normals=True
        w=o.modifiers.new('Surface','WEIGHTED_NORMAL');w.keep_sharp=True
    return o
def box(parent,mat,p,size,b=.04,r=(0,0,0),name=''):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object
    for v in o.data.vertices:v.co=tuple(a*d for a,d in zip(v.co,size))
    return shape(o,parent,mat,p,r,min(b,min(size)*.498),name or 'Housing')
def ball(parent,mat,p,radii,r=(0,0,0),name=''):
    if isinstance(radii,(int,float)):radii=(radii,)*3
    n=32 if max(radii)>.14 else 16
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=n//2);o=bpy.context.object
    for v in o.data.vertices:v.co=tuple(a*d for a,d in zip(v.co,radii))
    return shape(o,parent,mat,p,r,0,name or 'Dome')
def cyl(parent,mat,p,radius,depth,r=(0,0,0),b=.015,n=32,name=''):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=radius,depth=depth)
    return shape(bpy.context.object,parent,mat,p,r,min(b,radius*.48,depth*.47),name or 'Rotor')
def ring(parent,mat,p,radius,tube,r=(0,0,0),name=''):
    bpy.ops.mesh.primitive_torus_add(major_segments=48 if radius>.16 else 32,minor_segments=10,major_radius=radius,minor_radius=tube)
    return shape(bpy.context.object,parent,mat,p,r,0,name or 'Trim')
def rod(parent,mat,a,z,radius,name=''):
    a=Vector(a);z=Vector(z);vec=z-a
    o=cyl(parent,mat,(z+a)/2,radius,vec.length,n=20,name=name or 'Strut');o.rotation_euler=vec.to_track_quat('Z','Y').to_euler();return o
def wire(parent,mat,points,radius,name=''):
    c=bpy.data.curves.new(name or 'Hose','CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=2;c.use_fill_caps=True;c.resolution_u=6
    path=c.splines.new('BEZIER');path.bezier_points.add(len(points)-1)
    for pt,xyz in zip(path.bezier_points,points):pt.co=xyz;pt.handle_left_type='AUTO';pt.handle_right_type='AUTO'
    o=bpy.data.objects.new(c.name,c);bpy.context.collection.objects.link(o);o.parent=parent;c.materials.append(MATS[mat] if isinstance(mat,str) else mat);return o

def setpose(obj,p=(0,0,0),r=(0,0,0),s=(1,1,1)):
    if isinstance(s,(float,int)):s=(s,)*3
    l,e,scale=BASE[obj];POSES[obj]=(l+Vector(p),Vector(e)+Vector(rad(r)),Vector(tuple(a*b for a,b in zip(scale,s))))
def apply_pose(mod,state,t):
    POSES.clear();mod.pose(state,t)
    for o,base in BASE.items():o.location,o.rotation_euler,o.scale=POSES.get(o,base)

def bbox():
    bpy.context.view_layer.update()
    vs=[o.matrix_world@Vector(pt) for o in bpy.context.scene.objects if o.type in ('MESH','CURVE') for pt in o.bound_box]
    lo,hi=(Vector(f(v[i] for v in vs) for i in range(3)) for f in (min,max))
    return (hi+lo)*.5,hi-lo

def lights(scene,center,width):
    def look(o):o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
    def soft(name,p,power,size,c):
        d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=c
        o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=p;look(o)
    soft('Daylight',(-3.8,-4.2,6.7),770,4.5,(1,.91,.8));soft('Bounce',(4,-4,3.4),410,3.4,(.74,.86,1));soft('Edge',(1,3.1,5.2),950,3.2,(.85,.94,1));soft('Kicker',(-4,1,.7),150,2,(1,.7,.56))
    scene.world=bpy.data.worlds.new('Gallery');scene.world.color=(.37,.42,.52)
    bpy.ops.object.camera_add(location=(4,-10,4.1));cam=bpy.context.object;look(cam);cam.data.type='ORTHO';cam.data.ortho_scale=width;scene.camera=cam
    scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=True;scene.cycles.max_bounces=4
    scene.render.resolution_x=scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'

def run():
    global OUT,SOURCE
    assert bpy.app.background,'Use a fresh Blender background process.'
    args=sys.argv[sys.argv.index('--')+1:];code=args[0];mode=args[1] if len(args)>1 else 'all'
    if len(args)>2:
        base=Path(args[2]).resolve()
        SOURCE=base/'blender';OUT=base/'characters'
        SOURCE.mkdir(exist_ok=True,parents=True)
    assert mode in ('all','model','glb','preview')
    folder=OUT/code;folder.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;init()
    mod=importlib.import_module(code)
    if (HERE/'finish.py').exists():
        from finish import apply
        apply(code)
    from collection_v3 import timeline
    DUR.update(timeline(mod))
    for o in scene.objects:BASE[o]=(o.location.copy(),o.rotation_euler.copy(),o.scale.copy())
    center,dims=bbox();width=max(dims.x,dims.z,dims.y)*1.23
    if mode!='preview':export(mod,code,scene,folder,mode)
    if mode!='model':
        from collection_v3 import VIEWS
        apply_pose(mod,'idle',0)
        center,dims=bbox();lights(scene,center,max(dims.x,dims.z,dims.y)*1.24)
        cam=scene.camera;yaw,pitch=VIEWS[code][:2]
        cam.location=center+Vector((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))*10
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(folder/'preview.png');bpy.ops.render.render(write_still=True)
    info=folder/'character.manifest.json'
    if info.exists() and (folder/'preview.png').exists():
        data=json.loads(info.read_text(encoding='utf8'))
        data['runtime']['preview_sha256']=hashlib.sha256((folder/'preview.png').read_bytes()).hexdigest()
        info.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Ready',code,center,dims)
def bake(mod,scene):
    """Bake parent-local transforms once. Keep rest transforms separate from animation."""
    clips={}
    durations=DUR.copy()
    if getattr(mod,'ARRIVAL',None):durations['arrival']=5.2
    for state,seconds in durations.items():
        frames=round(seconds*scene.render.fps);tracks={}
        samples=[]
        for frame in range(frames+1):
            POSES.clear();mod.pose(state,frame/frames);samples.append(POSES.copy())
        for o in sorted({o for sample in samples for o in sample},key=lambda o:o.name):
            for k,data in enumerate(zip(*(sample.get(o,BASE[o]) for sample in samples))):
                if all((Vector(p)-Vector(BASE[o][k])).length<1e-6 for p in data):continue
                tracks[o,k]=data
        assert tracks,state
        clips[state]=(frames,tracks)
    return clips

def glb(path,clips,names):
    # Static mesh export plus named, synchronised TRS samplers avoids NLA track name
    # collisions across dozens of rigid parts. Convert Blender Z-up to glTF Y-up.
    raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n]);buf=bytearray(raw[28+n:])
    byName={o.get('name'):i for i,o in enumerate(doc['nodes'])};doc['animations']=[]
    def accessor(data,kind):
        offset=len(buf);flat=[v for row in data for v in row];buf.extend(struct.pack('<%df'%len(flat),*flat))
        item=dict(bufferView=len(doc['bufferViews']),componentType=5126,count=len(data),type=kind)
        if kind=='SCALAR':item.update(min=[flat[0]],max=[flat[-1]])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=offset,byteLength=len(buf)-offset))
        doc['accessors'].append(item);return len(doc['accessors'])-1
    for state,(frames,tracks) in clips.items():
        chans=[];samplers=[];tm=accessor([(f/30,) for f in range(frames+1)],'SCALAR')
        for (o,k),data in tracks.items():
            key=['translation','rotation','scale'][k]
            if k==1:
                values=[];last=None
                for row in data:
                    q=Euler(row,'XYZ').to_quaternion()
                    if last and q.dot(last)<0:q.negate()
                    values.append((q.x,q.z,-q.y,q.w));last=q
            else:values=[(x,z,-y if k==0 else y) for x,y,z in data]
            idx=accessor(values,'VEC4' if k==1 else 'VEC3')
            chans.append(dict(sampler=len(samplers),target=dict(node=byName[o.name],path=key)))
            samplers.append(dict(input=tm,output=idx,interpolation='LINEAR'))
        doc['animations'].append(dict(name=names['motion.'+state],channels=chans,samplers=samplers))
    doc['buffers'][0]['byteLength']=len(buf)
    text=json.dumps(doc,separators=(',',':')).encode();text+=b' '*(-len(text)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(text)+len(buf),len(text),b'JSON')+text+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def export(mod,code,scene,folder,mode):
    path=folder/(code+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False,export_apply=True,export_cameras=False,export_lights=False,export_yup=True,export_vertex_color='ACTIVE')
    clips=bake(mod,scene);names={'motion.'+k:code.upper()+'_'+k.upper() for k in DUR}
    glb(path,clips,{**names,'motion.arrival':code.upper()+'_ARRIVAL'})
    from collection_v3 import describe
    manifest=describe(code,mod,DUR,COLORS)
    stage=manifest['stage']
    if 'arrival' in clips:
        stage['arrival']=dict(mod.ARRIVAL,clip=code.upper()+'_ARRIVAL',seconds=5.2,
                              frame=1+sum(n+1 for k,(n,_) in clips.items() if k!='arrival'))
    if (HERE/'expression.py').exists():
        from expression import describe as expression
        stage['expression']=expression(code,stage['eyes'],stage['secondary'],path)
    if (HERE/'finish.py').exists():
        from finish import describe as finish
        stage['finish']=finish(code)
    manifest.update(runtime=dict(model=path.name,preview='preview.png',sha256=hashlib.sha256(path.read_bytes()).hexdigest()),anchors=ANCHORS,clips=names)
    (folder/'character.manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    if mode!='glb':
        write_source(scene,code,clips)

def write_source(scene,code,clips):
    timeline=1
    fields=['location','rotation_euler','scale']
    channels=set().union(*(tracks.keys() for _,tracks in clips.values()))
    for state,(frames,tracks) in clips.items():
        scene.timeline_markers.new(state,frame=timeline)
        for o,k in channels:
            field=fields[k];data=tracks.get((o,k))
            for i in (range(frames+1) if data else (0,frames)):
                setattr(o,field,data[i] if data else BASE[o][k]);o.keyframe_insert(data_path=field,frame=timeline+i)
        timeline+=frames+1
    scene.frame_start=1;scene.frame_end=timeline-1;scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    from atelier import prepare
    prepare(scene,code)
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/(code+'.blend')),compress=True)
    # Remove the source-only photography rig before rendering the thumbnail.
    for obj in list(scene.objects):
        if obj.type in ('CAMERA','LIGHT'):bpy.data.objects.remove(obj,do_unlink=True)
    scene.world=None
    # Only the saved file needs timeline keys.
    for o in BASE:
        if o.animation_data:o.animation_data_clear()

if __name__=='__main__':
    sys.path.insert(0,str(HERE));sys.modules['studio']=sys.modules[__name__];run()
