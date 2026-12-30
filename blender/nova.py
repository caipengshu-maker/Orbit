"""NOVA / 星簇 • an orbital instrument that arranges its six magnetic shuttles.

Local shuttle +Z is the pointing direction; the six docking seats are indexed
clockwise from one o'clock. The eye, indexing wheel and shuttle array are
independently suspended; no bones are shared across the floating satellites.
"""
from studio import *
from surfaces import loft
from parts import arch, ease, gate, canopy, compact

palette('#168f8b','#fff3dc','#ffb23c','#63ffe0')
material('Porcelain','#e4f4ed',.11,.22)
material('Graphite','#16363e',.57,.28)
material('Palladium','#d6b879',.78,.235)
material('Obsidian','#081526',.31,.19)
material('Lagoon','#19626a',.43,.18)

root = joint('Nova')
body = joint('Nova_Kernel',root,(0,0,1.805))
eye = joint('Nova_Optic',body,(0,-.071,0))
wheel = joint('Nova_Sextant',body)
retina = joint('Nova_Retina',eye,(0,-.606,0))
iris = joint('Nova_Aperture',retina)
anchors(root,eye,(0,-.662,0),body,(0,0,0),3.46)
front = (90,0,0)
canopy(body,'primary',[
    (.718,.06,.06),(.707,.164,.164),(.668,.301,.301),(.591,.453,.453),
    (.478,.566,.566),(.325,.657,.657),(.219,.696,.696),(.164,.7,.7),
    (.149,.68,.68)],.94,'Induction bell',64)
canopy(body,'Graphite',[
    (.201,.662,.662),(.118,.732,.732),(.041,.746,.746),(-.08,.73,.73),
    (-.165,.688,.688)],.94,'Flywheel casing',64)
for y,r,w,mat in [(.157,.695,.018,'Palladium'),(.1,.72,.014,'eye'),
                  (-.081,.722,.016,'Palladium')]:
    ring(body,mat,(0,y,0),r,w,front,'Cartridge rim')
for r,y,h,mat in [(.397,.622,.055,'Graphite'),(.317,.677,.039,'secondary'),
                  (.244,.704,.052,'Palladium'),(.195,.731,.02,'Obsidian')]:
    cyl(body,mat,(0,y,0),r,h,front,.015,48,'Rotary power inlet')
for i in range(3):
    box(body,'accent',((i-1)*.082,.745,0),(.035,.016,.162),.007,(0,0,0),'Pin')
canopy(eye,'secondary',[
    (.013,.698,.698),(-.034,.755,.755),(-.083,.778,.778),
    (-.176,.768,.768),(-.27,.718,.718),(-.355,.641,.641),
    (-.393,.562,.562),(-.398,.504,.504)],.89,'Gimbal fairing',64)
canopy(eye,'Graphite',[
    (-.294,.673,.673),(-.345,.68,.68),(-.419,.622,.622),
    (-.457,.564,.564),(-.461,.52,.52)],.92,'Retaining collet',64)
ring(eye,'Palladium',(0,-.438,0),.575,.027,front,'Cut brass lip')
canopy(eye,'Obsidian',[
    (-.431,.564,.564),(-.478,.534,.534),(-.518,.463,.463),(-.563,.35,.35),
    (-.589,.208,.208),(-.6,.06,.06)],1,'Sapphire meniscus',64)
ring(eye,'Lagoon',(0,-.54,0),.407,.012,front,'Coated edge')
# A sparse optical graticule on the meniscus. The ticks stay on the lens;
# the pupil can move through them without the housing floating with it.
for i in range(24):
    a=tau*i/24
    if i in (5,7,17,19):continue
    box(eye,'Palladium' if not i%3 else 'Lagoon',
        (.49*sin(a),-.511,.49*cos(a)),(.012,.014,.038 if not i%3 else .021),
        .004,(0,15*i,0),'Focus index')
# The single aperture has a luminous rim, a dark pupil and two tiny catchlights.
ring(iris,'eye',(0,0,0),.208,.052,front,'Limbus')
cyl(iris,'Lagoon',(0,.012,0),.19,.022,front,.008,48,'Iris')
cyl(iris,'black',(0,-.006,0),.154,.025,front,.012,48,'Stop')
ball(iris,'light',(-.087,-.048,.101),(.063,.018,.063),name='Key reflection')
ball(iris,'eye',(.079,-.041,-.06),(.024,.012,.024),name='Fill reflection')
for side in (-1,1):
    for i in range(3):
        a = radians(103+i*7)
        ball(eye,'accent' if i else 'eye',(side*.434*sin(a),-.544,.434*cos(a)),
             (.026,.013,.014),r=(0,-side*15,0),name='Lux scale')
    for i in range(3):
        a = radians(75+i*15)
        box(eye,'primary',(side*.718*sin(a),-.272,.718*cos(a)),(.036,.096,.048),
            .015,(0,side*(i-1)*15,-side*28),'Registration notch')

modules,keys = [],[]
angles = [30+60*i for i in range(6)]
radius = 1.17
for i,deg in enumerate(angles):
    a = radians(deg)
    seat = joint('Seat_'+str(i+1),wheel,r=(0,deg,0))
    box(seat,'Graphite',(0,.01,.726),(.372,.232,.145),.053,name='Magnetic seat')
    box(seat,'accent',(0,.008,.792),(.308,.189,.047),.019,name='Dielectric')
    box(seat,'eye',(0,-.097,.747),(.158,.029,.035),.012,name='Handshake light')
    module = joint('Nova_Shuttle_'+str(i+1),body,(radius*sin(a),0,radius*cos(a)),(0,deg,0))
    modules.append(module)
    # Inward-facing poles separated by a narrow non-ferrous shim.
    box(module,'Graphite',(0,0,-.255),(.38,.256,.124),.045,name='Magnetic foot')
    box(module,'Palladium',(0,0,-.301),(.29,.22,.048),.019,name='Pole plate')
    loft(module,'secondary',[
        (-.242,.167,.114,0,0),(-.212,.26,.17,0,0),(-.169,.304,.196,0,0),
        (-.077,.328,.201,0,0),(.033,.308,.181,0,0),(.234,.173,.122,0,0),
        (.369,.076,.059,0,0),(.412,.036,.033,0,0),(.418,.018,.017,0,0)
    ],.75,'Ceramic shuttle',32)
    loft(module,'primary',[
        (-.158,.174,.095,-.097,0),(-.12,.231,.128,-.099,0),
        (-.044,.249,.144,-.106,0),(.06,.219,.139,-.101,0),
        (.216,.122,.099,-.065,0),(.357,.043,.04,-.033,0),
        (.382,.016,.014,-.026,0)
    ],.72,'Flux guide',32)
    # A braked copper boss in a black recess; the light travels with the boss.
    cyl(module,'Graphite',(0,-.235,-.036),.117,.049,front,.017,28,'Trim washer')
    cyl(module,'Palladium',(0,-.259,-.036),.098,.021,front,.008,28,'Gyro bezel')
    key = joint('Nova_Catch_'+str(i+1),module,(0,-.276,-.036))
    keys.append(key)
    cyl(key,'accent',(0,0,0),.083,.021,front,.008,24,'Index puck')
    box(key,'Obsidian',(0,-.012,0),(.039,.018,.113),.008,name='Polarity mark')
    ball(key,'eye',(0,-.021,.028),.017,name='Inductor')
    box(module,'Palladium',(0,.181,-.054),(.207,.045,.067),.022,name='Heat spreader')
    for v in (-1,1):
        box(module,'Graphite',(v*.108,.156,.057),(.032,.049,.116),.014,
            (18,-v*24,0),'Vent')
compact(root)

SECONDARY=['Nova_Shuttle_1','Nova_Shuttle_6']
EYES=['Nova_Aperture']
LABELS = {
    'idle':'磁梭巡航','working':'隔位轮值','thinking':'两列排阵','tool_running':'对极咬合',
    'waiting':'展开双选','approval_enter':'立起护栏','approval_hold':'静候核准',
    'approved':'锁舌合拢','success':'六芒归星','failed':'失磁偏摆','offline':'追索载波','sleep':'归巢合眼',
    'working_1':'纵向校尺','working_2':'内外齿差动','working_3':'六向点验',
    'thinking_1':'同心透视','thinking_2':'推演天平','thinking_3':'对角拆分',
    'tool_running_1':'螺旋钻进','tool_running_2':'钳口紧固','tool_running_3':'三层压合',
    'life_1':'抛光镜面','life_2':'热羽散风','life_3':'逐梭消磁','life_4':'俯看倒影',
    'life_5':'伸展开机架','life_6':'接回走失的梭','life_7':'小憩时失重','life_8':'校准北极',
    'touch_head':'缩冠回看','touch_body':'合上快门','touch_side':'蹭一蹭侧翼','touch_repeat':'磁场过载',
    'drag':'磁梭下坠','land':'悬浮制动','success_1':'加冕礼','success_2':'日出放射',
    'failed_1':'错齿回退','failed_2':'散落回收','wake':'瞳孔复焦','focus':'校正轴线','settle':'解除联锁',
    'secret_1':'六瓣风车','secret_2':'行星合相','secret_3':'给你一颗心',
}
LENGTHS = {'working_3':4.4,'thinking_2':4.6,'life_2':3.1,'life_6':4.8,
           'life_7':5.4,'secret_2':5.7,'touch_head':1.3,'land':1.2}


def pose(state,t):
    a = tau*t
    u,v,q = sin(a),sin(2*a),sin(pi*t)**2
    def bell(c,w):
        return arch(t,c,w)
    def span(a,b,c,d):
        return gate(t,a,b,c,d)
    # Central movement; eye offsets slide over the meniscus, not the gimbal.
    x,y,lift,pitch,roll,yaw = 0,0,.023*u,0,0,0
    tilt,bank,gaze,gx,gz = 0,0,0,0,0
    height,width,blink = 1,1,0
    # Collective detent angle, radius change, tip twist, depth and latch.
    phase,gap,twist,depth,latch = 0,0,0,0,0
    # Each shuttle may run a separate polar path, or leave it for an
    # independently keyed XYZ formation. Rest rotation lives on the shuttle.
    polar = [[0,0,0,0,0,0,0] for _ in range(6)]
    slots = {}
    def slot(i,k,X,Y,Z,turn,tip=0):
        slots[i] = (k,X,Y,Z,turn,tip)
    if state == 'idle':
        look=span(.105,.17,.295,.4)-.56*span(.52,.585,.7,.805)
        gaze=9*look; gx=.061*look; tilt=-4*look
        lift=.058*u; phase=4.5*v; roll=2.7*u; blink=bell(.453,.024)+bell(.869,.019)
        for i,m in enumerate(polar):
            m[0]=.085+.065*sin(a-i*pi/3)
            m[2]=.089*sin(a*2+i*pi/3)
            m[3]=4.3*cos(a+i*pi/3)
    elif state == 'working':
        phase=7*u; tilt=5+3*v; height=.83; gx=.047*u; gz=-.035
        for i,m in enumerate(polar):
            step=(1-(-1)**i*cos(a))*.5
            m[0]=.006+.145*step
            m[2]=-.22*step
            m[5]=63*step
    elif state == 'thinking':
        align=span(.028,.32,.705,.975)
        lift=.062*u; bank=-10*align; gaze=15*u; gx=.075*u; gz=.046*v
        height=1-.22*align; blink=bell(.777,.038)
        for i,m in enumerate(polar):
            s=1 if i<3 else -1
            row=[1,0,-1,-1,0,1][i]
            slot(i,align,1.244*s,.13*row,-.09*u*s+.814*row,60*row*s)
            m[5]=90*align
    elif state == 'tool_running':
        # A pair of opposing teeth engage at once: there is never a frame
        # with a loose tooth and its seating pad in the same volume.
        phase=4*sin(3*a); pitch=6; height=.7; gz=-.041
        for i,m in enumerate(polar):
            k=(t-i%3/3)%1
            lock=gate(k,.04,.246,.485,.81)
            m[0]=.176*(1-lock)-.012*arch(k,.253,.058)
            m[4]=8*(1-lock)
            m[5]=90*gate(k,.206,.342,.618,.78)
    elif state == 'waiting':
        bank=-11;gaze=9;gz=.048;blink=bell(.385,.038);height=1+.065*u
        for i,m in enumerate(polar):
            if i in (1,4):
                m[0]=.2+.061*u;m[2]=-.284;m[3]=-35 if i==1 else 35
            else:
                m[1]=[10,0,-8,8,0,-10][i];m[2]=.141
    elif state in ('approval_enter','approval_hold'):
        enter=state=='approval_enter'
        lock=ease(t,.085,.77) if enter else 1
        take=bell(.201,.185) if enter else 0
        breath=0 if enter else u
        lift=.087*lock-.064*take+.019*breath
        tilt=-7*lock+6*take;gz=.054*lock
        height=1+.182*lock-.38*take;blink=0 if enter else bell(.72,.046)
        for i,m in enumerate(polar):
            s=1 if i<3 else -1
            row=[1,0,-1,-1,0,1][i]
            slot(i,lock,s*(1.175-.13*abs(row)),.07*row,.844*row+.009*breath,
                 ((s*50 if row>0 else -s*50) if row else 0))
            m[2]=-.25*take;m[5]=90*lock
    elif state == 'approved':
        catch=bell(.42,.226)
        lift=.096*bell(.161,.15)-.092*catch
        tilt=22*catch-7*bell(.72,.168)
        gap=.203*(1-ease(t,.07,.389))+.071*bell(.655,.18)
        latch=90*span(.331,.506,.752,.973)
        blink=bell(.435,.124)
    elif state == 'success':
        spread=span(.056,.224,.415,.612)
        star=span(.263,.537,.766,.999)
        phase=360*ease(t,.142,.687)-30*star
        lift=.217*star-.08*bell(.125,.12)
        gap=.198*spread;twist=54*spread;latch=90*star
        tilt=-12*star;width=1+.22*star;height=1+.21*star
        for i,m in enumerate(polar):
            m[2]=(-1)**i*.313*spread
            m[0]=.075*bell(.28+.038*i,.115)
    elif state == 'failed':
        fall=span(.11,.397,.683,.981)
        lift=-.083*fall;roll=9*fall;tilt=13*fall
        gx=.077*fall;gz=-.076*fall;height=1-.53*fall
        for i,m in enumerate(polar):
            loose=1 if i in (1,2) else .176
            m[0]=loose*(.119*fall+.048*sin(4*a)*q)
            m[1]=loose*12*fall
            m[3]=loose*(52*fall+17*v*q)
    elif state == 'offline':
        scan=sin(a)**3
        height=.49+.138*abs(scan);gx=.093*scan
        gaze=19*scan;tilt=8;lift=-.177+.031*v
        for i,m in enumerate(polar):
            if i in (0,5):
                m[0]=.185+.081*v;m[3]=25*scan;m[2]=-.12
            else:
                m[1]=13*scan;m[2]=.1
    elif state == 'sleep':
        gap=-.007;lift=-.263+.035*u;tilt=10+1.7*u;roll=-8
        height=.093;width=1.23;gz=-.044
        phase=1.7*u
        for i,m in enumerate(polar):
            m[4]=-18-2.4*u;m[2]=.161
    elif state == 'working_1':
        align=span(.016,.241,.729,.963)
        read=align*(1-2*ease(t,.279,.696))
        tilt=-12*read;gz=.072*read;width=1-.191*align
        for i,m in enumerate(polar):
            row=[1,0,-1,-1,0,1][i]
            s=1 if i<3 else -1
            point=bell(.291+.18*(1-row),.117)
            slot(i,align,s*(1.39-.146*point),-.163*point,.771*row,-s*90)
            m[5]=80*point
    elif state == 'working_2':
        spread=span(.054,.284,.76,.961)
        lift=.085*q;bank=8*u*q;phase=42*v*q;gz=-.03*q
        for i,m in enumerate(polar):
            k=(-1)**i
            m[0]=.095*spread*(1+k)
            m[1]=k*120*ease(t,.227,.761)-phase
            m[2]=k*.467*spread
            m[3]=-14*k*spread
    elif state == 'working_3':
        # Inspect sockets in increasing angular order; the eye leads the lock.
        theta=tau*ease(t,.024,.818)+pi/6
        gx=.108*sin(theta)*q**.4;gz=.105*cos(theta)*q**.4
        tilt=-5*cos(theta)*q;gaze=8*sin(theta)*q
        for i,m in enumerate(polar):
            peek=bell(.114+.144*i,.125)
            m[0]=.17*peek;m[2]=-.372*peek;m[5]=180*peek;m[6]=17*peek
    elif state == 'thinking_1':
        tunnel=span(.032,.307,.719,.955)
        pupil=bell(.363,.189)+.74*bell(.653,.168)
        height=1-.51*pupil;width=1-.42*pupil
        y=-.131*tunnel;tilt=7*pupil
        for i,m in enumerate(polar):
            k=(-1)**i
            m[0]=(-.178+.159*k)*tunnel
            m[2]=(-.523+.67*k)*tunnel-.096*sin(pi*tunnel)
            m[1]=31*k*math.sin(a)*tunnel
            m[5]=90*pupil
    elif state == 'thinking_2':
        balance=span(.035,.261,.764,.993)
        weigh=sin(2*a)*balance
        roll=5*weigh;gx=.101*weigh;gaze=13*weigh
        for i,m in enumerate(polar):
            s=1 if i<3 else -1
            row=[1,0,-1,-1,0,1][i]
            slot(i,balance,1.222*s,.209*row,.762*row-.467*weigh*s,-s*27)
            m[5]=-117*weigh*s
    elif state == 'thinking_3':
        fan=span(.111,.392,.675,.95)
        scan=fan*(1-2*ease(t,.368,.549))
        gaze=-15*scan;bank=11*fan;gz=.061*scan
        for i,m in enumerate(polar):
            s=1 if i in [0,1,5] else -1
            col=[0,1,-1,0,1,-1][i]
            slot(i,fan,(.57+.776*col)*s,.331*col,(1.078-.275*col)*s,27)
            m[0]=.174*bell(.251,.205)
    elif state == 'tool_running_1':
        spin=ease(t,.115,.867)
        ramp=span(.016,.193,.788,.985)
        phase=-720*spin;height=1-.453*ramp;pitch=13*ramp
        y=-.251*ramp;twist=39*ramp
        for i,m in enumerate(polar):
            m[2]=-.187*ramp-.104*ramp*sin(3*a+i*pi/3)
            m[4]=21*ramp;m[0]=.104*ramp
    elif state == 'tool_running_2':
        clamp=span(.066,.255,.687,.921)
        press=bell(.347,.131)+bell(.631,.145)
        pitch=7*clamp;tilt=6*press;gz=-.074*clamp;height=1-.37*press
        for i,m in enumerate(polar):
            s=1 if i<3 else -1
            if i in [1,4]:
                slot(i,clamp,s*(.927-.51*press),-1.122,-.231,-s*180)
                m[5]=90*press
            elif i in [2,3]:
                m[1]=s*10*clamp;m[5]=60*press
            else:
                m[0]=.103*press;m[3]=s*14*clamp
    elif state == 'tool_running_3':
        snap=span(.033,.247,.69,.97)
        push=span(.216,.393,.512,.688)
        lift=.143*snap-.114*push
        gz=-.065*push;blink=bell(.392,.071)
        for i,m in enumerate(polar):
            layer=[1,0,-1,-1,0,1][i]
            m[1]=[5,0,-5,5,0,-5][i]*snap
            m[2]=.571*layer*(snap-push)
            m[0]=.13*(snap-push);m[3]=(-1)**i*23*(snap-push)
            m[5]=130*push
    elif state == 'life_1':
        cover=span(.058,.303,.741,.953)
        sweep=sin(3*a)*span(.245,.37,.672,.782)
        blink=span(.198,.284,.674,.794)
        bank=-6*cover;gz=.07*bell(.839,.095)
        slot(0,cover,.055+.31*sweep,-1.098-1.35*(1-cover),.144+.16*cos(3*a),-103-31*sweep)
        polar[0][2]=-.68*cover;polar[0][0]=.156*sin(pi*cover)
        polar[0][5]=261*cover
        polar[5][3]=-26*cover;polar[5][2]=.331*cover
    elif state == 'life_2':
        fan=span(.033,.315,.792,.959)
        phase=71*fan;lift=.123*fan;tilt=-8*fan
        width=1+.206*fan;height=1-.29*fan
        for i,m in enumerate(polar):
            pulse=sin(3*a+i*pi/3)*fan
            m[0]=.157*fan;m[2]=.213*pulse
            m[4]=29*pulse;m[6]=37*fan
    elif state == 'life_3':
        lift=.142*q;gx=.063*v*q;gz=.039*u*q
        for i,m in enumerate(polar):
            p=bell(.163+[2,4,0,3,1,5][i]*.132,.141)
            m[0]=.21*p;m[6]=180*p;m[5]=-77*p
    elif state == 'life_4':
        look=span(.017,.349,.651,.976)
        pitch=26*look;tilt=7*look;lift=-.168*look
        gaze=12*u*look;gz=-.079*look;gx=.1*u*look
        for i in (2,3):
            polar[i][2]=.357*look;polar[i][3]=(-1)**i*19*look
    elif state == 'life_5':
        stretch=span(.067,.363,.603,.986)
        lift=.226*stretch;phase=-30*stretch
        tilt=-14*stretch;blink=span(.214,.367,.514,.65)
        for i,m in enumerate(polar):
            if i in (0,3):
                m[0]=.178*stretch;m[5]=177*stretch
            else:
                m[1]=[0,-11,11,0,-11,11][i]*stretch
                m[2]=.21*stretch
    elif state == 'life_6':
        wander=span(.018,.296,.658,.841)
        lost=bell(.423,.285)
        catch=bell(.842,.116)
        x=-.131*wander+.064*catch;roll=-9*wander+8*catch
        gaze=21*wander;gx=.079*wander;gz=-.056*lost
        blink=bell(.846,.048)
        slot(1,wander,1.592,-.6*lost,.623-1.137*lost,360*ease(t,.231,.671))
        polar[0][3]=31*lost;polar[2][3]=-23*wander
    elif state == 'life_7':
        nap=span(.092,.33,.667,.798);snap=bell(.806,.129)
        lift=-.234*nap+.231*snap;roll=9*nap-4*snap
        tilt=17*nap-15*snap;blink=nap;height=1+.25*snap
        for i,m in enumerate(polar):
            m[0]=.185*bell(.737+.019*i,.137)
            m[3]=(93-24*i)*snap
            m[4]=-27*nap
    elif state == 'life_8':
        seek=span(.016,.21,.77,.969)
        phase=-30*seek+35*seek*sin(2.25*a)*(1-t)
        gx=.083*sin(2.25*a)*q;gz=.08*seek;tilt=-12*seek
        gap=.059*seek;polar[0][0]=.146*seek;polar[0][5]=270*seek
    elif state == 'touch_head':
        duck=bell(.25,.249);peep=bell(.621,.322)
        lift=-.23*duck+.087*peep;tilt=11*duck-13*peep
        blink=duck;gz=.092*peep;bank=-9*peep
        for i in [0,5]:
            polar[i][1]=(-1)**i*14*duck;polar[i][2]=.217*duck
            polar[i][0]=.14*peep
    elif state == 'touch_body':
        shut=span(.036,.187,.329,.529);open_=bell(.597,.238)
        y=.219*shut-.16*open_;blink=shut;height=1+.24*open_
        width=1+.183*open_;latch=-77*shut;twist=22*shut
        gap=.197*open_;phase=18*open_
    elif state == 'touch_side':
        shy=bell(.17,.153);lean=span(.231,.476,.625,.981)
        x=-.124*shy+.13*lean;roll=-16*shy+11*lean
        bank=9*lean;gaze=17*lean;gx=.067*lean;height=1-.75*lean
        polar[1][0]=.17*lean;polar[1][3]=19*v*lean
        polar[1][2]=-.236*lean
    elif state == 'touch_repeat':
        phase=46*v*q;gx=.105*q*cos(3*a);gz=.101*q*sin(3*a)
        width=1-.27*q;height=1-.267*q
        for i,m in enumerate(polar):
            m[2]=.31*sin(3*a+i*pi/3)*q;m[0]=.129*q
            m[3]=(-1)**i*64*q
    elif state == 'drag':
        tug=ease(t,0,.269);pull=bell(.213,.213)
        lift=.13*tug+.082*pull;tilt=17*tug;roll=9*tug-13*sin(1.5*a)*q
        gz=-.117*tug;height=1+.147*pull
        for i,m in enumerate(polar):
            m[1]=[19,16,9,-9,-16,-19][i]*tug
            m[2]=.37*tug;m[4]=-21*tug
            m[0]=(.153 if i in [2,3] else .032)*tug
    elif state == 'land':
        plop=bell(.328,.259);rise=bell(.659,.282)
        lift=.143*(1-ease(t,0,.275))-.197*plop+.092*rise
        blink=plop;tilt=18*plop-8*rise
        phase=9*rise;gap=.132*rise
        for i in [2,3]:
            polar[i][1]=-16*(-1)**i*plop
            polar[i][2]=.273*plop
    elif state == 'success_1':
        crown=span(.088,.357,.688,.946)
        lift=-.14*crown;tilt=-11*crown;gz=.085*crown
        width=1+.18*crown;height=1+.19*crown
        for i in [0,1,4,5]:
            coord=[(.391,1.336),(.974,.902),None,None,(-.974,.902),(-.391,1.336)][i]
            slot(i,crown,coord[0],-.155,coord[1],(-12 if i in [0,1] else 12))
            polar[i][5]=225*crown
        for i in [2,3]:
            polar[i][3]=(-1)**i*36*crown
    elif state == 'success_2':
        leap=span(.104,.328,.577,.951)
        lift=.261*leap-.158*bell(.12,.116)
        bank=11*u*q;tilt=-13*leap;blink=bell(.153,.102)
        for i,m in enumerate(polar):
            spark=bell(.347+[1,2,3,3,2,1][i]*.087,.21)
            m[0]=.237*spark;m[5]=180*spark
            m[2]=-.36*spark;m[6]=360*ease(t,.255,.755)
    elif state == 'failed_1':
        jam=span(.049,.207,.71,.96)
        strain=(bell(.376,.09)+bell(.56,.103))
        phase=21*jam+8*strain;roll=-9*strain
        gx=-.114*jam;tilt=11*jam;blink=strain
        polar[4][0]=.182*jam-.109*strain;polar[4][1]=-phase
        polar[4][3]=48*jam;polar[4][2]=-.37*jam
    elif state == 'failed_2':
        lift=.128*q;tilt=15*q;gz=-.092*q
        height=1-.64*q;bank=-8*q
        for i,m in enumerate(polar):
            slip=span(.04,.418,.679,.969)
            m[0]=.245*slip+.058*bell(.411+.033*i,.081)
            m[1]=(118+24.8*i-angles[i])*slip
            m[2]=.26*(-1)**i*slip
            m[3]=(-1)**i*27*slip
    elif state == 'wake':
        d=1-ease(t,.082,.514)
        pop=bell(.603,.256)
        lift=-.263*d+.14*pop;roll=-8*d;tilt=10*d
        height=1-.907*d+.22*pop;width=1+.23*d;gz=-.044*d
        gap=.147*pop;blink=bell(.847,.071)
        for i,m in enumerate(polar):
            m[4]=-18*d;m[2]=.161*d
            m[3]=(-1)**i*21*pop
    elif state == 'focus':
        click=bell(.551,.26)
        pitch=6*ease(t,.272,.871);gz=-.04*ease(t,.269,.677)
        phase=-22*q;gap=.133*bell(.294,.287)
        height=1-.413*click-.172*ease(t,.512,.94);latch=90*click
        for i,m in enumerate(polar):
            m[1]=18*click;m[2]=-.284*click
    elif state == 'settle':
        relax=span(.072,.332,.543,.985)
        y=.189*relax;lift=-.118*relax;tilt=-12*relax;blink=bell(.616,.174)
        phase=-16*u*q;twist=23*relax;gap=.158*relax
        for i,m in enumerate(polar):
            m[4]=-25*bell(.273+i*.081,.225)
    elif state == 'secret_1':
        fan=span(.018,.226,.771,.957)
        phase=1080*ease(t,.161,.883)
        twist=83*fan;gap=.115*fan
        y=.14*fan;roll=-14*fan;tilt=-13*fan
        for i,m in enumerate(polar):
            m[6]=29*fan;m[5]=-phase
    elif state == 'secret_2':
        orbit=span(.009,.259,.733,.998)
        sweep=360*ease(t,.217,.773)
        roll=-15*orbit;gx=.092*sin(2*a)*orbit;gz=.04*orbit
        lift=.06*q;tilt=8*orbit
        for i,m in enumerate(polar):
            theta=radians(angles[i]+sweep)
            # Roll a vertical orbit over on its side, then unroll it.
            m[1]=sweep
            slot(i,orbit,1.361*sin(theta),1.328*cos(theta),.612*cos(theta),
                 -angles[i],22*cos(theta))
            m[6]=38*sin(theta)*orbit
    elif state == 'secret_3':
        heart=span(.019,.353,.73,.967)
        beat=bell(.43,.095)+.63*bell(.605,.101)
        lift=-.24*heart+.11*beat;bank=7*heart;tilt=-9*heart
        width=1+.248*beat;height=1+.193*beat
        for i,m in enumerate(polar):
            s=1 if i<3 else -1
            row=[0,1,2,2,1,0][i]
            X,Z,turn=[(.501,1.119,35),(1.171,.229,126),(.639,-.995,145)][row]
            slot(i,heart,s*X*(1+.089*beat),-.13,Z*(1+.062*beat),turn*s-angles[i])
    else:
        raise KeyError(state)
    setpose(body,(x,y,lift),(pitch,roll,yaw))
    setpose(eye,r=(tilt,bank,gaze))
    setpose(retina,(gx,0,gz))
    # A mechanical stop closes radially. Keep both catchlights inside the
    # laminae even during a blink, and a tiny ring visible in standby.
    aperture=max(.228,sqrt(width*height)*(1-.72*blink))
    setpose(iris,s=(aperture,1,aperture))
    setpose(wheel,r=(0,phase,0))
    for i,(dr,da,dz,rotate,nod,key,spin) in enumerate(polar):
        base=radians(angles[i])
        theta=radians(angles[i]+phase+da)
        arm=radius+dr+gap
        X,Y,Z=arm*sin(theta),depth+dz,arm*cos(theta)
        turn=phase+da+twist+rotate
        if i in slots:
            k,xx,yy,zz,dev,tip=slots[i]
            X+=(xx-X)*k;Y+=(yy-Y)*k;Z+=(zz-Z)*k
            turn+=(dev-turn)*k;nod+=(tip-nod)*k
        setpose(modules[i],(X-radius*sin(base),Y,Z-radius*cos(base)),(nod,turn,spin))
        setpose(keys[i],r=(0,latch+key,0))
