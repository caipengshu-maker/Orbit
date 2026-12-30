"""MOCHI – independently closing ceramic lames and a retractable chain tail.

The back and underside follow a common rolling radius. In the open pose, the
six lower plates move onto the centre line of the tail, where they telescope.
"""
from studio import *
from surfaces import loft
from parts import solid,compact,canopy
palette('#f6d8a3','#fff5de','#c57344','#9cfff4')
material('Malt','#69412f',.38,.32);material('Gilt','#edb876',.73,.225)
material('Bakelite','#301e21',.26,.245);material('Blush','#f16d56',.14,.33,.44)
material('Optic','#171521',.21,.145);material('Seal','#937061',.16,.49)
root=joint('MochiRoot');drum=joint('Gyroscope',root,(0,0,1.061));belly=joint('Cushion',drum)
ball(belly,'Malt',(0,0,-.04),(.879,.952,.887))
ball(belly,'secondary',(0,-.419,-.147),(.741,.62,.635))
for j,r in enumerate((.44,.404,.32)):
    box(belly,'primary',(0,-.937+j*.077,-.418-j*.094),(r*2,.177,.143),.067,(-29,0,0))
head=joint('Puff',drum,(0,-.805,.115))
# The head is deliberately broad at the crown and tucked at the jaw.
loft(head,'secondary',[(-.526,.244,.273,-.025,0),(-.48,.45,.368,-.032,0),(-.37,.664,.472,-.031,0),(-.147,.774,.54,.009,0),(.09,.757,.51,.011,0),(.25,.669,.446,.034,0),(.363,.468,.298,.048,0),(.4,.17,.15,.046,0)],.81)
loft(head,'accent',[(.17,.751,.489,.046,0),(.232,.759,.483,.041,0),(.313,.669,.434,.024,0),(.401,.494,.371,.04,0),(.439,.222,.221,.066,0)],.76)
loft(head,'primary',[(.209,.766,.503,.027,0),(.31,.696,.465,.026,0),(.431,.59,.374,.02,0),(.485,.401,.264,.037,0),(.503,.165,.113,.042,0)],.82)
visor=joint('BeanVisor',head,(0,-.358,-.066),(90,0,0))
loft(visor,'Malt',[(-.124,.651,.348,0,0),(-.024,.723,.366,0,0),(.109,.667,.351,0,0),(.195,.571,.282,0,0)],.716)
loft(visor,'Optic',[(.039,.688,.339,0,0),(.132,.616,.312,0,0),(.195,.51,.279,0,0),(.242,.357,.231,0,0),(.266,.203,.167,0,0),(.274,.101,.074,0,0)],.71)
# Tapered muzzle, split ceramic seam and a small wet nose.
snout=joint('Sniff',head,(0,-.525,-.287),(0,0,0))
canopy(snout,'secondary',[(.178,.222,.132),(.059,.279,.168),(-.069,.259,.15),(-.212,.181,.115,.015),(-.3,.094,.078,.03)],.84)
ball(snout,'Bakelite',(0,-.293,.047),(.114,.083,.068))
ball(snout,'Gilt',(-.034,-.364,.073),(.029,.009,.011))
eyes=[];blush=[];ears=[];feet=[];covers=[]
for side in (-1,1):
    s='R' if side==1 else 'L'
    eye=joint('BeanEye'+s,head,(side*.301,-.617,-.047),(0,0,side*13));eyes.append(eye)
    ball(eye,'eye',(0,0,0),(.077,.031,.102));ball(eye,'light',(-.015,-.022,.027),(.031,.014,.042))
    cheek=joint('Peach'+s,head,(side*.424,-.566,-.172),(0,0,side*22));blush.append(cheek)
    ball(cheek,'Blush',(0,0,0),(.087,.027,.033))
    ear=joint('Cup'+s,head,(side*.565,-.003,.251),(6,side*23,0));ears.append(ear)
    for mat,y,radius,d in [('Malt',.014,.179,.138),('accent',-.024,.171,.135),('Gilt',-.095,.123,.03),('primary',-.119,.092,.028)]:
        cyl(ear,mat,(0,y,.064),radius,d,(90,0,0),min(.035,d*.4),32)
    # These caps close the polar openings when the animal rolls up.
    cyl(drum,'Malt',(side*.829,0,0),.38,.267,(0,90,0),.057)
    bearing=joint('Bearing'+s,drum,(side*.826,0,0),(0,side*90,0))
    cap=joint('Hub'+s,bearing);covers.append((bearing,cap))
    for mat,z,r,d in [('Malt',0,.537,.141),('accent',.062,.489,.11),('primary',.102,.43,.1),('Gilt',.149,.337,.024),('secondary',.162,.3,.041)]:
        cyl(cap,mat,(0,0,z),r,d,b=min(d*.475,.056),n=48)
    ring(cap,'Seal',(0,0,.195),.171,.018)
    ring(cap,'Gilt',(0,0,.174),.277,.012,name='Porcelain keyline')
    for i in range(3):
        a=tau*i/3+pi/3
        box(cap,'Gilt',(.233*sin(a),.233*cos(a),.182),(.039,.047,.015),.007,
            (0,0,-degrees(a)+45),'Enamel lozenge')
    for j in range(3):
        b=j*tau/3;cyl(cap,'accent',(.088*sin(b),.088*cos(b),.195),.047,.026,b=.011,n=16)
        cyl(cap,'Malt',(.38*sin(b),.38*cos(b),.143),.026,.016,b=.006,n=16)
    for front in [1,-1]:
        f=joint(('Dig' if front>0 else 'Heel')+s,drum,(side*.536,-front*.467,-.848));feet.append(f)
        ball(f,'Malt',(0,.055,.137),(.197,.204,.234))
        ring(f,'Gilt',(0,.015,.084),.205,.027)
        box(f,'Bakelite',(0,-.039,-.144),(.427,.538,.138),.064)
        box(f,'accent',(0,-.016,-.065),(.453,.542,.181),.081)
        ball(f,'primary',(0,.012,.012),(.223,.262,.163))
        for j in [-1,0,1]:
            ball(f,'secondary',(j*.135,-.242+.034*abs(j),-.079),(.073,.158 if front==1 else .112,.075),(16,0,j*5))

def plate(parent,name,r0,r1,half,mat,offset):
    """A crowned band of a sphere with rolled edges; the overlap points aft."""
    vertices=[];faces=[];rows=29;cols=9
    for outer,r in enumerate((r0,r1)):
        for row in range(rows):
            a=radians(60)*(2*row/(rows-1)-1)
            for col in range(cols):
                b=radians(offset+half*(2*col/(cols-1)-1)-6.4*cos(a*2.15))
                vertices.append((r*sin(a),-r*sin(b)*cos(a),r*cos(b)*cos(a)-1.034))
                if row and col:
                    n=len(vertices)-1;f=(n-cols-1,n-1,n,n-cols);faces.append(f if outer else f[::-1])
    N=rows*cols
    for i in range(cols-1):
        j=N-cols+i;faces.extend([(i,i+1,N+i+1,N+i),(j,j+N,j+1+N,j+1)])
    for i in range(0,N-cols,cols):
        j=i+cols-1;faces.extend([(i,i+N,i+cols+N,i+cols),(j,j+cols,j+cols+N,j+N)])
    obj=solid(parent,mat,name,vertices,faces)
    bevel=obj.modifiers.new('Kiln lip','BEVEL');bevel.width=.017;bevel.segments=3;bevel.limit_method='ANGLE'
    obj.modifiers.new('Glaze','WEIGHTED_NORMAL').keep_sharp=True

scales=[]
for i in range(12):
    scale=joint('Lamella%02d'%i,drum);scales.append(scale)
    plate(scale,'Kiln%02d'%i,.978,1.04,14.68,'primary' if i not in (0,5,10) else 'secondary',0)
    plate(scale,'Lip%02d'%i,.951,1.018,2.14,'accent',-15.68)
    if i in (0,3,6,9):
        for x in (-.101,0,.101):
            box(scale,'Gilt',(x,.094,.003),(.044,.12 if x==0 else .072,.032),.014,(-5,0,0))
# Overlapping inner vertebrae keep the flexible tail visibly connected when open.
vertebrae=[joint('Vertebra'+str(i),drum) for i in range(5)]
for v in vertebrae:ball(v,'Malt',(0,0,-.132),(.38,.374,.265))
anchors(root,head,(0,-.62,0),belly,(0,0,0),2.27)
compact(root)
SECONDARY=['CupL','CupR'];EYES=['BeanEyeL','BeanEyeR']
LIP=[Vector((r*sin(a),-r*sin(b)*cos(a),r*cos(b)*cos(a)-1.034))
     for a in [radians(-60+5*j) for j in range(25)]
     for r in (.95,1.041)
     for b in [radians(c-6.4*cos(a*2.15)) for c in (-17.85,-8,0,8,14.7)]]

def armour(i,curl,ripple,fan,sweep,raise_tail,peek):
    a=49-i*30
    if i<=5:
        tuck=curl;angle=a+fan*(.72-i*.28)+ripple*3-peek*(12 if i==0 else 0)
        r=1.034+.045*ripple+.022*fan/14
        y=-r*sin(radians(angle));z=r*cos(radians(angle));x=0.;k=1.
    else:
        # The proximal ring closes first. Adjacent joints keep 1/12-turn pitch at lock.
        j=i-6;u=j/5;arc=-18-32*u+raise_tail*(u+.31)
        tuck=max(0,min(1,(curl-.019*j)/.905));tuck=tuck*tuck*(3-2*tuck)
        # Bend at the knuckles. A sideways turn shortens the projected tail;
        # the end plate must not slide out in a straight line past the socket.
        flex=radians(sweep*2.66*u)
        length=.237*j-.007*j*j
        x=length*sin(flex)*(1-tuck)
        y0=.998+length*cos(flex);z0=.152-.075*j-.008*j*j+raise_tail*.012*u
        # Lames slide towards the hub *before* rounding the knee, so the tip
        # never crosses through the torso or the ground plane.
        # Slide all six lower lames together, giving the muzzle a clear
        # aperture below the equator before the head starts to extend.
        close=a+peek*(5+j*10.4)
        theta=atan2(-y0,z0)*(1-tuck)+radians(close)*tuck
        radius=1.034+(hypot(y0,z0)-1.034)*max(0,1-tuck*3.1)
        y=-radius*sin(theta);z=radius*cos(theta)
        orient=min(1,tuck*3.1)
        angle=arc*(1-orient)+degrees(theta)*orient+5*ripple
        k=(.859-.111*j)*(1-tuck)+tuck
    return (x,y,z),(angle,(-.31*sweep if i>=6 else 0)*(1-tuck),0),k

# Keep a real open bind pose. Animation data is relative to these same mounts.
for i,scale in enumerate(scales):
    loc,rot,k=armour(i,0,0,0,0,0,0);scale.location=loc;scale.rotation_euler=rad(rot);scale.scale=(k,)*3
    if i>=7:
        vertebrae[i-7].location=loc;vertebrae[i-7].scale=(k,)*3

def position(obj,loc,rot,k):
    base,r,s=BASE[obj];POSES[obj]=(Vector(loc),Vector(rad(rot)),Vector((k,k,k)))

LABELS={
 'idle':'鼻尖问风','working':'覆甲巡读','thinking':'单眼数鳞','tool_running':'刨土找线','waiting':'侧盖微开',
 'approval_enter':'拱起示意','approval_hold':'抬鼻静候','approved':'额甲轻碰','success':'成球弹起','failed':'缩脸护鼻','offline':'尾椎探测','sleep':'背甲合眠',
 'working_1':'收拢散页','working_2':'匍匐查缝','working_3':'小步搬运','thinking_1':'侧压听针','thinking_2':'顺次量角','thinking_3':'立甲凝望',
 'tool_running_1':'交爪筛砂','tool_running_2':'尾锤落印','tool_running_3':'压爪绞盘',
 'life_1':'开甲晒背','life_2':'前爪擦鼻','life_3':'倚壳打盹','life_4':'伸腰撑盖','life_5':'卷尾挠痒','life_6':'闻到糖了','life_7':'单爪试温','life_8':'抱鼻摇摆',
 'touch_head':'缩颈眯眼','touch_body':'开合护盖','touch_side':'尾梢挡手','touch_repeat':'害羞抱成球','drag':'四爪内收','land':'滚晃立稳',
 'success_1':'开甲露笑','success_2':'转盖庆功','failed_1':'伏地埋脸','failed_2':'尾巴打滑',
 'wake':'先露鼻尖','focus':'撑爪前倾','settle':'收拢肩甲','secret_1':'合甲滚一圈','secret_2':'开缝偷看','secret_3':'不倒翁起身'
}
LENGTHS={'life_3':5.2,'life_8':4.6,'secret_1':5.6,'secret_2':6,'secret_3':5.3}

def pose(state,t):
    def rise(a,b):return .5-.5*cos(pi*min(1,max(0,(t-a)/(b-a))))
    def p(at,span):return .5+.5*cos(pi*min(1,abs(t-at)/span))
    def hold(a,b,c,d):return rise(a,b)-rise(c,d)
    a=tau*t;w=sin(a);h=sin(2*a);b=sin(pi*t)**2
    curl=peek=fan=sweep=raise_tail=ripple=phase=turn=lift=lean=bank=yaw=nod=roll=blink=wink=flush=spin=hub=cap=sniff=fold=gx=0.
    height=.011*w;face=1.;tuck=0.;step=[0.]*4;dig=[0.]*4
    if state=='idle':
        sniff=4*h+11*p(.34,.051)+8*p(.46,.052);nod=4*w-7*p(.377,.18);yaw=9*sin(a-.3);roll=-6*p(.72,.16)
        blink=p(.6,.028)+p(.854,.021);sweep=7*w;gx=.025*p(.347,.126);ripple=.21
    elif state=='working':
        yaw=12*w;nod=7+5*h;ripple=.75;fan=4*h;step[2]=.061*p(.734,.147);hub=16*w;blink=p(.435,.047)
    elif state=='thinking':
        wink=.83*p(.324,.223);nod=-11+4*w;roll=12*h;yaw=13*cos(a);hub=-22*w;gx=.034*sin(3*a);sweep=6*w
    elif state=='tool_running':
        z=p(.272,.23)+p(.68,.172);step[2]=.188*z;dig[2]=-.19*h*z;lean=5*z;nod=11+5*w;hub=38*h;sweep=8*h;face=.84
    elif state=='waiting':
        roll=10+3*w;nod=-6;yaw=8;cap=.036+.016*h;hub=14*w;fold=9*w;blink=p(.41,.045)
    elif state.startswith('approval'):
        held=state=='approval_hold';q=1 if held else rise(.088,.61);r=1 if held else rise(.286,.942)
        fan=11*q;lean=-4*r;nod=-11*r;sniff=12*q;face=1+.154*q;blink=p(.59,.057) if held else 0
        height=.034*q+(.009*w if held else 0);flush=.39*r;cap=.021*q
    elif state=='approved':
        nod=19*p(.425,.22)+7*p(.711,.148);lean=6*b;fan=15*p(.205,.182);height=-.077*p(.526,.245);blink=p(.424,.115);hub=42*b
    elif state=='success':
        curl=hold(.006,.314,.559,.816);lift=.327*p(.438,.185)+.076*p(.731,.104);bank=24*h*b;fan=19*p(.829,.104)
        flush=b;height=-.092*p(.166,.136);sweep=9*h;face=1+.2*p(.831,.17)
    elif state=='failed':
        tuck=.63*b;nod=27*b;fold=39*b;wink=b;step[2]=.19*b;dig[2]=-.111*b;lean=6*b;face=1-.6*b;fan=-7*b
    elif state=='offline':
        lock=p(.29,.082)+.71*p(.48,.07);scan=hold(.053,.244,.598,.872)
        yaw=31*scan*w;nod=8+9*lock;roll=-9;face=.58+.231*p(.67,.086);sweep=-13*w;raise_tail=9*h
        cap=.12*scan-.076*lock;hub=53*scan-32*lock;fold=-19*p(.55,.164);blink=lock
    elif state=='sleep':curl=1;face=.07;bank=2*w;hub=3*w;height=.005*w
    elif state=='working_1':
        left=p(.232,.179);right=p(.533,.227);finish=p(.806,.118)
        step[0]=.174*left;dig[0]=-.193*left;step[2]=.214*right;dig[2]=-.175*right
        nod=11*(left+right)+17*finish;yaw=23*(right-left);hub=55*(left-right);fan=13*finish;sniff=-17*finish;lean=6*finish
    elif state=='working_2':
        c=hold(.06,.24,.741,.96);height=-.121*c;lean=9*c;nod=13*c;yaw=23*c*w;sniff=11*h;fan=-7*c;face=1-.33*c;blink=p(.521,.051)
        sweep=-9*w;gx=.029*cos(a)*c
    elif state=='working_3':
        for i in range(4):
            k=p(.154+.23*i,.16);step[(i*3)%4]=.148*k;dig[(i*3)%4]=-.18*k*cos(2*a)
        bank=6*h;nod=-9*b;fold=13*w;sweep=11*w;hub=83*w;blink=p(.827,.054)
    elif state=='thinking_1':
        c=hold(.045,.255,.672,.917);bank=14*c;roll=19*c;hub=29*c+22*h*c;cap=.098*c;nod=8*c;face=1-.657*c;wink=c;step[0]=.126*c;raise_tail=10*c
    elif state=='thinking_2':
        c=hold(.086,.272,.82,.964);hub=120*(rise(.103,.224)+rise(.36,.49)+rise(.622,.754));yaw=-21*c+13*h;nod=-14*c
        fan=18*c;ripple=c;phase=a;gx=.039*cos(3*a)*c;blink=p(.323,.041)+p(.776,.046);sniff=9*h
    elif state=='thinking_3':
        c=hold(.041,.282,.717,.954);fan=19*c;roll=17*c;hub=-43*c;gx=.046*c*w;wink=p(.62,.148);face=1-.49*c
        nod=-21*c+9*p(.584,.19);step[2]=.22*c;dig[2]=-.14*c;fold=-23*c;raise_tail=22*p(.5,.316)
    elif state=='tool_running_1':
        for j in (0,2):
            q=sin(3*a+pi*j/2);step[j]=(.164+.113*q)*b;dig[j]=-.191*b*cos(3*a+pi*j/2)
        height=-.034*b;bank=8*sin(3*a)*b;lean=-7*b;roll=8*h;face=1-.37*b;hub=46*h;fan=6*b
    elif state=='tool_running_2':
        lift_tail=hold(.043,.259,.346,.482)+.42*hold(.493,.59,.642,.756);impact=p(.526,.083)+.48*p(.779,.079)
        raise_tail=39*lift_tail-18*impact;lean=11*lift_tail-7*impact;nod=-11*lift_tail+18*impact;blink=impact;sweep=8*b
        height=-.097*impact;fan=19*impact;ripple=b;phase=-a*2;hub=-31*impact;yaw=24*b
    elif state=='tool_running_3':
        up=p(.172,.13)+p(.505,.123);press=p(.32,.137)+p(.658,.14)
        step[0]=step[2]=.217*up;dig[0]=dig[2]=-.183*up;lean=-7*up+11*press;height=-.102*press
        hub=-180*(rise(.213,.377)+rise(.548,.716));cap=.142*press;nod=13*press;blink=.75*press;raise_tail=21*press
    elif state=='life_1':
        c=hold(.058,.289,.658,.961);fan=22*c;cap=.127*c;ripple=c;phase=-a*.5;nod=-16*c;face=1-.89*c;flush=c;raise_tail=17*c;sweep=9*h
    elif state=='life_2':
        c=hold(.044,.28,.774,.926);rub=(.5+.5*cos(3*a))*c;lean=7*c;nod=15*c;roll=-9*c;yaw=-24*c;face=1-.85*rub;sniff=-13*c
        step[0]=.439*c+.077*rub;dig[0]=-.52*c;fold=16*c;flush=c;sweep=-7*c
    elif state=='life_3':
        c=hold(.014,.375,.724,.863);j=p(.821,.086);bank=-15*c;roll=-14*c;nod=19*c-13*j;face=1-.93*c+.29*j;fold=29*c-17*j;hub=-22*c
        height=-.104*c+.044*j;tuck=.383*c;blink=p(.929,.038)
    elif state=='life_4':
        c=p(.376,.354);r=p(.713,.208);height=.056*c-.081*r;lean=-13*c+9*r;step[0]=step[2]=.136*c;nod=-15*c+11*r;fold=-21*c
        fan=16*c;raise_tail=21*r;hub=51*w;blink=p(.535,.123)
    elif state=='life_5':
        c=hold(.089,.308,.69,.952);sweep=14*c;raise_tail=21*c+9*h*c;hub=66*c*sin(3*a);cap=.077*c;yaw=38*c;roll=-13*c
        blink=p(.409,.126)+p(.671,.081);bank=9*c;flush=c;sniff=12*h*c
    elif state=='life_6':
        c=hold(.063,.186,.78,.96);sniff=26*sin(5*a)*c;lean=-7*c;nod=-14*c+5*h;gx=.03*h;face=1+.18*c;flush=.89*c;yaw=21*w;fold=21*h
    elif state=='life_7':
        touch=p(.22,.164)+.58*p(.451,.097);j=p(.608,.16);step[2]=.152*touch+.357*j;dig[2]=-.186*touch+.079*j
        nod=16*touch-17*j;blink=j;lean=-11*j;bank=-8*j;hub=24*touch-39*j;sweep=-11*j
    elif state=='life_8':
        c=hold(.041,.297,.69,.941);bank=11*h*c;lean=-12*c;roll=12*h*c;nod=25*c;face=1-.89*c;flush=c
        step[0]=step[2]=.694*c;dig[0]=dig[2]=-.688*c;fold=17*c;raise_tail=24*c;sniff=-12*c
    elif state=='touch_head':
        tuck=.57*b;fold=39*b;nod=-14*b;roll=13*w;face=1-.92*b;flush=b;fan=17*b;sniff=21*b;raise_tail=13*b
    elif state=='touch_body':
        j=p(.231,.194);c=p(.595,.309);cap=.16*j;hub=73*j-54*c;fan=15*j-8*c;curl=.38*c;nod=-13*j;step[0]=.194*j;blink=c
    elif state=='touch_side':
        sweep=18*b;raise_tail=24*b;bank=-11*b;yaw=31*b;wink=p(.583,.212);roll=-9*b;sniff=12*w;fold=15*h
    elif state=='touch_repeat':
        shield=hold(.012,.176,.364,.58);curl=.89*hold(.352,.572,.733,.984);flush=b;face=1-.89*shield
        nod=16*shield;fold=28*shield;step[0]=step[2]=.761*shield;dig[0]=dig[2]=-.814*shield;hub=-62*curl
    elif state=='drag':
        c=rise(.009,.367);height=.154*c;lean=-7*c;step=[(.23+.084*sin(a+j*1.7))*c for j in range(4)];dig=[.096*c,0,.096*c,0]
        cap=.074*c;sniff=-22*c;fold=28*c;roll=9*h;tuck=.35*c;sweep=7*w;raise_tail=-16*c;hub=33*h
    elif state=='land':
        j=p(.174,.147);s=p(.409,.192);r=p(.624,.191);lift=.154*(1-rise(.0,.147))+.096*s;height=-.13*j-.053*r;bank=19*j-13*s+9*r
        hub=47*j-34*s;lean=7*j;blink=j;fan=16*j;raise_tail=12*s;nod=14*r
    elif state=='success_1':
        c=hold(.174,.373,.647,.899);fan=23*c;ripple=c;phase=2*a;cap=.127*c;flush=c;face=1-.84*c;lean=-14*c;nod=-15*c
        step[0]=.347*c;step[2]=.347*c;dig[0]=dig[2]=-.089*c;roll=12*w;lift=.113*p(.335,.169);sweep=11*h
    elif state=='success_2':
        c=hold(.027,.188,.767,.937);hub=720*rise(.108,.742);bank=16*h*c;cap=.156*c;wink=p(.741,.142);yaw=17*w;fan=12*c;step[2]=.284*p(.757,.16)
    elif state=='failed_1':
        c=hold(.134,.333,.748,.899);lean=14*c;height=-.133*c;nod=23*c;face=1-.9*c;fold=39*c;tuck=.211*c;raise_tail=16*c;hub=22*h*c
    elif state=='failed_2':
        j=p(.252,.199);s=p(.539,.265);sweep=-17*j+12*s;bank=19*j-12*s;step[3]=.241*j;dig[3]=.198*j;blink=j;nod=-16*j+12*s
        fold=18*s;face=1-.64*s;sniff=-17*s;hub=-64*j+28*s
    elif state=='wake':
        curl=1-rise(.085,.849);peek=p(.353,.291);sniff=26*peek;face=.07+.93*rise(.239,.608);blink=p(.716,.061);fan=13*p(.761,.163)
    elif state=='focus':
        c=rise(.067,.707);lean=7*c;nod=6*c;fan=14*b;step[2]=.156*b;dig[2]=-.136*b;cap=.049*b;hub=31*b;sniff=-11*c
    elif state=='settle':
        c=p(.572,.34);height=-.094*c;fold=28*c;fan=16*p(.226,.189)-8*c;blink=c;roll=-8*c;sweep=8*w;hub=-22*c
    elif state=='secret_1':
        curl=hold(.034,.293,.724,.945);turn=-360*rise(.303,.711);hub=128*p(.528,.24);lift=.075*p(.713,.104);bank=9*p(.763,.151)
        fan=19*p(.887,.079);face=1-.86*curl;flush=1-curl
    elif state=='secret_2':
        curl=1-rise(.693,.962);peek=.64*p(.166,.112)+hold(.312,.472,.747,.898);wink=peek;gx=.039*h
        sniff=16*peek;face=1-.85*curl+.77*peek;bank=-14*peek;hub=21*peek;flush=peek;fold=18*peek;yaw=18*peek*h
    elif state=='secret_3':
        curl=hold(.007,.168,.357,.738);bank=62*p(.361,.216)-33*p(.616,.146)+18*p(.754,.115)-8*p(.894,.086)
        step[2]=.251*p(.641,.183);step[0]=.197*p(.789,.105);hub=-97*b;nod=15*p(.782,.145);roll=13*p(.852,.123);blink=p(.701,.049)
    else:raise ValueError(state)
    # The lower seal retracts as the snout reappears. Presentation and physics
    # remain independent: only the drum may rotate; its payload turns with it.
    emerge=max(0,min(1,(peek-.56)/.44))
    emerge=emerge*emerge*(3-2*emerge)
    tucking=max(0,min(1,tuck+curl-.58*emerge))
    # When the drum tips over, its weight transfers onto the circular hub lip.
    angle=abs(radians(bank))
    hub_rise=max(0,(.912+cap)*sin(angle)+.54*cos(angle)-1.049-height)
    setpose(root,p=(0,0,lift+hub_rise))
    setpose(drum,p=(0,0,height),r=(lean+turn,bank,spin))
    gate=min(1,1.77*curl)
    setpose(belly,p=(0,.327*gate,.035*curl),s=1-.29*gate)
    setpose(head,p=(0,.624*tucking,-.048*tucking+.069*peek),r=(nod,roll,yaw),s=1-.363*tucking)
    setpose(snout,r=(sniff,0,0))
    for n,s in enumerate((-1,1)):
        setpose(eyes[n],p=(gx,s*.214*gx,0),s=(1,1,max(.075,face-.93*blink-(wink if n==1 else 0))))
        setpose(blush[n],s=(1+.195*flush,1,1+.691*flush))
        setpose(ears[n],r=(fold,fold*s*.31,0))
        bearing,disc=covers[n]
        setpose(bearing,p=(s*cap,0,0))
        setpose(disc,r=(0,0,s*hub))
    neutral=Euler(rad((lean+turn,bank,0))).to_matrix().transposed();d=Vector((0,0,height))
    for i,f in enumerate(feet):
        start=BASE[f][0];goal=neutral@(start+Vector((0,dig[i],step[i]))-d)
        retract=min(1,1.82*curl)
        target=goal.lerp(Vector((start.x*.77,start.y*.8,-.37)),retract)
        setpose(f,p=target-start,r=tuple(degrees(x)*(1-retract) for x in neutral.to_euler()),s=1-.42*retract)
    down=Euler(rad((lean+turn,bank,spin))).to_matrix().row[2].copy()
    for i,scale in enumerate(scales):
        u=curl
        loc,rot,k=armour(i,u,ripple*sin(a+phase-.88*i),fan,sweep,raise_tail,peek)
        if i>=6:
            # Keep the glazed rim on the safe side of the support plane,
            # including the short interval between telescoping and latching.
            up=Euler(rad(rot)).to_matrix().transposed()@down
            # Sample the convex meridians of the bent ceramic strip.
            limb=min(up.dot(v) for v in LIP) if up.z>-.97 else -1.041-1.034*up.z
            bottom=1.061+height+lift+hub_rise+down.dot(Vector(loc))+k*limb
            if bottom<.023:loc=Vector(loc)+down*(.023-bottom)
        position(scale,loc,rot,k)
        if i>6:position(vertebrae[i-7],Vector(loc)*(1-.55*u),rot,k*(1-.72*u))
