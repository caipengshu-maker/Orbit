"""FOLD – an alert folded-metal song crane.

The leading edge and fan carry different keyed tracks. Each feather is a single
folded blank with a narrow contrasting return. Pins and feet use two-link IK.
"""
from studio import *
from parts import compact,canopy
from surfaces import loft
palette('#f9f7f2','#a2ccef','#175b9b','#7ffbff')
material('Sun','#ff913d',.47,.263);material('Brass','#e5b05a',.79,.225)
material('Slate','#243044',.54,.295);material('Iris','#081729',.31,.145)
material('Edge','#d8ebf7',.68,.227);material('Ocean','#20445c',.48,.282)
root=joint('FoldRoot');body=joint('Sternum',root,(0,.014,1.334))

def blank(parent,mat,name,points,faces,thick=.012):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(points,[],faces);mesh.update();mesh.materials.append(MATS[mat]);obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj);obj.parent=parent
    bevel=obj.modifiers.new('Coin edge','BEVEL');bevel.width=thick;bevel.segments=3;bevel.harden_normals=True
    obj.modifiers.new('Pressed planes','WEIGHTED_NORMAL').keep_sharp=True
    return obj

def blade(parent,mat,l,w,h=.044,name='Knife',inset=0):
    # Root at the pivot, length down -Z. A peaked ridge catches the rim light.
    vs=[(-w*.61,0,.039),(-w,0,-l*.214),(-w*.67,0,-l*.481),(.05*w,0,-l),(.86*w,0,-l*.417),(w,0,-l*.151),(.46*w,0,.036)]
    count=len(vs);vs.extend([(x,y+.046,z) for x,y,z in vs]);vs.append((0,-h,-l*.312));vs.append((0,.046+h*.52,-l*.36))
    fs=[]
    for j in range(count):
        k=(j+1)%count;fs.extend([(j,k,14),(k+count,j+count,15),(j,j+count,k+count,k)])
    o=blank(parent,mat,name,vs,fs,.009);o.location.y=inset;return o

loft(body,'Slate',[(-.53,.192,.252,.09,0),(-.386,.351,.448,.078,0),(-.036,.482,.607,.032,0),(.204,.469,.535,-.019,0),(.374,.36,.35,-.064,0),(.401,.224,.271,-.072,0)],.84,n=12)
loft(body,'primary',[(-.47,.241,.34,-.01,0),(-.315,.394,.499,.014,0),(-.062,.476,.608,-.038,0),(.189,.469,.559,-.078,0),(.284,.392,.398,-.072,0)],.817,n=12)
for i in range(3):
    pin=joint('Bib'+str(i),body,(0,-.612-i*.027,.194-i*.098),(-19-i*5,0,0))
    blade(pin,['accent','secondary','primary'][i],.328-i*.011,.235-.032*i,.057)
neck=joint('Reed',body,(0,-.15,.192),(-7,0,0));cyl(neck,'Slate',(0,0,.284),.184,.614,b=.046)
for i in range(4):cyl(neck,['Brass','secondary','primary','accent'][i],(0,0,.143+.095*i),.232-i*.009,.083,b=.027)
head=joint('Crown',neck,(0,-.144,.726),(7,0,0))
loft(head,'primary',[(-.397,.205,.205,0,0),(-.313,.428,.367,.011,0),(-.157,.59,.491,.028,0),(.098,.635,.497,.037,0),(.25,.561,.452,.047,0),(.37,.405,.312,.057,0),(.421,.181,.15,.059,0)],.82,n=16)
visor=joint('Dihedral',head,(0,-.286,-.016),(90,0,0))
loft(visor,'accent',[(-.093,.582,.274,.0,0),(-.014,.647,.317,.0,0),(.1,.568,.268,0,0),(.166,.413,.2,.0,0)],.718,n=16)
loft(visor,'Iris',[(.018,.613,.278,0,0),(.094,.585,.27,0,0),(.187,.516,.24,0,0),(.248,.343,.207,0,0),(.278,.176,.16,0,0)],.758,n=24)
beak=joint('Bill',head,(0,-.516,-.126))
blank(beak,'Sun','Mandible',[(-.16,0,0),(.16,0,0),(0,-.336,-.044),(0,-.014,.138),(0,.083,-.017)],[(0,2,3),(2,1,3),(1,4,3),(4,0,3),(0,4,1,2)],.019)
jaw=joint('Chin',beak,(0,.011,-.022))
blank(jaw,'Brass','Lower',[(-.121,0,-.004),(.121,0,-.004),(0,-.299,-.042),(0,-.011,-.104)],[(0,3,2),(2,3,1),(1,3,0),(0,2,1)],.013)
crests=[];wings=[];fans=[];quills=[];eyes=[];toes=[];hips=[];shins=[];tails=[];lids=[]
for i in (-1,0,1):
    crest=joint('Plume'+str(i+1),head,(i*.134,.008,.362),(145-8*abs(i),i*31,0));crests.append(crest)
    blade(crest,'Sun' if i==0 else 'accent',.487-.091*abs(i),.093,.044)
    tail=joint('Vane'+str(i+1),body,(i*.113,.472,-.026),(53,-i*22,0));tails.append(tail)
    blade(tail,['secondary','accent','secondary'][i+1],1.024-.164*abs(i),.147,.056)
for s in (-1,1):
    tag='L' if s<0 else 'R'
    eye=joint('FoldEye'+tag,head,(s*.279,-.555,-.002),(0,0,s*9));eyes.append(eye)
    ball(eye,'eye',(0,0,0),(.064,.029,.105));ball(eye,'light',(-.013,-.022,.034),(.031,.011,.046))
    lid=joint('Brow'+tag,head,(s*.292,-.545,.152),(0,-s*5,s*12));lids.append(lid)
    box(lid,'Edge',(0,0,0),(.167,.023,.022),.011)
    for j in (0,1):box(head,'Sun',(s*(.4+.043*j),-.511+j*.017,-.104),(.027,.026,.057),.01,(0,26*s,23*s))
    for mat,x,r,d in [('Slate',.586,.17,.073),('Edge',.613,.146,.068),('accent',.646,.114,.039),('Brass',.671,.064,.027)]:
        cyl(head,mat,(s*x,.068,-.035),r,d,(0,90,0),.012)
    wing=joint('Elbow'+tag,body,(s*.451,-.039,.182),(17,-s*18,0));wings.append(wing)
    for mat,x,r,d in [('Slate',.006,.186,.237),('accent',.085,.159,.119),('Edge',.162,.117,.074),('Brass',.195,.066,.042)]:
        cyl(wing,mat,(s*x,0,0),r,d,(0,90,0),.015)
    box(wing,'Slate',(.216*s,0,0),(.009,.018,.079),.004,(27*s,0,0),'Wing key')
    for k in range(3):
        a=tau*k/3
        cyl(wing,'Slate',(.197*s,.086*cos(a),.086*sin(a)),.014,.013,
            (0,90,0),.003,8,'Crown pin')
    blade(wing,'primary',.74,.215,.062,'Scapula',-.089)
    blade(wing,'Edge',.48,.14,.047,'Inset',-.117)
    rod(wing,'Slate',(0,0,-.03),(0,.028,-.472),.08)
    cyl(wing,'Brass',(0,.013,-.368),.124,.114,(90,0,0),.022)
    fan=joint('Wrist'+tag,wing,(0,.01,-.326),(11,s*4,0));fans.append(fan)
    row=[];quills.append(row)
    for i in range(5):
        k=i-2;n=joint('Flight'+tag+str(i),fan,(s*.047*k,.058*i,-.019*abs(k)),(k*6,-s*k*6,0));row.append(n)
        l=.914-.076*abs(k)+.036*k
        blade(n,['accent','secondary','primary','secondary','accent'][i],l,.168,.049,'Flight')
        if i in (0,2,4):blade(n,'primary' if i!=2 else 'Brass',l*.63,.079,.031,'Inlay',-.036)
    hip=joint('Stilt'+tag,body,(s*.234,.031,-.348));hips.append(hip)
    cyl(hip,'Slate',(0,0,0),.14,.242,(0,90,0),.027)
    rod(hip,'Slate',(0,0,0),(0,.143,-.39),.077)
    rod(hip,'secondary',(0,.028,-.072),(0,.099,-.289),.119)
    knee=joint('Shank'+tag,hip,(0,.143,-.39));shins.append(knee)
    cyl(knee,'Slate',(0,0,0),.119,.173,(0,90,0),.027)
    cyl(knee,'Brass',(s*.099,0,0),.072,.048,(0,90,0),.014)
    cyl(knee,'Slate',(s*.124,0,0),.032,.012,(0,90,0),.004,6,'Hinge pin')
    rod(knee,'Brass',(0,0,0),(0,-.209,-.47),.063)
    rod(knee,'accent',(0,-.067,-.155),(0,-.163,-.376),.088)
    foot=joint('Perch'+tag,knee,(0,-.209,-.47));toes.append(foot)
    ball(foot,'Slate',(0,.034,-.011),(.141,.164,.115))
    for i in (-1,0,1):
        q=(i*.13,-.322+.087*abs(i),-.059);rod(foot,'Sun',(0,0,-.037),q,.053)
        ball(foot,'Slate',q,(.056,.081,.057),(0,0,27*i))
    rod(foot,'Brass',(0,0,-.044),(0,.219,-.056),.047)
anchors(root,head,(0,-.573,0),body,(0,0,0),3.12)
compact(root)
SECONDARY=['Plume1','Vane1'];EYES=['FoldEyeL','FoldEyeR']
LABELS={
'idle':'闻风立羽','working':'顺行校对','thinking':'一足沉吟','tool_running':'尖喙啄击','waiting':'偏颈展掌',
'approval_enter':'起冠迎信','approval_hold':'持翼等候','approved':'收翼回礼','success':'轻跃双拍','failed':'垂翼后退','offline':'转颈听音','sleep':'藏喙翅下',
'working_1':'交翼翻页','working_2':'低首巡行','working_3':'测量风向','thinking_1':'绕颈画弧','thinking_2':'金冠寻星','thinking_3':'俯身验足',
 'tool_running_1':'钢羽裁纸','tool_running_2':'扇动拂尘','tool_running_3':'爪尖压线',
 'life_1':'单脚收腿','life_2':'逐片理羽','life_3':'掸去雨珠','life_4':'伸颈清嗓','life_5':'交腿歇息','life_6':'尾扇试开','life_7':'收拢羽冠','life_8':'探步过水',
 'touch_head':'顺势低头','touch_body':'挺胸应声','touch_side':'单翼遮脸','touch_repeat':'惊起回旋','drag':'悬空滑翔','land':'屈腿合翼',
 'success_1':'展翅鞠躬','success_2':'踏羽旋舞','failed_1':'失衡点地','failed_2':'藏冠抿喙','wake':'扬冠出羽','focus':'合翅前倾','settle':'回首敛羽',
 'secret_1':'折翼俯冲','secret_2':'羽笔签名','secret_3':'纸鹤行礼'}
LENGTHS={'life_1':4.6,'life_2':6.2,'life_3':3.4,'secret_1':5.4,'secret_2':5.6,'secret_3':5.2}

def pose(state,t):
    def ramp(a,b):return .5-.5*cos(pi*max(0,min(1,(t-a)/(b-a))))
    def p(at,span):return .5+.5*cos(pi*min(1,abs(t-at)/span))
    def hold(a,b,c,d):return ramp(a,b)-ramp(c,d)
    a=tau*t;w=sin(a);h=sin(2*a);b=sin(pi*t)**2
    pitch=roll=yaw=eye_x=eye_z=lean=bank=shift=side=lift=spin=stretch=neck_tilt=crest=tail=flare=blink=wink=chirp=spread=splay=flap=draw=trail=turn=aim=0.
    grin=1;breath=.017*w;legs=[[0.,0.,0.,0.] for _ in range(2)];openings=[0.,0.];elbows=[0.,0.];tips=[0.,0.];silks=[0.]*5
    def foot(i,up,fwd=0,out=0,angle=0):legs[i]=[up,fwd,out,angle]
    if state=='idle':
        s=hold(.122,.184,.344,.411);n=hold(.37,.472,.63,.773)
        crest=22*p(.129,.066)+14*p(.551,.082);yaw=24*s-16*n;roll=-7*s+9*n;turn=5*s-3*n;eye_x=.036*s-.027*n
        blink=p(.278,.021)+p(.684,.021);tail=5*h;spread=3*w;trail=4*h;stretch=.033*s
    elif state=='working':
        yaw=20*w;pitch=12+4*h;eye_x=.032*sin(a+.64);neck_tilt=7+3*h;tail=6*w;openings=[4*h,13*p(.538,.179)]
        blink=p(.768,.043);foot(1,.102*p(.337,.153),.065*p(.337,.153))
    elif state=='thinking':
        side=-.087;foot(1,.31+.049*w,.137,0,24);roll=11+6*h;yaw=-13+12*w;pitch=-9;eye_z=.028;crest=16*h
        bank=-4;openings=[7,15];tail=11;wink=p(.673,.108)
    elif state=='tool_running':
        tap=p(.189,.149)+p(.463,.139)+.77*p(.817,.112);lean=7*tap;neck_tilt=22*tap;pitch=17*tap;chirp=14*tap;breath=-.097*tap
        crest=-18*tap;spread=9*tap;tail=12*tap;grin=.89-.31*tap
    elif state=='waiting':
        roll=-12+4*w;yaw=8;openings=[6,31+4*h];tips=[0,-12];crest=11*p(.48,.13);blink=p(.572,.053);tail=4*w
    elif state.startswith('approval'):
        held=state=='approval_hold';alert=1 if held else ramp(.012,.284);q=1 if held else ramp(.178,.719);r=1 if held else ramp(.303,.957)
        crest=24*alert;stretch=.102*q;pitch=-9*q;spread=29*r;flap=-6*r;splay=4*r;eye_z=.024*r;grin=1+.14*alert
        if held:blink=p(.511,.051)
    elif state=='approved':
        q=p(.437,.328);spread=32*(1-ramp(.134,.66));lean=11*q;pitch=17*q;crest=-24*q;tail=13*q;blink=p(.45,.167);chirp=9*p(.759,.112)
    elif state=='success':
        air=p(.442,.309);lift=.353*air;breath=-.131*p(.158,.138)-.09*p(.766,.136);spread=74*p(.317,.217)+52*p(.648,.212)
        flap=-8*air;crest=23*air;pitch=-14*air;tail=24*air;chirp=19*p(.58,.177);flare=14*air
        for i in range(2):foot(i,.153*air,-.141*air,0,24*air)
    elif state=='failed':
        snap=p(.16,.156);breath=.041*snap-.146*b;pitch=-18*snap+24*b;shift=.135*snap;crest=-44*b;openings=[34*snap,15*snap];grin=1-.64*b
        roll=9*b;lean=12*b;blink=p(.319,.088);tail=-13*b
    elif state=='offline':
        crest=-18+13*h;roll=13;pitch=6;yaw=29*w;eye_x=.03*sin(a+.56);grin=.53+.28*p(.65,.104);breath=-.073;aim=6*w
    elif state=='sleep':
        yaw=-64;roll=-15;pitch=19;neck_tilt=13;stretch=-.116;breath=-.126+.019*w;grin=.08;crest=-38;tail=4*w;draw=6
    elif state=='working_1':
        for j in range(2):
            stage=hold(.042+.386*j,.175+.386*j,.288+.386*j,.489+.386*j);openings[j]=24*stage;elbows[j]=-42*stage;tips[j]=22*stage
            yaw+=(j*2-1)*19*stage;roll+=(1-j*2)*9*stage;pitch+=14*stage
        blink=p(.413,.04);crest=9*h
    elif state=='working_2':
        c=hold(.061,.212,.723,.916);lean=14*c;neck_tilt=17*c;pitch=7*c;breath=-.104*c;yaw=17*c*w;tail=11*c;draw=14*c
        for i in range(2):
            k=p(.317+i*.307,.158);foot(i,.177*k,.152*k*(1 if i==0 else -1),0,13*k)
        bank=6*h;eye_z=-.033*c
    elif state=='working_3':
        c=hold(.026,.24,.774,.943);spread=54*c+12*h;neck_tilt=-16*c;crest=18*c;trail=13*h;eye_x=.033*w;yaw=19*w;roll=9*h
        flare=17*c;aim=-9*w;blink=p(.531,.056)
    elif state=='thinking_1':
        c=hold(.022,.223,.786,.979);pitch=-15*h*c;roll=14*w;neck_tilt=13*cos(a)*c;yaw=36*w*c;stretch=.124*c;eye_z=.022*h;grin=1-.37*c
        openings=[12*c,4*c];crest=14*c;tail=12*w
    elif state=='thinking_2':
        c=hold(.129,.331,.71,.916);pitch=-23*c;lean=-8*c;crest=28*c;stretch=.139*c;eye_z=.032*c;eye_x=.029*h;chirp=9*p(.57,.139)
        wink=p(.49,.119);splay=12*c;spread=22*c;flare=11*c;tail=-17*c
    elif state=='thinking_3':
        c=hold(.103,.296,.71,.936);k=p(.627,.166);foot(0,.449*c,.244*c,.127*c,19*k);side=.107*c;turn=-12*c;lean=16*c;neck_tilt=23*c
        roll=-13*c;pitch=14*c;openings=[14*c,35*c];wink=k;tail=13*c;crest=-19*c
    elif state=='tool_running_1':
        lift_arm=hold(.061,.296,.38,.538);cut=p(.562,.187);reopen=p(.741,.161);openings=[14*cut,65*lift_arm+27*reopen]
        elbows[1]=-52*cut;tips[1]=27*cut;breath=-.133*cut;neck_tilt=17*cut;yaw=21*lift_arm+8*cut;bank=11*cut;tail=22*cut
    elif state=='tool_running_2':
        c=hold(.036,.245,.728,.931);spread=(43+21*sin(3*a))*c;flap=23*cos(3*a)*c;pitch=13*c;blink=p(.652,.074);flare=17*c
        tail=13*h;crest=-27*c;lean=-7*c;stretch=-.072*c
    elif state=='tool_running_3':
        c=hold(.019,.247,.81,.934);step=p(.228,.176)+.69*p(.523,.129)+.46*p(.773,.103);foot(1,.38*step,.151*step,.056*step,14*step)
        openings=[42*c,18*c];side=-.097*c;bank=-9*c;yaw=19*c;pitch=19*c;tail=13*c;crest=14*h
    elif state=='life_1':
        c=hold(.124,.31,.748,.938);foot(1,.537*c,-.038*c,-.121*c,49*c);side=-.196*hold(.047,.277,.756,.963);bank=-6*c
        pitch=9*c;roll=-9*c;grin=1-.86*p(.612,.179);draw=16*c;openings=[18*c,5*c];tail=18*c;crest=-25*c
    elif state=='life_2':
        c=hold(.055,.193,.82,.963);openings[1]=31*c;elbows[1]=-31*c;yaw=54*c;lean=11*c;neck_tilt=16*c;roll=21*c;bank=9*c;tail=17*c;crest=-24*c
        for j in range(5):
            q=p(.273+j*.116,.067);silks[j]=29*q;pitch+=12*q;chirp+=14*q;wink+=q;tips[1]+=(j-2)*4*q
    elif state=='life_3':
        c=hold(.076,.264,.68,.911);spread=(31+11*sin(5*a))*c;roll=17*sin(4*a)*c;crest=23*cos(4*a)*c;trail=14*sin(5*a)*c
        blink=c;tail=16*h;flare=13*c;breath=-.09*p(.776,.154)
    elif state=='life_4':
        c=hold(.081,.326,.68,.936);stretch=.156*c;neck_tilt=-16*c;pitch=-21*c;chirp=(23+7*cos(4*a))*c;grin=1-.85*c
        crest=24*c;openings=[25*c,21*c];flap=-9*c;tail=-13*c
    elif state=='life_5':
        c=hold(.113,.311,.746,.913);foot(0,.31*c,.172*c,.341*c,13*c);side=.132*c;roll=13*c;lean=-8*c;crest=-19*c;draw=16*c
        blink=p(.516,.128);yaw=29*c;flare=16*c;shift=.094*c
    elif state=='life_6':
        c=hold(.044,.251,.746,.94);tail=39*c;flare=(24+9*h)*c;aim=26*w*c;yaw=61*c;turn=14*c;eye_x=.044*c;roll=-12*c;crest=13*h;blink=p(.584,.042)
    elif state=='life_7':
        c=hold(.117,.321,.718,.881);crest=-71*c;roll=18*c;pitch=-17*c;openings[0]=26*c;elbows[0]=-26*c;neck_tilt=14*c
        blink=p(.485,.193);chirp=11*p(.847,.09);stretch=-.103*c
    elif state=='life_8':
        k=p(.346,.248);j=p(.682,.177);foot(1,.252*k+.108*j,.334*k,.078*k,18*k);side=-.128*b;pitch=21*b;roll=10*j;spread=23*b
        bank=6*h;tail=11*b;crest=26*j;blink=p(.531,.062)
    elif state=='touch_head':
        c=p(.397,.366);pitch=19*c;crest=-61*c;neck_tilt=22*c;stretch=-.12*c;blink=c;roll=12*w;tail=11*c;chirp=13*p(.766,.116)
    elif state=='touch_body':
        c=hold(.081,.272,.571,.876);lean=-14*c;pitch=-8*c;spread=32*c;draw=22*c;crest=26*c;chirp=23*p(.351,.126)+17*p(.647,.11);flare=17*c
    elif state=='touch_side':
        c=hold(.043,.211,.566,.931);openings[1]=27*c;elbows[1]=-77*c;tips[1]=34*c;yaw=31*c;wink=c;bank=11*c;pitch=17*c;neck_tilt=23*c
        breath=-.077*c;crest=-33*c;tail=18*c
    elif state=='touch_repeat':
        k=p(.481,.314);lift=.344*k;spin=360*ramp(.168,.793);spread=53*k;flare=27*k;crest=23*k;draw=14*k;breath=-.118*(p(.138,.109)+p(.801,.118))
        foot(0,.271*k,.066*k,.145*k,22*k);foot(1,.125*k,-.143*k,.02*k,29*k);roll=14*h
    elif state=='drag':
        c=ramp(.0,.276);spread=(61+9*h)*c;tail=22*c;flare=16*c;lean=26*c;pitch=-16*c;crest=-17*c;lift=.163*c;bank=9*h;eye_z=-.024*c
        for i in range(2):foot(i,.341*c,-.19*c,.044*c,34*c)
    elif state=='land':
        start=1-ramp(.126,.591);j=p(.334,.201);lift=.176*(1-ramp(0,.258));spread=61*start;lean=23*start;pitch=-16*start+21*j;crest=24*j;breath=-.166*j
        blink=p(.334,.097);tail=23*j;flare=11*start;neck_tilt=14*j;roll=8*p(.64,.212)
    elif state=='success_1':
        c=hold(.065,.236,.749,.966);bend=hold(.242,.42,.556,.79);spread=61*c;flap=19*bend;trail=9*h*c;lean=24*bend;pitch=11*bend
        neck_tilt=18*bend;blink=bend;crest=-21*bend;tail=19*bend;flare=17*c;breath=-.102*bend
    elif state=='success_2':
        c=hold(.13,.29,.715,.922);foot(1,.441*c,.181*c,.09*c,29*c);side=-.142*c;openings=[41*c,71*c];yaw=46*h*c;turn=16*h*c
        flare=17*c;tail=16*w;crest=23*c;roll=12*w;chirp=14*p(.714,.119);wink=p(.753,.093)
    elif state=='failed_1':
        j=p(.243,.171);k=p(.548,.254);foot(0,.31*j,.22*j,-.124*j,17*j);bank=19*j-11*k;openings=[54*j,47*k];breath=-.158*k
        lean=21*k;pitch=15*k;neck_tilt=17*k;blink=k;tail=21*k;crest=-34*k
    elif state=='failed_2':
        c=hold(.118,.338,.72,.93);crest=-66*c;pitch=18*c;yaw=-39*c;roll=-13*c;shift=.09*c;neck_tilt=-16*c;stretch=-.134*c;grin=1-.76*c;draw=19*c
        breath=-.141*c;tail=-12*c;eye_x=.029*p(.74,.092)
    elif state=='wake':
        c=1-ramp(.158,.795);yaw=-64*c;roll=-15*c;pitch=19*c;neck_tilt=13*c;stretch=-.116*c;breath=-.126*c;grin=1-.92*c;crest=-38*c+24*p(.572,.211)
        draw=6*c;spread=29*p(.636,.279);chirp=11*p(.824,.125)
    elif state=='focus':
        c=ramp(.126,.812);lean=9*c;neck_tilt=11*c;pitch=5*c;spread=19*b;draw=23*c;tail=14*c;crest=13*c;foot(0,.133*b,.079*b)
    elif state=='settle':
        c=p(.441,.356);draw=28*c;crest=-27*c;blink=c;yaw=29*c;roll=-9*c;tail=19*c;flare=12*c;breath=-.104*c
    elif state=='secret_1':
        # A low aerial arc: fold at the apex, tuck the claws, flare before touchdown.
        soar=hold(.114,.304,.494,.749);dive=hold(.362,.489,.568,.706);brake=p(.714,.133);air=hold(.117,.269,.608,.77)
        lift=.407*soar+.17*brake;spread=67*p(.239,.171)+68*brake+6*dive;draw=38*dive;lean=61*dive-11*soar+17*brake;pitch=-21*dive-11*brake
        tail=12*soar+27*brake;flare=23*brake;crest=-33*dive;neck_tilt=13*dive;shift=.14*soar-.243*brake;bank=-11*soar+14*dive
        breath=-.119*p(.11,.089)-.171*p(.793,.125);blink=p(.769,.059)
        for i in range(2):foot(i,.474*air,-.284*air,.034*air,41*air)
    elif state=='secret_2':
        c=hold(.082,.27,.711,.904);openings[1]=25*c;elbows[1]=(-56+17*w)*c;tips[1]=33*h*c;silks[4]=23*c;lean=16*c
        yaw=27*c+11*h;pitch=17*c;eye_x=.03*h;eye_z=.023*sin(3*a)*c;crest=17*c;blink=p(.781,.037);step=p(.82,.119);foot(1,.218*step,.094*step)
    elif state=='secret_3':
        c=hold(.07,.215,.694,.882);q=hold(.248,.41,.517,.682);foot(0,.511*c,.064*c,.127*c,39*c);side=.154*c;spread=42*c;flap=-47*q
        lean=19*q;pitch=16*q;neck_tilt=19*q;tail=22*q;flare=22*c;crest=-47*q;blink=q;chirp=14*p(.82,.064);draw=9*c
    else:raise ValueError(state)
    setpose(root,(0,0,lift),(0,0,spin));delta=Vector((side,shift,breath));torso=Euler(rad((lean,bank,turn))).to_matrix()
    setpose(body,p=delta,r=(lean,bank,turn));setpose(neck,r=(neck_tilt,0,0));setpose(head,(0,0,stretch),(pitch,roll,yaw));setpose(jaw,r=(chirp,0,0))
    for i in range(3):
        setpose(crests[i],r=(crest+3*sin(a-i*.36),(i-1)*crest*.18,0))
        setpose(tails[i],r=(tail+4*sin(a-.39*i),-flare*(i-1),aim))
    for i,s in enumerate((-1,1)):
        setpose(eyes[i],p=(eye_x,s*.142*eye_x,eye_z),s=(1,1,max(.073,grin-.93*blink-(wink if i==1 else 0))))
        setpose(lids[i],p=(0,0,.033*(grin-1)-.059*blink),r=(0,s*(6*(grin-1)+12*wink),0))
        setpose(wings[i],r=(flap+elbows[i]+draw,-s*(spread+openings[i]),0))
        setpose(fans[i],r=(trail+6*sin(a-.47)+draw*.54,s*(tips[i]+spread*.18),0))
        for j,q in enumerate(quills[i]):
            groove=silks[j] if s>0 else 0
            setpose(q,r=(groove+3*sin(a-.52*j)+splay*(j-2),-s*(groove*.4+(j-2)*spread*.07),0))
        # Plant the support foot in the root frame during whole-body moves.
        up,fwd,out,angle=legs[i];orig=BASE[hips[i]][0];goal=orig+Vector((s*out,-.066-fwd,-.86+up+.005*abs(angle)))
        x,y,z=torso.transposed()@(goal-delta)-orig
        abduction=atan2(-x,-z);z=-hypot(x,z)
        upper=hypot(.143,.39);lower=hypot(.209,.47);ext=max(0,hypot(y,z)+.001-upper-lower)
        shaft=lower+ext;jointAngle=acos(max(-1,min(1,(y*y+z*z-upper**2-shaft**2)/(2*upper*shaft))))
        first=atan2(z,y)+atan2(shaft*sin(jointAngle),upper+shaft*cos(jointAngle));hip=first-atan2(-.39,.143);shin=first-jointAngle-atan2(-.47,-.209)
        setpose(hips[i],r=(degrees(hip),degrees(abduction),0));setpose(shins[i],r=(degrees(shin-hip),0,0))
        ankle=((torso@Euler((shin,abduction,0)).to_matrix()).transposed()@Euler((radians(angle),0,0)).to_matrix()).to_euler()
        setpose(toes[i],p=(0,-.209*ext/lower,-.47*ext/lower),r=tuple(map(degrees,ankle)))
