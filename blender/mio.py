"""Mio / 鲸落. A small suspended submarine with a segmented hydrofoil tail.

The pressure hull, pectoral bearings and both trailing edges are independent
parts. The bodies of the tail segments overlap only at their spherical seals.
"""
from studio import *
from parts import arch, ease, gate, canopy, compact, rolled
from surfaces import loft

palette('#3895db','#fff8e8','#ffad52','#67f7fc')
material('Bathyal','#0d2948',.46,.25)
material('Cloud','#bbeafe',.25,.28)
material('Ocean','#146298',.38,.215)
material('Mouth','#0a1a34',.27,.27)
material('Champagne','#e4c78e',.74,.245)
material('Pearl','#69e7ea',.32,.164,.19)
material('Fleck','#ff956e',.23,.34,.4)

root = joint('Mio')
dive = joint('Mio_Dive',root,(0,-.435,1.412))
hull = joint('Mio_Hull',dive)
jaw = joint('Mio_Gulp',hull,(0,.345,-.302))
anchors(root,hull,(0,-1.124,-.014),dive,(0,.137,-.04),3.017)
front = (90,0,0)

# Porcelain hull with broad, uninterrupted reflections across the forehead.
forehead=loft(hull,'primary',[
    (-.317,.933,1.002,-.049,0),(-.302,1.004,1.093,-.059,0),
    (-.263,1.032,1.123,-.062,0),(-.182,1.059,1.154,-.05,0),
    (-.071,1.072,1.187,-.018,0),(.09,1.074,1.187,.006,0),
    (.243,1.048,1.165,.019,0),(.403,.985,1.094,.022,0),
    (.542,.896,.998,.016,0),(.668,.768,.861,.009,0),
    (.757,.635,.719,.006,0),(.828,.491,.554,.004,0),
    (.882,.321,.365,.001,0),(.91,.184,.211,0,0),(.914,.066,.075,0,0)
],.947,'Enamel carapace',72)
gasket=loft(hull,'Mouth',[
    (-.512,.881,.954,-.061,0),(-.428,.958,1.027,-.071,0),
    (-.305,.991,1.078,-.07,0),(-.271,.981,1.082,-.061,0)
],.936,'Smile gasket',64)
chin=loft(jaw,'secondary',[
    (-.551,.108,.12,-.37,0),(-.547,.257,.263,-.373,0),
    (-.514,.422,.439,-.378,0),(-.454,.605,.651,-.388,0),
    (-.36,.761,.819,-.393,0),(-.245,.89,.95,-.397,0),
    (-.149,.97,1.059,-.417,0),(-.087,.997,1.096,-.421,0),
    (-.056,.99,1.091,-.415,0),(-.041,.961,1.057,-.411,0)
],.94,'Floating chin',72)
for piece in (forehead,gasket,chin):
    # Continuous upturn across the three separately machined surfaces.
    for v in piece.data.vertices:
        x,y,z=v.co+piece.parent.location
        v.co.z+=max(0,1-abs(z+.326)/.28)*(.093*x*x-.046)*max(0,min(1,-y))
for i in range(-2,3):
    x=i*.143
    wire(jaw,'Champagne',[(x,-1.481+.086*i*i/4,-.153),
        (x*.98,-1.36+.064*i*i/4,-.267),(x*.83,-1.179+.05*i*i/4,-.375),
        (x*.69,-.992+.034*i*i/4,-.451)],.009,'Baleen rib')

# An expanding valve ring opens before each burst of air.
vent=joint('Mio_Vent',hull,(0,0,.902))
rolled(hull,'Bathyal','Whistle seat',[
    (.096,.874),(.24,.839),(.234,.886),(.218,.915),(.162,.93),(.1,.915)])
ring(hull,'Champagne',(0,0,.912),.189,.022,name='Crown seal')
cyl(vent,'Ocean',(0,0,.004),.155,.087,b=.014,n=40,name='Whistle piston')
ring(vent,'eye',(0,0,.046),.126,.011,name='Charging halo')
cyl(vent,'Mouth',(0,0,.046),.102,.009,b=.004,n=40,name='Breathing hole')

eyes, brows, arms = [], [], []
for side,letter in ((1,'R'),(-1,'L')):
    # Bevels sink slightly into the leading edge; the lens projects from it.
    port=joint('Mio_Window_'+letter,hull,(side*.647,-.959,.009),(3,0,side*34))
    for y,r,h,mat in [(.051,.311,.166,'Ocean'),(.003,.289,.102,'Champagne'),
                      (-.026,.269,.08,'Bathyal')]:
        cyl(port,mat,(0,y,0),r,h,front,.03,48,'Sight bezel')
    ball(port,'glass',(0,-.033,0),(.256,.089,.256),name='Sight glass')
    eye=joint('Mio_Pupil_'+letter,port,(0,-.121,0))
    eyes.append(eye)
    ball(eye,'eye',(0,0,0),(.125,.014,.167),name='Light well')
    ball(eye,'light',(-.039,-.014,.055),(.051,.007,.062),name='Gleam')
    brow=joint('Mio_Brow_'+letter,port,(0,.034,.332))
    brows.append(brow)
    wire(brow,'secondary',[(-.103,.001,-.017),(0,-.004,.01),(.103,.001,-.017)],
         .022,'Ceramic eyebrow')
    for i in range(3):
        angle=side*radians(51+i*5.8)
        ball(hull,'Fleck' if i!=2 else 'accent',
             (1.058*sin(angle),-1.16*cos(angle)-.044,-.192+i*.038),
             (.044,.022,.041-i*.004),r=(0,0,degrees(angle)),name='Cheek')
    for y,z,x,r in [(.316,.363,.973,.058),(.2,.407,.976,.035),
                    (.36,.245,1.008,.029),(.452,.307,.955,.036)]:
        ball(hull,'Cloud',(side*x,y,z),(.025,r,r),r=(0,-side*21,side*16),name='Spindrift inlay')

    # Trunnion + separate radial bearing, for pitch, sweep and feathering.
    pivot=joint('Mio_Chine_'+letter,hull,(side*.959,.241,-.184),(0,side*90,0))
    for z,r,h,mat in [(0,.277,.216,'Bathyal'),(.114,.244,.057,'Champagne'),
                      (.153,.204,.04,'Ocean')]:
        cyl(pivot,mat,(0,0,z),r,h,b=.02,n=44,name='Fin bearing')
    arm=joint('Mio_Paddle_'+letter,hull,(side*1.107,.243,-.182),(0,side*27,0))
    arms.append(arm)
    ball(arm,'Bathyal',(0,0,0),(.166,.168,.144),name='Spherical joint')
    blade=joint('Mio_PaddleSurface_'+letter,arm,(0,0,0),(0,90*side,0))
    loft(blade,'secondary',[
        (.001,.117,.104,0,0),(.09,.128,.247,.088,0),(.205,.128,.33,.191,0),
        (.361,.119,.321,.332,0),(.512,.092,.241,.493,0),
        (.626,.067,.15,.614,0),(.681,.036,.084,.668,0),(.696,.018,.038,.712,0)
    ],.88,'Paddle porcelain',36)
    loft(blade,'primary',[
        (.054,.081,.118,.014,-side*.069),(.134,.085,.24,.064,-side*.069),
        (.24,.081,.292,.177,-side*.068),(.41,.079,.253,.329,-side*.061),
        (.547,.066,.179,.492,-side*.046),(.622,.046,.107,.598,-side*.033),
        (.671,.026,.054,.661,-side*.018)
    ],.84,'Paddle enamel',36)
    wire(blade,'accent',[(-side*.101,-.106,.111),(-side*.105,-.071,.236),
        (-side*.087,.056,.383),(-side*.055,.254,.513)],.02,'Paddle trim')
    wire(blade,'Cloud',[(-side*.027,.504,.209),(-side*.028,.641,.373),
        (-side*.024,.726,.51),(-side*.013,.752,.652)],.015,'Pearl edge')

# Three coupled vertebrae drive the fork; taper keeps the tail visually light.
spine=[]
parent=hull
for i,(offset,pitch,r,reach) in enumerate(((.945,13,.473,.447),
                                            (.447,20,.357,.396),
                                            (.396,17,.264,.353))):
    seg=joint('Mio_Spine_'+str(i+1),parent,(0,offset,.032 if not i else 0),
              (pitch,0,-8 if not i else 0))
    spine.append(seg)
    ball(seg,'Bathyal',(0,0,0),(r,r*.73,r*.922),name='Accordion diaphragm')
    canopy(seg,'primary',[
        (reach,r*.684,r*.583),(reach-.031,r*.723,r*.636),
        (reach*.71,r*.796,r*.719),(reach*.4,r*.974,r*.848),
        (.078,r*1.018,r*.923),(.04,r*.992,r*.892)
    ],1,'Articulated vertebra',40)
    ring(seg,'Champagne' if i!=1 else 'accent',(0,.04,0),r*.948,.027,front,
         'Spine retaining ring').scale.y=.916
    ring(seg,'Cloud',(0,reach-.025,0),r*.7,.019,front,'Caudal marking').scale.y=.894
    parent=seg
fork=joint('Mio_Fork',parent,(0,.357,0),(1,0,0))
ball(fork,'Ocean',(0,.043,.007),(.201,.228,.173),name='Tail boss')
flukes=[]
for side,letter in ((1,'R'),(-1,'L')):
    fluke=joint('Mio_Fluke_'+letter,fork,(side*.073,.063,0),(0,-side*7,0))
    flukes.append(fluke)
    foil=joint('Mio_TailSurface_'+letter,fluke,r=(0,side*90,0))
    loft(foil,'secondary',[
        (0,.114,.164,.032,0),(.111,.14,.254,.09,0),
        (.231,.151,.283,.123,0),(.383,.137,.28,.171,0),
        (.539,.118,.232,.252,0),(.67,.091,.17,.344,0),
        (.778,.065,.117,.442,0),(.848,.041,.071,.527,0),
        (.876,.021,.032,.579,0),(.883,.011,.009,.611,0)
    ],.92,'Hydrofoil',36)
    loft(foil,'primary',[
        (.01,.09,.136,.018,-side*.066),(.106,.117,.231,.058,-side*.058),
        (.224,.12,.266,.084,-side*.064),(.372,.108,.249,.139,-side*.063),
        (.536,.095,.211,.219,-side*.059),(.69,.072,.148,.34,-side*.049),
        (.801,.048,.098,.455,-side*.029),(.866,.023,.045,.555,-side*.015)
    ],.94,'Tail enamel',36)
    wire(foil,'accent',[(-side*.088,-.16,.196),(-side*.097,-.092,.397),
         (-side*.089,.028,.545),(-side*.068,.199,.684)],.025,'Tail braid')

# An iridescent core rather than alpha blending: the companion uses a
# transparent surface itself, and must remain legible on white backgrounds.
bubbles=[]
for n in range(5):
    orb=joint('Mio_Bubble_'+str(n+1),hull,(0,0,.954))
    bubbles.append(orb)
    ball(orb,'Pearl',(0,0,0),.114,name='Air bead')
    ring(orb,'eye',(0,0,0),.112,.011,front,'Diffraction')
    ring(orb,'Ocean',(0,.009,0),.117,.009,front,'Lower meniscus')
    ball(orb,'light',(.006,-.093,.052),.034,name='Sun fleck')
    orb.scale=(.001,)*3
compact(root)

SECONDARY=[o.name for o in (*arms,*flukes)]
EYES=[o.name for o in eyes]
LABELS={
    'idle':'乘着长涌','working':'领航打水','thinking':'侧耳听潮','tool_running':'脊波泵送',
    'waiting':'摊鳍询问','approval_enter':'收尾出水','approval_hold':'浮停相望',
    'approved':'合鳍应承','success':'跃起吐光泡','failed':'呛了口水','offline':'低频寻声','sleep':'抱鳍入梦',
    'working_1':'巡过暗礁','working_2':'顺流校深','working_3':'轮桨排浪',
    'thinking_1':'循光找路','thinking_2':'在水面写问号','thinking_3':'分辨两股潮',
    'tool_running_1':'深潜取样','tool_running_2':'背阀排压','tool_running_3':'尾叉夹持',
    'life_1':'冲洗观测窗','life_2':'伸一伸尾椎','life_3':'发个长呵欠','life_4':'追小气珠',
    'life_5':'停靠海床','life_6':'拐个懒弯','life_7':'拍散小浪花','life_8':'试试浮力',
    'touch_head':'顶掌心','touch_body':'蹭一蹭肚皮','touch_side':'缩鳍偷看','touch_repeat':'挠到打嗝',
    'drag':'挂在水面','land':'沉底回弹','success_1':'双鳍献花','success_2':'鲸尾致意',
    'failed_1':'尾阀故障','failed_2':'逆流打滑','wake':'翻鳍睁眼','focus':'锁深下潜',
    'settle':'排水卸载','secret_1':'空游翻身','secret_2':'气泡生日环','secret_3':'逐浪跃迁'
}
LENGTHS={'life_2':4.7,'life_3':5.3,'life_4':4.6,'life_5':5.8,'life_8':4.5,
         'touch_side':1.9,'secret_1':5.8,'secret_2':6.2,'secret_3':5.2}


def pose(state,t):
    a=tau*t
    u,v,q=sin(a),sin(2*a),sin(pi*t)**2
    def bell(c,w):return arch(t,c,w)
    def span(a,b,c,d):return gate(t,a,b,c,d)
    x,y,z,pitch,roll,yaw=0,0,.026*u,0,0,0
    gx,gz,brow,width,height,blink=0,0,0,1,1,0
    jaw_open,air=0,0
    # lift / differential / sweep / feather / single fin
    paddle,lean,sweep,feather=0,0,0,0
    fin=[[0,0,0],[0,0,0]]
    bends=[0,0,0]
    lateral=[0,0,0]
    rudder,torque,cup,fork_open,split=0,0,0,0,0
    orbs={}
    def swim(force,phase,lag=.81):
        for i,k in enumerate((.76,1,1.08)):
            bends[i]+=force*k*sin(phase-(i+1)*lag)
    def kink(k1,k2,k3):
        bends[0]+=k1
        bends[1]+=k2
        bends[2]+=k3
    def low():
        return bell(.31,.142)+.66*bell(.62,.117)
    def bead(i,start,duration,drift,reach,size=1,wave=.04):
        s=(t-start)/duration
        if 0<s<1:
            h=ease(s,0,.187)*(1-ease(s,.79,1))
            orbs[i]=(drift*s+wave*sin(tau*s),-.106*s,.047+reach*s,size*h)
    if state=='idle':
        stretch=span(.108,.29,.444,.6)
        look=span(.547,.624,.76,.884)
        z=.098*u;pitch=3.1*sin(a+.37);roll=3.7*stretch
        paddle=7*sin(a-.9);lean=-8*stretch;feather=-8*u
        swim(7,a);rudder=9*sin(a-3.54);cup=9*cos(a)
        gx=.049*look;gz=.026*look;brow=.025*look
        blink=bell(.361,.041)+bell(.88,.026)
        jaw_open=.73*stretch;air=.39*bell(.584,.261)
    elif state=='working':
        z=.071*v;pitch=5.8*sin(2*a+.42)
        paddle=20*sin(2*a-.96);feather=-29*cos(2*a-.96)
        sweep=-11*(1-cos(2*a));lean=7*u
        swim(11,2*a,.994);rudder=19*sin(2*a-3.6)
        lateral[1]=7*u;gx=.035*u;gz=-.035;height=.85
    elif state=='thinking':
        listen=span(.035,.31,.769,.968)
        pitch=6*listen;roll=-13*listen;yaw=14*listen
        z=.052*u;gx=.073*listen;gz=.046*listen
        brow=.034*listen;height=1-.39*listen;blink=bell(.824,.06)
        fin[0]=[33*listen,-53*listen,32*listen]
        fin[1]=[-17*listen,9*listen,0]
        lateral[1]=-18*listen;torque=-11*listen;kink(4*listen,8*listen,17*listen)
    elif state=='tool_running':
        # A peristaltic stroke: the spine loads, then the fork snaps down.
        pitch=8+2.6*v;z=-.043*cos(a)
        height=.69;gz=-.044;paddle=-14+6*u;sweep=16;feather=-13*v
        for i in range(3):
            s=(t-.113*i)%1
            bends[i]=14*gate(s,.014,.3,.361,.512)-13*arch(s,.575,.164)
        rudder=21*sin(a-.978);cup=19*cos(a-.74);air=.73*q
    elif state=='waiting':
        z=.056*u;pitch=-7+1.8*v;roll=-5;yaw=7
        width=1.09;height=1.06;gz=.046;brow=.034
        paddle=28+6*u;sweep=-27;feather=32;lean=6*v
        kink(-11,-9,-5);torque=7*u;fork_open=-17
        blink=bell(.66,.043)
    elif state in ('approval_enter','approval_hold'):
        enter=state=='approval_enter'
        rise=ease(t,.107,.82) if enter else 1
        duck=bell(.21,.19) if enter else 0
        breath=0 if enter else u
        z=.19*rise-.077*duck+.018*breath
        pitch=-12*rise+7*duck;yaw=17*rise
        gx=.034*rise;gz=.057*rise;width=1+.101*rise
        brow=.035*rise;blink=.62*duck if enter else bell(.712,.06)
        paddle=-21*rise+11*duck+1.9*breath;sweep=13*rise
        kink(7*rise,13*rise,(11*rise+2.5*breath));cup=16*rise
    elif state=='approved':
        nod=bell(.415,.236);exhale=bell(.738,.226)
        pitch=16*nod-6*exhale;z=-.086*nod+.073*exhale
        blink=nod;sweep=-39*nod;feather=38*nod;paddle=-21*nod+14*exhale
        kink(-12*nod,-9*bell(.504,.273),22*exhale);cup=24*exhale
        bend=bell(.236,.183);brow=.051*bend
    elif state=='success':
        dip=bell(.126,.115);leap=bell(.508,.399)
        z=-.186*dip+.41*leap-.071*bell(.884,.116)
        pitch=12*dip-22*bell(.361,.215)+9*bell(.749,.192)
        paddle=-22*dip+46*leap;feather=-26*leap
        swim(14,a+.9);cup=27*leap;rudder=25*sin(a-2.7)*q
        air=span(.223,.337,.602,.74);jaw_open=4.2*leap
        blink=dip;height=1+.245*leap
        for i in range(4):
            bead(i,.302+i*.088,.417,(-1)**i*(.43+.06*i),.845-.066*i,
                 (1.09,.77,.94,.54)[i])
    elif state=='failed':
        choke=low();lose=span(.234,.47,.74,.995)
        pitch=15*choke;roll=9*lose;yaw=-9*choke
        z=-.173*lose+.08*choke;blink=choke;height=1-.51*lose
        jaw_open=5.8*choke;air=.65*choke
        paddle=-27*lose+18*choke;lean=13*choke
        kink(-11*lose,-22*lose,22*choke);cup=-24*lose
        bead(0,.325,.207,.227,.28,.7);bead(1,.633,.175,-.124,.21,.42)
    elif state=='offline':
        # Scan the water at two depths; use the crown as a hydrophone.
        z=-.158+.067*v;pitch=9-4*cos(2*a);yaw=19*u**3
        roll=-7*u;gx=.056*u;gz=-.044;height=.54;brow=-.024
        paddle=-11;lean=18*u;sweep=19;air=.54-.37*cos(2*a)
        lateral[0]=15*u;lateral[1]=11*sin(a-.76);kink(-9,-7,-12)
    elif state=='sleep':
        z=-.324+.04*u;pitch=5+1.6*u;roll=8
        height=.083;width=1.19;gz=-.028;brow=-.058
        paddle=-34;sweep=-21;feather=32
        kink(-17+1.9*u,-29,-3);cup=-24;rudder=-12;air=.28*q
    elif state=='working_1':
        # A slalom: look beyond the rock before steering around it.
        passby=span(.025,.306,.71,.986);arc=passby*(1-2*ease(t,.32,.677))
        x=.25*arc;z=.105*passby;y=-.21*passby;roll=19*arc
        yaw=-25*arc;gx=.067*sin(a+.6)*passby;lean=-16*arc
        sweep=15*passby;swim(7*passby,2*a)
        for i in range(3):
            lateral[i]=11*sin(a-i*.48)*passby
        torque=-21*arc
    elif state=='working_2':
        down=span(.044,.27,.481,.731)
        up=span(.452,.689,.801,.982)
        z=-.232*down+.18*up;pitch=12*bell(.175,.167)-11*bell(.56,.208)
        gz=-.066*down+.035*up;air=.81*bell(.516,.186)
        paddle=23*down-21*up;feather=38*down+18*up
        for i in range(3):
            bends[i]=14*bell(.29+i*.091,.24)-15*bell(.622+i*.072,.22)
        cup=25*up;blink=bell(.482,.057)
    elif state=='working_3':
        drive=span(.009,.173,.826,.988)
        tilt=sin(3*a)*drive;pull=cos(3*a)*drive
        lean=29*tilt;roll=6*tilt;pitch=6*drive
        x=.058*pull;y=-.154*drive;gz=-.042*drive
        for i in (0,1):
            fin[i]=[0,(-1)**i*31*pull,(-1)**i*33*tilt]
        lateral[0]=-9*tilt;torque=-14*tilt;split=27*pull
    elif state=='thinking_1':
        follow=span(.093,.352,.695,.964)
        beam=follow*sin(a-.69)
        yaw=-19*beam;gx=-.075*beam;pitch=-16*follow
        roll=11*beam;gz=.066*follow;brow=.03*follow
        z=.116*bell(.637,.285);sweep=21*follow
        kink(3*follow,11*follow,25*follow);cup=11*follow
        bead(0,.108,.739,.381,.817,1,.302);air=bell(.114,.113)
    elif state=='thinking_2':
        # Trace a curved stem, then stop below it for the dot.
        arc=span(.048,.189,.671,.829)
        theta=4.67*ease(t,.111,.74)
        x=.254*cos(theta)*arc;z=.209*sin(theta)*arc-.156*bell(.836,.113)
        roll=16*cos(theta)*arc;gx=-.066*sin(theta)*arc;gz=.052*cos(theta)*arc
        bend=bell(.419,.349)
        lateral[:]=[-13*bend,-25*bend,-22*bend]
        yaw=-17*bend;lean=19*bend;blink=bell(.832,.046)
        torque=29*bend;cup=-31*bend;air=bell(.802,.179)
    elif state=='thinking_3':
        near=span(.039,.19,.354,.54);far=span(.452,.619,.813,.961)
        compare=near-far
        yaw=21*compare;roll=9*compare;pitch=-7*far+5*near
        gx=.068*compare;gz=-.053*near+.035*far
        fin[0]=[28*near,-23*near,18*near]
        fin[1]=[34*far,-14*far,-22*far]
        split=35*compare;lateral[1]=-18*compare;brow=.029*far
    elif state=='tool_running_1':
        dive_in=span(.009,.329,.646,.948)
        bite=bell(.496,.188)
        pitch=23*dive_in-10*bell(.805,.166)
        z=-.132*dive_in+.121*bell(.83,.158)
        y=-.312*dive_in;gz=-.066*dive_in;blink=bell(.652,.075)
        jaw_open=6*bite;paddle=31*dive_in;sweep=22*dive_in
        kink(-11*dive_in,-24*dive_in,15*bite)
        rudder=16*bite;fork_open=-15*dive_in
    elif state=='tool_running_2':
        load=span(.031,.189,.364,.567)
        pump=bell(.472,.156)+.69*bell(.727,.142)
        z=.149*load-.134*pump;air=pump;pitch=-6*pump
        blink=pump;brow=.033*load;feather=-25*pump;paddle=29*pump
        kink(14*load-15*pump,17*load-19*pump,18*pump)
        for i in range(4):
            bead(i,(.415 if i<2 else .687)+.023*(i%2),.275,(-1)**i*.33,.617,.78)
    elif state=='tool_running_3':
        expose=span(.033,.255,.696,.992)
        clamp=span(.263,.384,.583,.754)
        yaw=-23*expose;pitch=6*expose;roll=-8*expose
        paddle=-11*expose;gz=.038*clamp;gx=.052*expose
        kink(7*expose,11*expose,-24*clamp)
        torque=-24*expose;cup=58*clamp-11*expose
        fork_open=11*expose-32*clamp
    elif state=='life_1':
        wash=span(.128,.368,.677,.891)
        shake=sin(3*a)*wash
        z=.112*wash;roll=9*shake;yaw=13*shake
        blink=wash;air=bell(.149,.138);paddle=16*wash;lean=18*shake
        torque=-18*shake;split=27*shake
        for i in range(4):
            s=(t-.103-i*.089)/.388
            if 0<s<1:
                orbs[i]=((1 if i%2 else -1)*.671*s,-1.34*sin(1.68*s),
                         .22*sin(pi*s)-1.22*s*s,.87*sin(pi*s)**.55)
    elif state=='life_2':
        first=span(.037,.253,.456,.79)
        second=span(.206,.475,.626,.909)
        pitch=-9*first;z=.174*second;blink=first;gz=.035*second
        paddle=38*first-8*second;feather=32*first
        kink(26*first,-37*second,-27*second);rudder=37*second
        cup=24*bell(.696,.23);torque=34*sin(2*a)*second
    elif state=='life_3':
        gasp=span(.071,.471,.633,.849);release=bell(.803,.164)
        pitch=-15*gasp+8*release;roll=8*gasp;z=.109*gasp-.107*release
        jaw_open=7.3*gasp;blink=span(.206,.39,.682,.861)
        paddle=-21*gasp+13*release;air=release
        kink(-14*gasp,-11*gasp,-9*gasp);cup=-17*gasp
        bead(0,.78,.22,.207,.35,.67)
    elif state=='life_4':
        chase=span(.123,.368,.768,.982)
        run=ease(t,.162,.756)
        x=-.231*chase*sin(a);y=-.25*chase;z=.191*chase
        yaw=25*chase*sin(a-.58);gx=.064*chase*sin(a+.45)
        pitch=-9*chase;swim(9*chase,2*a)
        lean=16*sin(a)*chase;paddle=-11*chase;air=bell(.112,.106)
        if 0<run<1:
            orbs[0]=(.554*sin(a),-1.441*run,
                      .559*sin(1.86*pi*run)-.83*run,1.077*sin(pi*run)**.26)
        jaw_open=4.6*bell(.744,.132);blink=bell(.76,.043)
    elif state=='life_5':
        bed=span(.017,.314,.71,.988)
        settle=bell(.312,.109)
        z=-.432*bed-.051*settle;pitch=5*settle;roll=-4*bed
        height=1-.84*bed;gz=-.036*bed
        paddle=23*bed;feather=-28*bed;sweep=15*bed
        kink(-16*bed,-16*bed,-14*bed)
        split=13*v*bed;air=.55*bell(.791,.146)
    elif state=='life_6':
        turn=span(.021,.486,.609,.974)
        steer=sin(a)*q
        x=-.207*turn;y=.129*turn;roll=-14*steer;yaw=-44*turn
        gx=-.069*turn;gz=.032*steer;lean=29*steer
        paddle=8*turn;sweep=-15*turn
        lateral[:]=[14*turn,18*turn,15*turn]
        rudder=-26*steer;torque=30*turn
    elif state=='life_7':
        slap=bell(.456,.167);rise=bell(.265,.23)
        z=.082*rise-.118*slap;roll=-12*rise+13*slap
        gx=.066*q;gz=-.043*q
        fin[0]=[61*rise-28*slap,-24*q,28*slap]
        fin[1]=[-13*rise+23*slap,0,0]
        kink(9*slap,-21*rise,24*slap);blink=bell(.48,.064)
        for i in range(3):
            s=(t-.448-i*.045)/.371
            if 0<s<1:
                orbs[i]=(1.54-.313*s,-.144*i,-1.289+(.62+i*.357)*sin(pi*s),
                         (.51+.182*i)*sin(pi*s))
    elif state=='life_8':
        test=span(.015,.237,.779,.983)
        z=.235*test*sin(a+.516);pitch=-9*test*cos(a+.516)
        roll=26*test;gx=-.047*test;gz=.06*test
        paddle=13*test;lean=31*test;sweep=-22*test
        torque=24*test;rudder=-12*test;kink(-9*test,14*test,26*test)
        air=.62*bell(.444,.228)
    elif state=='touch_head':
        press=bell(.194,.166);push=span(.241,.486,.625,.961)
        z=-.143*press+.211*push;pitch=6*press-12*push
        blink=push;brow=.043*press;air=.58*push
        paddle=-26*push+18*press;kink(9*press,-19*push,9*push)
    elif state=='touch_body':
        roll_in=span(.051,.343,.667,.938)
        roll=36*roll_in;z=.166*roll_in;pitch=-21*roll_in
        blink=bell(.493,.297);lean=24*roll_in
        jaw_open=2.6*roll_in;gx=-.044*roll_in
        lateral[:]=[-14*roll_in,-11*roll_in,0];torque=21*roll_in
    elif state=='touch_side':
        tuck=span(.017,.185,.513,.826);peek=bell(.65,.329)
        roll=-16*tuck;yaw=19*peek;x=-.18*tuck+.113*peek
        blink=bell(.206,.159);gx=.059*peek;height=1+.19*peek
        fin[0]=[-26*tuck,32*tuck,54*tuck];lean=18*peek
        split=-27*tuck;lateral[1]=22*peek
    elif state=='touch_repeat':
        jump=bell(.192,.146)+.85*bell(.463,.13)+1.38*bell(.761,.166)
        z=.183*jump;pitch=-12*jump;roll=12*sin(2*a)*q
        blink=.82*jump;air=.72*jump;jaw_open=3.5*jump
        paddle=27*jump;swim(9*q,3*a);rudder=-21*jump
        for i,start in enumerate((.178,.451,.742)):
            bead(i,start,.241,.139*(-1)**i,.4,.53+.14*i)
    elif state=='drag':
        pull=ease(t,.011,.24);swing=sin(1.54*a)*q
        z=.164*pull;pitch=11*pull;roll=12*swing
        height=1+.19*pull;gz=-.068*pull;gx=.05*swing
        paddle=-42*pull;lean=12*swing;sweep=-11*pull
        kink(-28*pull,-29*pull,-14*pull)
        lateral[0]=13*swing;cup=-24*pull
    elif state=='land':
        bottom=bell(.343,.308);up=bell(.664,.269)
        z=.176*(1-ease(t,0,.26))-.378*bottom+.154*up
        pitch=9*bottom-8*up;blink=bottom;air=up
        paddle=36*bottom-16*up;feather=37*bottom
        kink(13*bottom,-22*bell(.561,.317),14*up)
        rudder=-21*up
    elif state=='success_1':
        bloom=span(.118,.379,.639,.902)
        z=.173*bloom;pitch=-13*bloom;blink=bell(.266,.177)
        paddle=59*bloom;feather=49*bloom;sweep=-25*bloom
        cup=28*bloom;split=23*v*bloom;kink(9*bloom,17*bloom,7*bloom)
        for i in range(4):
            s=(t-.298-.109*(i//2))/.488
            if 0<s<1:
                orbs[i]=((-1)**i*(1.475-.862*s),-.71-.19*s,-.783+1.37*s,
                         (.74+.42*(i//2))*sin(pi*s))
    elif state=='success_2':
        salute=span(.048,.319,.69,.959)
        wave=sin(2*a)*salute
        pitch=12*salute;yaw=-26*salute;roll=-7*salute
        z=.067*salute;gx=.068*salute;gz=.052*salute
        kink(12*salute,15*salute,13*salute)
        lateral[1]=12*wave;torque=41*wave;split=31*wave
        paddle=-12*salute;lean=7*wave
    elif state=='failed_1':
        seize=span(.042,.216,.734,.928)
        tug=bell(.367,.13)+bell(.593,.129)
        yaw=-21*seize;pitch=5*seize;roll=11*tug;gx=.056*seize
        height=1-.33*seize;blink=tug
        kink(4*seize,21*seize,-34*seize+17*tug)
        torque=17*seize;split=-29*seize+22*tug;cup=29*seize
        fin[0]=[-14*tug,17*seize,-21*tug]
    elif state=='failed_2':
        shove=bell(.325,.28)
        slip=span(.327,.51,.709,.98)
        x=-.227*shove-.03*slip;y=-.191*shove+.252*slip
        pitch=13*shove-16*slip;roll=-16*slip
        z=-.072*slip;blink=bell(.419,.152);gz=-.046*slip
        paddle=-24*shove+34*slip;feather=-41*slip;sweep=23*slip
        kink(6*shove,-19*slip,-24*slip);torque=18*slip
    elif state=='wake':
        nap=1-ease(t,.044,.695);rise=bell(.693,.298)
        z=-.324*nap+.119*rise;pitch=5*nap-7*rise;roll=8*nap
        height=1-.917*nap+.11*rise;width=1+.19*nap
        gz=-.028*nap;brow=-.058*nap;blink=bell(.793,.069)
        paddle=-34*nap+24*rise;sweep=-21*nap;feather=32*nap
        kink(-17*nap,-29*nap,17*rise-3*nap);cup=-24*nap;rudder=-12*nap
    elif state=='focus':
        lock=ease(t,.304,.851)
        z=.091*q-.076*lock;pitch=6*lock;yaw=11*q
        gz=-.041*lock;height=1-.342*lock;brow=-.034*lock
        paddle=-14*lock;sweep=16*lock
        kink(11*q,-16*lock,-12*lock);cup=15*q
    elif state=='settle':
        rest=span(.044,.27,.51,.976)
        z=-.173*rest;pitch=-11*rest;blink=rest
        jaw_open=3.3*rest;air=rest
        paddle=21*rest;feather=19*rest;rudder=-13*rest
        for i in range(3):
            bends[i]=-14*bell(.379+i*.106,.328)
        bead(0,.233,.534,-.158,.52,.73)
    elif state=='secret_1':
        # The flippers tuck on the inverted pass; the tail lags the roll.
        turn=ease(t,.135,.847);bank=span(.052,.299,.704,.983)
        pitch=-9*bank;roll=360*turn;yaw=15*u*bank
        x=.224*sin(tau*turn);z=.296*bank;y=-.107*bank
        lean=23*sin(tau*turn);paddle=-13*bank;sweep=22*bank
        blink=bell(.476,.156);gz=.042*bank
        kink(-9*bank,-8*bank,-17*bank)
        torque=-36*bank;cup=19*bank;feather=24*cos(a)*bank
    elif state=='secret_2':
        form=span(.071,.317,.794,.946)
        z=-.213*form;pitch=-11*form;gx=.059*sin(2*a)*form
        gz=.055*form;paddle=16*form;lean=9*v*form
        air=span(.022,.114,.316,.449);blink=bell(.8,.081)
        kink(6*form,11*form,7*form);split=16*sin(3*a)*form
        for i in range(5):
            s=ease(t,.063+.049*i,.371+.052*i)
            theta=tau*i/5+tau*ease(t,.311,.91)
            burst=bell(.823+.021*i,.075)
            size=ease(t,.063+.049*i,.139+.049*i)*(1-ease(t,.82+.021*i,.914+.021*i))
            orbs[i]=(.994*sin(theta)*s,.947*cos(theta)*s,
                     (.313+.127*sin(2*theta))*s+.26*burst,size*(1+.399*burst))
    elif state=='secret_3':
        leap=bell(.327,.253);second=bell(.692,.206);deep=bell(.514,.18)
        x=.332*(leap-second);y=-.284*deep;z=.339*leap+.23*second-.216*deep
        pitch=17*sin(2*a+pi*.62)*q**.55;yaw=16*(leap-second);roll=-17*deep
        paddle=42*deep-21*(leap+second);feather=26*(leap-second)
        blink=deep;gx=-.044*leap+.049*second;gz=.045*leap
        swim(11*q,2*a+.172);cup=17*deep;torque=-31*second
        for i in range(4):
            s=(t-.264-.118*i)/.281
            if 0<s<1:
                orbs[i]=(.267*(-1)**i,1.394+.391*s,-.68+.63*s,sin(pi*s))
    else:
        raise KeyError(state)
    setpose(dive,(x,y,z),(pitch,roll,yaw))
    setpose(jaw,r=(jaw_open,0,0))
    setpose(vent,(0,0,.109*air))
    for i,sign in enumerate((1,-1)):
        setpose(eyes[i],(gx,0,gz),s=(width,1,max(.067,height*(1-.93*blink))))
        setpose(brows[i],(0,-brow*.28,brow),r=(0,sign*12*blink,0))
        rise,swing,twist=fin[i]
        setpose(arms[i],r=(feather+twist,-sign*(paddle+rise)-lean,sign*(sweep+swing)))
        setpose(flukes[i],r=(split*sign,-sign*cup,sign*fork_open))
    for i in range(3):
        setpose(spine[i],r=(bends[i],0,lateral[i]))
    setpose(fork,r=(rudder,torque,0))
    for i,orb in enumerate(bubbles):
        if i in orbs:
            dx,dy,dz,size=orbs[i]
            setpose(orb,(dx,dy,dz),s=max(1,size*1000))
