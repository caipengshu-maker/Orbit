"""INK / 墨团 · a restless eight-arm puzzle solver.

Each arm consists of five hard shells sliding over compliant suction joints.
Angles are solved in the horizontal plate frame so grip tips can move over
and under another arm, independently of head gestures. +Z up, -Y forward.
"""
from studio import *
from surfaces import loft
from parts import canopy, compact, arch, gate, ease

palette('#6442ae','#e5d6fe','#ff8f64','#80fcff')
material('Night','#17112b',.35,.245)
material('Abyss','#0e1122',.42,.165)
material('Titanium','#9491ae',.76,.24)
material('Sunset','#f3a673',.67,.269)
material('Jelly','#e391ff',.18,.219,.72)
material('Sole','#372953',.14,.47)
root = joint('Ink')
plate = joint('Ink_Turntable',root,(0,0,.643))
body = joint('Ink_Mantle',plate,(0,.031,.446))
head = joint('Ink_Goggles',body,(0,-.042,.278))
crest = joint('Ink_Tuft',head,(.025,.061,.692))
anchors(root,head,(0,-.873,.026),body,(0,-.115,0),2.386)

# A sealed lower bell with exposed suspension below the ceramic cowling.
for z,r,h,m in [(-.09,.413,.193,'Night'),(.037,.569,.143,'primary'),
                (.12,.598,.084,'Sunset'),(.165,.531,.168,'Night'),
                (.232,.49,.092,'eye'),(.267,.56,.118,'Titanium')]:
    cyl(plate,m,(0,0,z),r,h,b=.032,n=48,name='Water seal')
for i in range(12):
    a=tau*i/12
    box(plate,'Sole',(.487*sin(a),-.487*cos(a),.207),(.145,.052,.086),
        .018,(0,0,30*i),'Pressure rib')
loft(body,'primary',[
    (-.203,.362,.337,0,0),(-.151,.605,.562,0,0),(-.066,.717,.619,0,0),
    (.037,.74,.63,0,0),(.139,.691,.621,0,0),(.226,.597,.586,0,0)
],.87,'Skirt')
loft(head,'primary',[
    (-.347,.544,.537,.039,0),(-.264,.81,.7,.017,0),
    (-.138,.926,.757,.032,0),(.126,.948,.856,.068,0),
    (.305,.91,.826,.093,0),(.462,.827,.751,.102,0),
    (.599,.655,.656,.106,0),(.693,.424,.48,.125,0),
    (.739,.247,.301,.145,0),(.749,.086,.094,.145,0)
],.922,'Pressure dome',64)
loft(head,'Night',[
    (-.297,.767,.654,.005,0),(-.226,.871,.705,.011,0),
    (-.169,.925,.734,.021,0),(-.116,.93,.762,.034,0)
],.898,'Seal line')
canopy(head,'secondary',[
    (-.127,.919,.461,.025),(-.316,.927,.504,.032),
    (-.506,.873,.502,.033),(-.667,.776,.457,.027),
    (-.735,.648,.409,.025),(-.738,.52,.38,.025)
],.771,'Porcelain hood')
canopy(head,'Night',[
    (-.441,.851,.449,.026),(-.555,.836,.461,.026),
    (-.652,.794,.445,.024),(-.704,.77,.437,.022),
    (-.746,.725,.415,.022),(-.784,.678,.39,.021),(-.808,.572,.339,.02)
],.768,'Lens gasket')
canopy(head,'Abyss',[
    (-.651,.765,.411,.024),(-.737,.712,.394,.024),(-.778,.658,.377,.024),
    (-.824,.563,.331,.024),(-.852,.461,.291,.024),(-.875,.294,.215,.024),
    (-.89,.079,.071,.024)
],.792,'Smoked faceplate',64)

# Low profile antenna and two droplet hinges. A small asymmetry distinguishes
# the upper silhouette from the arm fan even when viewed from directly above.
cyl(crest,'Night',(0,0,.033),.19,.122,b=.037,name='Crown socket')
cyl(crest,'Sunset',(0,0,.099),.152,.054,b=.017,name='Ferrule')
stem = joint('Ink_Drop',crest,(0,0,.116),(14,20,0))
loft(stem,'secondary',[
    (0,.062,.077,0,0),(.089,.119,.11,.004,.008),
    (.183,.151,.139,-.006,.049),(.266,.124,.115,-.012,.091),
    (.302,.085,.076,-.024,.105),(.323,.022,.021,-.032,.121)
],.88,'Glass droplet',32)
ball(stem,'accent',(.075,-.129,.185),(.072,.042,.071),name='Ping switch')
eyes,brows = {},{}
for s in (-1,1):
    eye = eyes[s] = joint('Ink_Eye'+str(s),head,(s*.292,-.89,.014),(0,0,s*7))
    ball(eye,'eye',(0,0,0),(.105,.036,.158),name='Diode')
    ball(eye,'light',(-.025,-.032,.046),(.04,.014,.061),name='Catchlight')
    brow = brows[s] = joint('Ink_Brow'+str(s),head,(s*.31,-.864,.227),(0,0,s*8))
    wire(brow,'secondary',[(-.086,.003,-.007),(0,0,.014),(.086,.003,-.007)],.014,'Eyeline')
    for k in range(3):
        x=.437+.059*k
        box(head,'accent',(s*x,-.848+.016*k,-.104+.017*k),(.036,.021,.069),
            .01,(0,s*23,s*16),'Chromatophore')
    for x,r,h,mat in [(.897,.249,.149,'Night'),(.982,.217,.059,'Titanium'),
                      (1.026,.17,.079,'primary'),(1.075,.132,.037,'Sunset'),
                      (1.096,.09,.023,'Night')]:
        cyl(head,mat,(s*x,.021,.035),r,h,(0,90,0),.013,28,'Pressure valve')
    for k in (-1,0,1):
        box(head,'eye',(s*1.108,.021+k*.043,.035),(.017,.021,.074),
            .008,(18,0,0),'Pressure bar')
    for k in range(6):
        a=tau*(k+.5)/6
        cyl(head,'Night',(s*1.012,.021+.192*cos(a),.035+.192*sin(a)),
            .013,.011,(0,90,0),.002,6,'Valve bolt')
    for k in range(3):
        l=.356+k*.081
        ball(head,'secondary',(s*l,-.505+.031*k,.548-.017*k),
             (.032,.052,.041),name='Shell fleck')
for y,r,h,m in [(.883,.251,.073,'Night'),(.921,.214,.052,'Titanium'),
                  (.945,.181,.048,'primary'),(.969,.143,.024,'Sole')]:
    cyl(head,m,(0,y,.143),r,h,(90,0,0),.011,36,'Dorsal port')
for i in (-1,0,1):
    box(head,'accent' if i==0 else 'secondary',(i*.064,.986,.143),
        (.034,.017,.131),.008,(0,21,0),'Vent')
nozzle = joint('Ink_Siphon',head,(0,-.849,-.227))
for y,r,h,mat in [(.009,.161,.114,'Night'),(-.067,.145,.075,'accent'),
                  (-.112,.103,.037,'Sunset'),(-.136,.077,.019,'Night')]:
    cyl(nozzle,mat,(0,y,0),r,h,(90,0,0),.015,32,'Siphon')
ring(nozzle,'Jelly',(0,-.146,0),.056,.009,(90,0,0))

arms = {}
lengths=(.336,.326,.288,.226,.182)
sizes=(.162,.151,.133,.111,.083)
neutral=(55,27,16,-17,-47)
def chain(index,angles,steer,heave):
    """Four angular links and a suction cup. Stop each descending contact
    just above the desk, allowing upper pivots to bend without paw skating.
    """
    az=radians(index*45-22.5*copysign(1,index))
    x,y,z=.457*sin(az),-.457*cos(az),0
    for j,(length,bend,turn) in enumerate(zip(lengths,angles,steer)):
        a=az+radians(turn)
        # The forearm's vacuum port projects below the final joint shell.
        clearance=.045 if j==3 else .034
        limit=(z+.643+heave-sizes[min(j+1,4)]-clearance)/length
        if sin(radians(bend))>limit:
            bend=degrees(asin(max(-1,min(1,limit))))
        yield (x,y,z), (bend,0,degrees(a))
        reach=length*cos(radians(bend))
        x+=reach*sin(a);y-=reach*cos(a);z-=length*sin(radians(bend))

for s in (-1,1):
    for row in (1,2,3,4):
        index=s*row
        for j,(p,r) in enumerate(chain(index,neutral,(0,)*5,0)):
            arm = joint('Ink_Arm%s_%s'%(index,j+1),plate,p,r)
            arms[index,j]=(arm,p,r)
            h,rad=lengths[j],sizes[j]
            ball(arm,'Night',(0,0,0),rad*.934,name='Soft coupling')
            canopy(arm,'primary' if j%2==0 else 'secondary',[
                (.006,.68*rad,.68*rad),(-.076*h,.92*rad,.92*rad),
                (-.249*h,rad,rad),(-.629*h,.974*rad,.962*rad),
                (-.824*h,.854*rad,.836*rad),(-.893*h,.722*rad,.71*rad)
            ],.867,'Hydraulic sleeve',20)
            if j<4:
                cyl(arm,'Night',(0,-.863*h,0),.849*rad,.041,(90,0,0),.009,20,'Joint cuff')
                box(arm,'accent' if j in (0,2) else 'primary',(0,-h*.407,rad*.951),
                    (.816*rad,.324*h,.202*rad),.022,name='Contact strip')
            if j>=2:
                cyl(arm,'accent',(0,-.49*h,-rad*.861),.69*rad,.057,b=.013,n=16,name='Sucker')
                cyl(arm,'Night',(0,-.49*h,-rad*.861-.027),.41*rad,.016,b=.006,n=16,name='Vacuum')
                ring(arm,'Night',(0,-.49*h,-rad*.861-.021),.595*rad,.007,name='Vacuum lip')
            if j==4:
                ball(arm,'accent',(0,-h*.855,0),(.89*rad,.92*rad,.89*rad),name='Fingertip')
                ball(arm,'eye',(0,-h*1.143,0),.49*rad,name='Tactile diode')

compact(root)
SECONDARY=['Ink_Tuft','Ink_Drop']
EYES=['Ink_Eye-1','Ink_Eye1']

LABELS={
    'idle':'触须听潮','working':'四腕传递','thinking':'托腮解谜','tool_running':'交错压键',
    'waiting':'摊开双腕','approval_enter':'举腕招呼','approval_hold':'掌心静候',
    'approved':'收掌应答','success':'八腕齐放','failed':'抱头犯愁','offline':'伸腕探信','sleep':'垂首团眠',
    'working_1':'两列清点','working_2':'压纸翻页','working_3':'夹持对齐',
    'thinking_1':'旋腕记数','thinking_2':'沿边描摹','thinking_3':'绕线推演',
    'tool_running_1':'四角夹紧','tool_running_2':'挤压小泵','tool_running_3':'转动阀门',
    'life_1':'揉眼睛','life_2':'理顺吸盘','life_3':'试吹虹吸管','life_4':'朝后偷看',
    'life_5':'腕尖伸懒腰','life_6':'拍去水滴','life_7':'捡起小东西','life_8':'听桌面回音',
    'touch_head':'小冠缩回','touch_body':'八脚一缩','touch_side':'腕尖挠痒','touch_repeat':'挥腕求饶',
    'drag':'八爪垂落','land':'吸盘缓冲','success_1':'腕尖谢幕','success_2':'触手接力',
    'failed_1':'夹空了','failed_2':'侧倒撑起','wake':'伸腕睁眼','focus':'吸牢桌面','settle':'松开吸盘',
    'secret_1':'打结再解开','secret_2':'八腕依次击掌','secret_3':'水母伞舞'
}
LENGTHS={'life_1':3.2,'life_4':4.5,'life_5':5.6,'life_8':4.8,'touch_body':1.3,
         'touch_repeat':2.1,'secret_1':6.5,'secret_2':5.7,'secret_3':5.2}

# The first two sockets clear the skirt before reaching upward. Keys are
# absolute inclinations measured downward from the turntable, not accumulated.
TEND={
    'open':(19,-12,-46,-68,-47),
    'lift':(12,4,-14,-36,-79),
    'high':(4,-26,-59,-78,-96),
    'wave':(16,-3,-38,-96,-132),
    'fist':(36,8,-45,-116,-171),
    'curve':(42,11,-19,-76,-137),
    'flat':(43,31,11,1,0),
    'coil':(68,42,-16,-79,-143),
    'hang':(46,51,63,48,28),
    'tap':(24,3,12,39,64),
    'hook':(26,-2,-21,4,69)
}


def pose(state,t):
    phase=t*tau
    u,v,q=sin(phase),sin(2*phase),sin(pi*t)**2
    def pulse(c,w):
        return arch(t,c,w)
    def span(a,b,c,d):
        return gate(t,a,b,c,d)
    pitch,roll,yaw=0,0,0
    lift,lean,slip=0,0,0
    glance,scan,nod,bank=0,0,0,0
    height,width,blink,wink,brow=1,1,0,0,0
    crown,spout,pump=0,0,0
    hop,turn=0,0
    angles={i:list(neutral) for i in (-4,-3,-2,-1,1,2,3,4)}
    steer={i:[0.]*5 for i in angles}
    def bend(i,style,amount,swivel=0):
        dest=TEND[style] if isinstance(style,str) else style
        for j in range(5):
            angles[i][j]+=(dest[j]-angles[i][j])*amount
            s=1 if i>0 else -1
            steer[i][j]+=amount*s*(swivel[j] if isinstance(swivel,tuple) else swivel*(.37+.159*j))
    def pair(row,style,k,swivel=0):
        for s in (-1,1):
            bend(row*s,style,k,swivel)
    if state=='idle':
        glance=.048*span(.114,.171,.312,.362)-.039*span(.593,.656,.756,.793)
        yaw=glance*162;bank=2.7*u;lift=.023*v;blink=pulse(.381,.022)+pulse(.814,.024)
        for i in angles:
            angles[i][3]+=8*sin(phase+i*.752)
            angles[i][4]+=13*sin(phase+i*.752-.43)
    elif state=='working':
        glance=.047*u;scan=-.046;pitch=7+1.6*v;yaw=11*u;roll=3*u
        brow=11;height=.87;blink=pulse(.65,.041)
        for i,slot in enumerate((-2,-1,1,2)):
            liftk=arch((t-i*.22+.16)%1,.227,.211)
            bend(slot,'hook',liftk,(-24 if abs(slot)==2 else 8))
            angles[slot][4]+=31*liftk*v
    elif state=='thinking':
        consider=span(.04,.267,.764,.959)
        probe=pulse(.416,.12)+pulse(.676,.132)
        lift=-.058*consider;roll=11*consider;pitch=-6*consider
        bank=5*consider;glance=-.047*consider;scan=.037*consider
        brow=-14*consider;wink=.52*consider;spout=.42*consider
        bend(1,'wave',consider,7)
        bend(-1,'curve',probe*.75,-10)
        angles[1][4]+=24*probe
    elif state=='tool_running':
        pitch=11+2*cos(4*phase);scan=-.059;glance=.045*u;roll=3*v
        height=.73;brow=19;pump=.17*v
        for i,slot in enumerate((-1,2,1,-2)):
            press=arch((t-i*.25+.187)%1,.22,.194)
            bend(slot,'lift',.41,-7)
            bend(slot,'tap',press)
    elif state=='waiting':
        shrug=sin(pi*t)**2
        bank=-9;pitch=-3;glance=.031;brow=-21;lift=.022*u
        blink=pulse(.336,.042);height=1+.079*shrug
        pair(1,'open',.76+.17*shrug,7)
        for s in (-1,1):
            angles[s][4]+=s*16*u
    elif state in ('approval_enter','approval_hold'):
        enter=state=='approval_enter'
        lock=ease(t,.123,.739) if enter else 1
        dip=pulse(.196,.178) if enter else 0
        breath=0 if enter else u
        pitch=9*dip-6*lock;roll=-5*lock;lift=-.047*dip+.051*lock+.007*breath
        scan=.043*lock;height=1-.23*dip+.115*lock
        brow=-8*lock;blink=dip if enter else pulse(.734,.042)
        bend(2,'high',lock,-11)
        bend(1,'flat',lock)
        angles[2][4]+=4*breath
        bend(-1,'curve',.49*lock)
    elif state=='approved':
        nodding=pulse(.394,.206)+.49*pulse(.696,.161)
        nod=19*nodding;blink=.6*nodding;lift=-.042*nodding
        bend(2,'high',1-ease(t,.096,.676),-11)
        bend(2,'fist',pulse(.442,.271))
        bend(-2,'curve',pulse(.492,.382))
    elif state=='success':
        hop=.274*pulse(.418,.259)
        prep=pulse(.116,.109)+.64*pulse(.72,.161)
        lift=-.106*prep;roll=-12*q;pitch=9*prep-10*q
        wink=.97*span(.318,.403,.571,.716);brow=-16*q
        for i in angles:
            wave=pulse(.297+.067*abs(i),.248)
            bend(i,'open' if abs(i)%2 else 'high',wave)
    elif state=='failed':
        slump=span(.109,.403,.699,.961)
        pitch=13*slump;lift=-.119*slump;bank=9*slump
        height=1-.57*slump;blink=pulse(.36,.092);brow=-24*slump
        spout=-.34*slump
        pair(1,'wave',slump,-3)
        for s in (-1,1):
            angles[s][3]+=8*sin(4*phase)*slump
    elif state=='offline':
        seek=sin(phase)**3
        yaw=24*seek;pitch=6;glance=.063*seek;scan=-.037
        height=.49+.21*abs(seek);crown=14*seek
        for s in (-1,1):
            bend(2*s,'high',max(0,s*seek)*.86,-6)
            bend(s,'coil',.36)
    elif state=='sleep':
        pitch=13+1.4*u;bank=-8;lift=-.121+.018*u
        height=.093;width=1.24;scan=-.047;crown=-12+3*u
        spout=-.28+.16*u
        for i in angles:
            bend(i,'coil',.56+.026*u)
    elif state=='working_1':
        follow=span(.023,.132,.793,.962)
        pitch=7*follow;yaw=13*u*follow;glance=.079*u*follow
        scan=.036*v*follow;blink=pulse(.529,.034)
        for i,k in enumerate((-2,2,-1,1,-3,3)):
            count=pulse(.126+i*.149,.112)
            bend(k,'open',count)
            angles[k][4]-=21*count
    elif state=='working_2':
        mark=span(.025,.183,.735,.91)
        page=span(.162,.41,.601,.853)
        sweep=-41*ease(t,.326,.673)
        pitch=9*mark;glance=(.055+.0026*sweep)*mark;scan=-.063*mark
        bank=6*page;roll=4*page;lift=.047*page
        bend(-1,'flat',mark,-11)
        bend(1,'open',page,sweep)
        bend(2,'tap',pulse(.199,.172),-11)
        bend(-2,'hook',pulse(.751,.186))
    elif state=='working_3':
        align=span(.037,.271,.703,.941)
        squeeze=pulse(.374,.148)+pulse(.617,.121)
        scan=-.062*align;pitch=11*align;spout=.32*squeeze
        brow=16*align;blink=pulse(.771,.059)
        pair(1,'hook',align,-18-8*squeeze)
        pair(2,'tap',squeeze,-9)
    elif state=='thinking_1':
        count=span(.027,.237,.766,.969)
        gaze=sin(phase)*count;glance=.066*gaze;yaw=15*gaze
        bank=8*count;wink=.38*count;crown=11*v*count
        for i in (1,2,-1,-2):
            step=ease(t,.086+(.133*(i+2)),.211+(.133*(i+2)))
            bend(i,'wave',step*count)
            angles[i][4]+=27*step*count
    elif state=='thinking_2':
        draw=span(.044,.231,.765,.951)
        scan=-.055*draw;glance=.066*cos(phase)*draw;pitch=9*draw;roll=4*v*draw
        bend(1,'lift',draw,26*cos(phase))
        angles[1][3]+=33*v*draw
        angles[1][4]+=55*(1+sin(phase))*draw
        bend(-1,'fist',.662*draw)
    elif state=='thinking_3':
        thread=span(.063,.233,.736,.914)
        pitch=-5*thread;bank=-10*thread;yaw=-15*thread
        glance=-.049*thread;wink=.33*thread;brow=-12*thread
        bend(-1,'open',thread,7)
        bend(-2,'hook',thread,-9)
        for j in (2,3,4):
            angles[-1][j]+=26*thread*cos(2*phase-.67*j)
            steer[-2][j]+=14*thread*sin(2*phase-.51*j)
    elif state=='tool_running_1':
        lock=span(.067,.276,.744,.982)
        press=pulse(.433,.162)+.544*pulse(.617,.109)
        pitch=8*lock;lift=-.106*press;scan=-.067*lock
        brow=17*lock;blink=.93*press;spout=.37*press
        for i in (-2,2,-3,3):
            bend(i,'tap',lock,(9 if abs(i)==2 else -9))
            angles[i][4]+=39*press
        pair(1,'coil',lock*.438)
    elif state=='tool_running_2':
        pump=pulse(.32,.196)+pulse(.619,.174)+.57*pulse(.825,.117)
        aim=span(.037,.214,.81,.974)
        pitch=-3*aim+8*pump;lift=.063*aim-.1*pump
        scan=-.05*aim;blink=.711*pump;spout=.68*pump
        pair(1,'open',aim,-13)
        pair(1,'tap',pump)
        pair(2,'curve',.48*pump)
    elif state=='tool_running_3':
        grab=span(.035,.279,.684,.953)
        turn=14*v*grab;roll=7*u*grab
        yaw=-turn*.77;glance=.064*v*grab;height=1-.31*grab
        pair(1,'hook',grab,-9)
        for i in (-1,1):
            angles[i][3]+=31*i*sin(2*phase)*grab
            steer[i][4]+=22*cos(2*phase)*grab
            bend(3*i,'flat',grab,-7)
    elif state=='life_1':
        rub=span(.039,.244,.683,.924)
        bank=13*rub
        wink=.93*rub;blink=pulse(.824,.054);spout=-.24*rub
        bend(1,'wave',rub,-7)
        angles[1][3]+=11*sin(4*phase)*rub
        angles[1][4]+=18*cos(4*phase)*rub
    elif state=='life_2':
        tidy=span(.043,.281,.689,.937)
        yaw=17*tidy;pitch=12*tidy;glance=.068*tidy;scan=-.066*tidy
        bend(2,'open',tidy,-14)
        bend(1,'lift',tidy,21)
        for j in (2,3,4):
            angles[1][j]+=17*tidy*sin(3*phase-j*.744)
            steer[1][j]-=4*tidy
    elif state=='life_3':
        inhale=span(.034,.271,.388,.533)
        puff=pulse(.516,.121)+.77*pulse(.714,.098)
        pump=.92*puff;spout=.52*inhale-.26*puff
        pitch=-11*inhale+7*puff;lean=.094*puff
        blink=puff;brow=-14*inhale;lift=.066*inhale
        pair(2,'curve',inhale)
        pair(1,'flat',puff)
    elif state=='life_4':
        look=span(.061,.34,.683,.956)
        yaw=-69*look;bank=-8*look;glance=-.076*look
        turn=-8*look;crown=-15*look;wink=.34*look
        bend(-3,'high',.96*look,-8)
        angles[-3][4]+=28*v*look
        bend(-2,'flat',look)
    elif state=='life_5':
        stretch=span(.136,.432,.655,.931);bow=pulse(.124,.114)
        lift=.113*stretch-.089*bow;pitch=-12*stretch+11*bow
        blink=span(.285,.384,.632,.779);spout=.59*stretch
        for i in angles:
            bend(i,'flat',span(.04+.037*abs(i),.39,.676,.92))
        pair(2,'high',stretch)
        pair(3,'open',stretch)
    elif state=='life_6':
        shake=span(.11,.317,.62,.884)
        roll=9*sin(4*phase)*shake;crown=-21*sin(4*phase-.43)*shake
        blink=.937*shake;spout=-.261*shake
        bend(-2,'high',pulse(.306,.292),-9)
        bend(2,'high',pulse(.662,.302),-9)
        pair(1,'tap',.601*shake)
    elif state=='life_7':
        pinch=span(.077,.293,.753,.95)
        show=span(.227,.469,.595,.816)
        scan=-.081*pinch+.069*show;pitch=12*pinch-14*show
        height=1+.184*show;brow=-12*show;pump=.23*show
        pair(1,'tap',pinch,-21)
        pair(1,'open',show,-6)
        bend(2,'curve',show)
    elif state=='life_8':
        listen=span(.097,.351,.713,.938)
        knock=pulse(.143,.081)+pulse(.282,.092)
        roll=-16*listen;bank=-11*listen;slip=-.097*listen
        lift=-.086*listen;wink=.91*listen;glance=-.06*listen
        bend(-2,'flat',listen)
        bend(-1,'lift',knock)
        bend(2,'wave',listen)
    elif state=='touch_head':
        duck=pulse(.246,.219);peek=pulse(.62,.346)
        crown=-41*duck+24*peek;lift=-.109*duck
        pitch=8*duck-13*peek;scan=.077*peek;blink=duck
        bend(-1,'wave',.75*peek)
        pair(2,'tap',duck)
    elif state=='touch_body':
        hide=span(.036,.202,.444,.729);pop=pulse(.761,.22)
        lift=-.114*hide+.059*pop;spout=-.58*hide
        blink=hide;height=1+.22*pop
        for i in angles:
            bend(i,'coil',hide)
            bend(i,'lift',pop*.661)
    elif state=='touch_side':
        giggle=span(.038,.229,.683,.943)
        roll=-14*giggle;wink=.97*giggle;pump=.48*v*giggle
        bend(2,'wave',giggle,-13)
        bend(1,'curve',.687*giggle)
        for j in (2,3,4):
            angles[2][j]+=18*giggle*sin(3*phase-j*.831)
    elif state=='touch_repeat':
        fuss=span(.046,.249,.732,.963)
        yaw=17*v*fuss;glance=.067*cos(2*phase)*fuss
        height=1+.21*fuss;crown=-15*v*fuss
        for i in (-2,-1,1,2):
            bend(i,'wave',(.77+.21*sin(3*phase+i))*fuss)
            steer[i][4]+=11*sin(3*phase+i)*fuss
    elif state=='drag':
        pull=ease(t,0,.331);bob=sin(1.5*phase)*q
        hop=.685*pull+.043*bob;roll=9*bob
        scan=-.092*pull;pitch=12*pull;glance=-.033*bob
        for i in angles:
            bend(i,'hang',pull)
            angles[i][3]+=13*bob
            angles[i][4]+=16*sin(1.5*phase+i*.531)*q
    elif state=='land':
        # Plant the front feelers while the rear ones are still hanging,
        # then send the recoil from the shoulders out to the suction cups.
        drop=1-ease(t,0,.387);splat=pulse(.427,.188);spring=pulse(.673,.226)
        hop=.685*drop;lift=-.136*splat+.057*spring
        pitch=12*drop+8*pulse(.324,.16)-7*spring;scan=-.092*drop
        blink=splat;spout=.38*splat;crown=27*splat-14*spring
        for i in angles:
            delay=(abs(i)-1)*.046
            spread=span(.089+delay,.273+delay,.4+delay,.554+delay)
            bounce=pulse(.561+delay,.202)
            bend(i,'hang',1-ease(t,.034+delay,.247+delay))
            bend(i,'flat',spread)
            bend(i,'fist' if abs(i) in (1,4) else 'open',.83*bounce)
            angles[i][4]-=24*pulse(.715+delay,.129)
    elif state=='success_1':
        present=span(.019,.227,.681,.952)
        bow=pulse(.536,.287)
        pitch=18*bow-6*present;lift=-.112*bow
        blink=.98*bow;glance=.044*present
        pair(2,'high',present,5)
        pair(1,'flat',bow)
        pair(3,'wave',.74*present)
    elif state=='success_2':
        turn=14*u*q;roll=9*u*q;glance=.076*u*q
        brow=-11*q;wink=.96*pulse(.58,.184)
        for j,i in enumerate((-4,-3,-2,-1,1,2,3,4)):
            k=pulse(.184+.088*j,.173)
            bend(i,'high',k);angles[i][4]-=21*k
    elif state=='failed_1':
        miss=pulse(.311,.241)
        check=span(.342,.54,.779,.961)
        pitch=8*miss+13*check;lift=-.075*check
        scan=-.073*check;height=1-.651*check;brow=-14*check;spout=-.361*check
        pair(1,'hook',miss,-16)
        pair(1,'lift',check,14)
    elif state=='failed_2':
        tip=span(.031,.274,.434,.749)
        save=pulse(.676,.283)
        slip=.151*tip-.057*save;roll=21*tip-8*save
        lift=-.063*tip;blink=pulse(.316,.129);glance=.07*tip
        bend(2,'flat',tip)
        bend(-2,'wave',tip)
        bend(1,'tap',save)
        bend(3,'tap',save)
    elif state=='wake':
        doze=1-ease(t,.06,.508);pop=pulse(.596,.245)
        pitch=13*doze-11*pop;bank=-8*doze;lift=-.121*doze+.085*pop
        height=1-.907*doze+.163*pop;width=1+.24*doze
        scan=-.047*doze;crown=-12*doze+15*pop;spout=-.28*doze
        for i in angles:
            bend(i,'coil',.56*doze)
        pair(1,'open',.83*pop)
    elif state=='focus':
        ready=ease(t,.273,.927)
        pitch=8*ready;scan=-.058*ready;height=1-.22*ready
        brow=13*ready;lift=-.063*pulse(.585,.286)
        for i in angles:
            bend(i,'tap',.8*pulse(.269+.098*abs(i),.247))
    elif state=='settle':
        unzip=span(.023,.238,.524,.972)
        pitch=-9*unzip;bank=-8*unzip;lift=.058*unzip;blink=.91*pulse(.511,.212)
        for i in angles:
            bend(i,'curve',.73*pulse(.164+.084*(i+4),.219))
    elif state=='secret_1':
        # Cross the shafts in separate vertical planes. Both tips curl back
        # inward, tug against the loop, then unwind in reverse order.
        upper=span(.062,.253,.738,.954)
        lower=span(.172,.354,.62,.862)
        tug=pulse(.45,.051)+pulse(.578,.053)
        see=span(.235,.404,.601,.789)
        pitch=12*see;roll=6*see-7*tug;glance=.068*v*see;scan=-.083*see
        brow=-18*see;spout=.54*tug;blink=pulse(.852,.059)
        bend(-1,(1,-11,-24,-39,-34),upper,(-25,-53,-99,-133,-201))
        bend(1,(41,19,-2,-27,-81),lower,(-26,-56,-81,-128,-211))
        for s in (-1,1):
            steer[s][3]+=21*tug*s
            angles[s][4]-=13*tug
        bend(-2,'wave',.91*pulse(.68,.21))
    elif state=='secret_2':
        # Index the table exactly four notches. Each of the four neighbouring
        # pairs gets the front spot, where the two illuminated fingertips meet.
        for slot,(left,right) in enumerate(((-1,1),(-3,-2),(4,-4),(2,3))):
            peak=.129+.232*slot
            clap=pulse(peak,.061)
            turn+=90*ease(t,peak+.042,peak+.184)
            for i,side in [(left,1),(right,-1)]:
                swing=span(peak-.109,peak-.017,peak+.023,peak+.101)
                bend(i,(14,-6,-24,-41,-18),swing)
                for j,gain in enumerate((.04,.21,.54,.91,1.33)):
                    steer[i][j]+=58.5*side*gain*clap
            pump+=.51*clap;bank+=7*(-1)**slot*clap
        yaw=11*v*q;glance=.063*v*q;wink=.92*pulse(.824,.069)
    elif state=='secret_3':
        afloat=span(.123,.292,.673,.929)
        hop=.367*afloat+.109*v*afloat
        turn=360*ease(t,.185,.807);pitch=-9*afloat;roll=7*u*q
        width=1+.17*q;spout=.589*afloat
        for i in angles:
            bend(i,'hang',(.51+.4*sin(3*phase-.47*abs(i)))*afloat)
            angles[i][3]+=42*sin(3*phase-.671)*afloat
    else:
        raise KeyError(state)
    setpose(plate,(0,0,hop),(0,0,turn))
    counter=-turn if state=='secret_2' else 0
    setpose(body,(slip,lean,lift),(pitch*.54,roll*.61,yaw*.44+counter))
    setpose(head,r=(pitch*.46+nod,roll*.39+bank,yaw*.56))
    setpose(crest,r=(crown,-roll*.47,0))
    setpose(stem,r=(-crown*.39,6*v-bank*.62,0))
    setpose(nozzle,p=(0,-.099*pump,.021*spout),s=(1+.32*spout,1+.32*pump,1+.42*spout))
    for s in (-1,1):
        closed=max(blink,wink if s==1 else 0)
        setpose(eyes[s],(glance,0,scan),s=(width+.13*closed,1,max(.077,height*(1-.941*closed))))
        setpose(brows[s],p=(glance*.62,0,scan*.41-.071*closed),r=(0,-s*brow,0))
    for i,curve in angles.items():
        for j,(p,r) in enumerate(chain(i,curve,steer[i],hop)):
            arm,base,rest=arms[i,j]
            setpose(arm,tuple(v-w for v,w in zip(p,base)),tuple(v-w for v,w in zip(r,rest)))
