"""FORGE / 铸仔 — compact, articulated mountain rescue crawler."""
from math import sin, cos, pi, tau
import bpy
from studio import (palette, joint, anchors, box, ball, cyl, rod, wire, ring,
                    material, setpose)


def _mesh(name, parent, loc, verts, faces, mat, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(bpy.data.materials[mat] if isinstance(mat, str) else mat)
    for p in mesh.polygons:
        p.use_smooth = smooth
    out = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(out)
    out.parent = parent
    out.location = loc
    return out


def _panel(name, parent, loc, size, corner, mat, bevel=.012, crown=0, steps=7):
    """Rounded rectangle with separate radius on perimeter and on its lip.

    Front (-Y) optionally swells out slightly, like a molded glass lens.
    """
    x, y, z = [v / 2 for v in size]
    pts, faces = [], []
    r = min(x, z, corner)
    b = min(bevel, y * .99, r * .99)
    n = 4 * (steps + 1)

    def slice_at(k, d, scale=1):
        offset = len(pts)
        for i, (sx, sz) in enumerate([(1,1), (-1,1), (-1,-1), (1,-1)]):
            for j in range(steps + 1):
                a = (i + j / steps) * pi / 2
                pts.append(((sx*(x-r)+k*cos(a))*scale, d, (sz*(z-r)+k*sin(a))*scale))
        if offset:
            for j in range(n):
                a, c = offset+j, offset+(j+1)%n
                faces.append((a-n, c-n, c, a))
        else:
            faces.append(tuple(reversed(range(n))))

    for i in range(4):
        t = i*pi/6
        slice_at(r-b+b*sin(t), y-b+b*cos(t))
    for i in range(4):
        t = i*pi/6
        slice_at(r-b+b*cos(t), -y+b-b*sin(t))
    if crown:
        for i in range(1, 7):
            s = 1-i/7
            slice_at(r-b, -y-crown*(1-s**2), s)
    faces.append(tuple(range(len(pts)-n, len(pts))))
    return _mesh(name, parent, loc, pts, faces, mat)


palette('#ffb207', '#fff1cf', '#f64a1f', '#58ffef')
material('tread', '#333c47', .15, .55)
material('ink', '#132033', .10, .22)
material('glass_edge', '#425771', .74, .22)
visor = material('visor', '#07121c', .54, .28)
visor.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .065
material('signal', '#ff855d', .28, .24, .62)
material('bronze', '#dd9965', .79, .27)
material('cloth', '#50bdb7', .03, .62)
material('machined', '#d4d9d8', .87, .19)

root = joint('Forge_Crawler')
truck = joint('Forge_Axles', root, (0, 0, .3476))
cab = joint('Forge_Suspension', truck, (0, 0, .45))
head = joint('Forge_Gimbal', cab, (0, -.035, .906))
eyes = joint('Forge_Retinas', head, (0, -.675, -.015))
anchors(root, head, (0, -.7, 0), cab, (0, -.45, .05), 2.43)


def _tread(side):
    """Molded, continuous belt, with stepped tire shoes on a racetrack."""
    a, r, h, x = .455, .306, .185, .83 * side
    total = 4*a + tau*r

    def path(d, radius=r):
        d = d % total
        if d < 2*a:
            return a-d, radius, 0
        d -= 2*a
        if d < pi*r:
            t = d / r
            return -a-radius*sin(t), radius*cos(t), t
        d -= pi*r
        if d < 2*a:
            return d-a, -radius, pi
        t = (d-2*a)/r + pi
        return a-radius*sin(t), radius*cos(t), t

    def belt(name, profile, mat):
        pts, faces = [], []
        samples, k = 64, len(profile)
        for i in range(samples):
            for j, (l, radius) in enumerate(profile):
                y, z, _ = path(i*total/samples, radius)
                pts.append((l, y, z))
                b, c = i*k+j, i*k+(j+1)%k
                faces.append((b, c, (c+k)%(k*samples), (b+k)%(k*samples)))
        _mesh(name, truck, (x,0,0), pts, faces, mat)

    belt('Track belt', [(-h,.271), (-h+.012,.259), (h-.012,.259), (h,.271),
                        (h,r-.008), (h-.008,r), (-h+.008,r), (-h,r-.008)], 'rubber')
    for i in range(24):
        y, z, angle = path((i+.5)*total/24, r+.015)
        box(truck, 'tread' if i%8 else 'dark', (x,y,z), (.407,.133,.048),
            .012, (angle*360/tau,0,0), 'Grouser')
    # Side fairing behind the wheels, axle hubs and their dust covers.
    box(truck, 'ink', (x,0,0), (.31,1.27,.52), .115, name='Gearbox')
    for k in (-1,1):
        y = k*a
        cyl(truck, 'dark', (x,y,0), .257, .32, (0,90,0), .018, name='Idler')
        for mat, offset, radius, depth, n in [
                ('steel', .168, .224,.036,32), ('black',.189,.193,.018,32),
                ('primary',.201,.153,.038,32), ('dark',.219,.099,.03,24),
                ('steel',.243,.061,.039,6)]:
            cyl(truck, mat, (x+side*offset,y,0), radius, depth, (0,90,0), .009, n, 'Axle')
        ring(truck,'bronze',(x+side*.221,y,0),.111,.009,(0,90,0),'Oil seal')
        for i in range(6):
            theta=i*tau/6
            cyl(truck,'ink',(x+side*.222,y+.133*cos(theta),.133*sin(theta)),.012,.009,
                (0,90,0),.002,8,'Drive pin')
    guard = _panel('Drive skirt', truck, (x+side*.195,0,-.055),
                   (.518,.078,.287), .133, 'dark', .019, steps=5)
    guard.rotation_euler.z = side*pi/2
    for y in (-.1,.1):
        cyl(truck, 'steel', (x+side*.237,y,-.055), .047, .027, (0,90,0), .008, 8, 'Axle pin')
    for y in (-.52, .52):
        rod(truck, 'dark', (x,y,0), (x*.56,y,.11), .11)
    _panel('Split fender', cab, (x,.04,-.017), (.43,1.35,.125), .054, 'primary', .04)
    for i in range(3):
        box(cab, 'ink', (x,-.437+.092*i,.045),(.251,.047,.01),.004,
            (0,0,-side*20),'Safety chevron')
    _panel('Floodlamp seal', cab, (x,-.639,-.017), (.33,.035,.101), .045, 'ink', .012)
    _panel('Floodlamp', cab, (x,-.653,-.017), (.248,.023,.054), .025, 'light', .007)


for side in (-1, 1):
    _tread(side)

# Forged rescue frame. Recess the tow-hook and service grille in its front.
_panel('Subframe', truck, (0,.04,.091), (1.255,1.405,.437), .118, 'dark', .076)
_panel('Flotation shell', cab, (0,.015,-.035), (1.256,1.481,.588), .194, 'primary', .109)
_panel('Bumper', cab, (0,-.716,-.121), (1.238,.226,.302), .089, 'rubber', .051)
_panel('Bumper insert', cab, (0,-.824,-.106), (.985,.058,.185), .059, 'steel', .019)
_panel('Winch recess', cab, (0,-.85,-.106), (.643,.03,.131), .063, 'black', .011)
_panel('Hook', cab, (0,-.887,-.121), (.313,.089,.13), .061, 'accent', .023)
_panel('Handle', cab, (0,-.935,-.118), (.213,.017,.048), .021, 'ink', .005, steps=4)
for side in (-1, 1):
    cyl(cab,'dark',(.41*side,-.86,-.106),.036,.03,(90,0,0),.003,6,'Hex locking nut')
_panel('Front deck', cab, (0,-.686,.135), (.94,.156,.172), .077, 'primary', .049)
_panel('Grille recess', cab, (0,-.766,.132), (.616,.037,.125), .045, 'ink', .013)
gauges = []
for i in range(-2,3):
    scale = joint('Forge_Charge_'+str(i+2), cab, (.104*i,-.787,.132))
    box(scale,'eye' if i<1 else 'accent',(0,0,0),(.063,.016,.067),.007,(0,17,0),'Battery segment')
    gauges.append(scale)
for mat, z, radius, depth in [
        ('ink',.255,.49,.135), ('steel',.303,.402,.119), ('rubber',.377,.356,.103),
        ('accent',.414,.359,.036), ('ink',.459,.322,.095)]:
    cyl(cab, mat, (0,0,z), radius, depth, name='Gimbal bearing')
# Rear cooling fins and bumper.
_panel('Radiator', cab, (0,.735,-.019), (1.01,.119,.38), .087, 'ink', .038)
for n in range(-2, 3):
    box(cab, 'tread', (0,.802,.063*n-.019), (.854,.057,.038), .013, (-14,0,0))
for s in (-1,1):
    box(cab,'accent',(s*.807,.666,-.012),(.32,.046,.067), .018)

# Helmet dome with a wraparound enamel face plate.  The instrument cluster is
# set in its own gasket.  This keeps the visor legible even at taskbar scale.
_panel('Instrument pod', head, (0,.065,0), (1.788,1.131,1.04), .401, 'primary', .219)
_panel('Band', head, (0,.126,.005), (1.812,.136,1.052), .393, 'ink', .032)
_panel('Helmet brim', head, (0,-.182,.021), (1.869,.668,1.083), .406, 'primary', .164)
_panel('Crash rail', head, (0,-.381,-.009), (1.806,.369,.971), .387, 'secondary', .088)
_panel('Visor seal', head, (0,-.501,-.005), (1.64,.176,.829), .353, 'black', .043)
_panel('Visor bead', head, (0,-.573,-.002), (1.565,.096,.759), .337, 'glass_edge', .033)
_panel('Bulged canopy', head, (0,-.601,-.002), (1.517,.073,.718), .324, 'visor', .033, .028)
# Taper the stripe at either end; mount the rescue emblem above.
_panel('Brow emblem', head, (0,-.533,.449), (.26,.043,.127), .059, 'ink', .02)
for s in (-1, 1):
    box(head, 'primary', (.041*s,-.561,.452), (.037,.018,.087), .008, (0,-s*31,0))
    # Port and starboard dielectric pods.
    for mat, x, radius, thick, n in [
            ('ink',.903,.29,.15,32),('steel',.975,.247,.063,32),
            ('primary',1.009,.214,.045,32), ('ink',1.031,.147,.024,32)]:
        cyl(head, mat, (x*s,-.042,.006), radius, thick, (0,90,0), .013, n, 'Aural disc')
    for i in range(-1,2):
        box(head,'tread',(1.048*s,-.042+.057*i,.006),(.025,.026,.176), .012, (-18,0,0))
    for i in range(3):
        y=.285+i*.075
        box(head, 'dark',(s*.89,y,.019),(.026,.035,.253),.012,(-12,0,0),'Thermal slit')
    for i in range(3):
        _panel('Diode',head,(s*(.494+i*.048),-.655,-.106),(.03,.014,.042),.014,'signal',.004,steps=3)

_panel('Rear hatch',head,(0,.62,-.005),(1.297,.097,.718),.23,'primary',.047)
_panel('Rear power module',head,(0,.656,-.015),(.823,.076,.313),.142,'ink',.027)
for i in range(-4,5):
    box(head, 'tread', (i*.076,.696,-.015), (.047,.027,.191), .012,(0,14,0))
for s in (-1,1):
    cyl(head, 'steel', (s*.52,.667,-.01),.046,.021,(90,0,0),.009,6)
    # Top carry handle with oversize rubber shock boots.
    box(head, 'ink', (s*.352,.06,.503),(.19,.284,.112),.05)
    rod(head, 'steel',(s*.352,.06,.521),(s*.352,.06,.699), .056)
    ball(head, 'steel',(s*.352,.06,.698), .056)
rod(head,'steel',(-.352,.06,.698),(.352,.06,.698),.056)
rod(head,'accent',(-.306,.06,.698),(.306,.06,.698),.074)
for s in (-1,1):
    cyl(head,'ink',(s*.279,.06,.698),.08,.057,(0,90,0))

led, lids = {}, {}
for side in (-1,1):
    led[side] = lcd = joint('Forge_LED_' + ('L' if side<0 else 'R'), eyes,(side*.274,0,.016))
    _panel('Pixel',lcd,(0,0,0),(.152,.022,.256),.075,'eye',.009,steps=7)
    ball(lcd,'light',(-.017,-.012,.046),(.029,.009,.037), name='Eye highlight')
    lids[side] = lid = joint('Forge_Brow_' + ('L' if side<0 else 'R'), eyes,(side*.274,-.011,.196))
    _panel('Brow',lid,(0,0,0),(.137,.022,.027),.012,'eye',.009, steps=4)

mouth = joint('Forge_Expression', eyes,(0,-.002,-.112))
wire(mouth,'eye',[(-.031,0,-.014),(0,0,-.017),(.031,0,-.014)], .015, 'Smile')
corners = {}
for side in (-1,1):
    corners[side] = end = joint('Forge_Lip_' + ('L' if side<0 else 'R'), mouth, (side*.03,0,-.014))
    wire(end,'eye',[(0,0,0),(side*.033,0,.004),(side*.065,0,.017)], .015, 'Lip')
    ball(end, 'eye', (side*.065,0,.017),.015)

_panel('Skid plate',truck,(0,-.643,-.054),(.943,.172,.236),.081,'tread',.047)
for i in range(-3,4):
    box(truck,'rubber',(i*.103,-.727,-.053),(.064,.023,.123),.011,(0,0,0))

# A folding rescue gripper and a flexible emergency beacon occupy the two
# rails just above the track guards. The upper arm is fixed to the gimbal;
# the piston slides inside its cuff independently of the claw rotation.
_panel('Arm base', cab, (.878,.378,.097), (.285,.329,.24),.064,'ink',.042)
rod(cab,'steel',(.88,.378,.172),(1.227,.378,.172),.089)
arm = joint('Forge_Winch',cab,(1.24,.378,.172))
for x, mat, radius, length in [
        (0,'ink',.162,.235),(.119,'primary',.14,.062),
        (.151,'ink',.084,.035),(.169,'steel',.054,.033)]:
    cyl(arm,mat,(x,0,0),radius,length,(0,90,0),.012,24 if x<.151 else 6,'Pivot')
_panel('Telescopic boot',arm,(0,-.207,0),(.204,.37,.216),.064,'primary',.038)
_panel('Gasket',arm,(0,-.37,0),(.22,.088,.233),.068,'ink',.023)
actuator = joint('Forge_Piston',arm,(0,-.517,0))
rod(actuator,'steel',(0,.391,0),(0,0,0),.069)
for i in range(5):
    # Fine mechanical witness marks become visible as the ram extends.
    ring(actuator,'bronze',(0,.147+.046*i,0),.069,.005,(90,0,0),'Ram scale')
_panel('Socket', actuator, (0,0,0),(.228,.226,.254),.076,'accent',.044)
hand=joint('Forge_Hand',actuator,(0,-.045,0))
cyl(hand,'ink',(0,0,0),.108,.253,(0,90,0),.017,24,'Hinge')
cyl(hand,'steel',(.137,0,0),.057,.039,(0,90,0),.005,6,'Hinge lock')
clamps={}
for s in (-1,1):
    claw = clamps[s] = joint('Forge_Digit_' + ('U' if s>0 else 'D'),hand,(0,-.025,s*.043))
    box(claw,'dark',(0,-.107,s*.062),(.151,.247,.101),.027,(-s*30,0,0))
    box(claw,'steel',(0,-.248,s*.108),(.156,.171,.086),.022,(s*17,0,0))
    box(claw,'rubber',(0,-.306,s*.066),(.162,.071,.088),.019,(s*17,0,0))
    box(claw,'accent',(0,-.25,s*.156),(.152,.047,.017),.006,(s*17,0,0))

_panel('Beacon foot',cab,(-.823,.381,.113),(.243,.235,.17),.042,'ink',.029)
antenna=joint('Forge_Aerial',cab,(-.823,.381,.175),(0,-51,0))
rod(antenna,'steel',(0,0,0),(0,0,.529), .025)
rod(antenna,'ink',(0,0,-.047),(0,0,.18), .063)
for i in range(3):
    cyl(antenna,'tread',(0,0,.043*i+.073),.074,.028,b=.007,n=20)
cyl(antenna,'dark',(0,0,.477),.079,.09,b=.017,n=20)
cyl(antenna,'amber',(0,0,.537),.074,.105,b=.03,n=20)

# Clutch scale, split copper lock rings and independently sliding rescue pennant.
# The cloth and bolt are real prop meshes, parked inside the hand when not in use.
for d in (-1, 1):
    ring(head,'bronze',(1.045*d,-.042,.006),.165,.011,(0,90,0))
    for j in range(4):
        a = j*pi/2+.785
        cyl(head,'machined',(1.04*d,-.042+.192*cos(a),.006+.192*sin(a)),.015,.021,(0,90,0),.003,8)
for i in range(7):
    angle = (i-3)*.41
    box(arm,'steel' if i!=3 else 'accent',(.154,-.125*cos(angle),.125*sin(angle)),
        (.024,.027,.013),.004,(-angle*360/tau,0,0),'Clutch index')
for z in (-.075,.075):
    cyl(actuator, 'bronze', (.114,-.011,z), .021,.013,(0,90,0), .004, 12)
swatch=joint('Forge_Microfibre',hand,(0,-.307,0))
_panel('Folded cleaning cloth',swatch,(0,0,0),(.379,.127,.362),.067,'cloth',.04)
for x in (-.14,.14):
    _panel('Selvedge',swatch,(x,-.061,0),(.016,.008,.276),.005,'secondary',.003)
bolt=joint('Forge_TestNut',hand,(0,-.312,0))
for m,r,d,y in [('bronze',.127,.088,0),('steel',.096,.103,0),('ink',.072,.107,0)]:
    cyl(bolt,m,(0,y,0),r,d,(90,0,0),.009,6)
flag=joint('Forge_Pennant',antenna,(0,0,.416))
_panel('Patrol flag',flag,(-.181,0,0),(.366,.031,.255),.052,'accent',.012)
for x in (-.14,-.208):
    box(flag,'secondary',(x,-.021,0),(.029,.011,.128),.005,(0,-24,0),'Crossbar')
for prop in (swatch,bolt,flag):
    prop.scale=(.001,.001,.001)


def _batch_static_components():
    """Consolidate rigid subparts per joint and coating, preserving split normals.

    None of the moving pivots are meshes. A tread pad and a wheel, for example,
    may share one draw call, but the actuated claw remains freely articulated.
    """
    ctx = bpy.context
    groups = {}
    for obj in root.children_recursive:
        if obj.type == 'MESH' and not obj.children and len(obj.data.materials) == 1:
            groups.setdefault((obj.parent,obj.data.materials[0]),[]).append(obj)
    bpy.ops.object.select_all(action='DESELECT')
    for members in groups.values():
        if len(members)>1:
            for obj in members:
                obj.select_set(True)
    ctx.view_layer.objects.active=next(obj for obj in ctx.selected_objects)
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.select_all(action='DESELECT')
    for (parent,mat), members in groups.items():
        if len(members)<2:
            continue
        for obj in members:
            obj.select_set(True)
        ctx.view_layer.objects.active=members[0]
        bpy.ops.object.join()
        members[0].name=parent.name + '_' + mat.name
        members[0].select_set(False)


_batch_static_components()

SECONDARY = ['Forge_Aerial','Forge_Hand']
EYES = ['Forge_LED_L','Forge_LED_R']
LABELS = {
    'idle':'先看再歪头','working':'对位双推','thinking':'挑眉试夹','tool_running':'夹紧回拖',
    'waiting':'举爪询问','approval_enter':'压簧抬爪','approval_hold':'稳稳托住',
    'approved':'回执敬礼','success':'履带弹跳','failed':'松爪叹气','offline':'搜寻频道','sleep':'缩臂打盹',
    'working_1':'测量上下缘','working_2':'承重调平','working_3':'弧线描边',
    'thinking_1':'低头读仪表','thinking_2':'天线三角定位','thinking_3':'掂量零件',
    'tool_running_1':'拧紧六角帽','tool_running_2':'分步棘轮','tool_running_3':'锤击铆钉',
    'life_1':'夹爪自检','life_2':'擦拭面罩','life_3':'甩掉砂砾','life_4':'校正天线',
    'life_5':'懒腰升架','life_6':'轻敲电表','life_7':'枕着手臂','life_8':'转腕亮徽章',
    'touch_head':'收下摸头','touch_body':'弹簧压缩','touch_side':'转身找手','touch_repeat':'憋笑咧嘴',
    'drag':'提梁悬吊','land':'履带承重','success_1':'完工碰爪','success_2':'扬起巡逻旗',
    'failed_1':'螺母卡住','failed_2':'气压不足','wake':'满电开机','focus':'伸臂待命',
    'settle':'收臂归位','secret_1':'抛接螺母','secret_2':'小旗指挥官','secret_3':'抹布遮眼'
}
LENGTHS={'life_2':4.8,'life_3':3.2,'life_5':5.2,'life_7':5.7,'success_1':2.1,
         'secret_1':5.1,'secret_2':4.3,'secret_3':5.2,'land':1.2,'touch_head':1.8}

def _ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)


def pose(state, t):
    """An engineer watches the work before the chassis and claw respond.

    Normalised times are relative to the semantic clip. Loops use round-trip
    phase or compact gestures; the last approval-enter frame matches the hold.
    """
    phase=t*tau
    wave, two = sin(phase),sin(phase*2)
    def bell(at, half):
        return _ease(1-abs(t-at)/half)

    def span(start,end,d=.06):
        return _ease((t-start)/d)*_ease((end-t)/d)

    # Local neutral: slightly raised chin, smiling eyes, gently cocked claw.
    pitch,tilt,yaw,lift=-5,-5,8,0
    lunge,bank,pivot,hop=0,0,0,0
    bearing,reach,curl,open_=-18,.09,12,4
    scan,glance=0,0
    height,width,smile,brow,raise_,wink=1,1,1,0,0,0
    blink,flop,drift,heave=0,0,0,0
    swivel,screw,grip_yaw=3.2,-26,0
    rag,nut,flag_up,toss=0,0,0,0
    tip,charge=0,0
    if state=='idle':
        peep=span(.25,.6,.073)
        peep_back=span(.22,.582,.043)
        pitch+=1.3*two-3*peep
        tilt+=6*peep+.7*wave
        yaw+=11*peep+1.6*wave
        lift=.012*two
        bearing-=2*wave+6*peep
        curl+=4*two
        open_+=4*bell(.52,.068)
        glance=.052*peep_back
        blink=bell(.185,.021)+bell(.767,.022)+bell(.811,.014)
        raise_=.032*peep
        flop=2.1*two
    elif state=='working':
        turn=span(.12,.5,.082)
        push=bell(.33,.13)+bell(.79,.152)
        pitch=2+2.2*two
        yaw=1+12*turn
        tilt=-1-2.5*two
        lift=.018*two
        glance=-.037+.083*span(.096,.452,.071)
        scan=-.033
        blink=bell(.585,.043)
        height=.82
        brow=16
        smile=.51
        bearing=-14-11*turn+5*push
        reach=.078+.127*push
        open_=8-13*push
        curl=18-8*turn
        pivot=2.4*wave
        bank=1.25*two
        flop=-3.5*two
    elif state=='thinking':
        hmmm=span(.058,.804,.158)
        test=bell(.222,.085)+.67*bell(.366,.08)
        pitch=-4-6*hmmm+3*test
        yaw=7+10*hmmm
        tilt=-2-9*hmmm+4*test
        lift=.021*hmmm
        bearing=-14-29*hmmm+5*test
        curl=10-15*hmmm+13*test
        open_=4-10*hmmm+7*test
        reach=.068+.08*hmmm
        scan=.043*hmmm
        glance=.052*span(.02,.76,.075)-.054*span(.345,.653,.048)
        brow=-16*hmmm
        raise_=.04*hmmm
        height=.78+.23*test
        smile=.1
        wink=.39*hmmm
        blink=bell(.887,.034)
        flop=4*wave
    elif state=='tool_running':
        # Telescope, grip, pull, release. Preload the suspension before pulling.
        extend=span(.05,.728,.211)
        grip=span(.252,.861,.063)
        kick=bell(.316,.058)+.61*bell(.59,.1)
        pitch=1+5*extend-4*kick
        tilt=3.8*wave
        yaw=15+10*extend
        bank=1.6*extend
        lunge=1.6*extend-2*kick
        pivot=2.1*wave
        bearing=-19+16*extend-5*kick
        reach=.046+.209*extend
        curl=9-12*extend
        open_=13-20*grip
        glance=.057*extend
        scan=-.049*extend
        blink=bell(.901,.047)
        height=.79-.29*kick
        brow=21
        raise_=-.02
        smile=.13
        flop=-5*kick
    elif state=='waiting':
        ask=bell(.259,.146)+.63*bell(.445,.131)
        pitch=-8-3*ask
        tilt=8+4*ask
        yaw=14+1.8*wave
        lift=.021*wave
        bearing=-26-19*ask
        curl=21-12*ask
        reach=.085+.063*ask
        open_=3+6*ask
        brow=-15*wave
        raise_=.026
        height=.87+.21*ask
        smile=.51
        wink=.38
        blink=bell(.752,.031)
    elif state in ('approval_enter','approval_hold'):
        enter=state=='approval_enter'
        lock=_ease((t-.105)/.57) if enter else 1.
        catch=bell(.28,.235) if enter else 0.
        rebound=bell(.715,.196) if enter else 0.
        breathe=0. if enter else wave
        pitch=-5-4*lock+11*catch-3*rebound
        tilt=-5*(1-lock)
        yaw=8+9*lock
        lift=.032*lock-.038*catch+.018*rebound+.008*breathe
        lunge=-1.5*lock+2.9*catch-.6*rebound
        bearing=-18-42*lock+9*catch-5*rebound-2.7*breathe
        curl=12-20*lock
        open_=4+10*lock+2*breathe
        reach=.09+.024*lock
        height=1+.08*lock-.43*catch
        width=1+.12*lock
        smile=1-.93*lock
        brow=11*lock
        raise_=.025*lock+.005*breathe
        flop=10*catch-5*rebound+1.5*breathe
        blink=bell(.22,.112) if enter else bell(.705,.045)
    elif state=='approved':
        nod=bell(.266,.195)+.64*bell(.563,.146)
        salute=bell(.387,.349)
        pitch=-8+19*nod
        tilt=-4*salute
        yaw=13-5*nod
        bearing=-26-28*salute
        open_=3-9*nod
        blink=.93*nod
        smile=1+.47*salute
        raise_=.023*nod
        lunge=1.21*nod
        flop=-7*nod
    elif state=='success':
        # A spring-loaded tracked hop with a delayed, smaller rebound.
        crouch=bell(.123,.119)+.69*bell(.547,.072)
        air=bell(.339,.183)+.37*bell(.689,.12)
        cheer=span(.158,.903,.16)
        hop=.183*air
        lift=-.052*crouch+.028*cheer
        bank=air*3.2
        heave=-.018*crouch
        lunge=1.6*crouch
        pivot=10*air
        pitch=-5+13*crouch-8*air
        yaw=8+9*cheer
        tilt=-5+12*air
        wink=.94*span(.29,.637,.075)
        blink=.67*crouch
        smile=1+.59*cheer
        width=1+.169*cheer
        raise_=.025*cheer
        bearing=-18-49*cheer-13*air+5*crouch
        curl=12-14*air
        open_=5+8*air-7*crouch
        reach=.091+.092*air
        flop=11*air-12*crouch
    elif state=='failed':
        oops=bell(.158,.153)
        sigh=span(.249,.94,.19)
        shake=sin(phase*3)*span(.32,.826,.133)
        pitch=-5-7*oops+14*sigh
        tilt=-5+7*oops+11*sigh
        yaw=8+8*oops+7*shake
        lift=.03*oops-.041*sigh
        lunge=-2*oops+1.5*sigh
        drift=.038*oops
        bearing=-18-19*oops+18*sigh
        curl=12+11*sigh
        open_=4+8*oops-8*sigh
        blink=.87*bell(.384,.081)+.77*bell(.769,.064)
        raise_=.049*oops-.031*sigh
        height=1+.213*oops-.418*sigh
        smile=1-1.96*span(.086,.94,.119)
        brow=-24*sigh
        flop=9*oops-4*sigh
    elif state=='offline':
        search=span(.38,.88,.155)
        pitch=3+2*wave
        tilt=5-8*search
        yaw=-5+22*search
        lift=-.043+.012*wave
        bearing=-5-3*wave
        curl=5
        open_=-6
        glance=-.043+.086*span(.332,.845,.119)
        scan=-.023
        height=.46
        raise_=-.071
        smile=-.55
        brow=-26
        blink=bell(.22,.03)+bell(.29,.025)
        flop=-8*two
    elif state=='sleep':
        pitch=8+1.55*wave
        tilt=-5
        yaw=4
        lift=-.036+.015*wave
        bearing=-2+1.6*wave
        reach=.031
        open_=-6
        curl=4
        height=.139
        width=1.22
        smile=.617
        raise_=-.089
        brow=-7
        flop=2.5*wave
    elif state=='working_1':
        # Measure from the lower lip to the upper stop before marking the centre.
        low=span(.04,.38,.13);high=span(.32,.76,.19);mark=bell(.81,.115)
        bearing+=13*low-42*high-17*mark
        reach+=.135*(low+high)+.182*mark;curl+=10*high-20*low
        open_+=11*(low+high)-9*mark
        pitch+=13*low-6*high+4*mark;tilt+=8*high
        yaw+=18*span(.03,.92,.12);glance=.081*span(.01,.86,.08)
        scan=-.066*low+.051*high;smile=.3;brow=15*mark
        blink=.9*bell(.75,.048);flop=7*mark
    elif state=='working_2':
        brace=span(.11,.84,.133)
        settle=bell(.36,.152)+.54*bell(.59,.1)
        bearing-=24*brace-9*settle;open_-=8*brace;reach+=.144*brace
        bank=3.6*brace-4.6*settle;heave=-.042*settle;lunge=3*settle
        pitch-=5*brace-11*settle;tilt-=8*brace-11*settle
        glance=.05*brace-.06*settle;lift=-.045*settle
        brow=21*brace;smile-=1.55*settle;height-=.45*settle
        flop=16*settle-5*brace
    elif state=='working_3':
        line=span(.06,.95,.14);arc=pi*_ease((t-.16)/.65)
        swivel+=line*(-1+11*cos(arc));bearing+=line*(5-35*sin(arc))
        reach+=.128*line;open_-=7*line;curl+=line*(22*sin(arc)-8)
        gaze=cos(arc)*line;glance=.055*gaze;scan=.043*sin(arc)*line
        yaw+=line*18+12*gaze;pitch+=line*8-11*sin(arc)*line
        pivot=4*gaze;tilt+=5*line;smile-=.8*line;flop=-7*gaze
    elif state=='thinking_1':
        read=span(.08,.86,.18);count=sin(phase*2)*read
        pitch+=19*read;lift+=.039*read;tilt+=8*read-6*count
        scan=-.057*read;glance=.055*count;charge=read
        brow=-18*read;smile-=.78*read;wink=.65*bell(.7,.09)
        bearing+=10*read;open_-=6*read;flop=13*read
    elif state=='thinking_2':
        listen=span(.04,.88,.12)
        locate=span(.08,.35,.1)-span(.32,.63,.09)+.5*span(.61,.9,.12)
        yaw+=27*locate;tilt+=9*listen;glance=.058*locate;scan=.041*listen
        pitch-=9*listen;lift=.025*listen;flop=-26*locate;tip=17*listen
        bearing+=6*listen;open_-=7*listen;smile-=1.05*listen;raise_=.026*listen
        blink=bell(.315,.037)+bell(.609,.038)
    elif state=='thinking_3':
        look=span(.06,.93,.14);weigh=bell(.38,.13)+.63*bell(.654,.142)
        nut=span(.12,.87,.06)
        bearing-=12*look+24*weigh;curl+=21*weigh;reach+=.096*look;screw+=45*look
        pitch+=5*look-12*weigh;tilt-=9*look;glance=.065*look;scan=.062*weigh-.041*look
        yaw+=19*look;wink=.48*weigh;smile-=.94*look-.66*weigh;flop=-9*weigh
    elif state=='tool_running_1':
        lock=span(.09,.89,.12);turn=_ease((t-.245)/.477)
        nut=span(.14,.845,.072);screw-=360*turn
        bearing-=10*lock;reach+=.163*lock;curl-=3*lock
        bank=2.5*sin(tau*turn);yaw+=21*lock;tilt+=12*sin(tau*turn)
        glance=.067*lock;smile-=.87*lock;brow=19*lock;flop=-13*sin(tau*turn)
    elif state=='tool_running_2':
        ratchet=span(.06,.94,.12)
        turn=sum(span(x,x+.207,.067) for x in (.17,.395,.62))
        reach+=.131*ratchet+.033*turn;curl+=29*turn-9*ratchet
        screw+=52*turn;open_+=9*(ratchet-turn)-5*turn;bearing-=15*ratchet
        pitch+=5*turn;yaw+=21*ratchet;tilt-=6*turn;glance=.068*ratchet
        smile-=.65*ratchet;brow=22*turn;flop=-6*turn
    elif state=='tool_running_3':
        hammer=bell(.25,.16)+.58*bell(.588,.14)
        impact=bell(.426,.081)+.67*bell(.765,.073)
        brace=span(.036,.934,.115)
        bearing-=41*hammer-14*impact;reach+=.111*brace;open_-=9*brace
        curl-=15*hammer+4*impact;heave=-.045*impact;bank=2.2*impact-1.85*hammer
        pitch+=15*impact-7*hammer;lift=.021*hammer-.034*impact
        yaw+=16*brace;blink=.93*impact;brow=24*brace;smile-=.85*brace
        flop=14*hammer-16*impact
    elif state=='life_1':
        extend=span(.081,.904,.21)
        test=bell(.335,.079)+bell(.502,.059)+.73*bell(.711,.123)
        bearing-=29*extend;reach+=.096*extend;curl-=12*extend
        open_+=15*extend-24*test;screw+=74*span(.395,.778,.122)
        glance=.078*span(.03,.87,.107);yaw+=23*extend;tilt-=7*extend
        height-=.37*test;smile-=.89*extend-.7*test;flop=6*test
    elif state=='life_2':
        # The pad travels in front of the glass, with the gimbal meeting it.
        wipe=span(.15,.879,.15);stow=span(.032,.968,.09)
        arc=sin(phase*2.25-.85)*wipe
        rag=stow;swivel-=36*wipe+9*arc;bearing-=20*wipe+9*arc
        reach+=.175*wipe;curl-=41*wipe-13*arc;screw+=25*wipe
        yaw+=28*wipe;tilt-=5*arc;pitch+=2*wipe-8*arc
        blink=.96*wipe;smile+=.48*wipe;flop=-6*arc
    elif state=='life_3':
        pull=span(.09,.63,.171);flick=bell(.664,.117)
        grit=sin(phase*5)*span(.132,.553,.103)
        tilt+=11*grit;lift=.026*grit;bank=2.6*grit;flop=-20*grit
        bearing-=19*pull+38*flick;swivel+=19*flick
        curl-=37*flick;open_+=14*flick-7*pull
        pitch-=9*pull-13*flick;wink=.9*pull;smile-=1.5*pull-1.1*flick
    elif state=='life_4':
        angle=span(.055,.49,.156);align=bell(.494,.141)+.52*bell(.696,.104)
        tilt-=13*angle;pitch-=7*angle;yaw-=25*angle;glance=-.067*angle
        flop=38*angle-19*align;tip=-22*angle+16*align
        bearing+=12*angle;curl+=19*align;raise_=.033*angle;wink=.65*align
        bank=-2*angle;smile-=1.11*angle-.8*align
    elif state=='life_5':
        yawn=span(.116,.856,.287);stretch=bell(.495,.3)
        heave=.069*yawn;lift=.043*stretch;lunge=-3.5*yawn
        pitch-=13*stretch;tilt+=19*yawn;yaw-=15*yawn
        bearing-=56*yawn;reach+=.166*stretch;open_+=13*yawn;swivel+=12*yawn
        flop=-29*stretch;tip=12*yawn;blink=.973*stretch;smile-=1.44*yawn
    elif state=='life_6':
        tap=bell(.355,.073)+bell(.515,.059)
        downward=span(.113,.706,.161)
        swivel-=32*downward;reach+=.127*downward;open_-=8*downward
        bearing+=7*downward+8*tap;curl+=21*downward-11*tap
        pitch+=13*downward;tilt+=11*downward;glance=.06*downward;scan=-.058*downward
        charge=span(.368,.945,.102);brow=14*downward;flop=9*tap;smile+=.5*charge
    elif state=='life_7':
        drowse=span(.064,.923,.27);slip=bell(.761,.129);start=bell(.888,.082)
        bearing-=27*drowse;swivel-=8*drowse;open_-=8*drowse
        lift=-.047*drowse+.043*start;bank=2*drowse;tilt+=16*drowse+6*slip-12*start
        pitch+=7*drowse+5*slip-14*start;yaw+=14*drowse
        height+=.22*start;blink=.96*drowse;raise_=-.051*drowse+.029*start
        flop=13*drowse-22*start;smile-=.33*drowse
    elif state=='life_8':
        show=span(.082,.944,.207);tilt+=13*show;wink=.95*span(.477,.657,.066)
        bearing-=35*show;reach+=.091*show;curl-=28*show
        screw+=148*show;open_+=8*show
        yaw-=7*show;lift=.024*show;smile+=.59*show;flop=-18*show;tip=13*show
        charge=show
    elif state=='touch_head':
        lean=span(.041,.893,.202);nuzzle=sin(phase*1.5)*lean
        lift=.045*lean;pitch-=6*lean;tilt+=13*lean+6*nuzzle
        yaw+=9*nuzzle;blink=.91*lean;smile+=.63*lean;raise_=.023*lean
        flop=-15*lean;tip=9*nuzzle;open_+=6*nuzzle
    elif state=='touch_body':
        press=bell(.198,.197);spring=bell(.505,.216);bob=bell(.728,.143)
        heave=-.052*press+.043*spring-.015*bob;lunge=4*press-2*spring
        lift=-.04*press+.042*spring;pitch+=9*press-7*spring
        bearing+=15*press-23*spring+10*bob;open_+=13*spring
        blink=.91*press;flop=22*press-16*spring+7*bob;smile-=1.7*press
    elif state=='touch_side':
        twist=span(.076,.85,.188);late=bell(.521,.213)
        yaw-=31*twist;tilt-=9*twist;glance=-.079*span(.016,.756,.088)
        pivot=-9*late;bearing-=21*late;swivel+=13*late;flop=23*late
        height+=.17*twist;smile-=.86*twist
    elif state=='touch_repeat':
        laugh=sin(phase*3)*span(.069,.926,.122);giggle=span(.126,.907,.168)
        catch=span(.042,.476,.12);release=span(.296,.921,.128)
        pitch+=7*catch-9*release-6*laugh;lift=.029*laugh;tilt-=9*giggle
        yaw+=18*catch-11*release;heave=.027*laugh
        blink=.96*release;smile+=.75*release-.87*catch;raise_=.03*giggle
        bearing-=29*catch+13*release+11*laugh;open_+=9*laugh-6*catch;flop=16*laugh
        curl+=13*catch;swivel-=31*catch;screw+=47*catch-21*laugh;reach+=.117*catch
    elif state=='drag':
        up=_ease(t/.23);sway=sin(phase*2.25)*up*(1-t)**2
        hop=.112*up;heave=-.034*up;tilt+=9*up;pitch+=14*up
        lunge=5*up+9*sway;bank=9*sway;lift=.052*up
        bearing+=24*up+15*sway;curl+=21*up;open_+=8*up;scan=-.057*up
        brow=-17*up;smile-=2.1*up;flop=-15*up+16*sway
    elif state=='land':
        fall=1-_ease(t/.23);hit=bell(.28,.143);up=bell(.512,.187);after=bell(.74,.115)
        hop=.112*fall+.039*up;heave=-.034*fall-.051*hit+.021*up-.014*after
        lunge=5*fall+3*hit-2*up;lift=.052*fall-.041*hit
        tilt+=9*fall;pitch+=14*fall+9*hit-7*up
        bearing+=24*fall-28*hit+11*up;curl+=21*fall;open_+=8*fall
        scan=-.057*fall;brow=-17*fall;smile-=2.1*fall;blink=.95*hit
        flop=-15*fall+18*hit-12*up+4*after
    elif state=='success_1':
        preload=bell(.167,.162);bump=span(.19,.68,.15);contact=bell(.417,.098)
        drift=.055*preload-.117*bump+.034*contact
        bearing-=9*bump-8*preload;reach+=.174*bump-.047*preload-.053*contact
        swivel-=3*bump;curl+=12*bump;open_-=10*bump;screw+=32*bump
        grip_yaw=26*bump
        pitch+=9*preload-6*bump+8*contact;tilt+=12*bump;wink=.99*contact
        grin=span(.226,.92,.18);smile+=.63*grin;flop=-17*bump+20*contact
    elif state=='success_2':
        cheer=span(.098,.89,.218);spring=bell(.462,.179)
        tip=-29*cheer;flop=26*cheer-12*spring;flag_up=span(.243,.854,.103)
        bearing-=36*spring;pitch-=9*cheer;tilt-=11*spring;glance=-.058*cheer
        heave=.048*spring;lift=.027*cheer;smile+=.46*cheer;charge=cheer
    elif state=='failed_1':
        snag=span(.054,.685,.103)
        jam=bell(.254,.122)+bell(.472,.111);drop=bell(.737,.154)
        nut=snag;reach+=.14*snag-.063*jam;bearing-=21*snag-11*drop
        screw+=17*jam;curl+=12*jam;bank=3*jam;lunge=-3*jam
        glance=.058*snag;pitch+=12*drop-6*jam;tilt-=9*jam;blink=.86*jam
        smile-=2*span(.156,.936,.124);brow=24*jam;flop=-11*snag+24*drop
    elif state=='failed_2':
        flat=span(.151,.941,.221);hiss=sin(phase*6)*bell(.249,.231)
        pitch+=15*flat;heave=-.041*flat;tilt+=19*flat;lift=-.044*flat
        height-=.69*flat;raise_=-.06*flat;smile-=1.86*flat
        bearing+=17*flat+6*hiss;curl+=19*flat;open_+=8*flat
        flop=-29*flat+13*hiss;tip=-17*flat;charge=-flat
    elif state=='wake':
        trail=1-_ease((t-.136)/.572);pop=bell(.733,.218)
        pitch+=13*trail-8*pop;lift=-.036*trail+.043*pop
        height-=.86*trail-.17*pop;raise_=-.09*trail;smile-=.39*trail
        bearing+=16*trail-19*pop;open_-=10*trail-7*pop
        flop=7*trail-19*pop;charge=-trail+pop
    elif state=='focus':
        target=_ease((t-.099)/.664);check=bell(.283,.203)
        yaw+=15*target;tilt+=4*target;pitch+=5*target-6*check
        glance=.069*target;scan=-.044*target;brow=17*target;smile-=.82*target
        bearing-=15*check;reach+=.117*target;open_+=7*target;flop=14*check
    elif state=='settle':
        release=1-_ease((t-.08)/.534);nod=bell(.687,.225)
        reach+=.127*release;bearing-=24*release-7*nod;open_-=9*release
        yaw+=16*release;pitch+=5*release+9*nod;blink=.86*nod
        heave=-.026*nod;flop=-18*release+8*nod
    elif state=='secret_1':
        ready=span(.045,.914,.184);flip=bell(.274,.13)+bell(.712,.114)
        flight=max(0,1-((t-.491)/.218)**2)
        nut=span(.074,.866,.078);toss=1.09*flight
        bearing-=11*ready+21*flip;open_+=16*flight-4*ready;swivel+=8*ready
        reach+=.081*ready;curl+=9*ready-16*flip;screw+=26*ready
        yaw+=22*ready;pitch+=6*ready-23*flight;scan=.058*flight;glance=.06*ready
        smile-=.95*flight;wink=.83*bell(.794,.072);flop=15*flip-21*flight
    elif state=='secret_2':
        direct=span(.059,.939,.171)
        baton=sin(phase*2.5)*direct;beat=cos(phase*5)*direct
        tip=-22*direct+8*baton;flop=18*direct+27*baton;flag_up=direct
        bearing-=34*direct+21*baton;curl-=28*beat;swivel+=13*direct
        pitch+=7*beat;tilt+=13*baton;yaw+=14*baton
        pivot=7*baton;heave=.031*beat;glance=.063*baton;smile+=.57*direct
    elif state=='secret_3':
        hide=span(.142,.822,.175);peek=bell(.594,.165)
        rag=span(.052,.93,.119)*(1+1.45*hide)
        swivel-=35*hide-25*peek
        bearing-=27*hide-28*peek;reach+=.174*hide;curl-=17*hide-16*peek
        screw+=24*hide;tilt-=7*hide-25*peek;yaw+=18*hide-27*peek
        blink=.9*hide-.86*peek;glance=-.071*peek;flop=-28*hide+42*peek
        lift=.052*peek;heave=-.037*hide+.074*peek
        pivot=-8*hide+17*peek
        smile+=.65*peek
    else:
        raise KeyError(state)

    setpose(truck,p=(0,drift,hop),r=(0,0,pivot))
    setpose(cab,p=(0,0,heave),r=(lunge,bank,0))
    setpose(head,p=(0,0,lift),r=(pitch,tilt,yaw))
    setpose(eyes,p=(glance,0,scan))
    setpose(arm,r=(bearing,0,swivel))
    setpose(actuator,p=(0,-reach,0))
    setpose(hand,r=(curl,screw,grip_yaw))
    setpose(antenna,r=(flop,tip,0))
    setpose(swatch,s=max(1,1000*rag))
    setpose(bolt,p=(0,-.11*toss,toss),r=(0,0,230*toss),s=max(1,1000*nut))
    setpose(flag,r=(-flop,48-tip,-.33*flop),s=max(1,1000*flag_up))
    for i,cell in enumerate(gauges):
        flick=sin(phase*2+i*.6)*max(charge,0)
        setpose(cell,s=(1,1,max(.12,1+min(0,charge)*.83+.45*flick)))
    # Pose both corners independently, keeping the LED stroke width unchanged.
    setpose(mouth,p=(0,0,.017*(1-smile)),s=(1+.08*abs(smile),1,1))
    for side in (-1,1):
        shut=max(blink,wink if side==1 else 0)
        setpose(corners[side],r=(0,side*(14-28*smile),0))
        setpose(clamps[side],r=(-side*open_,0,0))
        setpose(led[side],s=(width+.207*shut,1,max(.096,height*(1-shut))))
        setpose(lids[side],p=(0,0,raise_-.026*shut),r=(0,-side*brow,0))

