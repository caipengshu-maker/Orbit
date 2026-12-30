"""BEAT, a pocket-size club technician. Coordinates use -Y forward, +Z up."""
import bpy
from math import cos, sin, pi, copysign, radians, degrees, atan2, acos, hypot, sqrt
from mathutils import Euler, Vector
from studio import (MATS, joint, palette, anchors, material, setpose, box, cyl,
                    wire, ring, ball)


def shell(parent, name, material, profile, power=0.72, n=48):
    """Lathe a set of rounded rectangular stations along Y, back to front.

    Stations are (depth, half_width, half_height[, z]). The relaxed exponent
    keeps a readable silhouette even when looking at the character edge-on.
    """
    def signed(v):
        return copysign(abs(v)**power, v)

    verts, faces = [], []
    for j, station in enumerate(profile):
        y, w, h, *height = station
        z = height[0] if height else 0
        for i in range(n):
            a = i * 2 * pi / n
            verts.append((w * signed(cos(a)), y, z + h * signed(sin(a))))
            if j:
                x, b = (j-1) * n + i, (j-1) * n + (i+1) % n
                faces.append((x, b, b+n, x+n))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(verts)-n, len(verts))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.materials.append(MATS[material])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    return obj


def band(parent, name, material, rx, rz, z, width, thick, depth, span=1.50, n=36):
    """Arched headphone bridge with rounded cross-section."""
    verts, faces = [], []
    for i in range(n+1):
        a = -span+2*span*i/n
        for j in range(12):
            b = j*2*pi/12
            dr = thick * copysign(abs(cos(b))**0.53, cos(b))
            y = width * copysign(abs(sin(b))**0.53, sin(b))
            verts.append(((rx+dr)*sin(a), depth+y, z+(rz+dr)*cos(a)))
            if i:
                x, q = (i-1)*12+j, (i-1)*12+(j+1)%12
                faces.append((x, x+12, q+12, q))
    faces.append(tuple(range(12)))
    faces.append(tuple(reversed(range(n*12, n*12+12))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.materials.append(MATS[material])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    return obj


palette('#2454ef', '#f3f1e4', '#d7f332', '#42ecff')
material('studio foam', '#222435', .07, .57)
material('display', '#091025', .24, .205)
material('indicator', '#ff6e5d', .04, .3, 1.0)
sideways = (0,90,0)
forward = (90,0,0)
root = joint('Beat')
hips = joint('Hips',root,(0,0,.783))
chest = joint('Chest',hips,(0,0,.05))
head = joint('Head',chest,(0,-.02,1.207))
anchors(root,head,(0,-.56,0),chest,(0,-.22,.31),2.82)

# A protective injection-moulded shell over a flush smoked lens.
shell(head,'Enamel crown','primary',[
    (.508,.18,.11),(.49,.36,.26),(.429,.525,.378),(.35,.618,.449),(.245,.676,.49),
    (.135,.697,.504),(.045,.702,.505),(-.065,.702,.505),(-.157,.692,.502),
    (-.255,.665,.484),(-.343,.623,.455),(-.371,.599,.433),(-.372,.56,.40)],.78)
shell(head,'Silicone seal','black',[
    (-.33,.604,.442),(-.364,.602,.44),(-.385,.584,.426),(-.39,.571,.413)],.78)
shell(head,'Bezel','secondary',[
    (-.366,.593,.433),(-.386,.588,.43),(-.405,.58,.421),(-.427,.555,.399),
    (-.431,.533,.378),(-.419,.516,.362)],.78)
shell(head,'Lens','display',[
    (-.412,.546,.385),(-.434,.541,.38),(-.454,.527,.366),(-.474,.5,.348),
    (-.496,.458,.321),(-.523,.38,.263),(-.541,.258,.18),(-.55,.11,.078)],.78)

# Split padded bridge and a pair of aluminium conductors.
band(head,'Headband','rubber',.805,.65,.01,.112,.044,.04,1.45)
band(head,'Crown pad','studio foam',.769,.594,.008,.125,.05,.046,.69)
band(head,'Band stripe','accent',.832,.689,.01,.094,.017,.04,1.19)
band(head,'Twin rail','steel',.812,.658,.01,.014,.018,-.071,1.42)
band(head,'Twin rail','steel',.812,.658,.01,.014,.018,.15,1.42)

eyes, ears, joy, frown, meter = {}, {}, {}, {}, {}
for d in (-1,1):
    eyes[d] = eye = joint('Pixel '+str(d),head,(.215*d,-.554,.038),(0,0,7*d))
    shell(eye,'OLED','eye',[(.015,.054,.139),(.008,.059,.145),
          (-.003,.059,.145),(-.009,.055,.14),(-.011,.03,.108)],.71,28)
    # Shift the alternative expressions inside the visor until called for.
    joy[d] = arc = joint('Smile '+str(d),head,(.215*d,-.432,.012),(0,0,7*d))
    wire(arc,'eye',[(-.094,0,-.044),(0,0,.04),(.094,0,-.044)],.024,'Arch')
    frown[d] = fault = joint('Uh-oh '+str(d),head,(.215*d,-.432,.024),(0,0,7*d))
    for i in (-1,1):
        ball(arc,'eye',(.094*i,0,-.044),.024,name='Arch end')
        box(fault,'eye',(0,0,0),(.038,.028,.222),.014,(0,45*i,0),'Cross')
    for i in range(2):
        box(head,'indicator',(d*(.293+i*.05),-.54+i*.009,-.127),(.021,.018,.064),
            .009,(0,19,13*d),'Hot pixel')

    ear = ears[d] = joint('Monitor '+str(d),head,(d*.698,.015,-.024))
    cyl(ear,'rubber',(0,0,0),.316,.15,sideways,.062,48,'Memory foam')
    ring(ear,'studio foam',(.01*d,0,0),.305,.021,sideways,'Hem')
    cyl(ear,'steel',(.087*d,0,0),.284,.051,sideways,.013,48,'Ear swivel')
    cyl(ear,'accent',(.167*d,0,0),.317,.156,sideways,.057,48,'Monitor pack')
    cyl(ear,'primary',(.231*d,0,0),.254,.058,sideways,.025,48,'Monitor trim')
    cyl(ear,'dark',(.262*d,0,0),.218,.016,sideways,.007,48,'Monitor face')
    ring(ear,'steel',(.272*d,0,0),.197,.008,sideways,'Diamond cut')
    # Two angled wire sets under the meter. One rigid draw after batching.
    for diagonal in (-1,1):
        for n in range(-5,6):
            pitch=n*.034
            chord=2*sqrt(.195**2-pitch*pitch)
            box(ear,'black',(.271*d,pitch*.707,diagonal*pitch*.707),(.005,.009,chord),
                .002,(diagonal*45,0,0),'Woven grille')
    for i, value in enumerate((.073,.144,.239,.18,.087)):
        meter[d,i] = joint('EQ'+str(d)+'_'+str(i),ear,(.273*d,(i-2)*.048,0))
        box(meter[d,i],'accent',(0,0,0),(.014,.024,value),.006,name='Meter')
    box(ear,'steel',(.072*d,.019,.293),(.077,.166,.214),.035,name='Yoke')
    box(ear,'primary',(.101*d,.019,.314),(.07,.179,.119),.032,name='Catch')
    cyl(ear,'black',(.138*d,.016,.314),.031,.017,sideways,.006,16,'Pivot')

smile = joint('Vox',head,(0,-.552,-.102))
wire(smile,'eye',[(-.063,0,.01),(0,-.001,-.019),(.063,0,.01)],.013,'Signal curve')
for x in (-.063,.063):
    ball(smile,'eye',(x,0,.01),.013,name='Signal cap')

# The torso is an amplifier with a driver on the front and a cooling
# assembly on the back. The voice cone has its own articulation.
cyl(hips,'dark',(0,0,.01),.232,.19,b=.04,name='Waist')
cyl(hips,'accent',(0,0,.03),.233,.055,b=.014,name='Belt')
cyl(chest,'rubber',(0,0,.609),.176,.31,b=.03,name='Neck')
cyl(chest,'steel',(0,0,.675),.181,.07,b=.01,name='Commutator')
cyl(chest,'accent',(0,0,.613),.244,.096,b=.027,name='Neckline')
shell(chest,'Speaker jacket','secondary',[
    (.28,.181,.148,.338),(.265,.263,.205,.338),(.214,.345,.253,.338),
    (.131,.386,.279,.338),(.045,.399,.292,.338),(-.093,.392,.293,.338),
    (-.19,.368,.275,.338),(-.243,.33,.24,.338),(-.272,.266,.21,.338),
    (-.278,.208,.164,.338)],.66,40)
box(chest,'primary',(0,.242,.34),(.491,.158,.392),.073,name='Heat exchanger')
for x in range(-3,4):
    box(chest,'rubber',(x*.049,.318,.35),(.022,.021,.194),.008,name='Cooling rib')
cyl(chest,'black',(0,-.269,.345),.25,.078,forward,.031,48,'Speaker basket')
ring(chest,'primary',(0,-.301,.345),.219,.027,forward,'Surround')
ring(chest,'rubber',(0,-.321,.345),.156,.04,forward,'Spider')
sub = joint('Bass',chest,(0,-.321,.345))
cyl(sub,'dark',(0,0,0),.148,.044,forward,.017,40,'Driver')
ring(sub,'accent',(0,-.019,0),.112,.011,forward,'Flux ring')
ball(sub,'primary',(0,-.024,0),(.098,.041,.098),name='Dust cap')
for d in (-1,1):
    for zz in (-1,1):
        cyl(chest,'steel',(.18*d,-.295,.345+zz*.145),.015,.053,forward,.005,10,'Bolt')

arms, elbows, fists, legs, shins, feet = {}, {}, {}, {}, {}, {}
digits = {}
for d in (-1,1):
    side = ' L' if d>0 else ' R'
    arm = arms[d] = joint('Upper'+side,chest,(d*.413,.01,.44),(0,-18*d,0))
    ball(arm,'rubber',(0,0,0),.143,name='Shoulder')
    cyl(arm,'primary',(0,0,-.048),.161,.189,b=.065,name='Epaulette')
    cyl(arm,'secondary',(.15*d,0,-.043),.092,.046,sideways,.02,24,'Stud')
    cyl(arm,'steel',(.177*d,0,-.043),.044,.018,sideways,.006,20,'Bushing')
    cyl(arm,'dark',(0,0,-.21),.089,.238,b=.03,name='Tricep')
    for z in (-.172,-.204,-.236):
        cyl(arm,'steel',(0,0,z),.095,.014,b=.005,n=20,name='Slip ring')
    fore = elbows[d] = joint('Forearm'+side,arm,(0,0,-.317),(-22,0,0))
    ball(fore,'rubber',(0,0,0),.117,name='Elbow')
    cyl(fore,'secondary',(0,0,-.164),.157,.257,b=.051,name='Gauntlet')
    cyl(fore,'primary',(0,0,-.243),.164,.121,b=.029,name='Sleeve')
    cyl(fore,'accent',(0,0,-.267),.166,.027,b=.008,name='Wrist band')
    box(fore,'dark',(0,-.151,-.129),(.077,.029,.044),.012,name='Actuator')
    box(fore,'light',(0,-.166,-.129),(.044,.008,.012),.004,name='Actuator light')
    hand = fists[d] = joint('Fist'+side,fore,(0,0,-.32))
    ball(hand,'dark',(0,0,-.043),.117,name='Glove')
    for i in (-1,0,1):
        finger = digits[d,i] = joint('Finger'+side+str(i),hand,(-d*.02,i*.092,-.129))
        box(finger,'rubber',(0,0,0),(.185,.091,.146),.043,name='Digit')
        box(finger,'steel',(d*.087,0,-.021),(.029,.075,.088),.013,name='Tip')
    box(hand,'rubber',(-d*.082,-.094,-.061),(.13,.132,.164),.058,(-21,0,0),'Thumb')

    leg = legs[d] = joint('Thigh'+side,hips,(d*.205,0,.009),(0,-9*d,0))
    ball(leg,'dark',(0,0,.002),.139,name='Hip')
    cyl(leg,'dark',(0,0,-.143),.12,.247,b=.032,name='Thigh shell')
    cyl(leg,'secondary',(0,0,-.127),.146,.166,b=.032,name='Thigh guard')
    shin = shins[d] = joint('Calf'+side,leg,(0,0,-.263))
    cyl(shin,'rubber',(0,0,0),.129,.269,sideways,.047,32,'Knee')
    cyl(shin,'steel',(d*.133,0,0),.093,.028,sideways,.01,24,'Knee ring')
    cyl(shin,'accent',(d*.148,0,0),.062,.03,sideways,.01,24,'Knee pin')
    cyl(shin,'rubber',(0,0,-.138),.123,.235,b=.011,name='Flex boot')
    foot = feet[d] = joint('Kick'+side,shin,(0,0,-.22),(0,9*d,10*d))
    cyl(foot,'primary',(0,0,.008),.182,.182,b=.041,name='High top')
    cyl(foot,'accent',(0,0,.073),.184,.039,b=.011,name='Ankle stripe')
    box(foot,'rubber',(0,-.079,-.267),(.421,.618,.095),.047,name='Outsole')
    box(foot,'secondary',(0,-.079,-.202),(.445,.646,.135),.063,name='Midsole')
    box(foot,'primary',(0,-.074,-.105),(.429,.63,.25),.114,name='Sneaker')
    box(foot,'secondary',(0,-.278,-.104),(.405,.238,.166),.08,name='Cap toe')
    for i in range(2):
        box(foot,'accent',(0,-.224+.063*i,.018+.033*i),(.269,.045,.049),.02,(19,0,0),'Laces')
    for i in (-1,1):
        box(foot,'secondary',(.212*d,-.044+.073*i,-.087),(.022,.051,.127),.009,
            (-27,0,0),'Decal')
    box(foot,'accent',(0,.21,-.021),(.121,.033,.148),.018,(9,0,0),'Tab')

# The stage gear is parked inside the torso. During a set, two brushed
# aluminium decks unfold with separately driven platters and cue lights.
decks, discs, bars = {}, {}, {}
for d in (-1,1):
    deck = decks[d] = joint('Turntable '+str(d),root,(0,0,1))
    deck.scale = (.001,)*3
    cyl(deck,'steel',(0,0,-.041),.421,.085,b=.028,n=48,name='Turntable rim')
    cyl(deck,'primary',(0,0,-.084),.391,.054,b=.019,n=48,name='Turntable skirt')
    ring(deck,'eye',(0,0,-.074),.399,.012,name='Light pipe')
    disc = discs[d] = joint('Platter '+str(d),deck,(0,0,.009))
    cyl(disc,'black',(0,0,0),.383,.03,b=.009,n=48,name='Record')
    for rad in (.177,.212,.319):
        ring(disc,'dark',(0,0,.016),rad,.006,name='Groove')
    cyl(disc,'accent',(0,0,.016),.137,.013,b=.003,name='Label')
    cyl(disc,'steel',(0,0,.03),.028,.026,b=.008,name='Spindle')
    box(disc,'secondary',(0,-.285,.017),(.052,.155,.009),.004,name='Cue stripe')
    for i in range(3):
        bar = bars[d,i] = joint('Light bar '+str(d)+'_'+str(i),root,(0,0,1))
        bar.scale = (.001,)*3
        box(bar,'eye' if i!=1 else 'accent',(0,0,.185),(.073,.083,.37),.035,name='EQ glow')

from parts import compact
compact(root)
SECONDARY=[o.name for o in ears.values()]
EYES=[o.name for o in eyes.values()]
LABELS={
    'idle':'跟着心跳','working':'四拍踏步','thinking':'单耳听音','tool_running':'左右搓碟',
    'waiting':'摊手等你','approval_enter':'举手停拍','approval_hold':'安静候场','approved':'点头接拍',
    'success':'两步腾空','failed':'丢了节奏','offline':'寻找电波','sleep':'抱臂打盹',
    'working_1':'横移滑步','working_2':'双手指挥','working_3':'拳脚切分',
    'thinking_1':'低头数拍','thinking_2':'左右校音','thinking_3':'试探回声',
    'tool_running_1':'压盘回拉','tool_running_2':'推开混音台','tool_running_3':'低音测试',
    'life_1':'整理耳罩','life_2':'踢掉鞋尘','life_3':'肩膀画弧','life_4':'摆臂热身',
    'life_5':'歪头小憩','life_6':'原地慢跑','life_7':'手臂波浪','life_8':'节奏问好',
    'touch_head':'头梁弹跳','touch_body':'音箱共振','touch_side':'侧身借听','touch_repeat':'笑着躲开',
    'drag':'提起蹬腿','land':'屈膝消力','success_1':'胜利定格','success_2':'谢幕飞吻',
    'failed_1':'错步找平衡','failed_2':'唱片卡住','wake':'伸懒腰','focus':'拉开架势','settle':'松肩收势',
    'secret_1':'月球漫步','secret_2':'霓虹独奏','secret_3':'机械人慢扭'}
LENGTHS={'working_1':3.9,'working_2':4.4,'thinking_1':4.1,'thinking_2':4.6,
         'tool_running_1':3.9,'tool_running_2':4.4,'life_1':3.6,'life_5':5.6,'life_6':3.8,
         'life_7':4.4,'touch_repeat':1.8,'land':1.4,'success_1':2.6,
         'secret_1':5.8,'secret_2':6.4,'secret_3':5.2}


def ramp(t,a,b):
    u = max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)


def envelope(t,a,b,c,d):
    return ramp(t,a,b)*(1-ramp(t,c,d))


def pulse(t,mid,width):
    return 1-ramp(abs(t-mid),0,width)


def limb(d, sway, sink, x, y, z, kick=0, out=0):
    """Solve the two-link knees in the leg's tilted sagittal plane.

    This keeps sneaker treads pinned when swaying or compressing the body.
    The exported transforms work without an IK solver in the runtime.
    """
    a, b = .263, .22
    dx = d*(.075+x) - sway
    dz = .792 - .3145 - sink - z
    base = hypot(dz,dx)
    reach = max(a-b+.001,min(a+b-.0001,hypot(y,base)))
    roll = -degrees(atan2(dx,dz))
    alpha = degrees(atan2(y,base)-acos((reach*reach+a*a-b*b)/(2*reach*a)))
    bend = degrees(acos((reach*reach-a*a-b*b)/(2*a*b)))
    foot = Euler(tuple(map(radians,(alpha+bend,roll,0)))).to_matrix().transposed()
    foot @= Euler(tuple(map(radians,(kick,0,d*(10+out))))).to_matrix()
    setpose(legs[d],r=(alpha,roll+9*d,0))
    setpose(shins[d],r=(bend,0,0))
    u, v, w = map(degrees,foot.to_euler('XYZ'))
    setpose(feet[d],r=(u,v-9*d,w-10*d))


def rotation(*degrees_):
    return Euler(tuple(map(radians,degrees_))).to_matrix()


def scratch_angle(d, torso, shoulder, pose_, deck):
    """Solve shoulder pitch for glove contact against the inclined record.

    The wrist still leads the motion in the plane of the record. Only correct
    the reach while the hand is actually playing; a lifted hand is free.
    """
    spread,reach,yoke,curl,twist = pose_
    dx,dy,dz,size,spin = deck
    if size < .3 or spread > 48:
        return reach
    origin = Vector((d*dx,dy,dz))
    normal = rotation(9,0,0) @ Vector((0,0,1))
    fore = rotation(-curl,0,0)
    wrist = rotation(0,0,d*twist)
    local = Vector((0,0,-.317))+fore @ Vector((0,0,-.32))
    pads = [local+fore @ wrist @ Vector((-.02*d,.092*i,-.133)) for i in (-1,0,1)]
    def clearance(angle):
        axes = torso @ rotation(-angle,-d*spread,d*yoke)
        return min(normal.dot(shoulder+axes @ p-origin) for p in pads)-.115
    low,high = max(0,reach-28),reach+25
    for _ in range(10):
        mid = (low+high)*.5
        if clearance(mid)>0: high = mid
        else: low = mid
    return reach+(mid-reach)*ramp(size,.3,.96)*(1-ramp(spread,37,48))


def pose(state,t):
    # Angles: torso and head are pitch, roll, yaw. Each arm takes
    # side raise, forward reach, swivel, elbow curl, then wrist twist.
    u = 2*pi*t
    sway, sink, lift = 0,.01,0
    pitch, lean, yaw = 0,0,0
    nod, tilt, gaze = 0,0,0
    eyeX, eyeZ, height, mouth, grin, cross = 0,0,1,1,0,0
    blink = 1
    energy = .12
    tempo = 2
    listen = 0
    signal = 0
    hands = {-1:(16,0,0,26,0),1:(16,0,0,26,0)}
    boots = {-1:(0,0,0),1:(0,0,0)}
    earmuff = {-1:0,1:0}
    deck_pose = {}
    lights = bass = 0
    q = .5-.5*cos(u)
    def hold(a,b,d=.13):
        return envelope(t,a,a+d,b-d,b)
    def beat(*at, width=.073):
        return sum(pulse(t,c,width) for c in at)
    if state == 'idle':
        sway = .03*sin(u)
        sink += .009*(1-cos(2*u))
        glance = envelope(t,.12,.19,.33,.415)-.7*envelope(t,.55,.64,.76,.835)
        nod, tilt, gaze = -1.5+2*sin(2*u), -6*cos(u), -2+17*glance
        yaw, lean = 2+glance*5, 1.7*sin(u)
        eyeX = .043*glance
        blink -= .93*(pulse(t,.172,.028)+pulse(t,.635,.024)+pulse(t,.694,.02))
        for d in (-1,1):
            hands[d] = (18+d*3*cos(u),3,2*d,26+d*6*sin(u),0)
    elif state == 'working':
        # Shift weight away from the active foot, then catch the downbeat.
        sway = .077*sin(2*u)
        sink = .033+.024*cos(4*u)
        pitch,lean,yaw = 5,2.5*sin(2*u),9*sin(2*u-.5)
        nod,tilt,gaze = 1+4*cos(4*u-.6),3*sin(2*u),-4*sin(2*u)
        blink -= .93*pulse(t,.49,.045)
        energy,tempo = .71,4
        for d in (-1,1):
            step = max(0,-d*sin(2*u))**2
            boots[d] = (.017*step,-.042*step,.074*step,8*step)
            hands[d] = (20+6*step,9+d*17*sin(2*u),-10,49+18*step,15)
    elif state == 'thinking':
        listen = envelope(t,.05,.23,.73,.9)
        tap = pulse(t,.39,.083)+pulse(t,.58,.083)
        sway = .043*listen
        sink += .013*listen+.012*tap
        pitch,lean,yaw = -3*listen,3*listen,-9*listen
        nod,tilt,gaze = -8*listen,8*listen-4*tap,14*listen
        eyeX,eyeZ = -.043*listen,.039*listen
        height,mouth = 1-.27*listen,1-.87*listen
        blink -= .92*pulse(t,.82,.041)
        hands[1] = (16+102*listen,0,8*listen,26-26*listen,-42*listen)
        boots[-1] = (0,-.064*listen,.037*tap,-10*tap)
    elif state == 'tool_running':
        # The record's chalk stripe reverses as each hand pulls it back.
        sway = .052*sin(u)
        sink = .042+.012*cos(4*u)
        pitch,lean,yaw = 9,3*sin(u),11*sin(u)
        nod,tilt,gaze = 5+3*sin(4*u),-4*sin(u),7*sin(u-.8)
        eyeX,eyeZ,height = .032*sin(u),-.024,.78
        blink -= .91*pulse(t,.72,.047)
        energy,tempo = 1,6
        for d in (-1,1):
            scratch = d*sin(3*u)
            hands[d] = (24+5*scratch,32+9*scratch,-8,39-14*scratch,36*d*cos(3*u))
            deck_pose[d] = (.592,-.68,.562,1,360*t+89*scratch)
    elif state == 'waiting':
        shrug = .5-.5*cos(u)
        sway = -.05
        sink += .016*(1-shrug)
        pitch,lean,yaw = 0,-2.5,-4
        nod,tilt,gaze = -3-5*shrug,-7-6*shrug,12-5*shrug
        mouth,height = .78,1+.08*shrug
        blink -= .94*pulse(t,.18,.038)
        for d in (-1,1):
            hands[d] = (39+18*shrug,7,-5,64+22*shrug,82)
    elif state in ('approval_enter','approval_hold'):
        # Anticipate, raise a hand, then settle into the same pose the
        # hold loop starts with. No second 'pop' as the card opens.
        enter = state == 'approval_enter'
        up = ramp(t,.15,.76) if enter else 1
        back = pulse(t,.25,.24) if enter else 0
        free = pulse(t,.62,.23) if enter else 0
        breathe = 0 if enter else .5-.5*cos(u)
        sway = -.037*up
        sink = .018+.069*back+.014*breathe
        pitch,lean,yaw = 8*back,-2*up,-5*up
        nod,tilt,gaze = -6*up-3*free+2*breathe,-4*up,11*up
        height = 1+.13*up-.08*breathe
        mouth = 1-.93*up
        blink -= .94*(back if enter else pulse(t,.74,.048))
        signal = up
        hands[1] = (16+56*up+7*free,64*up,8*up,26-26*up+3*breathe,-135*up)
        hands[-1] = (16+7*up,4*up,-9*up,26+13*up,0)
        energy = .12+.41*up
    elif state == 'approved':
        nodbeat = pulse(t,.32,.155)+.61*pulse(t,.58,.135)
        wave = envelope(t,.03,.29,.64,.95)
        sway = .052*wave
        sink += .056*nodbeat
        pitch,yaw = 3*nodbeat,11*wave
        nod,tilt,gaze = 14*nodbeat-3*wave,4*wave,-7*wave
        grin = envelope(t,.1,.18,.63,.72)
        hands[-1] = (16+96*wave,16*wave,9*wave,26-6*wave,-44*wave)
        boots[-1] = (.032*wave,-.129*wave,.078*wave,-14*wave)
        energy,tempo = .62,3
    elif state == 'success':
        # Crouch -> split hop -> counter-step on the opposite side -> land.
        takeoff = pulse(t,.135,.13)
        first = max(0,1-((t-.314)/.134)**2)
        landing = pulse(t,.487,.086)
        second = max(0,1-((t-.625)/.11)**2)
        lift = .238*first+.16*second
        sink = .012+.104*takeoff+.082*landing+.047*pulse(t,.77,.082)
        spread = envelope(t,.123,.287,.664,.894)
        sway = .057*first-.06*second
        pitch,lean,yaw = 8*takeoff,8*first-7*second,-23*first+21*second
        nod = 4*takeoff-6*spread+6*landing
        tilt,gaze = 4*first-2*second,-yaw*.66
        grin = envelope(t,.14,.22,.755,.834)
        energy,tempo = .97,5
        for d in (-1,1):
            hit = first if d>0 else second
            flip = second if d>0 else first
            hands[d] = (16+43*spread+53*hit,11*spread,12*spread,26-13*spread,55*hit)
            boots[d] = (.052*hit+.041*flip,-.157*hit+.112*flip,.077*hit+.145*flip,
                        -21*hit+29*flip,8*hit)
    elif state == 'failed':
        retreat = pulse(t,.18,.182)
        wobble = sin(5*u)*envelope(t,.145,.227,.389,.64)
        slump = envelope(t,.21,.46,.702,.986)
        sink += .07*retreat+.055*slump
        sway = -.04*retreat+.021*wobble
        pitch,yaw = -11*retreat+7*slump,7*wobble
        nod,tilt,gaze = -8*retreat+7*slump,3*wobble+7*slump,6*wobble
        cross = envelope(t,.04,.118,.465,.55)
        height = 1-.58*slump
        mouth = 1-1.78*envelope(t,.02,.12,.78,.98)
        for d in (-1,1):
            hands[d] = (16+47*retreat,21*retreat,7*retreat,26-21*slump,14*wobble)
    elif state == 'offline':
        # Listen, first to one side, then the other.
        seek = sin(u)**3
        sink = .067+.015*cos(2*u)
        lean, yaw = -2*seek,6*seek
        nod,tilt,gaze = 9-7*abs(seek),-4+6*seek,19*seek
        height,mouth,eyeX = .35+.16*abs(seek),-.38,.037*seek
        blink -= .81*(pulse(t,.28,.043)+pulse(t,.745,.044))
        for d in (-1,1):
            hands[d] = (17+11*abs(seek),-4,7,13+8*abs(seek),0)
        energy = .02
    elif state == 'sleep':
        sink = .129+.013*cos(u)
        pitch, lean = 7,3
        nod, tilt = 12+2*cos(u),7
        height, mouth = .102,.33
        eyeZ = -.035
        energy = 0
        for d in (-1,1):
            hands[d] = (11,16,-18,38,0)
    elif state == 'working_1':
        # Load the right sole first, then let the other shoe skim out.
        load = hold(.018,.454,.139)
        rock = hold(.325,.88,.198)
        slide = envelope(t,.154,.364,.695,.884)
        heel = beat(.215,.833,width=.103)
        sway = -.092*load+.142*rock
        sink += .057*load+.094*rock+.025*heel
        boots[1] = (.183*slide,-.03*slide,.018*heel,-4*heel,12*slide)
        boots[-1] = (.035*rock,.04*rock,.094*rock,17*rock)
        lean,yaw = 6*rock-4*load,19*load-25*rock
        tilt,nod,gaze = 7*load-6*rock,6*heel,-yaw*.57
        hands[-1] = (16+54*rock,22*load,6*rock,26+39*load,34*rock)
        hands[1] = (16+49*load,16*rock,8*load,26+38*rock,33*load)
        energy,tempo = .58,4
    elif state == 'working_2':
        conduct = hold(.043,.96,.168)
        strike = beat(.29,.468,.554,.829,width=.064)
        arc = sin(u*2)*conduct
        sway,lean,yaw = .057*arc,5*arc,14*arc
        sink += .039*strike+.017*conduct
        pitch,nod,tilt = 4*conduct,9*strike,-7*arc
        hands[1] = (16+54*conduct-27*strike,34*conduct+12*strike,7*arc,
                    26+45*conduct-30*strike,51*arc)
        hands[-1] = (16+23*conduct,28*conduct,-4*arc,26+25*arc+25*conduct,-27*arc)
        height = 1-.27*conduct
        eyeX = .047*arc
        energy,tempo = .82,6
    elif state == 'working_3':
        jab = beat(.168,.356,width=.12)
        kick = pulse(t,.666,.186)
        spring = beat(.241,.466,.831,width=.1)
        sway = .073*jab-.115*kick
        sink += .065*spring+.049*kick
        pitch,lean,yaw = 7*jab-6*kick,6*jab-5*kick,18*jab-14*kick
        nod,tilt,gaze = 8*spring,-7*jab,12*kick-14*jab
        hands[-1] = (16+11*jab+42*kick,58*jab,-8*jab,26-17*jab,73*jab)
        hands[1] = (16+21*jab,12*jab,14*kick,26+48*q,35*kick)
        boots[1] = (.057*kick,-.319*kick,.207*kick,-27*kick)
        height,energy,tempo = 1-.3*jab,.9,4
    elif state == 'thinking_1':
        count = hold(.065,.89,.17)
        finger = beat(.264,.39,.531,.722,width=.075)
        pitch,lean,yaw = 8*count,-4*count,13*count
        nod,tilt,gaze = 12*count+6*finger,6*count,-4*count
        eyeX,eyeZ,height = .033*count,-.037*count,1-.24*count
        sway = -.053*count
        sink += .036*count+.014*finger
        hands[1] = (16+6*count,12*count,-11*count,26+71*count,76*count)
        hands[-1] = (16+7*count,37*count,-34*count,26+18*count-12*finger,59*finger)
        boots[1] = (0,-.083*count,.039*finger,-6*finger)
        mouth = 1-.87*count
    elif state == 'thinking_2':
        left = hold(.026,.51,.152)
        right = hold(.459,.94,.138)
        compare = right-left
        sway,sink = .044*compare,.012+.025*q
        lean,yaw = 3*compare,-12*compare
        nod,tilt,gaze = -5*q,-13*compare,24*compare
        eyeX,mouth = .052*compare,1-.87*q
        blink -= .91*beat(.413,.632,width=.056)
        for d,check in ((1,right),(-1,left)):
            earmuff[d] = check
            hands[d] = (16+111*check,11*check,6*check,26-23*check,49*check)
        energy = .17+.46*abs(compare)
    elif state == 'thinking_3':
        send = pulse(t,.293,.169)
        listen = hold(.358,.913,.174)
        echo = beat(.539,.741,width=.068)
        sway = -.058*send+.069*listen
        pitch,lean,yaw = 11*send-8*listen,6*listen,-19*listen
        nod,tilt,gaze = 9*send-7*echo,11*listen,24*listen
        height = 1-.41*send+.18*echo
        eyeX = .054*listen
        hands[-1] = (16+45*send,49*send,-12*send,26-14*send,58*send)
        hands[1] = (16+98*listen,9*listen,11*listen,26-24*listen,16*listen)
        bass = send+.53*echo
        earmuff[1] = .94*echo
    elif state == 'tool_running_1':
        cue = hold(.066,.918,.143)
        back = (beat(.289,.552,.673,width=.088)-pulse(t,.413,.142))*cue
        spin = 360*ramp(t,.16,.839)-178*back
        sway = .061*cue
        sink += .052*cue+.013*back
        yaw,pitch,lean = 11*cue,7*cue,5*cue
        gaze,nod,tilt = -13*cue,8*cue-6*back,-6*cue
        height,eyeZ = 1-.31*cue,-.033*cue
        deck_pose[1] = (.614,-.671,.512,cue,spin)
        hands[1] = (16+8*cue+8*back,31*cue+12*back,-7*cue,
                    26+14*cue-17*back,59*back)
        hands[-1] = (16+92*cue,12*cue,7*cue,26-19*cue,44*cue)
        earmuff[-1] = cue
        energy,tempo = .85,6
    elif state == 'tool_running_2':
        open_ = hold(.047,.955,.222)
        spread = hold(.245,.78,.156)
        pass_ = sin(1.5*u)*spread
        sink += .026*open_+.023*spread
        sway,pitch,yaw = .062*pass_,7*open_,19*pass_
        nod,gaze,eyeX = 13*open_-7*spread,-11*pass_,.051*pass_
        for d in (-1,1):
            play = max(0,pass_*d)
            deck_pose[d] = (.465+.258*spread,-.724,.543+.04*play,open_,d*487*spread+84*play)
            hands[d] = (16+19*spread,36*open_-9*play,-8*open_+13*spread,
                        26+12*open_+23*play,57*spread)
        energy,tempo = .89,5
    elif state == 'tool_running_3':
        test = hold(.04,.93,.17)
        drum = beat(.211,.38,.47,.719,width=.099)
        rebound = beat(.301,.579,.835,width=.09)
        sink += .026*test+.058*drum
        pitch = -8*drum+7*rebound
        nod,tilt = 11*rebound-6*drum,7*sin(u)*test
        height = 1-.52*drum
        for d in (-1,1):
            hands[d] = (16+27*test+34*drum,14*test,9*drum,26+23*test-35*drum,49*test)
            earmuff[d] = .8*drum
        lights,bass,energy,tempo = test,drum,1,5
    elif state == 'life_1':
        adjust = hold(.04,.934,.205)
        seat = beat(.387,.621,width=.127)
        sink += .022*adjust+.032*seat
        nod,tilt,gaze = 8*adjust+7*seat,6*sin(u)*adjust,-8*sin(u)*adjust
        blink -= .92*seat
        for d in (-1,1):
            earmuff[d] = .76*adjust-1.2*seat
            hands[d] = (16+116*adjust+4*seat,7*adjust,9*adjust,
                        26-23*adjust+5*seat,32*adjust)
    elif state == 'life_2':
        balance = hold(.06,.939,.19)
        dust = beat(.386,.588,.742,width=.096)
        sway = .123*balance
        sink += .056*balance+.025*dust
        pitch,lean,yaw = 8*balance,5*balance,-11*balance
        nod,tilt,eyeZ = 13*balance,-8*balance,-.038*balance
        boots[-1] = (.031*balance+.092*dust,-.173*balance-.131*dust,
                     .144*balance+.08*dust,-16*balance+22*dust,18*dust)
        hands[1] = (16+53*balance,8*balance,0,26-15*balance,0)
        hands[-1] = (16+17*balance,23*balance,6*balance,26-13*dust,38*dust)
    elif state == 'life_3':
        circle = hold(.034,.946,.147)
        phase = sin(2*u)*circle
        shrug = cos(2*u)*circle
        yaw,lean,pitch = 18*phase,8*shrug,7*phase
        nod,tilt,gaze = -8*phase,-11*shrug,-15*phase
        sway = -.059*shrug
        sink += .038*circle+.02*shrug
        for d in (-1,1):
            hands[d] = (16+19*circle+14*d*shrug,24*d*phase,-9*d*shrug,26+19*circle,38*d*phase)
    elif state == 'life_4':
        reach = hold(.042,.93,.249)
        stretch = pulse(t,.535,.24)
        pitch = -9*stretch
        sink += .028*reach
        nod,tilt = -9*reach+6*stretch,8*stretch
        blink -= .92*stretch
        for d in (-1,1):
            sweep = hold(.047+.052*d,.93-.042*d,.279)
            hands[d] = (16+53*sweep+41*stretch,26*sweep-18*stretch,
                        12*stretch,26-26*sweep,81*sweep)
    elif state == 'life_5':
        doze = hold(.024,.846,.274)
        slip = pulse(t,.715,.132)
        catch = pulse(t,.83,.121)
        sway,sink = -.078*doze,.01+.071*doze+.051*slip
        lean,pitch = -4*doze,5*doze+9*slip-7*catch
        nod,tilt,gaze = 11*doze+9*slip-9*catch,-14*doze+7*catch,18*catch
        height,mouth = 1-.92*doze+.23*catch,1-.81*doze
        for d in (-1,1):
            hands[d] = (16+38*catch,7*doze,0,26-23*doze,0)
    elif state == 'life_6':
        run = hold(.048,.932,.177)
        stride = sin(4*u)*run
        sway,sink = .063*stride,.01+.059*run-.038*stride**2
        pitch,lean,yaw = 9*run,3*stride,-11*stride
        nod,tilt,gaze = 4*cos(8*u)*run,-4*stride,8*stride
        for d in (-1,1):
            knee = max(0,-d*stride)
            boots[d] = (.025*knee,.167*knee,.172*knee,26*knee)
            hands[d] = (16+8*run,29*stride*d,-8*run,26+43*run,19*run)
        energy,tempo = .8,8
    elif state == 'life_7':
        spread = hold(.029,.966,.177)
        wave = [pulse(t,.201+.089*i,.123) for i in range(7)]
        lean = 8*wave[2]-8*wave[4]
        sway = .073*(wave[4]-wave[2])
        sink += .03*spread+.053*wave[3]
        nod = 8*wave[3]
        tilt,gaze = -lean,-21*spread*cos((t-.19)*pi/.55)
        for d,k in ((-1,0),(1,6)):
            wrist,elbow,shoulder = wave[k],wave[k-d],wave[k-2*d]
            hands[d] = (16+58*spread+16*elbow+24*shoulder-13*wrist,
                        10*spread,0,26-16*spread+35*elbow,75*wrist)
    elif state == 'life_8':
        greet = hold(.059,.929,.169)
        wave = sin(3*u)*hold(.224,.774,.083)
        bow = pulse(t,.774,.173)
        sway,sink = -.074*greet,.01+.024*greet+.049*bow
        pitch,lean,yaw = 13*bow,-5*greet,11*greet
        nod,tilt,gaze = 8*bow,-5*greet,7*wave
        grin = hold(.161,.786,.112)
        hands[1] = (16+81*greet+10*wave,27*greet,9*greet,26-21*greet,77*wave)
        hands[-1] = (16+7*greet,15*bow,-9*bow,26+41*bow,23*bow)
    elif state == 'touch_head':
        push = pulse(t,.217,.191)
        spring = pulse(t,.486,.203)
        settle = pulse(t,.74,.151)
        sink += .091*push+.031*settle
        nod,tilt,gaze = 13*push-9*spring+5*settle,11*spring,-9*spring
        height = 1-.87*push+.19*spring
        grin = hold(.341,.859,.107)
        for d in (-1,1):
            earmuff[d] = 1.1*spring-.53*push
            hands[d] = (16+21*spring,6*push,0,26+12*spring,0)
    elif state == 'touch_body':
        hit = pulse(t,.192,.186)
        rumble = sin(3*u)*hold(.147,.883,.13)
        recoil = hold(.064,.819,.225)
        pitch,nod,yaw = -11*hit+5*rumble,9*hit-7*rumble,9*rumble
        sink += .076*hit+.024*recoil
        height = 1+.19*recoil-.38*hit
        bass = hit+.58*abs(rumble)
        energy,tempo = .79,4
        for d in (-1,1):
            hands[d] = (16+32*recoil+11*rumble,13*hit,7*rumble,26-17*hit,23*rumble)
    elif state == 'touch_side':
        listen = hold(.047,.909,.213)
        leanin = pulse(t,.518,.277)
        sway = .106*listen
        sink += .043*listen
        lean,yaw = 8*listen,-17*listen
        nod,tilt,gaze = -6*listen,9*listen+7*leanin,29*listen
        eyeX,eyeZ = .046*listen,.031*leanin
        earmuff[1] = listen
        hands[1] = (16+79*listen,11*listen,9*listen,26-23*listen,46*listen)
        hands[-1] = (16+31*listen,6*listen,0,26-9*listen,19*listen)
    elif state == 'touch_repeat':
        dodge = beat(.179,.647,width=.166)-pulse(t,.41,.172)
        giggle = hold(.084,.904,.124)
        sway = .096*dodge
        sink += .047*giggle+.037*abs(dodge)
        pitch,lean,yaw = -6*giggle,8*dodge,-19*dodge
        nod,tilt,gaze = 9*abs(dodge),7*dodge,14*dodge
        grin = giggle
        for d in (-1,1):
            hands[d] = (16+41*giggle-18*d*dodge,32*giggle,7*giggle,26+32*giggle,58*giggle)
            earmuff[d] = .75*abs(dodge)
    elif state in ('drag','land'):
        dragging = state=='drag'
        up = ramp(t,.01,.32) if dragging else 1-ramp(t,0,.341)
        kick = sin(3*u)*up*(1-t) if dragging else 0
        squash = 0 if dragging else pulse(t,.402,.191)
        rebound = 0 if dragging else pulse(t,.668,.224)
        lift,sink = .169*up+.027*rebound,.01+.117*squash
        pitch,lean,yaw = 6*up+9*squash-6*rebound,8*kick,14*kick
        nod,tilt,gaze = 8*up+9*squash-7*rebound,7*up,11*kick
        eyeZ,height = -.041*up,1+.13*up-.91*squash
        for d in (-1,1):
            boots[d] = (.035*up,.043*up+.143*d*kick,.087*up+.065*kick*d,9*up+19*d*kick)
            hands[d] = (16+58*up+11*d*kick+27*squash,22*up,
                        9*up,26-22*up+18*rebound,31*up)
            earmuff[d] = -.49*squash+.67*rebound
    elif state == 'success_1':
        # Sharp attack, long photographic hold. No dancing during the freeze.
        load = pulse(t,.147,.127)
        lock = envelope(t,.177,.343,.746,.946)
        hop = pulse(t,.281,.124)
        lift,sink = .144*hop,.01+.089*load+.05*lock
        sway = -.107*lock
        pitch,lean,yaw = 9*load,-6*lock,-23*lock
        nod,tilt,gaze = 6*load-9*lock,-8*lock,21*lock
        hands[1] = (16+99*lock,11*lock,9*lock,26-24*lock,61*lock)
        hands[-1] = (16+38*lock,44*lock,-17*lock,26+19*lock,47*lock)
        boots[1] = (.113*lock,-.196*lock,.138*lock,-17*lock,23*lock)
        grin = lock
        energy = .16*(1-lock)
    elif state == 'success_2':
        bow = pulse(t,.279,.262)
        offer = hold(.29,.929,.218)
        spread = pulse(t,.661,.216)
        sink += .081*bow+.022*offer
        pitch,nod,yaw = 15*bow-7*offer,11*bow-6*offer,11*offer
        grin = hold(.187,.883,.123)
        hands[1] = (16+13*offer,39*offer+22*spread,-11*offer,26+45*offer-58*spread,73*offer)
        hands[-1] = (16+64*offer,11*bow,7*offer,26-22*offer,48*offer)
        eyeZ = .049*spread
        bass = spread
    elif state == 'failed_1':
        trip = pulse(t,.231,.186)
        catch = pulse(t,.472,.221)
        wobble = sin(3*u)*hold(.292,.903,.139)
        sink += .058*trip+.083*catch+.019*abs(wobble)
        sway = -.113*trip+.12*catch+.021*wobble
        pitch,lean,yaw = 13*trip,-11*trip+9*catch,-12*trip+16*catch
        nod,tilt,gaze = 8*trip+9*catch,-11*wobble,12*trip
        mouth = 1-1.81*hold(.11,.891,.128)
        cross = hold(.15,.567,.088)
        for d in (-1,1):
            brace = trip if d==1 else catch
            boots[d] = (.051*brace,.174*brace,.121*brace,18*brace)
            hands[d] = (16+63*brace+26*abs(wobble),18*trip,7*brace,26+17*d*wobble,44*brace)
    elif state == 'failed_2':
        engage = hold(.018,.946,.148)
        jam = beat(.216,.342,.468,width=.061)
        stop = hold(.433,.894,.16)
        deck_pose[-1] = (.59,-.663,.542,engage,119*engage+53*jam)
        pitch,lean,yaw = 8*engage,-5*engage,-8*engage
        nod,tilt,gaze = 7*engage-11*jam,14*stop,-8*stop
        sink += .042*engage+.024*jam
        eyeX,eyeZ = -.04*engage,-.031*engage
        mouth,height = 1-1.71*stop,1-.57*stop
        hands[-1] = (16+9*engage+33*stop,33*engage-16*jam,0,26+12*engage+23*stop,41*jam)
        hands[1] = (16+19*stop,16*stop,-6*stop,26+52*stop,74*stop)
    elif state == 'wake':
        asleep = 1-ramp(t,.049,.54)
        stretch = pulse(t,.598,.329)
        sink += .132*asleep+.019*stretch
        pitch,lean = 7*asleep-6*stretch,3*asleep
        nod,tilt = 14*asleep-11*stretch,7*asleep-7*stretch
        height,mouth = 1-.898*asleep+.15*stretch,1-.67*asleep
        eyeZ = -.035*asleep
        energy = .12*(1-asleep)
        for d in (-1,1):
            hands[d] = (16-5*asleep+89*stretch,16*asleep+8*stretch,
                        -18*asleep,26+12*asleep-22*stretch,41*stretch)
    elif state == 'focus':
        wind = pulse(t,.227,.208)
        ready = ramp(t,.209,.826)
        sway,sink = -.049*ready,.01+.057*wind+.036*ready
        pitch,lean,yaw = -7*wind+7*ready,-3*ready,13*ready
        nod,tilt,gaze = 9*wind-4*ready,7*ready,-8*ready
        height = 1-.23*ready
        hands[1] = (16+11*ready,28*ready,-4*ready,26+41*ready,42*ready)
        hands[-1] = (16+26*wind,-16*ready,6*wind,26+19*ready,13*ready)
        boots[1] = (.041*ready,-.073*ready,.049*wind,-7*wind)
    elif state == 'settle':
        finish = 1-ramp(t,0,.651)
        drop = pulse(t,.486,.276)
        sink += .033*finish+.034*drop
        pitch,nod,tilt = 7*finish,9*drop,-4*finish
        blink -= .88*drop
        for d in (-1,1):
            hands[d] = (16+11*finish,22*finish-17*drop,-7*finish,26+29*finish-22*drop,28*finish)
            earmuff[d] = -.57*drop
    elif state == 'secret_1':
        # Heel-to-toe illusion: each unweighted foot glides backwards;
        # the other foot recovers in the air before the next weight transfer.
        dance = hold(.023,.968,.133)
        sway = .093*dance*sin(2*u+.68)
        sink += .077*dance+.023*dance*cos(4*u)
        pitch,lean,yaw = -7*dance,5*dance*sin(2*u),-17*dance
        nod,tilt,gaze = 9*dance+4*dance*cos(4*u),-6*dance,16*dance
        for d in (-1,1):
            travel = d*sin(2*u)
            heel = max(0,d*cos(2*u))**2*dance
            boots[d] = (.034*dance,.172*travel*dance,.136*heel,23*heel,5*heel)
            hands[d] = (16+14*dance,21*travel*dance,-7*dance,26+32*heel,48*dance)
        height,energy,tempo = 1-.3*dance,.71,8
    elif state == 'secret_2':
        show = hold(.04,.95,.159)
        solo = hold(.234,.774,.117)
        stab = beat(.258,.425,.508,.67,width=.053)
        sway,sink = .089*sin(2*u)*show,.01+.04*show+.058*stab
        pitch,lean,yaw = 6*show-11*stab,6*sin(2*u)*show,21*sin(2*u)*show
        nod,tilt,gaze = 7*show-14*stab,-9*sin(2*u)*show,-11*sin(2*u)*show
        for d in (-1,1):
            cue = max(0,d*sin(2*u))*solo
            spin = d*1080*ramp(t,.07,.91)-173*cue
            deck_pose[d] = (.572,-.683,.541-.044*stab,show,spin)
            hands[d] = (16+9*show+77*cue,31*show-16*cue,6*cue,26+14*show-31*cue,64*cue)
        lights,bass,energy,tempo = show,stab,1,9
        grin = hold(.522,.866,.086)
    elif state == 'secret_3':
        # A sequence of isolated mechanical locks travels from wrist to neck.
        poses = [hold(.041+.119*i,.941-.047*i,.055) for i in range(5)]
        a,b,c,e,f = poses
        release = pulse(t,.809,.106)
        sway = -.079*c+.039*release
        sink += .047*c+.038*release
        yaw,lean,pitch = 27*c-37*f,-5*c,-7*f+11*release
        gaze,tilt,nod = -31*e+34*f,11*e,-6*f+9*release
        hands[1] = (16+62*b,14*b,8*b,26+58*a-53*b,78*a)
        hands[-1] = (16+15*c+41*f,38*c,-7*c,26+41*e,66*f)
        boots[1] = (.079*e,.131*e,.109*e,13*e)
        height,eyeX = 1-.33*c,.041*(b-e)
        blink -= .94*release
    else:
        raise KeyError(state)

    # A bent toe pivots about the outsole, not the ankle centre. Compress
    # both knees together just enough to keep the support foot reachable.
    for d in (-1,1):
        x,y,z,kick,out = (*boots[d],0,0)[:5]
        k = radians(kick)
        z = max(z,.3145*(cos(k)-1)+(.389 if k>=0 else -.231)*sin(k))
        dx = d*(.075+x)-sway
        span = sqrt(max(0,.48285**2-y*y-dx*dx))
        sink = max(sink,.4775-z-span)
        boots[d] = (x,y,z,kick,out)
    setpose(hips,p=(sway,0,lift-sink))
    setpose(chest,r=(pitch,lean,yaw))
    setpose(head,r=(nod,tilt,gaze))
    setpose(sub,p=(0,-.038*energy*(.5-.5*cos(tempo*u))-.047*bass,0),s=1+.09*bass)
    setpose(smile,s=(1,1,mouth if abs(mouth)>.01 else .01))
    for d in (-1,1):
        limb(d,sway,sink,*boots[d])
        setpose(ears[d],p=(.048*d*earmuff[d],0,.009*earmuff[d]),r=(7*earmuff[d],0,0))
        if d in deck_pose:
            dx,dy,dz,size,spin = deck_pose[d]
            setpose(decks[d],p=(d*dx,dy,dz-1),r=(9,0,0),s=max(1,1000*size))
            setpose(discs[d],r=(0,0,spin))
        for i in range(3):
            if lights:
                power = .42+.78*(.5-.5*cos(tempo*u+i*1.9+d))+.57*bass
                setpose(bars[d,i],p=(d*(1.015+.118*i),-.166,-.673),
                        s=(1000*lights,1000*lights,1000*lights*power))
        raise_angle,reach,yoke,curl,twist = hands[d]
        if d in deck_pose:
            torso = rotation(pitch,lean,yaw)
            shoulder = Vector((sway,0,.833+lift-sink))+torso @ Vector((d*.413,.01,.44))
            reach = scratch_angle(d,torso,shoulder,hands[d],deck_pose[d])
        setpose(arms[d],r=(-reach,d*(18-raise_angle),d*yoke))
        if d == 1:
            setpose(elbows[d],r=(22-curl,-16*listen-54*signal,0))
            setpose(fists[d],r=(43*signal,34*signal,twist))
            for i in (-1,0,1):
                setpose(digits[d,i],p=(0,.018*i*signal,-.071*signal),
                        r=(9*i*signal,0,0),s=(1-.4*signal,1,1+(.86-.19*abs(i))*signal))
        else:
            setpose(elbows[d],r=(22-curl,0,0))
            setpose(fists[d],r=(0,0,d*twist))
        # Keep the mixed silhouettes on top of the OLED even through a fade
        # to another clip. The old two depth tracks both hid behind the lens.
        shift = max(grin,cross)
        dot = max(.001,1-shift)
        setpose(eyes[d],p=(eyeX,-.002,eyeZ),s=(dot**.6,dot,max(.05,height*blink)*dot**1.3))
        setpose(joy[d],p=(eyeX,-.13,eyeZ),s=max(.001,grin))
        setpose(frown[d],p=(eyeX,-.13,eyeZ),s=max(.001,cross))
        for i in range(5):
            amp = 1+energy*.46*sin(u*(tempo+i%2)+i*1.37)
            setpose(meter[d,i],s=(1,1,amp))
