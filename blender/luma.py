"""Luma. A floating mechanical manta with pearl nacelles and a folding astrolabe."""
from studio import *
from surfaces import loft
palette('#b299fe','#fff7ef','#623bb3','#6efcff')
material('pearl','#eedffc',.48,.2);material('mirror','#17132f',.42,.14);material('gold','#fbb168',.78,.235);material('lilac','#c79fff',.24,.19,1.9)
root=joint('Root');body=joint('Buoy',root,(0,0,1.51));head=joint('Mask',body,(0,-.1,.119))
# Swept wings folded into separate porcelain plates, with a continuous rolled edge.
loft(head,'primary',[(-.53,.336,.274,.038,0),(-.49,.56,.407,.02,0),(-.39,.724,.49,.021,0),(-.2,.849,.602,.04,0),(.12,.884,.69,.05,0),(.273,.867,.649,.075,0),(.439,.778,.551,.096,0),(.565,.63,.46,.108,0),(.691,.382,.28,.11,0),(.746,.131,.095,.106,0),(.758,.04,.03,.09,0)],.865)
mask=joint('Lens',head,(0,-.36,-.035),(93,0,0))
loft(mask,'secondary',[(-.18,.811,.52,.035,0),(-.1,.894,.545,.022,0),(.025,.894,.56,.02,0),(.174,.84,.538,0,0),(.266,.731,.493,0,0),(.325,.588,.395,0,0),(.345,.514,.311,0,0)],.784)
loft(mask,'gold',[(.178,.833,.489,-.02,0),(.231,.799,.485,-.018,0),(.324,.704,.418,-.025,0)],.81)
loft(mask,'mirror',[(.219,.795,.47,-.022,0),(.272,.77,.464,-.027,0),(.359,.642,.394,-.028,0),(.409,.49,.313,-.027,0),(.446,.284,.204,-.02,0),(.461,.081,.086,-.02,0)],.814)
# Split iris diadem and central navigation star.
for side in (-1,1):
    wire(head,'gold',[(side*.626,-.35,.511),(side*.38,-.536,.498),(side*.143,-.664,.416),(0,-.703,.333)],.014)
box(head,'gold',(0,-.712,.353),(.168,.063,.168),.031,(0,45,0))
box(head,'eye',(0,-.746,.353),(.109,.049,.109),.023,(0,45,0))
# Lower levitation drive and gemstone counterweight.
for idx,(col,rr,z,h) in enumerate([('dark',.467,-.391,.155),('gold',.482,-.474,.048),('accent',.41,-.546,.129),('eye',.404,-.607,.038),('mirror',.345,-.661,.09)]):
    cyl(body,col,(0,.014,z),rr,h,b=h*.36,n=56)
pendant=joint('Drop',body,(0,0,-.701));ring(pendant,'gold',(0,0,.011),.295,.023)
loft(pendant,'secondary',[(-.448,.018,.018,0,0),(-.388,.095,.09,0,0),(-.119,.268,.257,0,0),(-.056,.274,.261,0,0),(0,.247,.247,0,0)],.87)
box(pendant,'accent',(0,-.221,-.167),(.17,.085,.17),.038,(-29,0,45));ball(pendant,'eye',(0,-.272,-.144),(.052,.027,.065))
astro=joint('Astrolabe',body,(0,.715,.61),(72,0,0))
ring(astro,'gold',(0,0,0),.905,.032);ring(astro,'lilac',(0,0,.009),.866,.014)
ring(astro,'accent',(0,0,-.008),.931,.012,name='Astrolabe shadow line')
for i in range(12):
    a=i*pi/6
    box(astro,'secondary' if i%3==0 else 'accent',(.901*cos(a),.901*sin(a),0),(.135 if i%3==0 else .081,.071,.063),.027,(0,0,30*i))
star=joint('Polar_star',astro,(0,.91,0))
box(star,'gold',(0,0,0),(.19,.19,.097),.035,(0,0,45));box(star,'eye',(0,0,.049),(.12,.12,.059),.021,(0,0,45))
# A gimballed second dial stays independent of the large hour wheel.
latitude=joint('Latitude',astro,(0,0,.026),(-14,0,0))
ring(latitude,'pearl',(0,0,0),.797,.016)
for i in range(18):
    a=i*tau/18
    box(latitude,'gold' if i%3==0 else 'lilac',(.798*cos(a),.798*sin(a),0),
        (.084 if i%3==0 else .042,.019,.025),.008,(0,0,20*i),'Meridian')
material('moonstone','#f5dda4',.16,.155,1.4)
moons=[]
for i in range(3):
    orb=joint('Ephemeris_'+str(i),body);moons.append(orb);orb.scale=(.001,)*3
    ring(orb,'gold',(0,0,0),.083,.012,(90,0,0))
    box(orb,'moonstone',(0,0,0),(.075,.054,.075),.019,(0,45,0))
    ball(orb,'light',(0,-.031,0),.019)
wings=[];fins=[];eyes=[];tips=[];bands=[]
for side in (-1,1):
    s=side;suffix='L' if s<0 else 'R'
    eye=joint('Eyelight'+suffix,head,(s*.305,-.824,-.065),(0,0,s*10));eyes.append(eye)
    ball(eye,'eye',(0,0,0),(.082,.032,.133));ball(eye,'light',(-.016,-.028,.04),(.032,.012,.053))
    for j in range(2):box(head,'lilac',(s*(.41+j*.059),-.768+.019*j,-.206),(.025,.024,.063),.009,(0,s*29,s*20))
    hub=joint('Coupler',body,(s*.811,.025,.098))
    for col,rr,dx,h in [('accent',.255,.034,.139),('gold',.219,.119,.042),('mirror',.205,.167,.109),('eye',.163,.218,.031)]:cyl(hub,col,(s*dx,0,0),rr,h,(0,90,0),.017)
    wing=joint('Foil'+suffix,hub,(s*.17,0,.01),(0,s*41,0));wings.append(wing)
    profile=[(0,.124,.196,0,0),(.127,.222,.386,.014,s*.017),(.296,.227,.457,.062,s*.06),(.519,.183,.42,.119,s*.147),(.791,.125,.287,.19,s*.201),(1.009,.073,.137,.248,s*.223),(1.185,.021,.026,.356,s*.207)]
    loft(wing,'secondary',profile,.82,'Vane')
    loft(wing,'primary',[(z+.022,w*.695,d*.89,y-.092,x+s*.071) for z,w,d,y,x in profile],.82,'Enamel')
    wire(wing,'gold',[(s*.08,-.348,.117),(s*.168,-.425,.34),(s*.251,-.335,.572),(s*.304,-.102,.844),(s*.297,.126,1.033)],.018)
    # A dark return on the trailing edge keeps the thinnest white vane
    # readable on a light desktop, including the alabaster colourway.
    wire(wing,'accent',[(s*.039,.432,.269),(s*.133,.525,.527),
         (s*.198,.469,.805),(s*.224,.392,1.033),(s*.206,.373,1.179)],.019,'Folded return')
    tip=joint('Signal',wing,(s*.187,-.433,.379));tips.append(tip)
    ball(tip,'eye',(0,0,0),(.056,.029,.113),(31,0,0))
    for n in range(3):
        ball(wing,'gold',(s*(.272+n*.013),-.287+n*.056,.682+n*.071),
             (.022,.016,.028),name='Wing rivet')
    fin=joint('Remex',hub,(s*.123,.126,-.126),(-18,s*-47,0));fins.append(fin)
    loft(fin,'accent',[(0,.122,.183,0,0),(-.298,.179,.314,.043,s*-.036),(-.594,.138,.268,.108,s*-.055),(-.906,.051,.093,.236,s*.024),(-.99,.012,.01,.29,s*.056)][::-1],.87)
    loft(fin,'primary',[(-.846,.019,.031,.112,s*-.002),(-.557,.128,.21,-.044,s*-.083),(-.339,.149,.253,-.066,s*-.061),(-.05,.045,.141,-.077,0)],.9)
    band=joint('Streamer',body,(s*.35,.304,-.292),(14,0,-s*21));bands.append(band)
    wire(band,'gold',[(0,0,0),(s*.274,.149,-.246),(s*.481,.211,-.598),(s*.456,.26,-.926)],.02)
    box(band,'secondary',(s*.456,.26,-.926),(.156,.133,.156),.039,(0,45,0))
    ball(band,'eye',(s*.456,.19,-.926),(.049,.021,.049))
anchors(root,head,(0,-.829,0),body,(0,0,0),3.21)
from parts import compact
compact(root)
SECONDARY=['FoilL','FoilR','Drop']
EYES=['EyelightL','EyelightR']
LABELS={
 'idle':'摇曳星轨','working':'侧倾巡航','thinking':'逆转寻星','tool_running':'振翼推环','waiting':'低头倾听',
 'approval_enter':'升起航标','approval_hold':'定向悬停','approved':'俯首回应','success':'旋升一周','failed':'低垂收环',
 'offline':'搜寻微光','sleep':'静夜低悬','working_1':'逐翼校平','working_2':'星盘读数','working_3':'低空定点',
 'thinking_1':'对准北极星','thinking_2':'展开经纬仪','thinking_3':'追看坠饰',
 'tool_running_1':'四翼接力','tool_running_2':'双环锁定','tool_running_3':'分发星标',
 'life_1':'依次舒展','life_2':'拿翼遮阳','life_3':'轻拍吊坠','life_4':'仰头观星',
 'life_5':'打个哈欠','life_6':'划过水面','life_7':'拢翼御寒','life_8':'尾穗画圈',
 'touch_head':'星冠轻颤','touch_body':'水波扩散','touch_side':'单翼接住','touch_repeat':'害羞藏脸',
 'drag':'随手飘起','land':'缓冲涟漪','success_1':'向你赠星','success_2':'星芒礼赞',
 'failed_1':'对焦失准','failed_2':'亮星坠落','wake':'晨光开翼','focus':'低翼聚焦','settle':'回收航标',
 'secret_1':'绕月三星','secret_2':'镜花水月','secret_3':'星座魔术'}
LENGTHS={'life_1':5.4,'life_5':5.3,'life_7':4.6,'life_8':4.3,'touch_body':1.8,
         'land':1.9,'secret_1':5.8,'secret_2':5.2,'secret_3':6.2,'thinking_2':4.6}
def pose(state,t):
    a=t*tau;w=sin(a);v=sin(2*a);q=sin(pi*t)**2
    def pulse(c,d):return cos(min(1,abs(t-c)/d)*pi*.5)**2
    def ease(x):
        x=max(0,min(1,x))
        return x*x*(3-2*x)
    def hold(b,c,d=.13):return ease((t-b)/d)*ease((c-t)/d)
    altitude=.093*w;pitch=2*v;bank=-4*cos(a);yaw=0;turn=0;flap=7*sin(a-.5)
    tilt=6*w;spin=11*w;gaze=1;blink=0;drift=.032*v;radius=1;nod=0
    main=[0,0];lower=[0,0];stream=[0,0];sweep=0;depth=0
    pin=0;pend=0;pend_y=0;pend_drop=0;eyeX=0;eyeZ=0
    orb_pos=[(0,0,0,0)]*3
    twist=0;roll=0;latitude_tilt=0;fold=0;charge=0
    if state=='idle':
        yaw=8*v;blink=pulse(.18,.021)+pulse(.705,.021);spin=13*w
    elif state=='working':
        yaw=14*w;bank=7*w;pitch=6+4*v;flap=12*v;spin=38*w;drift=.097*w
        lower=[9*sin(2*a-.52),9*sin(2*a+.52)];twist=-41*v
    elif state=='thinking':
        spin=-360*t;tilt=21*w;bank=8+3*w;yaw=-12+8*v;pitch=-8+2*w;blink=pulse(.28,.035)
        twist=720*t;latitude_tilt=17*w;eyeX=.032*v
    elif state=='tool_running':
        spin=360*t;pitch=12+5*v;gaze=.73;flap=16*sin(3*a);yaw=17*v;altitude=.057*v;tilt=-17
        twist=-720*t;lower=[-8*sin(3*a-.7),-8*sin(3*a-.7)];charge=.5-.5*cos(3*a)
    elif state=='waiting':
        bank=-13+4*w;pitch=-3;flap=-12+6*v;blink=pulse(.37,.037)+pulse(.46,.029);spin=9*v
        altitude+=.103
    elif state.startswith('approval'):
        hold=state=='approval_hold';lock=1 if hold else 1-(1-t)**3*cos(2.7*pi*t)
        altitude=.158*lock+(.032*w if hold else 0);flap=-14*lock;tilt=13*lock;pitch=-5*lock
        spin=0 if hold else 85*(1-lock);yaw=drift=bank=0;gaze=1+.24*lock;radius=1+.11*lock
        # The navigation star remains fixed while the inner gimbal breathes.
        if hold:
            latitude_tilt=6*q;twist=-9*q
            lower=[-6*q,-6*q];stream=[3*q,-3*q]
    elif state=='approved':
        pitch=23*pulse(.37,.225)-7*pulse(.66,.22);altitude=.144*q;blink=pulse(.37,.096);spin=52*w;flap=17*v;nod=17*q
    elif state=='success':
        turn=360*(.5-.5*cos(pi*min(1,max(0,(t-.13)/.67))))
        altitude=.413*pulse(.474,.316)-.126*pulse(.11,.11);bank=16*w;spin=-turn;flap=25*v;radius=1+.18*q;pitch=-11*v
    elif state=='failed':
        altitude=-.077*q;pitch=17*q-14*pulse(.14,.13);gaze=1-.64*q;spin=20*sin(a*4)*q;flap=20*q;bank=17*q;radius=1-.21*q
    elif state=='offline':
        gaze=.4+.33*pulse(.72,.046);flap=23+4*w;bank=-10;altitude=-.021+.035*w;spin=29*v;radius=.88
        seek=pulse(.248,.19)-pulse(.682,.154)
        yaw=21*seek;eyeX=.042*seek;nod=8*abs(seek)
        latitude_tilt=18*seek;twist=-42*seek
        main=[-13*max(0,seek),-13*max(0,-seek)]
    elif state=='sleep':
        gaze=.087;flap=38+3*q;pitch=13;bank=5;altitude=-.161+.042*q;tilt=-21;spin=4*w;radius=.73
        # Nest the tips and tuck the pendant up into the lower drive.
        fold=21+4*q;sweep=29+4*q;nod=3*q
        lower=[12+6*q,12+6*q];pend_drop=-.064-.023*q
        latitude_tilt=-11+5*q;drift=.008*w
        stream=[-8*pulse(.314,.289),9*pulse(.647,.321)]
    elif state=='working_1':
        left=hold(.052,.51,.159);right=hold(.401,.906,.17)
        main=[29*left,23*right];lower=[-28*right,-22*left]
        bank=11*left-11*right;drift=.088*(right-left)
        pitch=7*q;yaw=19*(right-left);spin=55*(right-left)
        eyeX=.043*(right-left);blink=pulse(.45,.034)
    elif state=='working_2':
        read=hold(.081,.912,.201);mark=pulse(.277,.096)+pulse(.652,.126)
        pitch=-9*read;tilt=24*read;spin=-83*read+41*mark
        twist=172*read-114*mark;latitude_tilt=26*read
        radius=1+.14*read;gaze=1-.32*read;eyeZ=.046*read
        flap=12*read;sweep=-11*mark;pend=23*mark
    elif state=='working_3':
        dip=hold(.061,.894,.252);scan=sin(1.5*a)*dip
        altitude=-.191*dip;pitch=12*dip;gaze=1-.34*dip
        drift=.156*scan;bank=7*scan;tilt=-17*dip;spin=28*scan
        flap=16*dip;lower=[12*scan,-12*scan];eyeX=.053*scan
        pend=-14*scan;pend_drop=-.072*dip
    elif state=='thinking_1':
        seek=hold(.068,.92,.192);lock=pulse(.66,.158)
        spin=127*seek-96*lock;twist=-164*seek+92*lock
        radius=1+.16*lock;tilt=18*seek;pin=2*lock
        pitch=-13*seek+9*lock;yaw=-17*seek+19*lock
        eyeX=-.042*seek+.052*lock;eyeZ=.041*seek;blink=pulse(.73,.043)
        bank=11*seek;main=[-15*seek,8*seek]
    elif state=='thinking_2':
        fan=hold(.066,.923,.245);swing=sin(1.5*a)*fan
        spin=181*fan;twist=-349*fan;latitude_tilt=56*fan
        tilt=14*swing;radius=1+.18*fan;roll=23*swing
        bank=-11*fan;pitch=-6*fan;flap=37*fan
        drift=.09*swing;gaze=1-.41*fan;eyeX=.04*swing
    elif state=='thinking_3':
        peek=hold(.071,.928,.193);arc=sin(2*a)*peek
        pend=31*arc;pend_y=-21*peek;pend_drop=.121*peek
        pitch=19*peek;yaw=-21*arc;eyeX=-.046*arc;eyeZ=-.049*peek
        blink=pulse(.697,.043);main=[-14*peek,21*peek]
        bank=12*peek;altitude=.16*peek;spin=22*arc
    elif state=='tool_running_1':
        lift=[pulse(c,.187) for c in (.22,.395,.57,.745)]
        main=[34*lift[0],39*lift[2]];lower=[-34*lift[1],-31*lift[3]]
        stream=[27*lift[1],-27*lift[3]];sweep=17*q
        bank=12*(lift[1]-lift[3]);pitch=8*q;spin=-90*sum(lift)
        drift=.16*(lift[2]-lift[0]);gaze=1-.23*q;charge=sum(lift)
    elif state=='tool_running_2':
        latch=hold(.141,.839,.113);impact=pulse(.539,.087)
        spin=360*ease((t-.038)/.49);twist=-720*ease((t-.088)/.45)
        latitude_tilt=14*latch;tilt=12*latch;radius=1+.16*latch-.18*impact
        altitude=.131*latch-.093*impact;flap=-17*latch+24*impact
        pitch=11*latch;blink=.91*impact;pin=1.6*impact;pend_y=17*impact
    elif state=='tool_running_3':
        left=pulse(.249,.149);right=pulse(.702,.162)
        main=[-19*left,-19*right];lower=[23*left,23*right]
        yaw=21*(right-left);bank=7*(left-right);eyeX=.049*(right-left)
        spin=-68*left+68*right;tilt=-16*q;drift=.08*(left-right)
        for i,s in enumerate((-1,1)):
            u=t-.433*i;fly=ease((u-.189)/.29)
            orb_pos[i]=(s*(1.131+.751*fly),-.51,.32-.51*fly,hold(.083+.433*i,.514+.433*i,.082))
    elif state=='life_1':
        # Four individual hinges catch up one after the other.
        open_=[hold(.046+i*.104,.752+i*.072,.157) for i in range(4)]
        main=[-18*q+59*open_[0],-18*q+59*open_[2]]
        lower=[-32*open_[1],-35*open_[3]]
        stream=[-21*open_[1],25*open_[3]];sweep=-17*q
        altitude=.23*q;pitch=-7*q;bank=12*w;spin=89*q;twist=-167*q
        blink=.98*pulse(.529,.159)
    elif state=='life_2':
        shade=hold(.066,.936,.199);turning=sin(1.5*a)*shade
        main=[-38*shade,19*shade];lower=[24*shade,-16*shade]
        sweep=-36*shade;bank=21*shade;pitch=-9*shade;yaw=22*turning
        eyeX=.053*turning;eyeZ=.039*shade;gaze=1-.39*shade
        tilt=21*shade;spin=-29*shade
    elif state=='life_3':
        brush=pulse(.298,.134)+.72*pulse(.583,.112)
        swing=sin(3*a)*hold(.233,.946,.114)
        lower=[49*brush,-23*brush];main=[11*brush,0];pend=32*swing
        bank=12*brush;pitch=14*q;eyeX=-.034*brush;eyeZ=-.037*q
        altitude=.101*q;stream=[23*brush,-21*swing]
    elif state=='life_4':
        gaze_up=hold(.145,.884,.223);follow=sin(1.25*a)*gaze_up
        altitude=.189*gaze_up;pitch=-17*gaze_up;eyeZ=.038*gaze_up
        eyeX=.059*follow;yaw=22*follow;bank=-8*follow
        spin=-122*follow;pin=1.14*gaze_up;tilt=23*gaze_up
        flap=24*gaze_up;pend_y=21*gaze_up
        orb_pos[0]=(1.34*follow,.1,1.255+.159*follow,gaze_up)
    elif state=='life_5':
        yawn=hold(.077,.847,.278);catch=pulse(.816,.127)
        altitude=.022*yawn+.134*catch;blink=.96*yawn
        pitch=-19*yawn+16*catch;bank=12*yawn-7*catch
        radius=1-.239*yawn+.127*catch;flap=-27*yawn+31*catch
        spin=21*w;tilt=-23*yawn;lower=[12*catch,-27*yawn]
    elif state=='life_6':
        skip=pulse(.27,.181)+.69*pulse(.694,.17)
        drift=.254*w;bank=-16*w;altitude=.142*q-.183*skip
        yaw=21*v;pitch=11*v;flap=-16*skip+12*q;spin=47*w
        sweep=24*q;depth=.153*v;pend=19*w
    elif state=='life_7':
        hug=hold(.128,.904,.197);shiver=sin(5*a)*pulse(.564,.276)
        main=[-38*hug+8*shiver,-29*hug+9*shiver];lower=[27*hug,31*hug]
        sweep=47*hug;fold=31*hug;tilt=-23*hug;radius=1-.19*hug
        pitch=12*hug;bank=-8*hug+3*shiver;blink=.93*hug
        stream=[25*hug,-25*hug]
    elif state=='life_8':
        orbit=hold(.077,.923,.23)
        pend=32*orbit*w;pend_y=29*orbit*cos(a);pend_drop=.117*orbit
        stream=[37*sin(a+.7)*orbit,37*sin(a-.7)*orbit]
        turn=57*q;bank=16*w;altitude=.235*orbit;pitch=16*q
        yaw=-36*q;spin=-126*orbit;flap=16*w
    elif state=='touch_head':
        tap=pulse(.177,.163);after=pulse(.484,.196);wiggle=sin(3*a)*q
        altitude=-.145*tap+.137*after;tilt=-29*tap+18*after
        spin=31*wiggle;radius=1-.17*tap+.13*after;pin=1.9*after
        blink=.93*pulse(.353,.294);flap=16*tap-12*after;bank=9*wiggle
    elif state=='touch_body':
        expand=hold(.072,.86,.27);ripple=sin(2*a)*expand
        depth=.233*expand;pitch=-13*expand;nod=9*ripple;radius=1+.169*ripple
        altitude=.189*expand;main=[19*ripple,19*ripple]
        lower=[-23*sin(2*a-.74)*expand]*2;tilt=23*ripple
        gaze=1+.24*expand;charge=.84*expand
    elif state=='touch_side':
        catch=hold(.073,.841,.188);spring=pulse(.639,.152)
        bank=-19*catch+11*spring;drift=.169*catch;main=[22*catch,-26*catch]
        lower=[-21*catch,28*catch];yaw=24*catch;eyeX=.047*catch
        tilt=13*catch;spin=-61*catch;blink=pulse(.553,.071)
    elif state=='touch_repeat':
        shy=hold(.062,.906,.165);peek=pulse(.681,.192)
        main=[-35*shy,-31*shy+32*peek];lower=[27*shy,27*shy]
        fold=24*shy;sweep=51*shy;pitch=14*shy-18*peek;bank=17*shy
        blink=.97*shy-.93*peek;eyeX=.044*peek;radius=1-.219*shy
        drift=-.121*shy+.217*peek;spin=54*shy
        # Retreat behind one vane before popping out over the other.
        depth=.149*shy-.35*peek;altitude=-.026*shy+.231*peek
        yaw=-22*shy+47*peek;nod=-8*peek
    elif state=='drag':
        lofted=ease(t/.258);swing=sin(2*a)*lofted*(1-t)
        altitude=.193*lofted;drift=.063*swing;pitch=12*lofted
        bank=11*lofted+11*swing;yaw=13*swing
        flap=34*lofted;lower=[24*lofted]*2;pend=23*swing;pend_drop=.093*lofted
        tilt=-19*lofted;spin=31*swing;eyeZ=-.047*lofted
    elif state=='land':
        fall=1-ease(t/.385);cushion=pulse(.344,.259);rebound=pulse(.664,.237)
        altitude=.193*fall-.197*cushion+.098*rebound;drift=0
        pitch=12*fall+7*cushion-6*rebound;bank=11*fall-9*cushion+4*rebound
        flap=34*fall-23*cushion+18*rebound;lower=[24*fall+19*cushion]*2
        pend_drop=.093*fall-.063*cushion;tilt=-19*fall+16*cushion
        spin=21*q;eyeZ=-.047*fall;blink=.88*cushion;radius=1+.14*cushion
    elif state=='success_1':
        offer=hold(.113,.889,.202);reach=ease((t-.287)/.425)
        orb_pos[0]=(-.343+.66*reach,-.72-.93*reach,-.6+.411*reach,1.65*offer)
        altitude=.143*offer;pitch=11*offer;eyeZ=-.039*offer;bank=10*w
        lower=[33*offer]*2;flap=23*offer;pin=.93*offer
        spin=-113*offer;twist=197*offer
    elif state=='success_2':
        flower=hold(.153,.87,.189);surge=pulse(.516,.284)
        radius=1+.176*flower;spin=183*flower;twist=-354*flower
        altitude=.211*surge;flap=37*flower;tilt=17*flower;charge=1.24*flower
        pitch=-12*flower;blink=.93*surge;pin=1.7*surge;lower=[-32*flower]*2
        for i in range(3):
            angle=i*pi/3+pi/6
            orb_pos[i]=(1.37*cos(angle)*surge,.41,.38+.92*sin(angle)*surge,1.17*surge)
    elif state=='failed_1':
        stumble=sin(3*a)*hold(.05,.70,.136);fall=hold(.327,.914,.199)
        spin=87*stumble;twist=-126*stumble;tilt=-19*fall+14*stumble
        latitude_tilt=-24*fall;bank=13*stumble-11*fall;pitch=13*fall
        gaze=1-.63*fall;main=[26*fall,-17*fall];altitude=-.106*fall
    elif state=='failed_2':
        lose=ease((t-.183)/.471);tug=pulse(.36,.185);look=hold(.214,.948,.213)
        orb_pos[0]=(1.13-.43*lose,-.326,.63-1.652*lose,1.4*hold(.043,.756,.105))
        altitude+=.131*look
        pitch=19*look;bank=17*look;yaw=17*look;eyeZ=-.054*look
        main=[13*look,-28*tug];lower=[-13*tug,37*look];gaze=1-.54*look
        radius=1-.16*look;spin=-52*look
    elif state=='wake':
        asleep=1-ease((t-.08)/.61);lift=pulse(.681,.269)
        gaze=1-.913*asleep+.14*lift;altitude=-.186*asleep+.174*lift
        pitch=13*asleep-8*lift;bank=5*asleep-9*lift;flap=38*asleep-14*lift
        radius=1-.27*asleep+.117*lift;tilt=-21*asleep;spin=65*lift
    elif state=='focus':
        lock=ease((t-.19)/.507);beat=pulse(.249,.198)
        altitude=.119*beat-.045*lock;pitch=11*lock-7*beat
        main=[-17*lock,6*beat-17*lock];lower=[14*lock]*2
        spin=95*lock;twist=-167*lock;gaze=1-.24*lock;eyeZ=-.029*lock
    elif state=='settle':
        returning=1-ease(t/.774);nod=pulse(.636,.246)*13
        altitude=-.09*q;pitch=11*returning;flap=-18*returning
        tilt=-15*returning;radius=1+.154*returning;spin=-78*returning
        blink=.96*pulse(.66,.136)
    elif state=='secret_1':
        orbit=hold(.046,.963,.212)
        for i in range(3):
            ang=a*1.74+i*tau/3
            orb_pos[i]=(1.537*cos(ang),1.217*sin(ang),.396*sin(ang+.5),1.36*orbit)
        yaw=26*orbit*cos(a*1.74);eyeX=.041*orbit*cos(a*1.74)
        altitude=.184*w+.159*max(0,-w);bank=16*v;pitch=8*w;main=[22*orbit]*2
        spin=-360*ease(t);twist=720*ease(t);latitude_tilt=31*orbit
    elif state=='secret_2':
        # A barrel roll about the viewing axis, with the dial staying upright.
        gather=hold(.059,.885,.234);swirl=ease((t-.116)/.731)
        bank=360*swirl;tilt=23*gather;spin=-360*swirl;twist=720*swirl
        altitude=.296*gather;drift=.235*sin(swirl*tau);yaw=-16*gather
        sweep=69*gather;flap=-29*gather;lower=[26*gather,22*gather];blink=.94*pulse(.496,.21)
        radius=1-.168*gather
    elif state=='secret_3':
        draw=hold(.052,.941,.21);flash=pulse(.738,.182)
        for i in range(3):
            appear=hold(.058+.136*i,.963,.14);u=ease((t-.096-.123*i)/.393)
            angle=i*tau/3+pi/2
            orb_pos[i]=(1.439*cos(angle)*u,-.871-.064*i,.129+1.052*sin(angle)*u,
                        (1.1+.71*flash)*appear)
        bank=14*w;pitch=-14*flash;eyeX=.049*w;gaze=1+.19*flash
        altitude=.163*draw;spin=116*draw;flap=24*draw-31*flash
        lower=[-21*flash]*2;pin=1.8*flash;charge=1.46*flash
    else:
        raise KeyError(state)
    setpose(body,(drift,depth,altitude),r=(pitch*.44,bank,turn))
    setpose(head,r=(pitch*.56+nod,bank*.24 if state!='secret_2' else 5*w,yaw))
    setpose(astro,r=(tilt,roll,spin),s=radius)
    setpose(latitude,r=(latitude_tilt,0,twist))
    setpose(star,s=1+.54*pin)
    setpose(pendant,p=(0,0,-pend_drop),r=(5*v+pend_y,6*w-.91*bank+pend if state!='secret_2' else 14*w,0))
    for i,moon in enumerate(moons):
        x,y,z,size=orb_pos[i]
        setpose(moon,p=(x,y,z),r=(0,48*w,0),s=max(1,size*1000))
    for i,s in enumerate((-1,1)):
        setpose(eyes[i],p=(eyeX,0,eyeZ),s=(1,1,max(.072,gaze-.94*blink)))
        setpose(wings[i],r=(5*w+sweep,s*(flap+main[i])-(bank*.39 if state!='secret_2' else 0),s*(5*v+fold)))
        setpose(fins[i],r=(5*v-sweep*.49,s*(9*sin(a+.7)-flap*.42+lower[i]),s*(4*w+fold*.38)))
        if state=='sleep':
            # The two streamers settle one after the other; the lamps breathe
            # once with the drive instead of the three fast navigation flashes.
            setpose(bands[i],r=(-6+4*q,stream[i],s*(8-4*q)))
            setpose(tips[i],s=.56+.31*q)
        else:
            setpose(bands[i],r=(7*v,7*w+stream[i]-(bank*.6 if state!='secret_2' else 0),s*9*v))
            setpose(tips[i],s=1+.18*sin(a*3+s*.48)+.48*charge)
