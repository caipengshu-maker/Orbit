"""Survey fox. 3D foot targets, sprung optical ears and a two-stage signal brush."""
from studio import *
palette('#ff6a22','#fff1d9','#375778','#5efbff')
material('pad','#324050',.22,.42);material('lens','#071221',.22,.19);material('signal','#ff5631',.3,.22,.55)
material('titanium','#d0c7bf',.81,.24)
material('glint','#bfe1f6',.4,.17,.12)

from surfaces import loft
root=joint('Root');body=joint('Suspension',root,(0,.085,1.04))
loft(body,'dark',[(-.43,.23,.42,0,0),(-.38,.37,.62,0,0),(-.26,.43,.72,0,0),(.14,.455,.77,.02,0),(.24,.36,.69,.01,0)])
loft(body,'secondary',[(-.17,.44,.74,0,0),(-.1,.475,.765,0,0),(.17,.47,.76,0,0),(.29,.435,.74,0,0),(.365,.33,.68,0,0),(.396,.25,.56,.03,0)])
box(body,'primary',(0,.25,.347),(.62,.77,.17),.083)
for j in range(4):box(body,'dark',(0,.06+j*.108,.431),(.35,.04,.017),.008)
cyl(body,'rubber',(0,-.56,.345),.338,.285,(18,0,0),.045)
cyl(body,'primary',(0,-.56,.335),.37,.143,(18,0,0),.03)
box(body,'dark',(0,-.886,.22),(.34,.116,.22),.055,(12,0,0))
for i in (-1,0,1):box(body,'eye',(i*.074,-.948,.225),(.042,.018,.095),.009,(12,0,0))
head=joint('Look',body,(0,-.645,.915),(-4,0,0))
loft(head,'secondary',[(-.58,.38,.29,-.025,0),(-.55,.625,.425,-.02,0),(-.48,.762,.519,-.005,0),(-.341,.835,.588,0,0),(.02,.826,.62,.01,0),(.26,.805,.595,.02,0),(.435,.75,.555,.025,0),(.54,.623,.433,.036,0),(.606,.458,.328,.038,0),(.62,.32,.25,.04,0)],.69)
# An uninterrupted ceramic cap and an optical window curved along both axes.
loft(head,'primary',[(.186,.823,.602,.02,0),(.234,.824,.603,.02,0),(.391,.788,.581,.025,0),(.516,.71,.535,.03,0),(.594,.61,.448,.034,0),(.645,.43,.34,.035,0),(.661,.26,.2,.035,0)],.68)
loft(head,'pad',[(.143,.826,.605,.02,0),(.17,.83,.608,.02,0),(.19,.823,.602,.02,0)],.69)
visor=joint('Optics',head,(0,-.405,-.035),(90,0,0))
loft(visor,'dark',[(-.09,.74,.42,0,0),(.07,.805,.479,0,0),(.14,.8,.475,0,0),(.224,.719,.429,0,0),(.26,.66,.39,0,0)],.68)
loft(visor,'lens',[(.131,.788,.451,0,0),(.196,.75,.443,0,0),(.25,.676,.402,0,0),(.281,.56,.36,0,0),(.305,.368,.271,0,0),(.315,.13,.14,0,0)],.64)
box(head,'secondary',(0,-.637,-.392),(.474,.247,.233),.113)
box(head,'rubber',(0,-.754,-.339),(.2,.088,.098),.04)
box(head,'steel',(0,-.797,-.32),(.077,.009,.012),.004)
ears=[];eyes=[];paws=[];hips=[];knees=[];smiles=[];cheeks=[]
for side in (-1,1):
    x=side
    suffix='L' if x<0 else 'R'
    ear=joint('Receiver'+suffix,head,(x*.496,.02,.414),(-9,x*16,x*8));ears.append(ear)
    def earshape(mat,z0,width,d,offset,top):
        loft(ear,mat,[(z0,width*.94,d,offset,0),(z0+.075,width,d,offset,0),(top-.19,width*.48,d*.72,offset+.015,0),(top-.05,.073,d*.57,offset+.015,0),(top,.025,d*.21,offset+.018,0)],.68)
    earshape('primary',0,.258,.149,.01,.786)
    earshape('dark',.098,.197,.054,-.126,.706)
    earshape('accent',.151,.153,.027,-.165,.628)
    box(ear,'eye',(0,-.191,.342),(.044,.022,.226),.011)
    cyl(ear,'titanium',(0,-.188,.495),.019,.019,(90,0,0),.005,16)
    for j in range(3):
        box(ear,'pad',(0,.166-j*.005,.277+j*.061),(.206-.02*j,.019,.022),.009)
    for j in (0,1):box(ear,'secondary',(.078*x,-.198,.216+.055*j),(.032,.016,.023),.006)
    for radius,w,m,dx in [(.228,.12,'rubber',.787),(.205,.12,'primary',.828),(.152,.041,'dark',.895),(.124,.036,'accent',.92),(.052,.034,'steel',.948)]:
        cyl(head,m,(x*dx,-.008,-.045),radius,w,(0,90,0),.012)
    ring(head,'eye',(x*.939,-.008,-.045),.115,.009,(0,90,0))
    eye=joint('Pupil'+suffix,head,(x*.336,-.717,-.016),(0,0,x*7));eyes.append(eye)
    ball(eye,'eye',(0,0,0),(.09,.035,.145));ball(eye,'light',(-.021,-.026,.044),(.036,.014,.053))
    smile=joint('Crescent'+suffix,head,(x*.336,-.725,-.041),(0,0,x*7));smiles.append(smile)
    wire(smile,'eye',[(-.105,0,-.013),(-.056,-.001,.044),(0,-.003,.062),(.057,-.001,.044),(.105,0,-.013)],.026)
    cheek=joint('Flush'+suffix,head,(x*.496,-.679,-.201),(0,0,12*x));cheeks.append(cheek)
    for j in (-1,0,1):box(cheek,'signal',(x*.057*j,0,0),(.027,.028,.059),.01,(0,18*x,0))
    # Twin brushed pivot collars surround a visible optical detent.
    ring(head,'titanium',(x*.893,-.008,-.045),.181,.012,(0,90,0))
    for i in range(3):
        a=(i-1)*.32
        box(head,'glint',(x*.95,-.008+.087*sin(a),-.045+.087*cos(a)),(.012,.011,.019),.004,(-degrees(a),0,0))
    box(head,'secondary',(x*.685,-.456,.349),(.085,.055,.166),.026,(0,24*x,33*x))
    for bolt in (-1,1):
        cyl(head,'steel',(x*.794,.256,bolt*.106-.03),.036,.049,(0,90,0),.006,16)
    # Quarter-turn lock at the acoustic pod and a split mounting collar.
    box(head,'pad',(x*.966,-.008,-.045),(.008,.021,.064),.003,(33*x,0,0),'Driver slot')
    ring(ear,'titanium',(0,.005,.088),.245,.012,name='Receiver ferrule').scale.y=.63
    for j in range(3):
        box(body,'accent',(x*.477,-.092+j*.084,.09),(.022,.037,.182),.009,(-20,0,0))
    for front in (1,-1):
        tag=('Fore' if front==1 else 'Hind')+suffix
        p=(x*.471,-front*.465,-.055);hip=joint('Link'+tag,body,p);hips.append(hip)
        for mat,dx,rad1,thick in [('dark',.008,.255,.219),('primary',.093,.22,.163),('secondary',.183,.152,.032),('dark',.207,.108,.019),('steel',.221,.056,.023)]:cyl(hip,mat,(x*dx,0,0),rad1,thick,(0,90,0),.016)
        for angle in (0,120,240):
            a=radians(angle)
            cyl(hip,'dark',(x*.198,.129*cos(a),.129*sin(a)),.013,.01,(0,90,0),.002,8,'Bearing bolt')
        box(hip,'dark',(x*.233,0,0),(.007,.017,.069),.003,(21*front,0,0),'Shoulder key')
        box(hip,'secondary',(.058*x,front*.09,-.183),(.291,.33,.467),.11,(22*front,0,0))
        knee=joint('Spring'+tag,hip,(.061*x,front*.148,-.369));knees.append(knee)
        cyl(knee,'rubber',(0,0,0),.141,.301,(0,90,0))
        cyl(knee,'accent',(x*.157,0,0),.09,.049,(0,90,0))
        cyl(knee,'steel',(x*.183,0,0),.039,.016,(0,90,0),.003,6,'Knee key')
        rod(knee,'steel',(0,0,-.01),(0,front*-.176,-.396),.088)
        box(knee,'dark',(0,-.122*front,-.249),(.22,.24,.25),.048,(-22*front,0,0))
        foot=joint('Paw'+tag,knee,(0,-.183*front,-.465));paws.append(foot)
        box(foot,'rubber',(0,-.051,-.094),(.409,.513,.115),.052)
        box(foot,'secondary',(0,-.047,.015),(.393,.479,.198),.087)
        box(foot,'primary',(0,-.204,-.002),(.385,.204,.145),.066)
        for j in (-1,1):box(foot,'rubber',(j*.068,-.302,-.023),(.022,.017,.079),.008)
        for j in range(3):
            box(foot,'rubber',(x*.195,.017-j*.055,-.006),(.014,.024,.046),.006,(18,0,0),'Breather')
tail=joint('Beacon',body,(0,.697,.014),(-58,0,0))
cyl(tail,'rubber',(0,0,.108),.139,.256)
ring(tail,'titanium',(0,0,.154),.138,.013)
loft(tail,'primary',[(.173,.124,.122,0,0),(.212,.158,.154,0,0),(.448,.202,.186,0,0),(.532,.189,.17,0,0)])
ball(tail,'pad',(0,0,.525),(.174,.161,.156))
tip=joint('Quill',tail,(0,0,.537),(12,0,0))
loft(tip,'primary',[(.04,.175,.156,0,0),(.068,.214,.2,0,0),(.233,.222,.207,0,0),(.276,.189,.186,0,0)])
ring(tip,'accent',(0,0,.265),.2,.025)
ring(tip,'eye',(0,0,.292),.194,.012)
loft(tip,'secondary',[(.28,.194,.182,0,0),(.372,.182,.15,0,0),(.565,.088,.079,-.031,0),(.618,.021,.018,-.067,0)])
anchors(root,head,(0,-.71,0),body,(0,0,.1),3.38)
from parts import compact
compact(root)

LABELS={
    'idle':'耳转目随','working':'循迹读风','thinking':'偏头分辨','tool_running':'试探踩键',
    'waiting':'悬爪问候','approval_enter':'竖耳前探','approval_hold':'守候回音','approved':'点头应答',
    'success':'腾空回旋','failed':'摇头伏耳','offline':'单耳搜台','sleep':'蜷颈守夜',
    'working_1':'贴地嗅线','working_2':'远近三点校准','working_3':'高低交错巡步',
    'thinking_1':'尾尖演算','thinking_2':'贴耳听地','thinking_3':'斜仰捕光',
    'tool_running_1':'交替扒沙','tool_running_2':'咬绳后拽','tool_running_3':'双爪盖印',
    'life_1':'四足伸懒腰','life_2':'侧头梳肩','life_3':'弓背抖水','life_4':'舔爪洗脸',
    'life_5':'踮脚看窗外','life_6':'困倦打盹','life_7':'顺尾正坐','life_8':'踏步除尘',
    'touch_head':'抬额蹭掌','touch_body':'露腹示好','touch_side':'翘尾回望','touch_repeat':'笑眼跳脚',
    'drag':'悬空划水','land':'前爪接地','success_1':'扑起邀功','success_2':'歪头比心',
    'failed_1':'滑步收爪','failed_2':'别脸偷看','wake':'耳尖叫醒','focus':'向前就位','settle':'松肩收势',
    'secret_1':'追逐尾灯','secret_2':'伏低扑蝶','secret_3':'狐步敬礼'
}
LENGTHS={'life_4':4.6,'life_7':5.2,'secret_1':5.4,'secret_2':4.8,'secret_3':5}
SECONDARY=['ReceiverL','ReceiverR','Quill']
EYES=['PupilL','PupilR']

def leg(i, paw, delta, torso, air):
    """Solve hip abduction + two sagittal links. A telescopic stanchion covers extension."""
    front=1 if i%2==0 else -1
    side=-1 if i<2 else 1
    px,py,pz,curl=paw
    origin=BASE[hips[i]][0]
    delta_local=torso.transposed() @ (origin+Vector((side*.061+px,-front*.035+py,-.834+pz+abs(curl)*.004+air))-delta)-origin
    dx,dy,dz=delta_local
    across=hypot(dx,dz)
    out=asin(.061*side/max(.062,across))-atan2(dx,-dz)
    dz=-sqrt(max(0,across**2-.061**2))
    l=hypot(.148,.369);r=hypot(.183,.465)
    length=hypot(dy,dz)
    stroke=max(0,length+.003-l-r)
    r1=r+stroke
    q=front*acos(max(-1,min(1,(length**2-l*l-r1*r1)/(2*l*r1))))
    start=atan2(dz,dy)+atan2(r1*sin(q),l+r1*cos(q))
    ang=start-atan2(-.369,.148*front)
    bend=start-q-atan2(-.465,-.183*front)
    setpose(hips[i],r=(degrees(ang),degrees(out),0))
    setpose(knees[i],r=(degrees(bend-ang),0,0))
    m=torso @ Euler((bend,out,0)).to_matrix()
    ankle=(m.transposed() @ Euler((radians(curl),0,0)).to_matrix()).to_euler()
    setpose(paws[i],p=(0,-front*.183*stroke/r,-.465*stroke/r),r=tuple(map(degrees,ankle)))

def pose(state,t):
    a=tau*t;w=sin(a);h=sin(2*a);beat=sin(pi*t)**2
    def pulse(at,window):return cos(min(1,abs(t-at)/window)*pi/2)**2
    def ramp(start,end):return .5-.5*cos(pi*min(1,max(0,(t-start)/(end-start))))
    def hold(a,b,c,d):return ramp(a,b)-ramp(c,d)
    lift=roll=yaw=pitch=wag=bow=ear=blink=spin=0
    sway=shift=lean=bank=twist=tailbend=tailtilt=wink=smile=gx=gz=flush=0
    left=right=0;focus=1;bounce=.014*w
    feet=[[0,0,0,0] for _ in range(4)]
    def paw(i,z,y=0,x=0,curl=0):feet[i]=[x,y,z,curl]
    def reach(i,b):paw(i,.25*b,-.12*b,.048*b*(1 if i==2 else -1),-19*b)
    if state=='idle':
        # First turn one ear; the line of sight leads the nose, then the shoulders.
        right=-21*hold(.02,.09,.38,.59)+15*pulse(.28,.054)
        left=20*pulse(.21,.083)-14*pulse(.67,.08)
        gx=.045*hold(.092,.146,.34,.51)-.033*pulse(.715,.123)
        yaw=16*hold(.14,.28,.41,.59)-10*pulse(.765,.166)
        twist=4.8*hold(.215,.36,.42,.63);roll=-5+8*pulse(.33,.192);pitch=2*w-6*pulse(.32,.2)
        wag=16*h+9*sin(3*a);blink=pulse(.48,.024)+pulse(.872,.021)
    elif state=='working':
        yaw=14*w;pitch=7+5*h;wag=20*h;left=9*sin(3*a);bounce=.024*h;blink=pulse(.48,.04);reach(2,.5*pulse(.22,.18))
        twist=3*sin(a-.5);gx=.033*sin(a+.38)
    elif state=='thinking':
        yaw=-16+12*pulse(.63,.2);pitch=-9+4*w;roll=15-24*pulse(.6,.24);left=19*h;blink=pulse(.6,.04);wag=-22+10*w;focus=.82
        gz=.035*cos(a);right=10*pulse(.3,.084);bank=3*h
    elif state=='tool_running':
        reach(2,.9*pulse(.245,.19)+.44*pulse(.505,.12)+.78*pulse(.78,.135))
        pitch=11+5*h;yaw=9+4*sin(3*a+.6);ear=-10*h;wag=26*w;bounce=.033*sin(3*a);focus=.76
    elif state=='waiting':
        roll=-16+6*w;pitch=-5;bow=.03;reach(2,.825+.16*h);left=20*pulse(.28,.1);wag=16*h;blink=pulse(.6,.04)
    elif state.startswith('approval'):
        held=state=='approval_hold'
        hot=1 if held else ramp(.02,.27)
        lock=1 if held else ramp(.14,.54)+.094*pulse(.56,.145)
        lean_in=1 if held else ramp(.36,.89)
        bow=-.073*lean_in;shift=-.053*lean_in;pitch=-7*lock;bounce=.053*lock+(.014*w if held else 0)
        ear=-15*hot;wag=3*w;focus=1+.14*hot;gz=.027*(1 if held else ramp(.56,.93))
        if held:blink=pulse(.62,.051)
    elif state=='approved':
        pitch=19*pulse(.34,.22)+13*pulse(.67,.21)-7*beat;roll=6*w;ear=13*h;wag=30*h;reach(2,.72*beat);blink=pulse(.31,.08)
    elif state=='success':
        air=pulse(.43,.228);lift=.408*air+.133*pulse(.76,.115);bounce=-.117*pulse(.176,.122)-.092*pulse(.65,.071)
        spin=360*ramp(.202,.658);pitch=-13*pulse(.34,.215)+11*pulse(.66,.112);roll=10*h;ear=16*h;reach(2,.52*air);blink=pulse(.16,.065);wag=29*sin(3*a);smile=hold(.265,.32,.77,.92)
    elif state=='failed':
        pitch=-14*pulse(.115,.11)+19*pulse(.6,.4);yaw=17*sin(4*a)*beat;ear=36*beat;bounce=-.138*beat;focus=1-.56*beat;wag=-14*h
    elif state=='offline':
        pitch=9;roll=-11;yaw=19*w;ear=17+7*h;right=-31*pulse(.71,.13);bounce=-.07;focus=.38+.16*pulse(.7,.12);tailtilt=-25
    elif state=='sleep':
        pitch=18+2*w;roll=9;ear=39;focus=.105;bounce=-.201+.022*w;wag=3*w;tailtilt=-36;tailbend=-18
    elif state=='working_1':
        low=hold(.025,.24,.74,.97);bounce=-.173*low;lean=12*low;shift=-.083*low;pitch=13*low
        yaw=22*sin(a-.43)*low;twist=6*w*low;bow=-.072*low-.045*sin(5*a)*low
        wag=27*sin(a+.34)*low;ear=13*low;focus=1-.32*low
    elif state=='working_2':
        far=hold(.015,.164,.263,.373);near=hold(.277,.392,.529,.665);up=hold(.548,.667,.81,.978)
        yaw=-24*far+24*near+6*up;roll=-9*near+8*far;pitch=-10*far+15*near-19*up
        bounce=.048*far-.115*near+.063*up;gx=-.041*far+.043*near;gz=.04*up;wag=29*near-25*up
        left=-15*far+13*up;right=-18*near;blink=pulse(.329,.041)+pulse(.57,.034)
    elif state=='working_3':
        for n,i in enumerate([1,0,3,2]):
            at=.157+.224*n;p=pulse(at,.153);paw(i,(.14 if i%2 else .268)*p,-.12*p*sin((at-t)*12),curl=-13*p)
        sway=.069*sin(a-.14)*beat;bounce=.023*sin(4*a);lean=4*w;pitch=8*beat;bank=-6*h;ear=12*w;wag=27*w
    elif state=='thinking_1':
        # The tip indicates two imaginary choices, then pauses deliberately on a third.
        c=hold(.08,.265,.815,.976);wag=62*c;tailtilt=11*c;tailbend=(21*sin(3*a)-14)*c
        yaw=49*c+8*c*h;twist=11*c;gx=.033*c;roll=8*w;pitch=-7*c;bounce=-.092*c;left=24*c;wink=pulse(.532,.15)
    elif state=='thinking_2':
        c=hold(.091,.342,.764,.974);lean=11*c;bank=9*c;roll=25*c;pitch=12*c;left=29*c;right=-19*c+19*pulse(.51,.074)
        bounce=-.222*c;gz=-.044*c;focus=1-.652*c;wag=-24*c;blink=pulse(.712,.096);reach(0,.66*c)
    elif state=='thinking_3':
        c=hold(.03,.224,.716,.949);pitch=-21*c;roll=-14*c;focus=1+.166*c;gx=.053*c*cos(a);gz=.035*sin(1.5*a)*c
        shift=.081*c;bounce=.052*c;lean=-7*c;ear=-11*c;wag=-31*c;wink=pulse(.38,.136);reach(2,.72*pulse(.681,.162))
    elif state=='tool_running_1':
        for side,i in enumerate([0,2]):
            phase=a*2+pi*side;z=.5+.5*cos(phase);paw(i,.267*z*beat,-.245*sin(phase+.89)*z*beat,curl=-24*z*beat)
        bounce=-.106*beat;bank=5*h;pitch=14*beat;yaw=-9*h;ear=16*beat;wag=29*h;focus=1-.22*beat
    elif state=='tool_running_2':
        bite=hold(.04,.182,.31,.512);pull=hold(.289,.552,.722,.81);recoil=pulse(.843,.11)
        pitch=20*bite-15*pull+9*recoil;bow=-.096*bite+.099*pull;bounce=-.141*bite-.075*pull;shift=-.097*bite+.184*pull-.089*recoil
        ear=32*pull;wag=35*sin(4*a)*pull;lean=8*bite-14*pull;blink=pulse(.714,.094);roll=13*pull
    elif state=='tool_running_3':
        swing=hold(.077,.235,.37,.449);pound=pulse(.5,.117);inspect=pulse(.697,.204)
        for i in (0,2):paw(i,.34*swing,-.166*swing,curl=-12*swing)
        lean=-14*swing+9*pound;shift=.091*swing-.128*pound;bounce=.032*swing-.187*pound-.056*inspect;pitch=-8*swing+17*inspect
        ear=22*pound;blink=pulse(.485,.066);wag=32*inspect;roll=11*inspect
    elif state=='life_1':
        extend=hold(.051,.278,.472,.644);arch=pulse(.729,.226)
        lean=17*extend-8*arch;shift=-.157*extend+.136*arch;bounce=-.154*extend-.059*arch;pitch=-6*extend-14*arch
        wag=26*extend;ear=23*extend-9*arch;focus=1-.89*extend;tailtilt=16*extend-17*arch;tailbend=18*arch
    elif state=='life_2':
        c=hold(.08,.283,.785,.94);r=(.5-.5*cos(3*a))*c
        yaw=-56*c;roll=14*c+11*r;pitch=11*c+9*r;bow=.077*c;twist=-7*c;bounce=-.082*c;left=33*c;wag=31*c
        wink=c;reach(0,.774*r);flush=r
    elif state=='life_3':
        shake=hold(.093,.317,.648,.889);s=sin(5*a)*shake
        yaw=23*s;roll=13*s;left=23*cos(5*a)*shake;right=-left;twist=8*shake*sin(5*a-.88);wag=24*sin(5*a-1.75)*shake
        tailbend=23*s;bounce=.044*shake-.121*pulse(.139,.139)-.086*pulse(.883,.106);focus=1-.88*shake
    elif state=='life_4':
        wash=hold(.136,.334,.741,.937);rub=(.5+.5*cos(3*a))*wash
        yaw=18*wash;pitch=21*wash-8*rub;roll=11*wash;lean=13*wash;bounce=-.142*wash;bank=5*wash
        paw(2,.55*wash+.09*rub,-.349*wash,-.119*wash,-17*wash);wink=wash;focus=1-.81*rub;right=28*rub;wag=22*wash
    elif state=='life_5':
        tall=hold(.134,.315,.677,.877);look=hold(.427,.585,.768,.914)
        shift=.162*tall;lean=-18*tall;bounce=.05*tall-.098*pulse(.123,.117)-.069*pulse(.866,.088);pitch=-4*tall;ear=-14*tall
        for i in (0,2):paw(i,.31*tall,-.12*tall,curl=-21*tall)
        yaw=-24*tall+56*look;gx=.044*look;wag=39*h*tall;tailtilt=-22*tall;blink=pulse(.51,.041)
    elif state=='life_6':
        c=hold(.012,.37,.691,.85);nod=pulse(.292,.13)+1.62*pulse(.66,.21);jolt=pulse(.793,.097)
        bounce=-.128*c-.041*nod+.044*jolt;ear=32*c-19*jolt;pitch=8*c+12*nod-21*jolt;focus=1-.83*c+.26*jolt
        roll=10*c-11*jolt;wag=10*w;tailtilt=-33*c;blink=pulse(.904,.037)
    elif state=='life_7':
        c=hold(.074,.259,.786,.939);lean=-17*c;bounce=-.212*c;shift=.158*c;pitch=12*c;wag=61*c;tailtilt=-20*c
        tailbend=-12*c+7*h;ear=11*c;blink=pulse(.494,.118);gx=.036*sin(a-.44);roll=-8*c;flush=.39*c
    elif state=='life_8':
        for n,i in enumerate([3,1,0,2]):
            p=pulse(.16+n*.218,.128);paw(i,.205*p,.212*p if i%2 else -.113*p,(-1 if i<2 else 1)*.097*p,-12*p)
        pitch=-12*w;yaw=28*beat;roll=9*h;bounce=-.076*beat;wag=41*beat*sin(a+.82);right=26*beat
    elif state=='touch_head':
        n=hold(.078,.231,.72,.961);yaw=21*w*n;roll=-13*w;pitch=-18*n;bounce=.055*n;shift=-.072*n;smile=n;ear=31*n;wag=28*h;flush=n
    elif state=='touch_body':
        c=pulse(.434,.414);s=pulse(.672,.273)
        bank=-16*c;lean=-12*c;roll=-12*c;yaw=-18*c;focus=1-.71*c;bounce=-.108*c;wag=42*c;left=19*s
        paw(0,.476*c,-.147*c,-.199*c,-19*c);paw(1,.13*c+.177*s,.114*c,-.09*c,-12*c)
    elif state=='touch_side':
        start=pulse(.172,.171);turn=hold(.127,.388,.632,.94)
        wag=62*start-47*turn;tailtilt=18*turn;twist=13*turn;yaw=51*turn;bounce=-.087*turn;gx=.049*turn;right=-18*start+32*turn
        pitch=-9*start;blink=pulse(.333,.048);reach(2,.64*turn)
    elif state=='touch_repeat':
        skip=pulse(.308,.173)+.66*pulse(.683,.179);lift=.212*skip;bounce=-.094*(pulse(.117,.114)+pulse(.505,.116)+pulse(.859,.106))
        reach(0,pulse(.31,.178));reach(2,pulse(.685,.172));smile=hold(.116,.161,.815,.917);flush=beat;ear=23*h;wag=42*sin(3*a);roll=18*w
    elif state=='drag':
        d=ramp(0,.22);lift=.12*d;lean=-9*d;bank=7*h;pitch=13*d;ear=25*d;focus=1+.16*d;wag=32*w;tailtilt=-27*d;gx=.039*h
        for i in range(4):
            f=sin(2.5*a+i*2.47)*d;paw(i,.055*d+.109*f,.205*f,.067*d*(-1 if i<2 else 1),-23*d)
    elif state=='land':
        sink=pulse(.233,.158);back=pulse(.365,.175);bound=pulse(.532,.176)
        lift=.122*(1-ramp(0,.153))+.056*bound;lean=-9*(1-ramp(0,.14))+12*sink-9*back;bounce=-.147*sink-.093*back
        pitch=16*sink-11*bound;ear=32*back;wag=29*bound;blink=pulse(.24,.127);roll=7*pulse(.74,.194)
        for i in (1,3):paw(i,.097*(1-ramp(.092,.287)),curl=-17*(1-ramp(0,.298)))
    elif state=='success_1':
        p=pulse(.42,.222);c=pulse(.17,.154);d=pulse(.655,.143)
        lift=.288*p;shift=.149*c-.23*p-.11*d;bounce=-.162*c-.146*d;lean=9*c-8*p+12*d
        pitch=-21*p+13*d;wag=35*sin(3*a)*beat;ear=-15*c+29*d;smile=hold(.343,.411,.782,.926)
        for i in [0,2]:paw(i,.151*p,-.34*p,(-1 if i==0 else 1)*.084*p,-11*p)
    elif state=='success_2':
        c=hold(.1,.354,.769,.946);bounce=-.13*c;lean=-14*c;shift=.077*c;roll=-19*c;pitch=7*c;smile=c;flush=c;ear=13*c
        for i in [0,2]:paw(i,.42*c,-.155*c,(1 if i==0 else -1)*.324*c,-14*c)
        wag=42*h;tailbend=18*w
    elif state=='failed_1':
        step=pulse(.294,.211);flinch=pulse(.127,.106);fall=hold(.195,.367,.625,.944)
        pitch=-19*flinch+16*fall;shift=.178*step-.09*fall;lean=13*fall;bounce=-.217*fall;ear=27*fall;wink=fall
        paw(0,.196*step,-.213*step,-.102*step,-9*step);paw(2,.146*step,-.257*step,.081*step,-17*step);wag=-42*fall
    elif state=='failed_2':
        c=hold(.026,.236,.725,.967);peek=pulse(.654,.15);yaw=-43*c+23*peek;gx=.049*peek;roll=14*c;bounce=-.137*c
        pitch=16*c-12*peek;left=26*c;right=36*c-32*peek;focus=1-.82*c+.71*peek;tailtilt=-31*c;wag=-12*c
    elif state=='wake':
        c=1-ramp(.118,.678);pitch=18*c-9*pulse(.691,.132);roll=9*c;left=39*(1-ramp(.092,.288));right=39*(1-ramp(0,.132))
        bounce=-.201*c+.047*pulse(.72,.154);focus=1-.895*(1-ramp(.15,.423));blink=pulse(.826,.066);wag=26*beat;tailtilt=-36*c;tailbend=-18*c
    elif state=='focus':
        c=ramp(.159,.742);shift=-.095*c;bounce=-.049*c;lean=7*c;pitch=4*c;ear=-12*c;gx=-.03*pulse(.27,.194);wag=23*beat;reach(0,.561*pulse(.395,.267))
    elif state=='settle':
        c=pulse(.52,.413);pitch=-8*pulse(.173,.163)+9*c;bounce=-.119*c;ear=24*c;focus=1-.82*c;tailtilt=-19*c;wag=-21*c;roll=8*pulse(.784,.152)
    elif state=='secret_1':
        turn=hold(.051,.198,.715,.92);yaw=57*turn;roll=-11*turn;gx=.04*turn;twist=13*turn
        wag=69*turn;tailbend=18*turn+15*sin(4*a)*turn;tailtilt=-13*turn;ear=22*turn;bounce=-.122*turn;pitch=6*turn
        # Each change of bearing is airborne. The four pads have a short planting beat.
        for n in range(5):
            at=.258+n*.116;k=pulse(at,.055);spin+=72*ramp(at-.055,at+.055);lift+=.175*k;bounce-=.047*pulse(at+.056,.021)
            reach(2 if n%2 else 0,.792*k)
        wink=pulse(.841,.107);blink=pulse(.916,.042);wag-=28*pulse(.921,.061)
    elif state=='secret_2':
        track=hold(.019,.124,.42,.54);c=hold(.255,.41,.477,.562);soar=pulse(.616,.102);sink=pulse(.736,.077);peek=pulse(.865,.121)
        yaw=31*track*cos(1.4*a)+19*peek;gx=.044*track*cos(1.4*a+.38);pitch=-18*track+12*c-14*soar+19*sink+13*peek
        bounce=-.187*c-.183*sink-.099*peek;lean=14*c+11*sink;lift=.376*soar;shift=.142*c-.271*soar-.121*sink;right=-14*track;left=15*track
        for i in (0,2):paw(i,.218*soar,-.277*soar,(1 if i==0 else -1)*.207*soar,-13*soar)
        wag=42*sin(4*a)*c-26*peek;wink=peek;ear=26*sink
    elif state=='secret_3':
        bowing=hold(.532,.687,.81,.963);show=hold(.089,.245,.377,.518);lean=-12*show+18*bowing;bounce=-.193*bowing-.071*show
        shift=.116*show-.112*bowing;pitch=11*show+19*bowing;yaw=20*show;ear=24*bowing;roll=12*show;wink=show;focus=1-.88*bowing
        paw(2,.516*show,-.166*show,.16*show,-28*show);wag=46*show-27*bowing;tailtilt=16*bowing;left=-15*show
    else:raise ValueError(state)
    setpose(root,(0,0,lift),(0,0,spin))
    delta=Vector((sway,shift,bounce));torso=Euler(rad((lean,bank,twist))).to_matrix()
    setpose(body,delta,(lean,bank,twist));setpose(head,(0,bow,0),(pitch,roll,yaw))
    setpose(tail,r=(tailtilt+4*h,0,-wag));setpose(tip,r=(tailbend+5*w,6*h,-.31*wag+7*w))
    for i,side in enumerate((-1,1)):
        flap=ear+(left if i==0 else right)
        setpose(ears[i],r=(2*h-abs(flap)*.23,side*(flap+2*w)+.34*roll,side*5*w))
        aperture=max(.076,focus-.94*blink-(.95*wink if i else 0))
        # Cross the two shapes on the same optical plane. Recessing the dot
        # while the arch was still inside the lens left a hole at mid-blend.
        smile_weight=max(.001,min(1,smile))
        dot=max(.001,1-smile)
        depth=.115*side*gx
        setpose(eyes[i],p=(gx,depth-.004,gz+.017*smile),s=(dot**.58,dot,aperture*dot**1.5))
        setpose(smiles[i],p=(gx,depth-.002,gz),s=(smile_weight,smile_weight**.5,smile_weight))
        setpose(cheeks[i],s=(1,1,1+.68*flush))
    for i in range(4):leg(i,feet[i],delta,torso,lift*.22)
