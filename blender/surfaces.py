from studio import *

def loft(par,mat,profile,power=.72,name='Shell',n=48):
    # Cross sections (z, half width/depth, y, x) with a superelliptic section.
    pts=[];faces=[]
    def exp(x):return copysign(abs(x)**power,x)
    for z,w,d,y,x in profile:
        for i in range(n):
            a=tau*i/n;pts.append((x+w*exp(cos(a)),y+d*exp(sin(a)),z))
    for i in range(len(profile)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;faces.append((a,b,b+n,a+n))
    faces.extend([list(reversed(range(n))),list(range(len(pts)-n,len(pts)))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(pts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);obj.parent=par;mesh.materials.append(MATS[mat]);
    for f in mesh.polygons:f.use_smooth=True
    return obj
