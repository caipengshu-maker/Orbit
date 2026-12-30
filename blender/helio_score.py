"""A mechanical bestiary, part XI • 30 fps cue sheet for 衔曦.

All rotations are local degrees; points are in suspension coordinates.
The escapement is reversible. Its two wheels have a 3:2 tooth ratio.
Avoid hiding full turns in a transition: only the instrument itself spins.
"""
from math import tau, pi, sin, cos, degrees, atan2, hypot
from mathutils import Vector
from studio import setpose, BASE
from parts import ease, arch, gate

N=20
SIDES=((-1,'L'),(1,'R'))
X,Y,Z=map(Vector,((1,0,0),(0,1,0),(0,0,1)))
# Separate hanging and weight-bearing poses. Never shear the ring vertically:
# that collapses the vertical section of the spring into a knot of lames.
STREAM=tuple(map(Vector,(
    (-1.06,-.18,.638),(-1.13,-.11,.412),(-1.10,-.036,.155),(-1.0,.05,-.085),
    (-.854,.135,-.252),(-.671,.193,-.365),(-.462,.242,-.423),(-.25,.289,-.396),
    (-.024,.304,-.32),(.157,.319,-.176),(.347,.294,-.043),(.556,.246,.035),
    (.761,.159,.025),(.928,.027,-.067),(1.07,-.069,-.228),(1.138,-.17,-.439),
    (1.132,-.232,-.644),(1.039,-.301,-.828),(.884,-.346,-.956),(.706,-.378,-1.035))))
PENDULUM=tuple(map(Vector,(
    (-.866,-.157,.686),(-.96,-.072,.477),(-.969,.048,.291),(-.88,.162,.104),
    (-.727,.237,-.007),(-.526,.312,-.057),(-.304,.355,-.061),(-.091,.356,.004),
    (.092,.312,.12),(.291,.225,.246),(.506,.114,.273),(.703,.012,.207),
    (.832,-.036,.023),(.846,-.067,-.194),(.737,-.065,-.399),(.558,-.044,-.549),
    (.325,.005,-.641),(.146,.088,-.801),(.005,.167,-.986),(-.011,.198,-1.188))))

def rot(v):
    d=Vector(v)
    return Vector((0,-degrees(atan2(d.z,hypot(d.x,d.y))),degrees(atan2(d.y,d.x))))

def relative(a,b):
    return (a-b+180)%360-180

def perform(rig,state,t):
    # This solver has no retained state. A seek gives exactly the same result
    # as continuous playback, including spring tails after landing.
    def base(name):return BASE[rig[name]][0]
    def key(name,*args,**named):setpose(rig[name],*args,**named)
    def pulse(k,width):return arch(t,k,width)
    def stay(a,b,c,d):return gate(t,a,b,c,d)
    phi=t*tau
    w=sin(phi)
    h=1-cos(phi)
    breathe=sin(phi*.5)**2
    body=Vector()
    bank=Vector()
    crown=Vector()
    aim=Vector()
    sun=Vector()
    orbit=Vector()
    hands=[Vector(),Vector()]
    twist=[Vector(),Vector()]
    talon=Vector()
    look=Vector()
    blink=jaw=ears=feeler=smile=coil=underside=flex=bend=sway=0
    gear=dial=shutter=fan=comb=wave=sparks=leaf=0
    reach=0
    stretch_to=None
    grip=[0.,0.]
    vane=lambda f:0
    scatter=lambda f:Vector()
    finger=lambda side,j:0
    chain=lambda f:0
    if state=='idle':
        body.z=.049*w
        breath=.52*h
        crown.z=.038*breath
        aim.x=-3.6*breath
        aim.z=4*w
        ears=3.2*w
        feeler=4.1*w
        sun.z=.034*breath
        bend=.045*w
        sway=.056*breath
        gear=16*w
        dial=-9*w
        talon.y=-8*h
        vane=lambda f:4.5*(sin(phi-f*3.8)+sin(f*3.8))
    elif state=='working':
        wind=stay(.06,.28,.36,.65)
        flick=pulse(.43,.15)
        crown.z=-.077*wind
        aim.x=10*wind
        aim.y=-6*flick
        look.z=-.011*wind
        hands[0]=Vector((.043,-.039,.259))*wind+Z*.071*flick
        twist[0].y=24*wind-15*flick
        grip[0]=.51*wind
        gear=85*flick-19*wind
        dial=39*stay(.24,.46,.71,.96)
        finger=lambda s,j:(29-7*j)*pulse(.31+j*.038,.161) if s<0 else 0.
        chain=lambda f:11*pulse(.413+.379*f,.193)
    elif state=='thinking':
        # The final links reverse first. The brow finds the star a beat later.
        twistback=stay(.04,.42,.57,.96)
        aim.z=31*stay(.16,.47,.65,.96)
        aim.x=-21*twistback
        crown.x=.117*twistback
        look.x=.016*breathe
        ears=15*twistback
        talon.z=-41*twistback
        talon.y=-27*twistback
        scatter=lambda f:Vector((-.36,.28,.11))*twistback*ease(f,.52,1)
        coil=7*twistback
        bank.z=-4*w
        dial=-39*twistback
        shutter=.26*breathe
    elif state=='tool_running':
        wind=stay(.035,.219,.59,.954)
        lock=stay(.211,.295,.42,.61)
        cock=pulse(.21,.139)
        sun=Vector((0,-.089*wind,.097*wind-.059*lock))
        gear=65*lock-33*cock
        shutter=.51*cock
        dial=25*wind
        for k,(s,l) in enumerate(SIDES):
            hands[k]=X*s*(.128*cock-.05*lock)+Z*.143*lock
            twist[k].y=s*(32*lock+11*cock)
            grip[k]=.8*lock-.53*cock
        aim.x=8*lock
        fan=-11*wind
        bend=-.051*lock
    elif state=='waiting':
        crown=Vector((.01,-.031,.086+.019*w))
        aim=Vector((-17+2*w,-8+1.7*h,-7))
        sun.x=-.08
        look.z=.012
        feeler=-9+4*w
        talon.x=13*w
        ears=7+2*w
        body.z=.022*w
        flex=.029*w
        dial=9*h
    elif state in ('approval_enter','approval_hold'):
        # No meaningful movement towards a choice. Keep the mouth, iris and
        # lights stable throughout the host's decision interval.
        enter=state=='approval_enter'
        clear=ease(t,.0,.91) if enter else 1.
        settle=pulse(.66,.31) if enter else 0
        quiet=0 if enter else w
        body=Vector((-.117*clear,0,-.082*clear-.017*settle+.011*quiet))
        aim.x=-5*clear
        aim.z=-14*clear+2*settle
        feeler=18*clear
        sun=Vector((-.179,0,-.085))*clear
        coil=9*clear
        comb=-18*clear
        gear=2*quiet
        talon.x=1.75*quiet
    elif state=='approved':
        bow=pulse(.33,.294)
        rise=pulse(.695,.265)
        crown=Vector((0,-.071,-.134))*bow+Z*.059*rise
        aim.x=28*bow-6*rise
        feeler=16*pulse(.484,.37)
        blink=.86*pulse(.319,.148)
        ears=-11*bow+7*rise
        bank.x=3*bow
        gear=31*rise
        talon.y=13*pulse(.713,.275)
    elif state=='success':
        recoil=pulse(.144,.144)
        reach=stay(.128,.389,.535,.985)
        crown.z=.184*reach-.099*recoil
        aim.x=-26*reach+16*recoil
        aim.z=12*reach
        body.z=.125*reach-.103*recoil
        ears=18*reach
        feeler=-23*reach
        fan=24*reach
        shutter=.82*reach
        dial=76*reach
        vane=lambda f:47*stay(.132+f*.196,.315+f*.196,.551+f*.168,.815+f*.173)-7*pulse(.361+f*.167,.104)
        jaw=.43*reach
    elif state=='failed':
        slip=stay(.0,.214,.282,.526)
        catch=stay(.208,.454,.499,.92)
        sun=Vector((.319*slip-.14*catch,.054*slip,-.281*slip+.09*catch))
        orbit.z=61*slip
        hands[0]=Vector((-.16*slip,-.063,-.219*slip+.18*catch))*breathe
        hands[1]=Z*(-.144*slip+.164*catch)
        twist[1].y=-45*catch
        aim=Vector((23*slip,13*catch,27*slip-9*catch))
        jaw=.39*slip
        gear=-97*catch
        dial=122*slip
        bank.y=9*slip-4*catch
        talon.z=-41*pulse(.562,.41)
    elif state=='offline':
        feeler=23+10*w
        ears=-22+3*h
        blink=.36+.12*h
        aim=Vector((17+3*w,-5*w,-6+12*w))
        crown.z=-.126
        sun.z=-.117
        body.z=-.063+.022*w
        coil=-7
        comb=-25
        shutter=-.089
        sway=.07*w
    elif state in ('sleep','wake'):
        rest=1 if state=='sleep' else 1-ease(t,.139,.784)
        rise=0 if state=='sleep' else pulse(.756,.242)
        quiet=w if state=='sleep' else 0
        pre=0 if state=='sleep' else pulse(.096,.096)
        body.z=-.098*rest+.016*quiet+.059*rise
        crown=Vector((.322,-.094,-.481))*rest+Z*(.023*quiet+.085*rise)
        aim=Vector((7*rest-9*rise,-13*rest,-14*rest))
        blink=.935*rest
        feeler=12*rest-21*pre
        ears=-24*rest+11*rise
        sun=Vector((-.11,0,-.326))*rest
        bend=-.152*rest
        comb=-29*rest
        talon=Vector((-24,-33,-5))*rest
        shutter=-.108*rest
        scatter=lambda f:Vector((-.593,-.375,-1.011))*ease(f,.53,1)*rest
        vane=lambda f:7*rise*sin(f*4)
    elif state=='arrival':
        u=t*5.2
        griptime=gate(u,1.16,1.77,2.08,2.92)
        uncoil=1-ease(u,1.65,2.98)
        peek=arch(u,1.86,.471)
        crouch=arch(u,4.616,.345)
        body.z=-.134*crouch+.041*arch(u,4.927,.252)
        crown=Vector(((.762+.085*griptime)*uncoil,.403*uncoil,-.19*uncoil-.08*crouch))
        aim=Vector((9*uncoil+13*crouch-7*arch(u,4.937,.246),11*griptime,-25*uncoil))
        look.x=.024*peek
        look.z=.011*peek
        seek=1-ease(u,.32,1.11)
        reach=1-ease(u,2.05,3.1)
        hands[0]=Vector(((.48+.203*seek)*reach-.54*griptime,.239*seek-.24*reach,(.337+.08*seek)*reach+.16*griptime))
        twist[0]=Vector((12*griptime,158*reach+19*seek-15*griptime,8*reach-14*griptime))
        finger=lambda s,j:36*arch(u,.911+j*.113,.259)-12*griptime if s==-1 else 0
        hands[1]=Vector((.24,.138,-.082))*gate(u,2.26,2.718,3.51,4.366)
        def emerging(f):
            a=2.36+.092*(N-1)*f
            p=base('Link%02d'%round(f*(N-1)))
            flexion=ease(f,.468,.726)
            half=ease(u,a-.037,a+.547)
            strike=arch(u,a+.277,.297)
            delta=Vector((-p.x*(.58+.42*flexion),.393,-p.z*(.47+.53*flexion)))
            delta.x+=.104*flexion
            return delta*(1-half)+Vector((.047,-.028,-.174))*strike*flexion
        scatter=emerging
        vane=lambda f:-21*(1-ease(u,2.95+1.39*f,3.4+1.39*f))+11*arch(u,3.46+1.42*f,.218)
        talon.y=-92*(1-ease(u,4.237,4.581))+31*arch(u,4.673,.224)-9*arch(u,4.912,.207)
        sun=Vector((.39,.033,.21))*(1-ease(u,4.0,4.53))
        shutter=.745*arch(u,4.42,.359)
        feeler=-14*arch(u,2.39,.719)+13*arch(u,4.665,.257)
        ears=-23*griptime+12*arch(u,2.779,.525)
        dial=86*arch(u,4.161,.494)
    elif state=='working_1':
        # A mechanical inspection wave runs along the back then resets.
        track=stay(0,.234,.683,.982)
        aim=Vector((19*w,-13*track,31*track))
        crown=Vector((.082,0,.066))*track
        ears=13*track
        wave=.059*breathe
        chain=lambda f:17*pulse(.165+f*.631,.155)
        vane=lambda f:53*pulse(.096+f*.681,.119)-21*pulse(.231+f*.654,.105)
        gear=12*sin(phi*7)*track
        talon.x=30*pulse(.841,.156)
    elif state=='working_2':
        # Three unequal, ratcheted advances. The right hand never lets go.
        step=sum(ease(t,u,u+.091) for u in (.143,.343,.603))
        touch=sum(pulse(u,.089) for u in (.157,.353,.594))
        release=ease(t,.778,1)
        dial=30*step-90*release
        gear=35*step-105*release
        sun.z=.075*breathe
        hands[1]=(X*.042+Z*.26)*touch
        twist[1].x=24*touch
        grip[0]=.72*breathe
        grip[1]=-.53*touch
        aim.x=13*breathe
        blink=.34*pulse(.755,.074)
        look.x=.01*touch
        bank.z=6*breathe
    elif state=='working_3':
        # Circumnavigate the suspended disk. The muzzle traces an ellipse.
        aim=Vector((14*breathe,13*w,22*w))
        crown=Vector((.183*w,-.094*h,-.137*h))
        sun=Vector((-.112*w,.085*breathe,.014*w))
        bank.y=9*w
        talon.y=-41*breathe
        flex=.136*w
        sway=.18*breathe
        gear=-44*w
        dial=15*sin(2*phi)
        ears=-17*w
    elif state=='thinking_1':
        align=stay(.035,.274,.708,.99)
        lock=pulse(.57,.196)
        aim=Vector((-19*align,8*lock,-18*align))
        crown.z=.104*align
        ears=-26*align+11*lock
        look.z=.012*align
        shutter=.74*lock
        talon=Vector((11,24,-7))*align
        fan=-27*align
        coil=13*align
        vane=lambda f:-14*align*cos(f*pi)
        dial=93*lock
    elif state=='thinking_2':
        reset=stay(.118,.418,.633,.911)
        inspect=pulse(.536,.214)
        gear=-179*reset+19*inspect
        dial=-63*reset
        orbit.y=-32*reset
        hands[0]=Z*.163*reset
        hands[1]=Vector((.134,-.04,-.055))*reset
        twist[0].z=-64*reset
        grip[0]=.62*reset
        aim.x=13*reset
        aim.y=21*inspect
        blink=.58*inspect
        feeler=13*reset
        body.x=.079*inspect
    elif state=='thinking_3':
        listen=stay(.081,.338,.711,.988)
        twitch=pulse(.445,.121)-.8*pulse(.643,.082)
        crown=Vector((-.045,-.125,-.128))*listen
        aim=Vector((7*listen,-31*listen-7*twitch,17*listen))
        ears=-26*listen+16*twitch
        blink=.595*listen
        sun=Vector((.106,.03,-.105))*listen
        gear=sin(7*phi)*11*listen
        feeler=11*twitch
        bank.y=-9*listen
        flex=-.139*listen
        talon.y=21*twitch
    elif state=='tool_running_1':
        spread=stay(.079,.185,.307,.467)
        clamp=stay(.263,.364,.745,.969)
        push=pulse(.48,.112)+pulse(.672,.112)
        for k,(s,l) in enumerate(SIDES):
            hands[k]=Vector((s*(.132*spread-.061*clamp),-.067*clamp,.179*clamp))
            twist[k].z=s*24*clamp
            grip[k]=.86*clamp-.55*spread
        sun=Vector((0,.161*push,.045*clamp))
        gear=17*push
        shutter=.48*spread-.095*clamp
        aim.x=12*push
        body.z=-.082*push
        talon.y=-15*push
        comb=-27*clamp
    elif state=='tool_running_2':
        carry=stay(.126,.371,.569,.97)
        release=stay(.353,.508,.702,.891)
        scatter=lambda f:Vector((-.197,-.518,-.565))*ease(f,.57,1)*carry
        talon=Vector((19,-59,-15))*carry
        hands[1]=Vector((.19,.064,.295))*carry
        twist[1].y=32*carry
        sun.x=.162*release
        aim=Vector((7*release,4*carry,21*carry))
        dial=24*release
        grip[1]=-.86*carry+.71*release
        vane=lambda f:19*pulse(.38+(.86-f)*.253,.184)
    elif state=='tool_running_3':
        thrust=stay(.1,.28,.6,.933)
        bite=stay(.24,.346,.578,.681)
        notch=pulse(.547,.094)
        crown=Vector((.114,-.136,-.16))*thrust
        aim.x=17*thrust
        jaw=.797*thrust-.68*bite
        feeler=-19*thrust
        sun=Vector((-.119,-.19,.285))*thrust
        orbit.z=-21*thrust
        dial=-48*bite
        gear=74*notch
        blink=.73*notch
        hands[0]=Z*(-.118*thrust)
        hands[1]=Z*(-.133*thrust)
        coil=-8*thrust
    elif state=='life_1':
        groom=stay(.079,.298,.69,.982)
        stroke=stay(.282,.621,.707,.878)
        crown=Vector((.027,-.142,-.114))*groom
        aim=Vector((7*groom,6*groom,19*groom))
        hands[0]=Vector((-.018,-.687,.661))*groom+Vector((-.299,.084,-.19))*stroke
        twist[0]=Vector((61,-39,13))*groom
        finger=lambda s,j:30*pulse(.365+j*.093,.153) if s<0 else 0.
        feeler=13*groom-22*stroke
        blink=.655*stroke
        sun=Vector((.142,.055,-.093))*groom
        fan=11*groom
    elif state=='life_2':
        scrape=stay(.061,.347,.704,.982)
        rasp=sin(phi*3.94)*scrape
        # Polish the nearer tuning fork against the hard back of the tail.
        crown=Vector((.198,-.039,.067))*scrape
        aim=Vector((-10*scrape,18*scrape+5*rasp,11*scrape))
        ears=23*scrape+4*rasp
        talon=Vector((14,-11,-29))*scrape+Y*8*rasp
        coil=22*scrape
        scatter=lambda f:Vector((.045*rasp,-.36*scrape,.109*scrape))*ease(f,.61,1)
        blink=.477*scrape
        bend=-.044*scrape
        body.z=-.049*scrape
    elif state=='life_3':
        preen=stay(.047,.291,.716,.967)
        march=ease(t,.165,.831)
        aim=Vector((-10*preen+22*sin(march*pi),15*preen,37*preen))
        crown=Vector((.074,0,-.084))*preen
        chain=lambda f:-23*pulse(.171+.608*f,.128)
        scatter=lambda f:Vector((-.023,-.132,.073))*pulse(.145+f*.628,.167)
        vane=lambda f:-38*pulse(.129+f*.606,.119)+23*pulse(.187+f*.683,.118)
        feeler=26*preen
        ears=-15*preen
        bank.z=11*preen
        talon.y=-29*pulse(.801,.191)
    elif state=='life_4':
        bask=stay(.063,.381,.724,.984)
        bank=Vector((23,13,4))*bask
        underside=-102*bask
        aim=Vector((-16,-16,-14))*bask
        blink=.861*bask
        feeler=-24*bask
        fan=31*bask
        talon.x=57*bask
        sun=Vector((.126,-.119,.168))*bask
        shutter=.454*bask
        for k,(s,l) in enumerate(SIDES):
            hands[k]=Vector((s*.117,0,-.099))*bask
            twist[k].z=s*31*bask
    elif state=='life_5':
        inhale=stay(.057,.287,.371,.449)
        sneeze=pulse(.477,.094)
        recoil=pulse(.63,.17)
        flinch=pulse(.816,.145)
        aim.x=-19*inhale+29*sneeze-11*recoil+5*flinch
        jaw=.65*inhale+.82*sneeze
        blink=.968*pulse(.464,.166)
        crown=Vector((.016,-.211,-.136))*sneeze+Vector((-.029,.063,.083))*inhale
        fan=-21*inhale+49*sneeze+17*recoil
        ears=8*inhale-35*sneeze+13*recoil
        feeler=26*sneeze-24*recoil
        chain=lambda f:19*pulse(.477+f*.287,.123)
        vane=lambda f:39*pulse(.501+f*.338,.107)
        body.z=-.138*sneeze+.081*recoil
        sun.z=-.149*pulse(.511,.143)+.084*recoil
    elif state=='life_6':
        # Unwind the distal half onto a descending S before tapping the water.
        lengthen=stay(.021,.428,.682,.984)
        dip=pulse(.478,.105)+.69*pulse(.667,.093)
        stretch_to=STREAM,lengthen
        talon.y=-2*lengthen-17*dip
        talon.z=-21*lengthen
        aim=Vector((23*lengthen,11*lengthen,23*lengthen))
        crown.z=-.149*lengthen
        ears=16*dip
        sun.z=.075*lengthen
        bank.z=8*lengthen
    elif state=='life_7':
        chase=stay(.012,.215,.753,.988)
        hunt=pulse(.217,.2)-pulse(.492,.192)+pulse(.726,.224)
        look.x=.017*hunt
        aim=Vector((.5+14*sin(2*phi+.14),9*hunt,26*hunt))*chase
        crown.x=.137*hunt
        sparks=.68*chase
        sun=Vector((-.106*hunt,0,.065*w))
        hands[1]=Vector((.19,hunt*.075,.271))*pulse(.694,.173)
        twist[1].y=-43*pulse(.724,.156)
        grip[1]=-.86*pulse(.596,.17)+.86*pulse(.769,.135)
        shutter=.66*chase
        flex=.085*hunt
        talon.x=31*hunt
    elif state=='life_8':
        yawn=stay(.063,.354,.509,.836)
        stretch=pulse(.467,.437)
        droop=pulse(.847,.145)
        aim=Vector((-23*yawn+13*droop,-11*yawn,-19*yawn))
        crown.z=.089*stretch-.079*droop
        blink=.939*yawn+.32*droop
        jaw=1.19*yawn
        fan=16*stretch
        ears=-17*stretch
        body.z=.115*stretch
        hands[0]=Vector((-.172,-.375,.268))*stretch
        hands[1]=Vector((.22,-.496,.224))*stretch
        twist[0].y=-56*stretch
        twist[1].y=34*stretch
        finger=lambda s,j:-41*stretch+(j-1)*15*yawn
        sun.y=.134*stretch
        talon.y=-31*stretch
        coil=-9*stretch
    elif state=='touch_head':
        hesitate=pulse(.126,.124)
        rub=stay(.104,.434,.551,.959)
        lean=pulse(.641,.327)
        crown=Vector((-.113,.08,-.041))*hesitate+Vector((.125,-.188,.109))*rub
        aim=Vector((-9*rub,-22*rub+17*lean,-11*hesitate+7*rub))
        ears=13*hesitate-18*rub
        blink=.824*rub
        feeler=-11*lean
        smile=.64*rub
        talon.y=11*pulse(.739,.25)
    elif state=='touch_body':
        shelter=stay(0,.158,.417,.851)
        loosen=pulse(.731,.253)
        sun=Vector((-.129,.244,.162))*shelter
        crown=Vector((.054,-.21,-.17))*shelter
        aim=Vector((11,-7,-19))*shelter
        for k,(s,l) in enumerate(SIDES):
            hands[k]=Vector((-s*.072,-.091,.082))*shelter+X*s*.128*loosen
            grip[k]=.831*shelter-.53*loosen
            twist[k].z=s*17*shelter
        comb=-18*shelter
        shutter=.42*loosen
        bend=-.097*shelter
    elif state=='touch_side':
        swerve=stay(.024,.242,.466,.927)
        bank=Vector((-14,-13,18))*swerve
        body.x=.153*swerve
        aim.y=15*swerve
        aim.z=-29*swerve
        underside=69*swerve
        fan=-19*swerve
        ears=17*swerve
        talon.z=43*pulse(.487,.481)
        flex=.17*swerve
    elif state=='touch_repeat':
        curl=stay(.013,.206,.641,.982)
        crown=Vector((.166,-.196,-.093))*curl
        aim=Vector((-7*curl,14*w,11*curl))
        feeler=43*curl
        ears=21*w
        smile=.79*curl
        blink=.568*pulse(.57,.149)
        sun.z=-.198*curl
        fan=15*w
        coil=10*w
        talon.y=25*w
    elif state=='drag':
        hang=stay(.021,.331,.772,.996)
        rock=sin(phi*1.64)*hang
        # The hook of the question mark is the head, the weight is the sun.
        stretch_to=PENDULUM,hang
        bank.z=10*rock
        aim=Vector((-16*hang,-8*rock,-29*hang))
        crown.x=.214*hang
        ears=15*hang
        body.z=.168*hang
        feeler=26*hang
        sun.z=-.249*hang
        talon.y=15*rock+23*hang
        talon.z=-26*hang
        hands[1]=Vector((.22,.051,-.086))*hang
        hands[0]=Vector((-.114,.051,-.199))*hang
    elif state=='land':
        spring=pulse(.211,.201)
        hit=pulse(.277,.206)
        bounce=pulse(.581,.243)
        relax=pulse(.812,.18)
        stretch_to=STREAM,1-ease(t,.263,.83)
        talon.y=-27*spring+27*bounce
        body.z=.155*(1-ease(t,0,.211))-.088*hit+.122*bounce-.047*relax
        scatter=lambda f:Vector((.042,0,-.051))*spring*ease(f,.47,1)
        vane=lambda f:-31*pulse(.116+.286*(1-f),.146)+19*bounce
        bend=.052*hit-.059*bounce
        aim.x=19*hit-10*bounce
        crown.z=-.085*hit
        blink=.78*hit
        feeler=17*hit-11*bounce
        sun.z=-.141*pulse(.37,.18)
    elif state=='success_1':
        offer=stay(.059,.43,.683,.967)
        letgo=stay(.344,.525,.669,.891)
        sun=Vector((.203,-.609,.196))*offer
        orbit.x=-13*offer
        shutter=.911*letgo
        dial=71*offer
        sparks=.41*letgo
        for k,(s,l) in enumerate(SIDES):
            hands[k]=Vector((s*.084,0,-.095))*letgo
            twist[k].z=s*34*letgo
            grip[k]=-.94*letgo
        crown=Vector((.113,-.123,-.081))*offer
        aim=Vector((11*offer,-4*offer,-13*letgo))
        blink=.55*pulse(.64,.197)
        smile=.66*offer
        fan=19*offer
    elif state=='success_2':
        launch=stay(.053,.296,.679,.977)
        lift=pulse(.473,.393)
        flip=ease(t,.125,.823)
        bank=Vector((8*launch,360*flip,-13*launch))
        body.z=.182*lift-.085*pulse(.112,.102)-.089*pulse(.854,.125)
        body.x=-.129*sin(tau*flip)
        bend=-.172*launch
        crown.z=-.181*launch
        crown.x=.114*launch
        ears=-17*launch
        talon.y=-26*launch
        aim.x=16*launch
        comb=-27*launch
        # Rotate contrary to the root to keep the sun in the lower arc.
        sun=Vector((.147-.336*sin(tau*flip),-.286,.245-.336*cos(tau*flip)))*launch
        orbit.y=-360*flip
        dial=134*launch
        grip[0]=grip[1]=-.85*launch
        vane=lambda f:27*pulse(.245+.512*f,.231)
    elif state=='failed_1':
        stall=stay(.021,.228,.627,.973)
        catch=sin(phi*9)*stay(.168,.214,.421,.503)
        rewind=stay(.404,.626,.773,.988)
        dial=38*stall+5*catch-178*rewind
        gear=57*stall+11*catch-183*rewind
        aim=Vector((14*stall,8*catch,-18*rewind))
        crown.z=-.107*rewind
        grip[0]=.788*stall
        grip[1]=.822*rewind
        hands[1]=Vector((.054,0,.163))*rewind
        ears=11*catch-21*rewind
        blink=.43*rewind
        body.x=-.104*rewind
        talon.z=22*stall
    elif state=='failed_2':
        lean=stay(.064,.357,.736,.999)
        peek=pulse(.57,.192)
        shutter=-.108*lean
        sun=Vector((-.063,-.239,-.147))*lean
        crown=Vector((.094,-.156,-.154))*lean
        aim=Vector((19*lean,-16*peek,7*lean))
        blink=.235*lean
        look.z=-.011*peek
        ears=-23*lean
        feeler=17*lean
        coil=-9*lean
        gear=27*peek
        fan=-12*lean
        comb=-17*lean
    elif state=='focus':
        tuck=stay(.055,.47,.667,.994)
        bend=-.171*tuck
        coil=16*tuck
        comb=-31*tuck
        crown=Vector((.148,.039,-.016))*tuck
        aim=Vector((3,-7,-19))*tuck
        blink=.237*tuck
        ears=-14*tuck
        sun=Vector((-.046,.173,.087))*tuck
        grip[0]=grip[1]=.51*tuck
    elif state=='settle':
        close=stay(.021,.356,.582,.994)
        release=stay(.307,.519,.65,.986)
        shutter=.71*(1-ease(t,0,.265))-.106*close
        dial=-37*close
        hands[0]=Vector((-.127,0,-.158))*release
        hands[1]=Vector((.144,0,-.119))*release
        grip[0]=grip[1]=-.82*release
        twist[0].y=-29*release
        twist[1].y=31*release
        body.z=-.108*release
        blink=.937*pulse(.471,.19)
        jaw=.257*release
        aim.x=10*close-5*release
    elif state=='secret_1':
        # Six-second eclipse. The disk crosses centre just before the tail
        # aligns with the fork. The vanes ratchet one at a time on release.
        u=t*6
        free=gate(u,.38,.844,4.346,5.496)
        centre=gate(u,.713,2.031,4.126,5.493)
        align=gate(u,.83,2.183,3.228,4.677)
        eclipse=gate(u,1.794,2.16,3.078,3.567)
        warm=gate(u,3.128,3.766,4.313,5.473)
        cast=gate(u,.023,.674,1.537,2.355)
        lift=arch(u,5.49,.504)
        aim=Vector((13*cast-17*align-11*lift,-7*cast,18*align))
        crown=Vector((.106*cast,-.068*align,.139*align-.09*cast+.047*lift))
        look.z=-.012*cast+.012*lift
        feeler=-17*align+11*warm
        ears=14*align-8*warm
        coil=39*align
        bend=-.045*align
        chain=lambda f:-32*gate(u,.654+f*.863,1.145+f*.937,3.127+f*.783,3.822+f*.932)
        scatter=lambda f:Vector((-.051,-.127,.109))*align*ease(f,.63,1)
        talon=Vector((11,-3,13))*align
        sun=Vector((.147,-.211,.245))*centre
        for k,(s,l) in enumerate(SIDES):
            hands[k]=Vector((s*.217,.24,-.291))*free
            twist[k].y=s*42*free
            grip[k]=-.91*free
        shutter=-.108*eclipse+.935*warm
        gear=98*centre-53*warm
        dial=-90*align+99*warm
        fan=34*warm
        vane=lambda f:-28*eclipse+54*gate(u,3.099+.917*f,3.387+.92*f,4.481+.646*f,5.183+.692*f)-11*arch(u,3.443+.92*f,.12)
    elif state=='secret_2':
        mapout=stay(.153,.376,.694,.95)
        weave=sin(2*phi)*mapout
        spark=stay(.264,.487,.651,.924)
        sparks=mapout
        crown=Vector((.122*mapout,-.144*mapout,.106*weave))
        aim=Vector((3*mapout,6*weave,17*mapout+12*weave))
        feeler=-27*mapout+16*weave
        sun=Vector((-.078,.083,-.162))*spark
        dial=119*mapout
        shutter=.365*mapout
        talon.y=26*weave
        ears=18*spark
        vane=lambda f:14*mapout*cos(phi*3+f*8)
    elif state=='secret_3':
        cast=stay(.031,.302,.472,.646)
        catch=stay(.457,.637,.803,.966)
        leaf=stay(.132,.395,.675,.963)
        wave=.094*cast
        aim=Vector((17*cast-8*catch,13*leaf,29*catch))
        crown=Vector((.127*cast,-.091*catch,-.164*cast+.081*catch))
        sun=Vector((-.108,.041,-.079))*catch
        hands[1]=Vector((.245,-.179,.283))*catch
        twist[1].z=39*catch
        grip[1]=-.86*cast+.75*catch
        gear=31*catch
        shutter=.56*catch
        chain=lambda f:21*pulse(.113+f*.423,.122)
        vane=lambda f:31*pulse(.171+f*.563,.176)
    else:
        raise ValueError(state)

    key('Suspension',body,bank)
    key('Head',crown,aim)
    key('Mandible',r=(23*jaw,0,0))
    key('Sun',sun,orbit)
    key('Escape',r=(0,gear,0))
    key('Zodiac',r=(0,-1.5*gear,0))
    key('Orbit',r=(0,dial,0))
    key('Talon',r=talon)
    for j in range(3):
        a=phi*1.52+tau*j/3
        dst=Vector((.408+.39*cos(a),-.245,.359+.247*sin(a)))
        if state=='life_7':
            dst=Vector((.182+.543*cos(1.97*phi),-.23,.339+.25*sin(2*phi)))
        key('Ephemeris'+str(j),(dst-base('Ephemeris'+str(j)))*sparks,s=1+sparks*.61)
    # A scale rises from its own parent pin, loops past the outstretched
    # hand and slips back over the bearing; no detached mesh is spawned.
    key('Leaf',(leaf*.34,-.981*leaf,leaf*(-1.136+.25*sin(phi))),r=(0,295*leaf,173*leaf),s=1+.71*leaf)
    for k,(s,l) in enumerate(SIDES):
        key('Iris'+l,look,s=(1+.053*smile,1,max(.064,1-blink)))
        key('Lid'+l,(0,-.023*blink,-.067*blink))
        key('Horn'+l,r=(-.61*ears,s*ears,0))
        key('Whisker'+l,r=(.61*feeler,s*.41*feeler,-s*.75*feeler))
        key('WhiskerTip'+l,r=(0,s*(.85*feeler+.34*aim.x),-s*.77*aim.z))
        key('Brow'+l,(0,0,.014*smile-.022*blink),r=(0,s*(5*smile-2*ears*.18),0))
        key('Shutter'+l,(s*.128*shutter,0,0))
        for j in range(3):
            key('Ruff'+l+str(j),r=(s*fan*(.57-j*.27),fan*(1-j*.22),0))
            kappa=grip[k]*31+finger(s,j)
            key('Digit'+l+str(j+1),(0,0,(j-1)*.033*reach*(s<0 and state=='arrival')),r=(kappa*.13,s*kappa,s*kappa*.45))
    # Spine positions first, then their actual tangent. Retain each reference
    # offset so blades align exactly at the handoff to the neutral pose.
    points=[]
    neutral=[]
    for i in range(N):
        f=i/(N-1)
        p=base('Link%02d'%i)
        delta=scatter(f)
        angle=coil*ease(f,.12,1)*pi/180
        v=Vector((p.x*cos(angle)-p.z*sin(angle),p.y,p.z*cos(angle)+p.x*sin(angle)))
        delta.x+=bend*p.x + flex*sin(f*tau)
        delta.y+=sway*sin(5*f-.47)
        delta.z+=wave*sin(f*tau-phi)
        v+=delta+crown*(.56*(1-ease(f,0,.185)))
        if stretch_to:
            path,strength=stretch_to
            v=v.lerp(path[i],strength)
            v.y+=.69*sin(strength*pi)*sin(f*2*pi-1.738)
        points.append(v)
        neutral.append(p)
    previous=0
    for i in range(N):
        f=i/(N-1)
        a,b=max(0,i-1),min(N-1,i+1)
        d=points[b]-points[a]
        ref=neutral[b]-neutral[a]
        if stretch_to:
            # Never estimate the instantaneous tangent of a half-reversed
            # stroke. Its screen-space length passes through zero. Transport
            # each terminal trunnion angle from the preceding unwrapped one.
            d=path[b]-path[a]
        heading=relative(degrees(atan2(d.z,d.x)),degrees(atan2(ref.z,ref.x)))
        pitch=relative(degrees(atan2(d.y,hypot(d.x,d.z))),degrees(atan2(ref.y,hypot(ref.x,ref.z))))
        if stretch_to:
            previous=previous+relative(heading,previous)
            heading=previous*strength
            pitch=pitch*strength+27*cos(f*2*pi-1.738)*sin(strength*pi)
        if state=='arrival':
            # The spring is wound up behind the slit. Rotations must remain
            # defined even with entirely coincident vertebral centres.
            a=2.36+.092*i
            folded=1-ease(u,a+.013,a+.519)
            heading=(-13-41*ease(f,.583,.994))*folded+6*arch(u,a+.517,.132)
            pitch=14*folded
        key('Link%02d'%i,points[i]-neutral[i],(chain(f)+underside*sin(f*pi),-heading,-pitch))
        key('Corona%02d'%i,r=(0,comb+vane(f),0))
    for k,(s,l) in enumerate(SIDES):
        # During the crossing the palm is braced on the lip, not yet on
        # the sun. Its position must not inherit the hidden disk's offset.
        follow=ease(u,3.736,4.486) if state=='arrival' else 1
        hand=base('Hand'+l)+follow*sun+hands[k]
        key('Hand'+l,hand-base('Hand'+l),twist[k],1+.92*reach if s<0 and state=='arrival' else 1)
        shoulder=base('Boom'+l)+points[2]-neutral[2]
        elbow=base('Brace'+l)+(sun+hands[k])*.53+(points[2]-neutral[2])*.43
        for name,p,q,child in [('Boom'+l,shoulder,elbow,'Brace'+l),('Brace'+l,elbow,hand,'Hand'+l)]:
            v=q-p
            ref=base(child)-base(name)
            rotation=tuple(relative(a,b) for a,b in zip(rot(v),rot(ref)))
            key(name,p-base(name),rotation,(max(.12,v.length/ref.length),1,1))
