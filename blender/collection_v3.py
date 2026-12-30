"""Art direction and performance notes for the first-party rigs.
This module has no Blender dependency. All values are exported into the pack.
"""
PAINT = {
'helio':['霜瓷银 E7EFF2 27394E A6BAC8 8FCED1 7E4757 FFFFF2',
         '暮紫铜 4D356B 211E34 D78B68 AD85C5 E06248 FFDFC2',
         '玄曜金 202530 0D131C BFA16B 63798B 9277BC FFF0BA',
         '云海青 347493 163043 D5DEE4 73D5DA F28854 EDFFFF',
         '绛雪 932E3E 291928 E0B791 F8EEE0 DB8168 FFF1D9'],
'pip':['苔原 416654 f8eacd fc963c afffc8','雪松蓝 225683 f8f5dc db8e54 75e5ff','蜜桃 f18d99 fff2de 803954 ffd67d','黑曜金 252633 c4c7d7 fbb541 ffdb85'],
'forge':['青铜矿 147d78 e5e3d1 ef8438 96ffff','救援红 d53c31 fff9e6 283b54 ffc263','重工蓝 396ca8 dce7f6 ffb51f affffa','煤灰 363b41 c3cbd5 ff6627 ffdc78'],
'luma':['水镜 73cfda eafbf9 305582 b4fbff','胭脂 e187a1 fff5dd a33362 ffe8a1','黑珍珠 342a59 c9bbf6 db924b ffbf81','初雪 eef1ea d6e2ed 7292bb 8adfff'],
'beat':['西柚 ff6043 f9eade 303457 ffb24e','紫电 8d43da fdefff 3de0ba 3cfbdf','酸橙 bfe62e 354052 f6f3e3 d5ff7c','长夜 232230 b2c2d5 f94480 ff8cb6'],
'ink':['梅子 a3316e ffcecd 572057 ffb676','潮池 18747e b9ffe9 194064 6dffdb','雾霾蓝 5373ac e2e7fe 25304e 99f5ff','墨水 282337 9889d5 ff9059 f5c68e'],
'fold':['朱鹭 e5654a fff1e0 842628 ffca7c','翡翠 238c7e dee9d6 e3a942 98ffde','冰川 9fc5e9 eefcff 275596 9ef6ff','夜鹭 282e41 c6ccd9 f1b949 ffd170'],
'mochi':['青瓷 8ac8af fff4dc 457669 c4ffd6','豆沙 d28f91 fbe6d3 a34347 ffd8a5','炭烧 5b4d4c dbba9d f2933d ffb972','奶芋 b99ad4 fff0ed 645287 ffecbd'],
'nova':['天狼 3c57df e2f0ff 243360 83caff','阳极金 ffb757 fff0d4 a34b25 ffd989','脉冲 d76288 f6dee7 521f58 ffa8d3','暗星 263545 86a1b0 52edd4 4ff7cf'],
'mio':['蓝鲸 205486 e6f0ef 74ced7 91f4ff','落日 f79176 fff2df 995269 ffe991','海玻璃 6ad0bb f2ffed 287474 91ffed','深潜 242e52 b7cfea 765fe3 b6a3ff'],
'zip':['赛道黄 fabe13 202c46 e96627 ffdd64','薄荷 50d9b0 f4fff5 163d5e 74ffce','蓝焰 245cb9 f0e6d4 f86821 c6f5ff','碳纤 383644 cabfc7 ff322e ff8a70']
}

EXTRA = {
    **{f'{kind}_{i+1}':s for kind in ('working','thinking','tool_running') for i,s in enumerate((3.6,4.2,3.2))},
    **{f'life_{i+1}':4 for i in range(8)},
    'touch_head':1.6,'touch_body':1.6,'touch_side':1.6,'touch_repeat':1.6,'drag':2.4,'land':1.6,
    'success_1':2.3,'success_2':2.3,'failed_1':2.3,'failed_2':2.3,
    'wake':1.3,'focus':1.3,'settle':1.3,'secret_1':4.5,'secret_2':4.5,'secret_3':4.5
}
VIEWS = dict(helio=[.025,.112,1.24,1.25,.015],pip=[.47,.215,1.88,1.28,.04],forge=[.36,.215,1.16,1.25,.015],
    luma=[.22,.14,1.26,1.41,.072],beat=[.31,.215,1.53,1.24,.018],
    ink=[.31,.25,1.285,1.46,.048],fold=[.41,.19,1.97,1.32,.06],mochi=[.4,.22,1.63,1.34,.007],
    nova=[.24,.13,1.24,1.46,.027],mio=[.64,.22,1.50,1.86,.078],zip=[.4,.18,1.45,1.25,.054])

def timeline(mod):
    if not hasattr(mod,'LABELS'):return {}
    custom=getattr(mod,'LENGTHS',{})
    assert not set(custom)-set(EXTRA),set(custom)-set(EXTRA)
    return {k:round(30*custom.get(k,s))/30 for k,s in EXTRA.items()}

# Activity, curiosity, affinity, calm; gaze yaw/pitch, nod, roll; head cutoff, outer hit zone.
CAST = {
 'helio':('衔曦','日轮守夜人','御翠鎏金','把昨夜守住的一粒光，放到你手边。',[.36,.71,.76,.94],[.13,.082,.105,.072],[.46,.33]),
 'pip':('巡风','仿生巡游狐','雪线橙','一有动静，耳朵总比脚步先到。',[.82,.96,.88,.42],[.23,.13,.2,.12],[.52,.28]),
 'forge':('铸仔','履带工程师','工坊黄','拧紧最后一颗螺丝，才愿意碰爪收工。',[.46,.56,.83,.85],[.16,.10,.16,.06],[.53,.3]),
 'luma':('浮光','星环领航员','晚霞紫','沿一枚星环，安静地为你引路。',[.31,.67,.72,.96],[.22,.16,.15,.19],[.49,.23]),
 'beat':('节拍','耳机舞者','电音蓝','走路要踩拍子，等你时也一样。',[.97,.71,.92,.29],[.27,.12,.26,.15],[.43,.24]),
 'ink':('墨团','八腕解谜师','桑葚紫','八只手忙完，偶尔还要解个结。',[.79,.98,.69,.41],[.2,.12,.17,.13],[.51,.26]),
 'fold':('折翼','折纸机械鸟','云母白','站得笔直，每一片羽毛都有自己的次序。',[.54,.85,.51,.78],[.31,.15,.18,.08],[.42,.23]),
 'mochi':('团子','陶瓷穿山甲','米糖釉','慢热，喜欢从盔甲的缝隙里偷看。',[.28,.46,.74,.89],[.18,.12,.21,.11],[.55,.27]),
 'nova':('星簇','磁力编队师','极光青','六枚卫星，各自在精确的轨道上等你。',[.43,.73,.38,.97],[.15,.11,.14,.1],[.46,.2]),
 'mio':('鲸落','浮游小鲸','浅海蓝','遇到高兴的事，会吐一串发光的泡泡。',[.23,.58,.91,.94],[.12,.1,.17,.13],[.48,.25]),
 'zip':('疾驰','独轮试车手','竞速红','刹车总慢半拍，但总有办法站稳。',[.95,.84,.66,.23],[.26,.13,.2,.18],[.41,.27])
}
LOOP={'idle','working','thinking','tool_running','waiting','approval_hold','offline','sleep'}
def group(key):
    if key not in EXTRA:return 'core'
    if key in ('wake','focus','settle'):return 'transition'
    if key.startswith(('working_','thinking_','tool_running_')):return 'work'
    if key.startswith(('success_','failed_')):return 'result'
    if key.startswith(('life_','secret_')):return key.split('_')[0]
    return 'touch'

def describe(code,mod,durations,colors):
    name,role,finish,note,traits,reaction,zones=CAST[code]
    labels=getattr(mod,'LABELS',{})
    if labels: assert set(labels)==set(durations),set(labels)^set(durations)
    themes=[dict(name=finish,colors=colors)]
    for row in PAINT[code]:
        n,*values=row.split()
        themes.append(dict(name=n,colors=['#'+v for v in values]))
    motions={}
    frame=1
    for i,(key,seconds) in enumerate(durations.items()):
        pool=group(key)
        cooldown={'work':18,'life':100,'secret':1200,'result':8}.get(pool,0)
        interrupt={'work':.55,'life':.6,'secret':.72,'touch':.4,'result':.88,'transition':.42}.get(pool,0)
        motions[key]=dict(label=labels.get(key,key),seconds=seconds,loop=key in LOOP,group=pool,frame=frame,
            weight=(1,.82,.68)[(i-12)%3] if cooldown else 1,cooldown=cooldown,interrupt=interrupt)
        frame+=round(seconds*30)+1
    return dict(schema_version='pet.character.v3',asset_version='3.1.0',id=code,display_name=name,role=role,description=note,
        materials=dict(slots=getattr(mod,'SLOTS',['primary','secondary','accent','eye']),presets=themes),
        personality=dict(zip(('activity','curiosity','affinity','calm'),traits)),
        stage=dict(framing=VIEWS[code],reaction=reaction,zones=zones,shadow=[.85,.88,.54] if code in ('luma','mio','nova') else [1.19,1.1,.94],
                   secondary=getattr(mod,'SECONDARY',[]),eyes=getattr(mod,'EYES',[])),
        motions=motions)
