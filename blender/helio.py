"""衔曦 · The escapement keeper. Blender Z-up, facing -Y.

The outside links ride separate trunnions on an open, eccentrically wound
spring. Each rigid draw group has one finish and one parent. All dimensions
below are in local space, including the teeth of the escapement.
"""
from studio import *
from parts import arch, gate, ease
from collections import defaultdict

SLOTS = ['primary', 'secondary', 'accent', 'jade', 'seal', 'eye']
COLORS[:] = ['#075B46', '#071F20', '#D5AF65', '#27A47B', '#B33129', '#FFF0C6']
for slot, pigment, response in zip(SLOTS, COLORS, (
    (.21,.265,0), (.61,.39,0), (.85,.245,0),
    (.18,.24,.07), (.33,.27,.07), (.08,.17,1.65)
)):
    inputs=material(slot, pigment, *response).node_tree.nodes['Principled BSDF'].inputs
    inputs['Coat Weight'].default_value={'primary':.25,'jade':.17,'eye':.115}.get(slot,.035)
    inputs['Coat Roughness'].default_value=.23
    if slot=='accent':inputs['Anisotropic'].default_value=.41

LABELS = dict(zip((*DUR, *__import__('collection_v3').EXTRA), (
    '盘身听息','前爪拨轮','反卷寻星','双爪合闸','抬颌望笺','敛须让席','稳托静候','颔首回执','昂首开冕','拢回失日','垂须寻讯','枕尾合睑',
    '校准背甲','拨针对刻','绕核巡查','双角定位','逆拨复核','侧听擒纵','钳紧轴心','尾刃送件','咬合锁环',
    '慢理游丝','磨亮双角','次第梳鳞','翻腹晒光','震甲喷嚏','尾尖试水','捕捉光斑','伸爪呵欠',
    '额角蹭手','护核松爪','侧露腹甲','双须绕指','垂成问号','尾刃卸力',
    '掌中赠曦','跃过日轮','卡齿倒转','探看暗核','游丝初醒','收身凝神','合盖收工',
    '日食归环','游丝缀星','落鳞复拾'
), strict=True))
LENGTHS = dict(secret_1=6,secret_2=5.3,secret_3=5.5,life_8=4.6,success_2=3.2,drag=3)
EYES = ['Helio_IrisL','Helio_IrisR']
SECONDARY = ['Helio_BrowL','Helio_BrowR']
ARRIVAL = {'groups':[]}
N = 20
X,Y,Z = [Vector(axis) for axis in ((1,0,0),(0,1,0),(0,0,1))]
O = Vector()
objects = {}
geometry = defaultdict(lambda:([],[]))

def pivot(name, parent=None, p=O, r=O, group=None):
    obj = objects[name] = joint('Helio_'+name, parent, p, r)
    if group:
        kind,a,b = group
        ARRIVAL['groups'].append(dict(node=obj.name,kind=kind,start=round(a,3),end=round(b,3)))
    return obj

def sweep(node, finish, path, n=12, up=Z, power=1):
    """Closed super-elliptical ribs, sampled along an arbitrary 3D spine.

    Each row is (centre, half-width, half-height); a circular cross-section
    may omit the last value. Consecutive sections share a transported normal.
    """
    verts, faces = geometry[node,finish]
    start = len(verts)
    path = [(Vector(c), w, h[0] if h else w) for c,w,*h in path]
    def rounded(x):return copysign(abs(x)**power,x)
    for k,(p,w,h) in enumerate(path):
        t = (path[min(k+1,len(path)-1)][0]-path[max(k-1,0)][0]).normalized()
        if abs(up.dot(t))>.999: up = Y if abs(t.dot(Y))<.8 else X
        side = up.cross(t).normalized()
        up = t.cross(side).normalized()
        for j in range(n):
            a = tau*j/n
            verts.append(p+side*w*rounded(cos(a))+up*h*rounded(sin(a)))
            if k:
                u = start+(k-1)*n+j
                v = start+(k-1)*n+(j+1)%n
                faces.append((u,v,v+n,u+n))
    faces.extend((tuple(reversed(range(start,start+n))),tuple(range(len(verts)-n,len(verts)))))

def turn(node,finish,center,axis,r,w,n=28):
    d = Vector(axis).normalized()
    c = Vector(center)
    sweep(node,finish,[(c-d*w*.5,r*.9),(c-d*w*.37,r),(c+d*w*.37,r),(c+d*w*.5,r*.9)],n)

def bezel(node,finish,center,axis,r,w,n=40,m=8):
    d = Vector(axis).normalized()
    u = d.cross(Z if abs(d.z)<.95 else Y).normalized()
    v = d.cross(u)
    verts,faces = geometry[node,finish]
    start = len(verts)
    for j in range(n):
        a = tau*j/n
        e = u*cos(a)+v*sin(a)
        for i in range(m):
            b=tau*i/m
            verts.append(Vector(center)+e*(r+w*cos(b))+d*(w*sin(b)))
            p,q=j*m+i,j*m+(i+1)%m
            faces.append((start+p,start+(p+m)%(n*m),start+(q+m)%(n*m),start+q))

def flush():
    for (node,finish),(verts,faces) in geometry.items():
        name=node.name+'_'+finish
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces)
        mesh.update()
        mesh.materials.append(MATS[finish])
        mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
        ob=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(ob)
        ob.parent=node
    geometry.clear()

def rest(i):
    f = i/(N-1)
    a = 148+256*f
    t = radians(a)
    p = Vector((1.171*cos(t)+.103*sin(2*t), .071+.39*sin(f*tau-.71), 1.882+1.068*sin(t)))
    p += Vector((.036,.263,-.043))*ease(f,.73,1)
    return p,90-a

def blade(node,finish,points,width,thickness,up=Y,edge=.0,inset=None):
    """Domed enamel on forged leaf stock. The stock is the tiny bright rim
    visible only around the edges; a separate enamel band rides on top.
    """
    sections=[(Vector(p),max(.002,f*width),max(.002,h*thickness)) for p,f,h in points]
    sweep(node,'accent' if edge else finish,sections,10,up,.73)
    if edge:
        normal = Vector(up).normalized()
        skin=[]
        for i,(p,w,h) in enumerate(sections):
            if i==0:p=p.lerp(sections[1][0],edge)
            if i==len(sections)-1:p=p.lerp(sections[-2][0],edge*1.5)
            skin.append((p-normal*h*.48, w*(1-edge), h*.69))
        sweep(node,inset or finish,skin,10,up,.8)

def lozenge(node,finish,center,radii,steps=16,up=Z):
    r,h,d=radii
    sweep(node,finish,[(Vector(center)+Y*y*d,max(r*size,.0005),max(h*size,.0005))
                       for size,y in ((.03,1),(.47,.83),(.85,.56),(1,0),(.85,-.56),(.47,-.83),(.03,-1))],steps,up)

def face():
    # The chin and nasals are separate from the skull. A shadow gap continues
    # uninterrupted from one lip hinge round the bridge to the other hinge.
    sweep(head,'secondary',[((0,y,z),w,h) for y,z,w,h in [
        (.416,.0,.175,.15),(.28,.01,.33,.30),(.105,.01,.413,.344),(-.122,.008,.43,.33),
        (-.268,.004,.378,.258),(-.437,-.023,.318,.178),(-.574,-.068,.231,.129),
        (-.796,-.073,.216,.109),(-.907,-.091,.167,.075)]],24,Z,.8)
    sweep(head,'primary',[((0,y,z),w,h) for y,z,w,h in [
        (.382,.073,.167,.155),(.265,.115,.303,.22),(.08,.128,.407,.25),(-.115,.115,.418,.242),
        (-.266,.123,.316,.199),(-.375,.116,.205,.147),(-.444,.076,.142,.114),
        (-.55,.026,.136,.1),(-.712,-.019,.193,.123),(-.78,-.035,.196,.11)]],28,Z,.8)
    # Sword-tip forehead plate; seal set into a thin raised gold coffer.
    sweep(head,'accent',[((0,.245,.322),.044,.052),((0,.009,.364),.121,.055),
                         ((0,-.246,.307),.148,.07),((0,-.463,.158),.064,.041),((0,-.651,.09),.004,.008)],12,Z,.84)
    sweep(head,'jade',[((0,.226,.36),.028,.035),((0,-.025,.402),.098,.042),
                       ((0,-.263,.337),.116,.061),((0,-.428,.207),.051,.032),((0,-.579,.133),.004,.005)],12)
    for finish,y,w,h in [('accent',-.339,.077,.132),('seal',-.353,.054,.095)]:
        sweep(head,finish,[((0,y+h*.645,.324+h*.8),.002,.003),
                           ((0,y,.326),w,.027),((0,y-h*.645,.326-h*.8),.002,.003)],4)
    # Articulated lower jaw, recessed ink-black lip and two small fangs.
    jaw=pivot('Mandible',head,(0,-.223,-.166))
    sweep(jaw,'primary',[((0,.067,-.005),.241,.058),((0,-.104,-.052),.299,.089),
                          ((0,-.259,-.078),.216,.071),((0,-.531,-.081),.192,.057),
                          ((0,-.627,-.065),.192,.057),((0,-.679,-.036),.125,.034)],20,Z,.78)
    sweep(jaw,'accent',[((0,-.273,-.145),.106,.013),((0,-.473,-.125),.148,.024),
                        ((0,-.612,-.123),.176,.02),((0,-.693,-.047),.143,.014)],16,Z,.72)
    sweep(head,'primary',[((0,-.646,-.042),.174,.113),((0,-.727,-.023),.243,.14),
                          ((0,-.817,-.028),.257,.135),((0,-.887,-.042),.221,.127),
                          ((0,-.925,-.064),.171,.072)],20,Z,.75)
    for s,l in ((-1,'L'),(1,'R')):
        # Scooped nostril with its own raised lip instead of a flat painted dot.
        nose=pivot('Naris'+l,head,(s*.132,-.885,.034),(-17,-s*21,s*14))
        lozenge(nose,'accent',O,(.072,.046,.026))
        lozenge(nose,'secondary',(0,-.018,-.001),(.055,.032,.021))
        sweep(head,'accent',[((s*.17,-.846,-.135),.03),((s*.181,-.825,-.176),.028),((s*.19,-.794,-.226),.003)])
        sweep(head,'accent',[((s*.221,-.756,-.147),.018),((s*.221,-.591,-.16),.013),
                             ((s*.279,-.446,-.137),.018),((s*.369,-.255,-.107),.014)])
        # The eye rim is fixed to the orbit; iris slides within the opening.
        eye_loc=(s*.323,-.393,.047)
        eye_rot=(-5,-s*10,s*37)
        socket=pivot('Socket'+l,head,eye_loc,eye_rot)
        lozenge(socket,'accent',O,(.213,.141,.056),24)
        lozenge(socket,'secondary',(0,-.019,-.001),(.204,.131,.061),24)
        iris=pivot('Iris'+l,head,(s*.349,-.443,.05),eye_rot,('eye',1.4,1.64) if s==-1 else None)
        lozenge(iris,'eye',O,(.146,.096,.052),24)
        for f,r,y,w in [('accent',.077,-.044,.011),('secondary',.071,-.051,.006)]:
            bezel(iris,f,(0,y,0),Y,r,w,24,6)
        turn(iris,'jade',(0,-.048,0),Y,.063,.017,20)
        lozenge(iris,'secondary',(0,-.062,0),(.036,.072,.013),16)
        lozenge(iris,'eye',(-.023,-.075,.039),(.019,.02,.011),12)
        lid=pivot('Lid'+l,socket,(0,-.046,.104))
        sweep(lid,'primary',[((-.168,0,-.029),.008,.006),((-.083,-.046,-.02),.022,.02),
                             ((0,-.069,-.022),.021,.023),((.079,-.052,-.02),.018,.018),
                             ((.168,0,-.029),.006,.008)],8)
        for j in range(8):
            u=tau*j/8
            v=Vector((cos(u),0,sin(u)))
            sweep(iris,'accent',[(v*.056-Y*.06,.005),(v*.046-Y*.06,.002)],5)
        brow=pivot('Brow'+l,head,(s*.319,-.441,.139),eye_rot)
        for f,dy,size in [('accent',0,1),('primary',-.03,.75)]:
            sweep(brow,f,[((-s*.177,dy-.004,-.071),.011,.014),
                          ((-s*.084,dy-.02,-.021),.043*size,.044*size),
                          ((s*.015,dy-.018,.021),.056*size,.063*size),
                          ((s*.153,dy+.027,.057),.046*size,.056*size),
                          ((s*.304,dy+.157,.167),.007,.009)],12,Z,.76)
        sweep(socket,'seal',[((s*.151,-.044,-.069),.009),((s*.234,.003,-.052),.027),((s*.276,.038,-.026),.002)],6)
        # A staggered stack of enamel leaves on the pre-opercular hinge.
        for j,(z,bias,colour) in enumerate(((.028,.235,'primary'),(-.104,.047,'jade'),(-.199,-.143,'primary'))):
            pts=[((s*.239,-.455,z-.082),.15,.6),((s*.389,-.277,z-.058),.69,.96),
                 ((s*(.457+j*.007),-.106,z),1,1),((s*.535,.096,z+bias*.44),.78,.83),
                 ((s*.607,.285,z+bias*.84),.45,.63),((s*.602,.441-j*.061,z+bias),.02,.04)]
            blade(head,colour,pts,.12-j*.009,.055,-s*X,.095)
        turn(head,'accent',(s*.506,-.109,-.079),X,.086,.054)
        turn(head,'secondary',(s*.533,-.109,-.079),X,.067,.027)
        turn(head,'jade',(s*.548,-.109,-.079),X,.037,.016)
        # Two forked resonators, with a concave gold rear tine and dark socket.
        horn=pivot('Horn'+l,head,(s*.249,.01,.265))
        root_axis=Vector((s*.2,.32,.86)).normalized()
        turn(horn,'secondary',O,root_axis,.133,.165)
        for h,r in [(.058,.123),(.104,.096),(.15,.08)]:
            bezel(horn,'accent',root_axis*h,root_axis,r,.013,20,6)
        horn_path=[(O,.103),((s*.038,.064,.177),.087),((s*.071,.16,.287),.061),
                   ((s*.154,.301,.35),.046),((s*.172,.47,.4),.033),
                   ((s*.211,.577,.53),.018),((s*.223,.64,.651),.003)]
        sweep(horn,'accent',horn_path,12,Z,.81)
        sweep(horn,'accent',[((s*.069,.15,.272),.052),((s*.096,.159,.389),.038),
                             ((s*.085,.217,.489),.028),((s*.073,.323,.608),.004)],12)
        sweep(horn,'jade',[((s*.154,.301,.35),.034),((s*.27,.439,.365),.025),((s*.318,.545,.421),.004)],10)
        # Thin enamel inlet along the long tine.
        sweep(horn,'primary',[(p-Y*r*.85,r*.275) for p,r in [(Vector(q),r) for q,r in horn_path[1:-1]]],8)
        # A two-link feeler with swept tangency at the ferrule.
        feel=pivot('Whisker'+l,head,(s*.21,-.727,-.086))
        tip=pivot('WhiskerTip'+l,feel,(s*.413,-.158,-.014))
        turn(feel,'accent',O,X,.057,.08)
        sweep(feel,'accent',[(O,.026),((s*.132,-.09,-.023),.023),
                             ((s*.271,-.15,.004),.02),((s*.413,-.158,-.014),.018)])
        sweep(tip,'accent',[(O,.019),((s*.126,.004,-.05),.017),((s*.218,.065,-.151),.015),
                            ((s*.236,.165,-.266),.013),((s*.199,.223,-.369),.012),((s*.113,.241,-.444),.009)])
        sweep(tip,'jade',[((s*.169,.233,-.404),.017),((s*.113,.241,-.444),.032),((s*.006,.236,-.474),.002)],8)

def vertebra(i):
    p,r=rest(i)
    a=2.36+.092*i
    link=pivot('Link%02d'%i,body,p-body.location,(0,r,0),('body' if i<15 else 'tail',a,a+.235))
    w=.327-.181*(i/(N-1))**1.53
    # Flexible sleeve / double-ended universal joint behind the three lames.
    sweep(link,'secondary',[((x,0,0),w*b,w*b*.97) for x,b in
                            ((-.245,.48),(-.187,.57),(-.114,.8),(-.041,.91),(.11,.852),(.149,.72),(.212,.55))],16)
    for x in (-.142,.118):
        bezel(link,'accent',(x,0,0),X,w*(.771 if x>0 else .724),.009,20,5)
    # Segmented belly with a tiny lip where it disappears below the next shingle.
    sweep(link,'primary',[((x,0,w*z),w*b,w*h) for x,b,h,z in
                           ((-.164,.25,.055,-.765),(-.111,.6,.21,-.703),(-.006,.71,.33,-.622),
                            (.097,.671,.252,-.615),(.142,.51,.13,-.621))],16,Z,.76)
    # Spine plate. The high point rides just ahead of the socket pin.
    sweep(link,'primary',[((x,0,w*z),w*b,w*h) for x,b,h,z in
                           ((-.211,.17,.113,.844),(-.157,.527,.209,.736),(-.043,.788,.415,.564),
                            (.066,.749,.396,.519),(.132,.51,.291,.44))],16,Z,.82)
    for s in (-1,1):
        # Tapered cheek laminations; lower run is recessed under upper run.
        points=[((.148,s*w*.623,.09*w),.41,.63),((.099,s*w*.777,.09*w),.81,.91),
                ((.017,s*w*.916,.102*w),1,1),((-.132,s*w*.904,.185*w),.91,.94),
                ((-.218,s*w*.749,.285*w),.643,.72),((-.282,s*w*.425,.467*w),.01,.02)]
        blade(link,'primary',points,w*.686,w*.248,-s*Y,.14)
        # Cloud scroll incision follows the crown of the flank. Its brushed
        # outer trim is interrupted at the axial bearing to avoid a bright band.
        sweep(link,'accent',[((-.194,s*w*.924,w*.611),.003),
                              ((-.143,s*w*1.065,w*.425),.011),
                              ((-.113,s*w*1.181,w*.144),.012),
                              ((-.108,s*w*1.138,-w*.157),.009),
                              ((-.034,s*w*1.058,-w*.471),.003)],6)
        sweep(link,'jade',[((.077,s*w*.713,-.42*w),.017,w*.064),
                            ((-.015,s*w*.764,-.531*w),w*.109,w*.195),
                            ((-.124,s*w*.708,-.614*w),w*.134,w*.177),
                            ((-.228,s*w*.533,-.672*w),.004,.006)],8)
        # External load pin, garnet only on the major compass points.
        if i in (1,4,8,12,16,19):
            axis=s*Y
            c=Vector((.027,s*w*1.176,w*.099))
            turn(link,'accent',c,axis,w*.178,.029,16)
            turn(link,'secondary',c+axis*.015,axis,w*.136,.019,16)
            turn(link,'seal' if i in (4,12) else 'jade',c+axis*.024,axis,w*.082,.009,8)
    # The brass ferrule turns with the shaft; the sun vane is a separate
    # organ, held against its stop by the golden pre-load wire.
    stop=Vector((.017,0,w*.891))
    turn(link,'secondary',stop,Y,.081,.173,16)
    for s in (-1,1):
        turn(link,'accent',stop+s*Y*.093,Y,.052,.018,14)
    vane=pivot('Corona%02d'%i,link,stop)
    L=(.303+.061*cos(i*.51))*(1-.42*i/N)
    blade(vane,'jade',[(O,.57,.71),((-.076,0,.056),1,1),
                      ((-L*.53,0,L*.5),.72,.815),((-L*.801,0,L*.73),.457,.655),
                      ((-L*1.219,0,L*.856),.02,.04)],.082,.061,Y,.085)
    # Counterblade, viewed from the opposite side of the coil.
    if i%3==1:
        blade(vane,'primary',[(O,.5,.63),((-.067,.033,.093),.94,.97),
                             ((-L*.24,.061,L*.64),.57,.75),((-L*.547,.067,L*1.274),.015,.06)],.055,.041,-Y,.09)
    return link

def caudal(link):
    tail=pivot('Talon',link,(-.126,0,0),group=('tail',4.2,4.51))
    turn(tail,'accent',O,X,.124,.097,24)
    turn(tail,'secondary',(-.056,0,0),X,.106,.055,24)
    blade(tail,'primary',[(O,.53,.64),((-.115,0,-.008),.87,.98),
            ((-.235,0,-.053),1,1),((-.341,0,-.109),.76,.8),
            ((-.526,0,-.135),.54,.63),((-.725,0,-.111),.016,.018)],.149,.09,Y,.1)
    for s in (-1,1):
        blade(tail,'jade',[(O,.52,.7),((-.121,0,s*.091),1,1),
                ((-.235,0,s*.151-.018),.841,.88),((-.377,0,s*.254-.074),.37,.434),
                ((-.492,0,s*.277-.076),.03,.02)],.075,.051,Y,.12)
    sweep(tail,'accent',[((-.153,-.099,-.024),.004),((-.249,-.101,-.065),.033),((-.514,-.067,-.131),.003)],6)

def cogs(par,finish,r,n,thick=.027):
    bezel(par,finish,O,Y,r*.885,r*.091,n*2,8)
    for i in range(n):
        a=tau*i/n
        v=X*cos(a)+Z*sin(a)
        sweep(par,finish,[(v*r*.87,r*.115,thick*.72),
                          (v*r*1.04,r*.092,thick*.65),(v*r*1.06,r*.073,thick*.52)],6,Y,.71)
    for i in range(5):
        a=tau*i/5
        v=X*cos(a)+Z*sin(a)
        sweep(par,finish,[(v*r*.13,r*.115,thick*.63),(v*r*.836,r*.069,thick*.61)],6,Y,.7)

def drive():
    # Concentric escapement and counter-rotating zodiac wheel, carried by
    # the third vertebra rather than arranged flat against the camera.
    frame=pivot('Escutcheon',links[2],(.01,-.307,.018),(0,78,0))
    turn(frame,'secondary',O,Y,.267,.163,40)
    turn(frame,'primary',(0,-.079,0),Y,.241,.04)
    bezel(frame,'accent',(0,-.089,0),Y,.244,.016)
    turn(frame,'secondary',(0,-.108,0),Y,.211,.032)
    wheel=pivot('Escape',frame,(0,-.133,0))
    cogs(wheel,'accent',.193,18)
    zodiac=pivot('Zodiac',frame,(0,-.169,0))
    cogs(zodiac,'jade',.118,12,.023)
    turn(zodiac,'accent',(0,-.014,0),Y,.068,.055)
    turn(zodiac,'seal',(0,-.046,0),Y,.043,.022,8)
    for j in range(4):
        a=tau*j/4
        v=X*cos(a)+Z*sin(a)
        turn(frame,'accent',v*.268-Y*.072,Y,.031,.039,12)
        turn(frame,'secondary',v*.268-Y*.092,Y,.013,.016,6)
    # A flower of four nested fan blades trails the shoulder, each independently
    # braked by a separate keyed pivot.
    for s,l in ((-1,'L'),(1,'R')):
        for j in range(3):
            paddle=pivot('Ruff'+l+str(j),links[1],(.03,s*.229,.158),(-s*(42+j*13),-50-15*j,0))
            length=.44-j*.062
            blade(paddle,'jade' if j%2==0 else 'primary',[(O,.51,.5),((-.108,0,.062),1,1),
                          ((-length*.628,0,.144),.725,.755),((-length,.023*s,.253),.047,.04)],.079,.056,-s*Y,.154)

def orrery():
    # The sun is a shutter, not a luminous ball: a dark disk occludes a
    # cinnabar chamber, leaving a cut of warm light in a double gimbal cage.
    turn(sun,'secondary',O,Y,.253,.156,48)
    turn(sun,'accent',(0,-.073,0),Y,.238,.028,48)
    turn(sun,'seal',(0,-.086,0),Y,.216,.026,48)
    turn(sun,'eye',(0,-.099,0),Y,.179,.014,48)
    for s,l in ((-1,'L'),(1,'R')):
        lid=pivot('Shutter'+l,sun,(s*.014,-.119,0))
        # Horizontal chords form a domed D-section shutter.
        rows=22
        verts,faces=geometry[lid,'secondary']
        n=8
        for j in range(rows+1):
            a=pi*(j/rows-.5)*.985
            w=.211*cos(a)
            z=.211*sin(a)
            for k in range(n):
                u=k*tau/n
                x=w*(.5+.5*copysign(abs(cos(u))**.62,cos(u)))
                verts.append((s*x,.034*sin(u)-.017*(1-x/.211)*cos(a),z))
                if j:
                    b=(j-1)*n+k;c=(j-1)*n+(k+1)%n
                    face=(b,c,c+n,b+n)
                    faces.append(face if s>0 else face[::-1])
        faces.extend([tuple(range(n))[::(-s)],tuple(range(n*rows,n*(rows+1)))[::s]])
        sweep(lid,'accent',[((s*.006,-.035,-.176),.003),((s*.006,-.049,0),.009),((s*.006,-.035,.176),.003)],6)
    bezel(sun,'eye',(0,-.067,0),Y,.255,.009,52)
    orbit=pivot('Orbit',sun,(0,-.038,0))
    bezel(orbit,'accent',O,Y,.283,.015,56)
    for i in range(12):
        a=i*tau/12
        v=X*cos(a)+Z*sin(a)
        rad=.022 if i%3==0 else .011
        sweep(orbit,'accent',[(v*.252,rad*.45),(v*.282,rad),(v*(.33 if i%3==0 else .298),.002)],6)
    for i in range(3):
        a=tau*i/3
        point=pivot('Ephemeris'+str(i),sun,(.28*cos(a),-.057,.28*sin(a)))
        turn(point,'accent',O,Y,.029,.045,8)
        turn(point,'eye',(0,-.023,0),Y,.017,.024,8)
    scale=pivot('Leaf',links[5],(-.048,-.353,.033))
    blade(scale,'jade',[((0,0,-.069),.061,.27),((0,0,0),1,1),((0,0,.099),.061,.06)],.045,.022,Y,.12)

def facing(delta):
    # Rails telescope along their own X axes; keep their plane parallel to
    # local vertical. This avoids a quaternion half-turn as a wrist crosses.
    d=Vector(delta)
    return Vector((0,-degrees(atan2(d.z,hypot(d.x,d.y))),degrees(atan2(d.y,d.x))))

def arm(s,l):
    wrist=pivot('Hand'+l,body,(-.147+s*.342,-.73,-.408),group=('claw',.874,1.23) if s==-1 else ('body',2.5,2.95))
    shoulder=links[2].location+Vector((.14,-s*.27,-.042))
    elbow=Vector((-.77 if s<0 else .048,-.64 if s<0 else -.143,-.636 if s<0 else -.556))
    for tag,base,end in [('Boom',shoulder,elbow),('Brace',elbow,wrist.location)]:
        d=end-base
        length=d.length
        rod=pivot(tag+l,body,base,facing(d),('body',2.52,3.017))
        sweep(rod,'secondary',[(O,.088),(X*length*.4,.091),(X*length,.063)])
        for v in (-1,1):
            sweep(rod,'accent',[(Z*v*.055+X*length*.12,.018),(Z*v*.055+X*length*.93,.014)],8)
        sweep(rod,'primary',[(X*length*.073,.092,.101),(X*length*.235,.124,.145),
                        (X*length*.511,.116,.124),(X*length*.747,.094,.095)],14,Z,.79)
        bezel(rod,'accent',X*length*.701,X,.102,.012,20,6)
        if tag=='Brace':
            turn(rod,'secondary',O,Y,.109,.226,24)
            for v in (-1,1):
                turn(rod,'accent',v*Y*.111,Y,.083,.03,20)
                turn(rod,'jade',v*Y*.127,Y,.047,.024,8)
    sweep(wrist,'primary',[((s*.105,.071,.03),.087,.081),((s*.039,.011,.01),.118,.157),
                           ((-s*.052,-.021,0),.104,.142),((-s*.093,-.05,0),.084,.114)],16)
    turn(wrist,'secondary',(s*.011,-.09,.006),Y,.093,.046)
    bezel(wrist,'accent',(s*.011,-.116,.006),Y,.073,.013,22)
    turn(wrist,'jade',(s*.011,-.122,.006),Y,.045,.028,6)
    for j in range(3):
        digit=pivot('Digit'+l+str(j+1),wrist,(-s*.062,-.075+(j-1)*.047,(j-1)*.086),group=('claw',.4+j*.125,.89+j*.105) if s==-1 else None)
        turn(digit,'secondary',O,Z,.051,.076,16)
        sweep(digit,'accent',[(O,.047),((-s*.048,-.055,-.001),.052),((-s*.117,-.105,.015),.038),
                              ((-s*.16,-.126,.051),.024),((-s*.182,-.122,.105),.002)],12,Z,.8)
        sweep(digit,'primary',[(O,.031),((-s*.047,-.087,.002),.036),((-s*.114,-.141,.028),.003)],8)

root=pivot('Meridian')
body=pivot('Suspension',root,(0,0,1.882))
head=pivot('Head',body,(-.79,-.475,.665),(7,0,26),('head',1.86,2.56))
sun=pivot('Sun',body,(-.147,-.707,-.245),group=('core',4.02,4.47))
anchors(root,head,(0,-.32,.02),body,(0,0,0),3.55)
face()
links=[vertebra(i) for i in range(N)]
caudal(links[-1])
tail=objects['Talon']
drive()
orrery()
for s,l in ((-1,'L'),(1,'R')):arm(s,l)
flush()

from helio_score import perform

def pose(state,t):
    perform(objects, state, t)
