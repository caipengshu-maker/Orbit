# Orbit 3.1 · Blender 制作与导出

## 查看和编辑

用 Blender 5.1 打开下表中的 `.blend`，勾选「载入 UI」可恢复材质预览和角色专用相机视图。空格播放，F12 渲染当前帧，数字键盘 0 进出相机视图，Shift + Alt + Z 切换叠加层。`Orbit · Studio` 集合内有正交相机与四盏面光源；Cycles 预设 1440 × 1440、32 采样、透明背景。动画输出在工程旁的 `renders` 目录。

原十份工程各有 45 个时间轴标记，衔曦有 46 个，统一 30 fps。先按[动作帧表](ANIMATION-STATE-DESIGN.md)设置预览范围。例如 528–622 检查审批进场和等待，660–714 检查核心完成动作。第 1099 帧起各角色的片段长度可以不同，点击下表的「帧表」查看各段首尾、触发和对应图板。

**先另存手改工程并备份角色目录。** [studio.py](blender/studio.py) 的所有模式都从空场景执行 Python，均不读取磁盘上的 `.blend`。保存时还会关闭 Blender 的版本备份；不要依靠 `.blend1` 恢复。可以把调整写回生成脚本，也可以将手工工程作为主版本，按下文的手工流程另行导出。

## 调整关节与动作

十一只伙伴通过空物体组织关节，刚性部件跟随父节点。表中 `→` 表示实际父子关系，左右对称处只列一侧。先看控制节点，再查外壳、线缆与接缝。

| 工程 · 脚本 · 帧表 | 主干和关键节点 | 修改后重点看 |
| --- | --- | --- |
| [巡风](blender/pip.blend) · [pip.py](blender/pip.py) · [帧表](docs/motions/pip.md) | `Root → Suspension → Look → ReceiverL`；`Beacon → Quill`；`LinkForeL → SpringForeL → PawForeL` | 腿长与连杆解算一致；耳先动、视线随后，伏低扑起后脚垫有支撑 |
| [铸仔](blender/forge.blend) · [forge.py](blender/forge.py) · [帧表](docs/motions/forge.md) | `Forge_Axles → Forge_Suspension → Forge_Gimbal`；`Forge_Winch → Forge_Piston → Forge_Hand` | 伸臂时活塞不脱套；检查 `Forge_TestNut` 的抛接和 `Forge_Microfibre` 的收纳 |
| [浮光](blender/luma.blend) · [luma.py](blender/luma.py) · [帧表](docs/motions/luma.md) | `Buoy → Mask`；`Astrolabe → Latitude`；`Coupler` 下的 `FoilL`、`Remex`；`Drop` | 主副翼分时展开；星环反转、下沉时检查翼尖和吊坠 |
| [节拍](blender/beat.blend) · [beat.py](blender/beat.py) · [帧表](docs/motions/beat.md) | `Hips → Chest → Head`；`Upper L → Forearm L → Fist L`；`Thigh L → Calf L → Kick L`；`Turntable 1 → Platter 1` | `limb()` 腿长与关节一致；换重心看支撑脚，搓碟看手掌与盘面 |
| [墨团](blender/ink.blend) · [ink.py](blender/ink.py) · [帧表](docs/motions/ink.md) | `Ink_Turntable → Ink_Mantle → Ink_Goggles`；每腕五节如 `Ink_Arm1_1` 至 `Ink_Arm1_5` 均直接挂转台 | 腕节按转台空间求解；打结时让前腕分前后穿行，击掌看头部反向稳定，落地看吸盘错峰受力 |
| [折翼](blender/fold.blend) · [fold.py](blender/fold.py) · [帧表](docs/motions/fold.md) | `Sternum → Reed → Crown`；`ElbowL → WristL → FlightL0` 到 `FlightL4`；`StiltL → ShankL → PerchL` | 逐片理羽、单脚支撑、俯冲收翼、鞠躬时喙尖与翼尖的距离 |
| [团子](blender/mochi.blend) · [mochi.py](blender/mochi.py) · [帧表](docs/motions/mochi.md) | `MochiRoot → Gyroscope → Puff`；`Lamella00` 至 `Lamella11`、`Vertebra0` 至 `Vertebra4` 均挂 `Gyroscope` | 合甲先收尾，滚动看壳面接地；开缝时露出眼睛，起身看支撑转移 |
| [星簇](blender/nova.blend) · [nova.py](blender/nova.py) · [帧表](docs/motions/nova.md) | `Nova_Kernel → Nova_Optic → Nova_Retina → Nova_Aperture`；六对磁梭和锁扣如 `Nova_Shuttle_1 → Nova_Catch_1` | 两列排阵、对极咬合、重组为星时分别检查模块间距、朝向与中心光圈 |
| [鲸落](blender/mio.blend) · [mio.py](blender/mio.py) · [帧表](docs/motions/mio.md) | `Mio_Dive → Mio_Hull → Mio_Spine_1 → Mio_Spine_2 → Mio_Spine_3 → Mio_Fork → Mio_Fluke_L`；`Mio_Vent`、`Mio_Bubble_1` | 脊背先于尾鳍发力；翻身看腹部连接，跃起看光泡出水和最高点 |
| [疾驰](blender/zip.blend) · [zip.py](blender/zip.py) · [帧表](docs/motions/zip.md) | `Zip_Axle → Zip_Tyre`；`Zip_Axle → Zip_Chassis → Zip_Suspension → Zip_Ballast → Zip_Weight`；`Zip_Lever_L` | 轮径要同步滚动解算；压弯看胎纹接地，急刹看配重反向滑移与悬架回弹 |
| [衔曦](blender/helio.blend) · [helio.py](blender/helio.py) · [帧表](docs/motions/helio.md) | `Helio_Meridian → Helio_Suspension → Helio_Head`；二十节 `Helio_Link00` 至 `Helio_Link19` 并列挂在悬架下；`Helio_Sun → Helio_Orbit` | 看指节前后扣入、须尖回弹、轮系反转、分节卷身和尾刃收口。[动作脚本](blender/helio_score.py)与[离屏传动对照](previews/helio/transmission.mp4) |

脚本先搭中立姿态，再用 `pose(state, t)` 描述动作，`t` 为 0–1 的段内进度。`setpose()` 的 `p` 是父空间位移增量，`r` 是 XYZ 欧拉角增量（度），`s` 是相对初始缩放的倍率。每一帧从中立姿态计算，同一节点重复设置只保留最后一次。使用 [parts.py](blender/parts.py) 的 `compact()` 时，只合并父节点、材质均相同的静态叶部件。需要独立运动的零件应先挂到独立关节。

默认色来自角色脚本，原十只调用 `palette()`，衔曦直接定义六个材质槽的 `COLORS`。[collection_v3.py](blender/collection_v3.py) 的 `PAINT` 给原十只各补四套，衔曦在御翠鎏金之外另有五套。`CAST` 定义角色身份、性格、反应幅度和交互区域。角色脚本的 `LABELS`、可选 `LENGTHS`、`EYES` 和 `SECONDARY` 分别对应动作名、扩展时长覆盖、眼部表情及附属结构；改节点名时同时更新这些引用与 `anchors()`。

[finish.py](blender/finish.py) 处理表面细节与接地点，[expression.py](blender/expression.py) 从导出的 GLB 识别已制作眼形的剪辑。修改眼形、眉梢、指节、足垫后同步检查这两处引用，避免桌面表情覆盖原动作。实时灯光、接触阴影和视线叠加在客户端计算，F12 用的是工程相机与灯光。

## 从脚本重建

在源码根目录用 PowerShell 运行。每个角色独立启动后台进程。**建议保留第三个参数**：指定一个新的输出根目录，源脚本仍从本项目读取。下例会得到 `.work/art-pip-01/blender/pip.blend` 和 `.work/art-pip-01/characters/pip/`，不会注册或发布。

```powershell
& 'D:\Blender\blender.exe' -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P blender/studio.py -- pip all .work/art-pip-01
```

省略输出根目录会直接写到当前项目的 `blender/` 和 `characters/<id>/`。确认备份后，才将审过的整套文件同步到源目录或在源目录执行正式重建。可用其他内置 `id` 替换 `pip`。

| 模式 | 目标目录内的写入范围 |
| --- | --- |
| `all`（默认） | 覆盖 `.blend`、GLB、清单和透明预览图 |
| `model` | 覆盖 `.blend`、GLB 和清单；不渲染 PNG。已有 PNG 时会计算其摘要，仍需核对是否与新模型相符 |
| `glb` | 重写 GLB、清单和 PNG，保留原 `.blend` |
| `preview` | 从脚本的 `idle` 起始姿态渲染 720 × 720 透明 PNG；已有清单时更新 `runtime.preview_sha256` |

`studio.py` 先导出静态中立模型，再以 30 fps 采样父空间变换，写入独立命名的平移、四元数旋转、缩放轨道。Blender 使用 Z 向上、−Y 向前；GLB 为 Y 向上、+Z 向前。相机、灯光不进入桌面模型。

**以手改工程为准时**，在另存副本中保留原点与中立姿态，烘焙约束，沿标记切分全部 45 段，每段时间从零开始并保留首尾。用清单 `clips` 中的名字导出，例如 `motion.approval_enter` 对应 `PIP_APPROVAL_ENTER`。整条时间轴单次导出无法供播放器按键选段。用同一版模型另渲染透明 PNG，按[资产交接清单](characters/ASSET-INTAKE.md)更新 `motions` 帧号、时长、GLB 和 PNG 摘要，并注明哪些改动尚未回写生成器。自有角色可直接交付[角色包](CHARACTER-PACK-SPEC.md)，无需修改内置生成器。

**衔曦还要单独切出 `HELIO_ARRIVAL`**（4354–4510 帧，5.2 秒，含首尾 157 帧），登记在 `stage.arrival`，不挤占常规 45 段。关节变形随 GLB 导出，裂隙和 33 组分段揭示由[登场播放器](companion/src/arrival.js)处理。单独在 Blender 拖时间轴只能检查关节，完整效果请对照[实窗登场](previews/Orbit-arrival.mp4)。更改分组时检查每个网格都归属一组，开场无完整角色轮廓，跳过或被请求打断后没有残留碎片。

## 验收和取景

三种画面的相机分开处理：

- **桌面端**从 `stage.framing` 读取 `[水平角, 俯角, 宽度倍率, 高度倍率, 垂直偏移]`。角度用弧度，后三项相对静态包围盒，正偏移将取景中心抬高。调整内置角色时改 `collection_v3.py` 的 `VIEWS`，然后执行 `python scripts/sync-views.py pip`，只同步指定角色清单的取景参数。省略 `pip` 会同步所有内置角色。自有包直接改自己的清单。
- **角色库 PNG**在重建时取 `VIEWS` 的前两个角度，按待机轮廓单独定宽。仅同步清单不会刷新 PNG，变更角度后按制作路径重渲。
- **Blender 工程**由 [atelier.py](blender/atelier.py) 配置。前四只使用 `FRAMES` 的独立目标点、角度和跨度，其余七只从 `VIEWS` 取角度并按初始包围盒定跨度。调整实时取景不会移动已经保存的工程相机。

按[开发说明](companion/README.md)装好依赖，将选定的源文件放回正式路径后，在项目根目录执行：

```powershell
node scripts/validate_character_packages.mjs --id=pip
node scripts/framing.mjs --id=pip --verbose
& 'D:\Blender\blender.exe' -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P scripts/check-blends.py
node scripts/motion-index.mjs
node scripts/film/render.cjs --boards --id=pip
node scripts/film/render.cjs --detail --id=pip
```

1. 角色校验检查摘要、节点、轨道、接缝和近似动作。取景脚本用默认视角逐帧检查刚性网格，输出左右、上下、最低点以及对应的段内零基帧号。用 `maxW`、`maxH`、`needH`、`offset` 调整取景；`worst > 1` 表示至少一种画幅出框。`low` 是世界坐标最低点，要结合动作意图判断。脚本不改相机。发布前运行 `npm run validate` 和不带 `--id` 的 `node scripts/framing.mjs`，后者刷新[取景记录](evidence/framing.json)。
2. [check-blends.py](scripts/check-blends.py) 会重新打开注册表中的工程，核对标记、关键帧、灯光和接缝，对待机、审批静候及一个代表动作每隔四帧抽查接地，试渲染每只一张 480 × 480 图，写入[工程记录](evidence/blender.json)与 `previews/blender/`。这是整套内置工程检查；注册仅有 GLB 的外部包时，先在独立的内置角色副本中运行。
3. 最后三条依次刷新逐只帧表和[离线手册](previews/index.html)、指定角色的三张动作板、三张高清帧条合集。两套图各取 10%、30%、50%、70%、90% 五个相同相位，按清单顺序一一对应。用控制台检查正面、侧面、暗浅背景和配色，再执行 `npm run build`、`npm run test:desktop`，看真实透明小窗、审批衔接、遮挡、拖放及减弱动态效果。静态图和默认角度的边界数值不能排除播放中的穿模、滑脚或次级动作裁切。

