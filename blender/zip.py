"""Zip / 疾驰 • a race marshal riding on one broad driven wheel.

The tyre, sliding stanchions, steering yoke, ballast and helmet are separate
frames. The forks tilt about the axle and the helmet can countersteer.
"""
from studio import *
from parts import arch, ease, gate, canopy, compact, rolled, solid
from surfaces import loft
from mathutils.bvhtree import BVHTree

palette('#ed322d','#fff4dc','#ffc037','#6defff')
material('Carbon','#171b28',.31,.33)
material('Tyre','#15182a',.02,.54)
material('Tread','#252938',.09,.47)
material('Gunmetal','#38445c',.67,.235)
material('Beryllium','#e9b963',.78,.194)
material('Reflector','#ff4525',.35,.19,1.26)
material('Navy','#101c2e',.45,.176)

R=.565
root=joint('Zip')
axle=joint('Zip_Axle',root,(0,0,R))
wheel=joint('Zip_Tyre',axle)
rim=joint('Zip_Rim',wheel,r=(0,90,0))
steering=joint('Zip_Chassis',axle)
saddle=joint('Zip_Suspension',steering,(0,0,.849))
helmet=joint('Zip_Helmet',saddle,(0,-.096,.806))
rear=joint('Zip_Ballast',saddle,(0,.29,.133))
mass=joint('Zip_Weight',rear,(0,.499,0))
anchors(root,helmet,(0,-.819,.018),saddle,(0,0,.16),3.03)
sideways=(0,90,0)
front=(90,0,0)

# Rounded shoulders are included when solving the ground contact.
shoulder=[(.503,.278),(.531,.24),(.547,.19),(.558,.139),(.563,.078),(R,.023)]
rolled(rim,'Tyre','Round shoulder slick',[
    (.319,-.208),(.337,-.272),(.376,-.295),(.443,-.297),(.478,-.287),
    *((x,-y) for x,y in shoulder),*reversed(shoulder),
    (.478,.287),(.443,.297),(.376,.295),(.337,.272),(.319,.208)
],80)
for s in (-1,1):
    ring(rim,'accent',(0,0,s*.297),.423,.013,name='Painted sidewall')
    ring(rim,'Tread',(0,0,s*.295),.465,.011,name='Mould line')
    ring(rim,'Tread',(0,0,s*.111),.557,.006,name='Rain groove')
    for k in range(3):
        a=tau*k/3+pi/13
        for j in (-1,0,1):
            f=a+j*.068
            box(rim,'Tread',(.402*cos(f),.402*sin(f),s*.297),(.034,.012,.008),
                .003,(0,0,degrees(f)+15),'Sidewall wear index')
    for i in range(22):
        a=tau*(i+.5*(s==1))/22
        # Cast the chevron onto the rounded shoulder, flush to the rubber.
        points,faces=[],[]
        for j,(r,w) in enumerate(reversed(shoulder[:-1])):
            theta=a+w*.697
            for delta in (-.039,.039):
                points.append(((r+.0011)*cos(theta+delta),(r+.0011)*sin(theta+delta),s*w))
            if j:
                face=(2*j-2,2*j-1,2*j+1,2*j)
                faces.append(face if s==1 else tuple(reversed(face)))
        solid(rim,'Tread','Grip',points,faces)
cyl(rim,'Gunmetal',(0,0,0),.347,.565,b=.035,n=56,name='Magnesium rim')
for s in (-1,1):
    ring(rim,'steel',(0,0,s*.278),.336,.026,name='Polished lip')
    cyl(rim,'Carbon',(0,0,s*.288),.302,.014,b=.006,n=48,name='Brake disc')
    for i in range(7):
        a=tau*i/7
        box(rim,'Beryllium' if i==0 else 'Gunmetal',(.218*cos(a),.218*sin(a),s*.303),
            (.195,.08,.036),.016,(0,0,degrees(a)+18),'Rib')
        cyl(rim,'black',(.268*cos(a-.411),.268*sin(a-.411),s*.295),
            .023,.013,b=.004,n=16,name='Disc vent')
    ring(rim,'primary',(0,0,s*.312),.206,.013,name='Brake caliper')
cyl(steering,'steel',(0,0,0),.105,.891,sideways,.023,36,'Through axle')
for s in (-1,1):
    x=s*.397
    for dx,r,h,mat in [(0,.194,.128,'Carbon'),(.054,.158,.073,'primary'),
                       (.09,.117,.037,'steel'),(.113,.08,.038,'Gunmetal')]:
        cyl(steering,mat,(x+s*dx,0,0),r,h,sideways,.018,40,'Axle block')
    cyl(steering,'accent',(x+.14*s,0,0),.059,.025,sideways,.004,6,'Axle nut')
    box(steering,'primary',(x,0,.178),(.161,.242,.389),.074,name='Fork shoe')
    cyl(steering,'Gunmetal',(x,0,.339),.119,.184,b=.018,name='Dust cover')
    cyl(steering,'Beryllium',(x,0,.544),.084,.398,b=.011,name='Stanchion')
    ring(steering,'steel',(x,0,.429),.101,.012,name='Oil seal')
    cyl(saddle,'Carbon',(x,0,-.105),.121,.242,b=.02,name='Top tube')
    ring(saddle,'accent',(x,0,-.182),.118,.019,name='Travel stop')
    box(saddle,'Gunmetal',(x,.05,.045),(.268,.408,.318),.075,name='Clamp')

# Mass shifts behind the wheel on two rails; contrasting guide marks read
# as a moving mechanical indicator even on a small transparent window.
for s in (-1,1):
    cyl(rear,'steel',(s*.211,.313,0),.055,.65,front,.012,24,'Ballast rail')
    for i in range(3):
        ring(rear,'accent',(s*.211,.272+.105*i,0),.056,.012,front,'Rail mark')
box(mass,'Carbon',(0,.07,0),(.847,.319,.304),.112,name='Movable ballast')
box(mass,'primary',(0,.098,.068),(.916,.332,.205),.083,name='Spoiler')
box(mass,'Reflector',(0,.257,-.006),(.62,.044,.086),.02,name='Stop light')
for s in (-1,1):
    box(mass,'secondary',(s*.411,.05,.073),(.064,.481,.239),.031,(-7,0,0),
        'Spoiler end plate')
loft(saddle,'Carbon',[
    (-.129,.295,.253,0,0),(-.084,.422,.367,-.035,0),(.053,.574,.478,-.041,0),
    (.198,.576,.474,-.017,0),(.309,.387,.351,.006,0)
],.79,'Monocoque')
canopy(saddle,'primary',[
    (-.28,.428,.131,.089),(-.44,.442,.136,.081),
    (-.501,.417,.118,.066),(-.55,.311,.094,.06),(-.566,.213,.078,.058)
],.75,'Front fairing')
for i in (-1,0,1):
    box(saddle,'light' if not i else 'accent',(i*.083,-.571,.058),(.047,.04,.11),.019,
        (8,21,0),'Pit lights')
cyl(saddle,'steel',(0,-.056,.251),.319,.274,b=.026,name='Headset')
ring(saddle,'Carbon',(0,-.056,.286),.336,.026,name='Steering stop')
ring(saddle,'accent',(0,-.056,.228),.341,.022,name='Pilot light')

# Wraparound helmet. The racing stripe follows the crown's exact sections,
# so its silhouette stays clean at the leading and trailing ends.
shell=[
    (-.51,.432,.395,.028,0),(-.478,.586,.524,.024,0),
    (-.434,.73,.623,.016,0),(-.323,.869,.716,.046,0),
    (-.137,.912,.753,.063,0),(.113,.909,.76,.078,0),
    (.278,.851,.71,.091,0),(.433,.74,.613,.097,0),
    (.537,.589,.494,.087,0),(.615,.367,.329,.067,0),
    (.645,.187,.199,.047,0),(.65,.092,.104,.041,0)
]
helmet_shell=loft(helmet,'primary',shell,.814,'Racing helmet',64)
peak=canopy(helmet,'primary',[
    (-.209,.792,.124,.271),(-.476,.809,.112,.297),(-.617,.749,.086,.309),
    (-.713,.653,.06,.317),(-.746,.549,.037,.318)
],.585,'Peak',48)
surfaces=[BVHTree.FromPolygons([v.co for v in m.data.vertices],
         [p.vertices[:] for p in m.data.polygons]) for m in (helmet_shell,peak)]
for s in (-1,1):
    # Cast each pinstripe against both separate shell and peak surfaces.
    points,faces=[],[]
    for i in range(117):
        y=-.739+1.476*i/116
        for x in (s*.127-.056,s*.127,s*.127+.056):
            hits=[tree.ray_cast((x,y,1),(0,0,-1))[0] for tree in surfaces]
            z=max(hit.z for hit in hits if hit is not None)
            points.append((x,y,z+.005))
        if i:
            for j in range(2):
                m=(i-1)*3+j
                faces.append((m,m+1,m+4,m+3))
    stripe=solid(helmet,'secondary','Rally stripe',points,faces)
    foil=stripe.modifiers.new('Foil backing','SOLIDIFY')
    foil.thickness=.012
loft(helmet,'secondary',[
    (-.551,.415,.368,-.089,0),(-.527,.655,.576,-.086,0),
    (-.471,.767,.698,-.062,0),(-.411,.828,.751,-.038,0),
    (-.367,.84,.74,-.018,0),(-.351,.8,.676,-.018,0)
],.726,'Chin guard')
for i in (-1,0,1):
    box(helmet,'Gunmetal',(i*.087,-.772,-.443),(.056,.038,.084),.018,(25,0,0),
        'Under visor vent')
canopy(helmet,'Carbon',[
    (.063,.86,.31,-.007),(-.124,.908,.368,-.014),(-.343,.887,.407,-.036),
    (-.529,.828,.417,-.051),(-.637,.761,.391,-.065),
    (-.701,.696,.348,-.076),(-.718,.655,.297,-.08)
],.635,'Visor rubber',56)
canopy(helmet,'Navy',[
    (-.639,.763,.367,-.061),(-.692,.73,.351,-.064),
    (-.752,.661,.32,-.067),(-.792,.579,.275,-.069),
    (-.817,.458,.213,-.071),(-.829,.318,.161,-.072),
    (-.833,.103,.074,-.074)
],.61,'Shield',56)
eyes,brows,plates=[],[],[]
for s,letter in ((1,'R'),(-1,'L')):
    eye=joint('Zip_Lamp_'+letter,helmet,(s*.312,-.835,-.071),(0,0,s*6))
    eyes.append(eye)
    box(eye,'eye',(0,0,0),(.173,.049,.278),.023,(0,-s*7,0),'LED bar')
    ball(eye,'light',(-.027,-.022,.071),(.037,.014,.041),name='Catchlight')
    brow=joint('Zip_Brow_'+letter,helmet,(s*.314,-.815,.153),(0,-s*8,s*11))
    brows.append(brow)
    box(brow,'accent',(0,0,0),(.269,.045,.057),.021,name='Signal brow')
    for i in range(2):
        box(helmet,'Reflector',(s*(.502+.064*i),-.798+.024*i,-.211),(.037,.04,.078),
            .017,(0,22,s*24),'Pit mark')
    boss=joint('Zip_Ear_'+letter,helmet,(s*.85,-.097,-.019),(0,s*90,0))
    for z,r,h,mat in [(.019,.311,.137,'Carbon'),(.104,.264,.094,'secondary'),
                      (.163,.192,.069,'primary'),(.21,.139,.053,'Gunmetal')]:
        cyl(boss,mat,(0,0,z),r,h,b=.02,n=44,name='Hinge')
    ring(boss,'Beryllium',(0,0,.227),.136,.012,name='Bezel')
    for k in range(5):
        a=radians(34*k-68)
        box(boss,'Carbon',(.17*sin(a),.17*cos(a),.197),(.015,.023,.007),
            .003,(0,0,-degrees(a)),'Ratchet detent')
    plate=joint('Zip_Index_'+letter,boss,(0,0,.236))
    plates.append(plate)
    box(plate,'accent',(0,0,0),(.161,.045,.018),.009,name='Quarter-turn cam')
    box(plate,'eye',(0,-.053,0),(.061,.021,.019),.009,name='Status')
    # Twin carbon vanes, pitched back like the fins of a 1950s race car.
    fin=joint('Zip_Aerial_'+letter,helmet,(s*.748,.174,.251),(-36,s*17,0))
    loft(fin,'Carbon',[
        (-.098,.067,.091,.021,0),(.033,.085,.196,.044,0),
        (.228,.068,.16,.084,0),(.417,.049,.068,.121,0),(.461,.028,.038,.131,0)
    ],.745,'Aerial')
    loft(fin,'accent',[
        (.339,.058,.096,.103,0),(.417,.054,.075,.121,0),
        (.464,.036,.048,.13,0),(.475,.025,.028,.131,0)
    ],.74,'Aerial tip')
    for j in range(3):
        box(helmet,'Carbon',(s*(.799-j*.04),.443+j*.075,.004),(.065,.035,.207),
            .017,(18,0,s*29), 'Cooling slit')
box(helmet,'Carbon',(0,.818,.002),(.58,.056,.167),.028,name='Tail gasket')
box(helmet,'Reflector',(0,.847,.006),(.483,.04,.078),.019,name='Reflective visor')

# Each arm is a hinged flyweight, with a roller puck at its distal end.
arms,pucks=[],[]
for s,letter in ((1,'R'),(-1,'L')):
    arm=joint('Zip_Lever_'+letter,saddle,(s*.548,.007,.091),(0,s*34,0))
    arms.append(arm)
    ball(arm,'Gunmetal',(0,0,0),.184,name='Yoke')
    rod(arm,'Beryllium',(s*.027,0,0),(s*.51,0,0),.116,'Box beam')
    box(arm,'Carbon',(s*.287,.018,0),(.389,.178,.293),.077,name='Slider')
    box(arm,'secondary',(s*.276,-.064,0),(.243,.087,.218),.041,name='Reflector')
    puck=joint('Zip_Puck_'+letter,arm,(s*.532,0,0))
    pucks.append(puck)
    cyl(puck,'Carbon',(0,.004,0),.249,.247,front,.063,36,'Weight')
    cyl(puck,'primary',(0,-.044,0),.244,.192,front,.052,36,'Weight shell')
    cyl(puck,'Gunmetal',(0,-.132,0),.153,.083,front,.018,36,'Countershaft')
    ring(puck,'Beryllium',(0,-.171,0),.13,.012,front,'Roller seal')
    cyl(puck,'accent',(0,-.181,0),.096,.055,front,.021,28,'Puck')
    box(puck,'Carbon',(0,-.21,0),(.096,.016,.03),.008,name='Index')
compact(root)

# The wheel includes tread strips and rounded sidewalls. Bake support heights
# from their actual vertices so a contact remains exact even at full bank.
bpy.context.view_layer.update()
contact_patch=[]
for obj in rim.children:
    if obj.type=='MESH' and obj.data.materials[0].name in ('Tyre','Tread'):
        to_axle=rim.matrix_local@obj.matrix_local
        for vertex in obj.data.vertices:
            x,y,z=to_axle@vertex.co
            if y*y+z*z > .495**2:
                contact_patch.append((x,y,z))

SECONDARY=[o.name for o in arms]
EYES=[o.name for o in eyes]
LABELS={
    'idle':'停线微调','working':'巡检赛道','thinking':'侧头估弯','tool_running':'左右限位',
    'waiting':'举臂发问','approval_enter':'刹停敬候','approval_hold':'亮灯驻车',
    'approved':'放行手势','success':'冲过方格旗','failed':'急刹过冲','offline':'亮起双闪','sleep':'收架熄灯',
    'working_1':'八字绕桩','working_2':'倒车对线','working_3':'出弯加速',
    'thinking_1':'试探抓地','thinking_2':'瞄准远端','thinking_3':'核对左右镜',
    'tool_running_1':'棘轮进给','tool_running_2':'制动自检','tool_running_3':'双臂扭紧',
    'life_1':'清空避震行程','life_2':'整一整头盔','life_3':'靠边泊车','life_4':'点亮仪表',
    'life_5':'伸展配重杆','life_6':'偷偷练压弯','life_7':'车轮除尘','life_8':'打盹一滑',
    'touch_head':'顶回帽檐','touch_body':'压缩弹簧','touch_side':'让你搭把手','touch_repeat':'晕乎找正',
    'drag':'悬空蹬轮','land':'落地吃震','success_1':'小跳举杯','success_2':'赛道致礼',
    'failed_1':'反向配重救车','failed_2':'起跑熄火','wake':'滚轮点火','focus':'进入起跑位',
    'settle':'滑回检修位','secret_1':'压弯漂移','secret_2':'空中换向','secret_3':'单轮走钢索'
}
LENGTHS={'working_1':4.1,'working_2':3.1,'life_1':3.2,'life_3':4.6,
         'life_8':5.1,'touch_body':1.1,'touch_repeat':1.9,'secret_1':4.9,
         'secret_2':3.9,'secret_3':5.6}


def pose(state,t):
    a=tau*t
    u,v,q=sin(a),sin(2*a),sin(pi*t)**2
    def bell(c,w):return arch(t,c,w)
    def span(a,b,c,d):return gate(t,a,b,c,d)
    # travel length, swept arc, initial heading and deliberate lateral slip
    travel,arc,track,slide,skid,free=0,0,0,0,0,0
    # body dynamics: bank from the wheel centre, pitch above the axle.
    lean,pitch,heave,jump=0,0,.011*u,0
    # Headset + face
    nod,bank,look,eye_x,eye_z=0,0,0,0,0
    blink,width,height,brow,slope,index=0,1,1,0,0,0
    # Ballast has an independent rail, brake angle and side extension.
    counter,tail,rail=0,0,0
    lift,reach,stroke,swing,wrist=0,0,0,0,0
    armside=[[0,0,0,0],[0,0,0,0]]
    if state=='idle':
        glance=span(.074,.144,.312,.463)-.74*span(.547,.639,.708,.799)
        check=bell(.86,.121)
        travel=.051*u;lean=1.6*v;pitch=2.7*u
        nod=-3.3*glance+8*check;look=17*glance;eye_x=.043*glance
        eye_z=-.037*check;blink=bell(.392,.023)+bell(.791,.018)
        lift=3.2*v;swing=-4*u;counter=7.5*sin(2*a-.41)
        tail=5*check;index=38*check
    elif state=='working':
        travel=.198*u;arc=8*u;pitch=8+4.3*cos(a)
        lean=4*sin(a-.62);heave=-.038+.03*v
        nod=-4+3*v;look=-7*u;eye_x=.046*u;eye_z=-.036
        swing=13*v;reach=-9;stroke=.03
        counter=9*sin(a-.84);rail=.05;tail=5*v
    elif state=='thinking':
        weigh=span(.013,.312,.691,.968)
        lean=-7*weigh;pitch=4*weigh;bank=-13*weigh
        travel=-.133*weigh;look=16*weigh;eye_x=.044*weigh
        eye_z=.033*weigh;height=1-.27*weigh;blink=bell(.71,.051)
        armside[0]=[29*weigh,-36*weigh,.056*weigh,93*weigh]
        armside[1]=[-16*weigh,9*weigh,0,0]
        index=-68*weigh;counter=-21*weigh
    elif state=='tool_running':
        # The upper chassis stays steady against the two end stops.
        tick=sin(2*a)**3
        pitch=7;lean=3.6*tick;bank=-3.6*tick;heave=-.082+.021*cos(4*a)
        slope=8;height=.75;eye_z=-.043
        for i in (0,1):
            press=.5+.5*tick*(-1)**i
            armside[i]=[12*press,-36*press,.083*press,126*press]
        counter=11*tick;index=26*tick
    elif state=='waiting':
        lean=3.8;look=11;nod=-9;bank=7+2*u
        eye_z=.039;height=1.09;brow=.039;slope=-14
        armside[0]=[33+6*v,-24,.099,27*u]
        armside[1]=[19,-13,.067,-57]
        counter=14;heave=.025+.021*u;blink=bell(.51,.043)
    elif state in ('approval_enter','approval_hold'):
        enter=state=='approval_enter'
        brace=ease(t,.146,.812) if enter else 1
        compress=bell(.296,.26) if enter else 0
        breath=0 if enter else u
        travel=.11*brace+.139*compress
        pitch=9*compress-4*brace;heave=-.121*compress+.032*brace+.007*breath
        tail=9*compress;rail=.061*brace
        lift=-14*brace+11*compress;swing=1.3*breath
        reach=-15*brace;look=14*brace;nod=-6*brace+5*compress
        width=1+.156*brace;height=1+.083*brace
        eye_z=.031*brace;brow=.022*brace;slope=-8*brace
        blink=0 if enter else bell(.642,.046)
        index=90*brace
    elif state=='approved':
        wave=span(.042,.361,.571,.942);tap=bell(.49,.203)
        nod=18*tap-4*wave;blink=tap;heave=-.073*tap
        lean=-5*wave;pitch=5*tap
        armside[0]=[31*wave,-39*wave,.101*wave,167*wave]
        counter=-19*wave;look=9*wave
        travel=.174*bell(.706,.278)
    elif state=='success':
        ready=bell(.151,.15);go=bell(.454,.324);brake=bell(.776,.18)
        travel=-.207*ready+.423*bell(.612,.327)
        pitch=11*go-10*brake;lean=-8*go+6*brake
        heave=-.113*ready+.049*go-.074*brake
        lift=31*go;stroke=.114*go;reach=-18*go;wrist=180*ease(t,.234,.806)
        swing=-18*brake;nod=-16*go;eye_z=.041*go;blink=ready
        slope=-11*go;tail=11*go;counter=-24*go
    elif state=='failed':
        # Momentum carries the headset through after the tyre has locked.
        start=bell(.179,.171);brake=bell(.427,.207)
        catch=bell(.584,.189);settle=bell(.762,.213)
        travel=-.126*start+.507*span(.157,.43,.51,.91)
        free=-21*brake+11*catch;pitch=6*start+19*brake-10*catch+4*settle
        heave=-.126*brake+.047*catch-.048*settle
        nod=13*bell(.507,.192)-11*settle
        lift=-13*start+28*brake;reach=-41*brake+18*catch
        rail=.093*catch;tail=12*brake;eye_z=-.051*settle
        height=1-.53*settle;blink=brake;brow=.041*catch;slope=-21*catch
    elif state=='offline':
        search=sin(a)**3
        look=23*search;nod=9-4*cos(2*a);eye_x=.061*search
        height=.59;slope=-13;eye_z=-.023;heave=-.077+.018*v
        swing=9*v;index=77*sin(3*a);wrist=-index
        counter=23*search;tail=8*cos(2*a)
    elif state=='sleep':
        heave=-.109+.014*u;pitch=5;nod=12+2*u;bank=5
        height=.086;width=1.23;brow=-.082;slope=-8
        lift=-17+2*u;reach=-21;tail=-17;rail=-.041
    elif state=='working_1':
        # Zigzag on adjacent curves; the head chooses the exit in advance.
        drive=span(.02,.174,.798,.994)
        bend=sin(2*a)*drive
        travel=.379*bend;arc=31*bend;track=-13*drive
        lean=13*bend;bank=-9*bend;look=19*sin(2*a+.63)*drive
        pitch=7*drive;eye_x=.052*sin(2*a+.87)*drive
        counter=29*bend;swing=-18*bend;stroke=.063*drive;tail=11*drive
    elif state=='working_2':
        check=span(.035,.191,.686,.864);back=span(.251,.518,.691,.951)
        line=bell(.674,.106)
        travel=-.382*back+.097*line;arc=-17*back;lean=-4*back
        look=-31*check;bank=-8*check;eye_x=-.056*check;blink=bell(.748,.062)
        armside[1]=[26*check,34*check,.067*check,77*line]
        rail=-.069*check;counter=-24*check
        nod=9*line;heave=-.053*line
    elif state=='working_3':
        apex=bell(.293,.272);fast=bell(.611,.341)
        travel=-.204*apex+.486*fast;arc=38*apex
        lean=12*apex;pitch=7*apex+13*fast
        heave=-.094*apex-.039*fast;nod=-11*fast;bank=-9*apex
        slope=11*fast;counter=37*apex;reach=31*fast;tail=12*fast
        rail=.094*fast;armside[1]=[19*apex,0,.082*apex,0]
    elif state=='thinking_1':
        study=span(.042,.26,.747,.961)
        tap=bell(.311,.129)+.82*bell(.669,.127)
        pitch=6*study;heave=-.092*tap;nod=15*study;eye_z=-.059*study
        travel=.103*tap;free=-14*tap;lean=7*study
        lift=-19*study;swing=6*tap;counter=22*study
        wrist=101*tap;index=-71*tap;blink=bell(.804,.049)
    elif state=='thinking_2':
        sight=span(.039,.355,.793,.96)
        scan=sight*(1-2*ease(t,.441,.687))
        heave=.07*sight;pitch=-6*sight;look=19*scan
        eye_x=.045*scan;eye_z=.048*sight;height=1-.47*sight
        slope=9*sight;index=148*scan
        armside[0]=[27*sight,-42*sight,.093*sight,73*scan]
        armside[1]=[-15*sight,0,0,0];rail=.077*sight;counter=11*scan
    elif state=='thinking_3':
        left=span(.032,.236,.317,.49);right=span(.412,.633,.786,.989)
        alt=right-left
        lean=-5*alt;look=23*alt;eye_x=.053*alt;nod=7*(left+right)
        bank=6*alt;blink=bell(.446,.061)
        armside[0]=[21*right,-23*right,.077*right,139*right]
        armside[1]=[26*left,-28*left,.029*left,-124*left]
        counter=-26*alt;index=64*alt
    elif state=='tool_running_1':
        ratchet=span(.029,.12,.798,.985)
        pitch=8*ratchet;reach=-21*ratchet;stroke=.051*ratchet
        height=1-.311*ratchet;eye_z=-.038*ratchet
        for i in range(3):
            k=.154+i*.219
            click=bell(k,.092)
            turn=ease(t,k-.056,k+.072)
            travel+=.077*turn*ratchet
            wrist+=120*turn;index+=60*turn
            heave-=.062*click;armside[0][0]+=18*click
            armside[0][1]-=17*click;nod+=5*click
    elif state=='tool_running_2':
        roll=span(.022,.376,.491,.887)
        stop=bell(.377,.14)+.71*bell(.871,.113)
        travel=.295*roll-.061*stop;free=29*stop
        heave=-.109*stop;pitch=-9*stop+4*roll
        rail=.095*stop;tail=11*stop;reach=-23*stop
        brow=.044*stop;lift=15*roll;blink=.61*stop
    elif state=='tool_running_3':
        lock=span(.013,.186,.788,.965)
        screw=ease(t,.218,.793)
        lift=16*lock;reach=-42*lock;wrist=540*screw
        stroke=.051*lock*(1-cos(3*a));index=-180*screw
        pitch=9*lock;heave=-.069*lock;eye_z=-.055*lock
        height=1-.257*lock;slope=11*lock;counter=11*lock*sin(3*a)
    elif state=='life_1':
        load=span(.033,.357,.487,.662)
        unload=bell(.661,.193);shock=bell(.814,.107)
        heave=-.126*load+.077*unload-.056*shock
        pitch=-3*load+5*unload;nod=11*load-9*unload+6*shock
        lift=-16*load+27*unload;tail=-13*load+11*unload
        blink=load;eye_z=.037*unload
    elif state=='life_2':
        adjust=span(.04,.267,.73,.932)
        click=bell(.322,.113)+bell(.614,.139)
        look=13*sin(a)*adjust;bank=11*adjust*cos(2*a)
        nod=12*click;blink=click;index=90*adjust-46*click
        wrist=-index;lift=21*adjust;reach=-9*adjust
        stroke=.062*adjust;counter=14*adjust*sin(a)
    elif state=='life_3':
        park=span(.128,.413,.708,.963)
        turn=span(.046,.328,.802,.98)
        arc=48*turn;travel=-.37*park;lean=6*turn
        heave=-.073*park;pitch=-6*park
        look=-29*turn;eye_x=-.051*turn;blink=bell(.565,.139)
        counter=37*turn;rail=-.078*park
        armside[1]=[-17*park,-23*park,.088*park,72*turn]
    elif state=='life_4':
        scan=span(.055,.262,.722,.974)
        nod=13*scan;eye_z=-.072*scan;eye_x=.052*scan*sin(2*a)
        for i in (0,1):
            turn=bell(.328+.283*i,.222)
            armside[i]=[19*turn,-31*turn,.091*turn,260*turn]
            index+=170*turn*(-1)**i
        width=1+.19*scan;blink=bell(.832,.068);brow=.046*scan
    elif state=='life_5':
        spread=span(.023,.336,.653,.912)
        test=sin(a)*spread
        lift=29*spread;stroke=.117*spread;swing=9*test
        counter=44*test;lean=4*test;bank=-7*test
        width=1+.115*spread;blink=span(.244,.386,.538,.731)
        pitch=-8*spread;nod=-5*spread;rail=.09*spread
    elif state=='life_6':
        practice=span(.019,.352,.631,.959)
        harder=bell(.561,.184);resolve=bell(.774,.174)
        lean=12*practice+5*harder-5*resolve
        bank=-9*practice;look=11*practice
        eye_x=.057*practice;eye_z=-.032*harder
        swing=-14*practice;counter=31*practice+16*harder
        armside[1]=[19*harder,11*practice,.102*practice,-76*practice]
        heave=-.069*harder;blink=bell(.704,.055)
    elif state=='life_7':
        coil=bell(.219,.214);launch=bell(.451,.179)
        land=bell(.643,.147);check=bell(.806,.182)
        jump=.201*launch;heave=-.119*coil+.06*launch-.124*land
        free=360*ease(t,.284,.616)
        pitch=7*coil-11*launch+6*land;nod=13*check
        lift=23*launch-16*land;reach=21*launch;blink=land
        eye_z=-.053*check;tail=-12*launch;stroke=.084*launch
    elif state=='life_8':
        nap=span(.039,.344,.547,.68)
        drift=bell(.637,.23);catch=bell(.743,.132)
        heave=-.079*nap+.064*catch
        nod=16*nap-14*catch;bank=-9*nap;pitch=11*drift-9*catch
        travel=.311*drift-.092*bell(.857,.122)
        blink=nap;height=1+.241*catch;look=18*catch;brow=.047*catch
        lift=-14*nap+28*catch;reach=-32*catch;tail=11*catch
    elif state=='touch_head':
        tap=bell(.204,.195);kick=bell(.52,.274)
        nod=16*tap-17*kick;heave=-.076*tap+.037*kick
        pitch=-6*kick;bank=8*kick;brow=.047*kick
        blink=tap;eye_z=.059*kick;index=89*kick
        armside[0]=[21*kick,-29*kick,.077*kick,76*kick]
    elif state=='touch_body':
        press=bell(.29,.263);recoil=bell(.596,.31)
        heave=-.127*press+.079*recoil;pitch=7*press
        nod=9*press-7*recoil;blink=press;eye_z=-.042*recoil
        lift=29*press-12*recoil;stroke=.083*press;tail=11*press
        wrist=98*recoil;travel=-.116*recoil
    elif state=='touch_side':
        shy=bell(.173,.164);offer=span(.197,.43,.618,.96)
        lean=-7*shy+6*offer;bank=9*offer;look=17*offer
        eye_x=.046*offer;height=1-.52*offer;slope=-15*offer
        armside[0]=[-14*shy+31*offer,-39*offer,.115*offer,91*offer]
        armside[1]=[-11*offer,21*offer,0,0]
        counter=23*offer;rail=.082*offer
    elif state=='touch_repeat':
        wobble=sin(3*a)*q
        lean=9*wobble;bank=-17*wobble;look=15*cos(3*a)*q
        eye_x=.056*cos(3*a)*q;eye_z=-.051*wobble;width=1-.36*q
        swing=19*wobble;counter=33*wobble;index=360*ease(t,.11,.869)
        heave=-.07*bell(.831,.147);blink=bell(.82,.066)
    elif state=='drag':
        tug=ease(t,.014,.223);sway=sin(1.66*a)*q
        heave=.068*tug;pitch=12*tug;lean=11*sway
        free=-540*ease(t,.049,.95);jump=.159*tug
        swing=-12*sway;lift=-17*tug;bank=-8*sway;nod=9*tug
        eye_z=-.05*tug;width=1+.203*tug;brow=.044*tug
        counter=21*sway;rail=.079*tug;tail=-19*tug
    elif state=='land':
        impact=bell(.316,.185);bounce=bell(.53,.168);damp=bell(.7,.129)
        jump=.223*(1-ease(t,.016,.284))+.066*bounce
        heave=-.128*impact+.059*bounce-.054*damp
        pitch=11*impact-6*bounce+5*damp;blink=impact
        lift=29*impact-13*bounce;reach=-21*damp;tail=12*impact
        nod=12*bell(.363,.181)-7*damp
        travel=.173*bell(.527,.344)
    elif state=='success_1':
        coil=bell(.13,.129);leap=bell(.374,.206)
        punch=span(.207,.39,.691,.955);impact=bell(.584,.131)
        jump=.267*leap;heave=-.109*coil+.041*leap-.119*impact
        lean=-9*punch;bank=6*punch;pitch=-7*punch
        armside[0]=[37*punch,-22*punch,.114*punch,178*punch]
        armside[1]=[-16*punch,17*punch,.036*punch,-99*punch]
        counter=-27*punch;look=14*punch;nod=-9*leap;blink=impact
        height=1+.143*punch;slope=-14*punch
    elif state=='success_2':
        salute=span(.083,.354,.576,.868);bow=bell(.586,.253)
        pitch=11*bow;nod=13*bow;heave=-.066*bow;blink=bow
        reach=-26*salute;lift=21*salute;stroke=.066*salute
        wrist=181*salute;index=132*salute
        travel=-.173*salute;arc=16*salute;rail=.086*bow
    elif state=='failed_1':
        tip=bell(.37,.339);reverse=bell(.617,.223);recover=bell(.791,.169)
        catch=span(.25,.449,.537,.798)
        lean=19*tip-9*reverse+4*recover;bank=-12*catch;pitch=5*tip
        travel=.197*tip-.146*reverse;heave=-.092*catch+.032*recover
        armside[0]=[-18*tip+13*reverse,13*tip,0,0]
        armside[1]=[32*catch,-11*catch,.116*catch,142*catch]
        counter=52*catch-17*reverse;rail=.097*catch
        blink=bell(.57,.081);eye_x=-.056*catch;brow=.049*tip
    elif state=='failed_2':
        crank=bell(.169,.144)+.73*bell(.389,.128);stall=span(.411,.603,.808,.989)
        travel=.087*crank-.203*stall;pitch=10*crank+7*stall
        heave=-.075*crank-.112*stall;nod=-8*crank+14*stall
        height=1-.79*stall;slope=-21*stall;brow=-.044*stall
        lift=17*crank-14*stall;tail=11*crank-12*stall
        index=39*crank;wrist=-104*stall
    elif state=='wake':
        nap=1-ease(t,.096,.631);pop=bell(.617,.264)
        heave=-.109*nap+.073*pop;pitch=5*nap-7*pop
        nod=12*nap-11*pop;bank=5*nap
        height=1-.914*nap+.18*pop;width=1+.23*nap
        brow=-.082*nap+.04*pop;slope=-8*nap;blink=bell(.803,.077)
        lift=-17*nap+22*pop;reach=-21*nap;tail=-17*nap;rail=-.041*nap
        travel=.159*pop;index=137*pop
    elif state=='focus':
        set_=ease(t,.257,.81);rock=bell(.287,.271)
        heave=-.088*set_;travel=-.158*rock
        pitch=12*set_;nod=-8*set_;eye_z=-.033*set_
        slope=9*set_;height=1-.214*set_;blink=bell(.261,.067)
        reach=29*set_;lift=-19*set_;rail=.097*set_;tail=11*set_
    elif state=='settle':
        back=bell(.441,.421);park=bell(.717,.272)
        travel=-.31*back;pitch=-7*back+6*park;arc=-11*back
        heave=-.056*park;look=14*back;nod=8*park;blink=park
        lift=21*back-17*park;stroke=.072*back;tail=-11*park
    elif state=='secret_1':
        # Slide the rear mass out first; the driven wheel locks at the apex
        # and then unwinds against the direction of the corner.
        ready=bell(.127,.123);turn=span(.159,.393,.491,.724)
        slide_out=bell(.519,.264);right=bell(.714,.191)
        travel=-.371*ready+.438*turn-.218*right
        arc=35*turn;skid=-58*slide_out;slide=.312*slide_out-.136*right
        free=-67*slide_out+29*right
        lean=16*turn-10*right;pitch=9*turn-7*right;heave=-.111*turn
        counter=49*turn-29*right;rail=.084*turn;tail=11*slide_out
        armside[0]=[-13*turn,19*turn,0,-62*turn]
        armside[1]=[31*turn,-14*turn,.113*turn,138*turn]
        bank=-11*turn;nod=-6*turn;look=24*slide_out-11*right
        slope=9*turn;eye_x=.056*turn;blink=bell(.713,.052)
    elif state=='secret_2':
        load=bell(.19,.186);land=bell(.72,.162)
        airtime=bell(.456,.278)
        heave=-.127*load+.059*airtime-.126*land
        jump=.322*airtime;skid=360*ease(t,.225,.684)
        free=360*ease(t,.225,.684)
        lean=8*airtime;bank=-11*airtime;pitch=8*load-9*airtime+13*land
        blink=land;eye_z=.054*airtime;look=24*load-17*land
        lift=23*airtime;reach=27*airtime;swing=11*airtime
        counter=-27*airtime;stroke=.048*airtime;rail=-.064*airtime
    elif state=='secret_3':
        balance=span(.036,.229,.809,.996)
        wobble=sin(2.3*a)*balance;save=bell(.686,.151)
        lean=8*wobble+7*save;bank=-7*wobble
        travel=.248*sin(a+.613)*balance
        lift=27*balance;stroke=.113*balance
        swing=-12*wobble-7*save;reach=19*balance*cos(2*a)
        counter=33*wobble+16*save;rail=.079*balance
        look=11*sin(a)*balance;nod=12*balance;eye_z=-.059*balance
        blink=bell(.721,.047);brow=.041*save;slope=-16*save
    else:
        raise KeyError(state)

    theta=radians(arc)/2
    chord=travel*sin(theta)/theta if abs(theta)>1e-7 else travel
    x=chord*sin(radians(track)+theta)+slide
    y=-chord*cos(radians(track)+theta)
    phi=radians(lean)
    spin=travel/R+radians(free)
    nx,ny,nz=sin(phi),-cos(phi)*sin(spin),-cos(phi)*cos(spin)
    contact=max(x*nx+y*ny+z*nz for x,y,z in contact_patch)
    setpose(axle,(x,y,contact-R+jump),(0,lean,track+arc+skid))
    setpose(wheel,r=(degrees(spin),0,0))
    setpose(steering,r=(pitch,0,0))
    setpose(saddle,(0,0,heave))
    setpose(rear,r=(tail,0,counter))
    setpose(mass,(0,rail,0))
    setpose(helmet,(0,0,.0021*(abs(nod)+abs(bank))),(nod,bank,look))
    for i,s in enumerate((1,-1)):
        rise,extend,extra,turn=armside[i]
        setpose(arms[i],r=(0,-s*(rise+lift+s*swing),s*(extend+reach)))
        setpose(pucks[i],(s*(stroke+extra),0,0),r=(0,s*(turn+wrist),0))
        setpose(plates[i],r=(0,0,index*s))
        setpose(eyes[i],(eye_x,0,eye_z),s=(width,1,max(.071,height*(1-.93*blink))))
        setpose(brows[i],(0,0,brow),r=(0,-s*slope,0))
