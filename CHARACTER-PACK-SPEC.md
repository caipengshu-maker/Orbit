# Orbit 3.1 · 扩展角色包

控制台点「导入伙伴」，选中含下列三份文件的普通文件夹。程序验证后复制到 `%APPDATA%\Orbit\characters\<id>`，只导入清单、GLB 和 PNG。只选中一只时才加载它的 GLB；启动会列出预览，跳过无效清单，所选模型损坏时尝试恢复内置伙伴。ID 不可重复。如需更换或移除已导入的包，先选回内置角色，完全退出桌宠，备份后移走对应的用户角色目录，再重新导入。

旧版 `pet.character.v1` 只需原 12 段。`pet.character.v3` 可在相同核心上逐步增加能力，不用改播放器、行为调度或审批接口。源码中 `test/fixtures/pip-classic` 可直接试导入；`characters/pip` 和 `characters/nova` 为完整 v3 样本。安装版可在 `resources\app\dist\characters` 找到只读参考样本。自制包选新 ID；不要编辑应用安装目录。若要随应用内置，见第 5 节。

## 1. 准备模型和目录

以自有角色 `moss` 为例，在源码根目录准备：

```text
characters/
  registry.json
  moss/
    character.manifest.json
    moss.glb
    preview.png
```

- ID 用小写字母、数字开头，允许下划线或短横线，总长 1–48；避免 Windows 保留名、`local`、`registry`、已有角色。源码目录名、清单 `id`、注册项 `id` 必须一致。资源名限 ASCII 字母、数字、下划线、短横线和点，无连续点，不以点开头，后缀 `.glb`、`.png`。
- 本地导入上限：清单 256 KiB，GLB 48 MiB，PNG 8 MiB 且每边不超过 4096 px。无需压缩整个文件夹，不使用链接、脚本或子目录。模型最多 4096 个节点、2048 个网格、128 个剪辑，节点树深度不超过 96 层，无稀疏访问器。
- 从 Blender 导出 glTF 2.0 二进制 GLB，采用 Y 轴朝上、正 Z 方向面向镜头的最终坐标。以地面 `y=0` 为基准，角色居中。可参考内置角色约 2–3 个单位高的尺度。请在导出前检查父子关系、原点和关节轴，烘焙依赖控制器或约束的动画。
- 目前的离线验收规范使用单一内嵌缓冲区、纯色 PBR 材质，避免外置 URL、图片纹理及需要另装解码器的压缩扩展。每个网格使用一个可着色材质，节点使用不重复的名称。保留静态中立姿态，避免把一次性动作的第一帧写入静态模型。
- 用透明背景 PNG 展示默认配色和完整轮廓。角色选择栏和无法使用三维加速时都会展示这张图，预览图应与模型一同更新。

## 2. 创建清单与配色

以下为清单的前半部分示例；`clips` 应按下一节补全。`asset_version` 标记资源迭代，`schema_version` 只表示清单格式。清单使用 UTF-8 无 BOM 的 JSON。

```json
{
  "schema_version": "pet.character.v3",
  "id": "moss",
  "display_name": "青苔",
  "role": "林间向导",
  "asset_version": "1.0.0",
  "runtime": {
    "model": "moss.glb",
    "preview": "preview.png",
    "sha256": "替换为 GLB 的 64 位小写十六进制摘要",
    "preview_sha256": "替换为 PNG 的 64 位小写十六进制摘要"
  },
  "materials": {
    "slots": ["primary", "secondary", "accent", "eye"],
    "presets": [
      { "name": "林间绿", "colors": ["#356955", "#FFF5D5", "#FF9763", "#83FFF7"] },
      { "name": "雾海蓝", "colors": ["#315073", "#EAF5FF", "#87D9C6", "#FCD788"] }
    ]
  },
  "anchors": {
    "gaze": "anchor_gaze",
    "fx_head": "anchor_fx_head",
    "fx_body": "anchor_fx_body",
    "shadow": "anchor_shadow",
    "status": "anchor_status"
  }
}
```

每次导出最终的 GLB 后，在项目根目录执行以下 PowerShell 命令，把输出写入 `runtime.sha256`。加载器会在解析模型前检查文件摘要。

```powershell
(Get-FileHash -LiteralPath .\characters\moss\moss.glb -Algorithm SHA256).Hash.ToLowerInvariant()
(Get-FileHash -LiteralPath .\characters\moss\preview.png -Algorithm SHA256).Hash.ToLowerInvariant()
```

`slots` 与 GLB 实际使用的材质名称逐字匹配，大小写敏感。每套 `colors` 依次给出对应的 `#RRGGBB` 色值，至少一套，第一套为初始配色。`eye` 同时更新基色与自发光色；未列入槽位的金属、橡胶、镜片等保留原材质。控制台用前三个色值生成配色缩略图。

五个锚点是 GLB 内五个不同的命名节点，可用 Blender 空物体建立。`gaze` 放在视线中心，它的父节点参与注视；`fx_head` 跟随头部，`fx_body` 跟随躯干并控制接触阴影，`shadow` 放在地面投影中心，`status` 留在头顶。

## 3. 将 12 段动作映射到状态

在清单顶层补充 `clips`，键固定、值对应 GLB 内实际动画名称。例如 `"motion.idle": "MOSS_IDLE"`。所有名称区分大小写，每个键对应独立剪辑。共享的是动作含义和触发时机，姿势与节奏可按角色结构设计。

| 清单键 | 示例剪辑 | 播放 | 内置时长（秒） |
| --- | --- | --- | ---: |
| `motion.idle` | `MOSS_IDLE` | 待机循环 | 5.8 |
| `motion.working` | `MOSS_WORKING` | 工作循环 | 2.8 |
| `motion.thinking` | `MOSS_THINKING` | 思考循环 | 3.6 |
| `motion.tool_running` | `MOSS_TOOL_RUNNING` | 调用工具循环 | 2.0 |
| `motion.waiting` | `MOSS_WAITING` | 等待选择循环 | 3.2 |
| `motion.approval_enter` | `MOSS_APPROVAL_ENTER` | 审批进场一次 | 0.7 |
| `motion.approval_hold` | `MOSS_APPROVAL_HOLD` | 审批等待循环 | 2.4 |
| `motion.approved` | `MOSS_APPROVED` | 收到批准回执后一次 | 1.2 |
| `motion.success` | `MOSS_SUCCESS` | 完成一次 | 1.8 |
| `motion.failed` | `MOSS_FAILED` | 失败一次 | 1.9 |
| `motion.offline` | `MOSS_OFFLINE` | 离线循环 | 4.8 |
| `motion.sleep` | `MOSS_SLEEP` | 休眠循环 | 6.0 |

四个单次动作按表中时长制作；八个循环允许自定时长（1/30 至 60 秒）。循环表示素材可连续衔接，实际调度会插入安静姿势。所有轨道从 0 秒开始，同一剪辑内的轨道在同一时刻结束，关键帧时间严格递增。使用节点或骨骼的平移、四元数旋转、缩放，推荐 30 fps 烘焙；本地导入只支持 LINEAR 插值，四元数应归一化。

每个循环的最后一帧必须回到第一帧姿态。审批进场的最后一帧还必须与审批等待的第一帧吻合：这里会直接切换，不依赖渐变掩盖跳帧。桌面端减少动态效果时会直接显示审批等待姿态，所以该动作的起始部分也要能看出角色在等待。

## 4. 给 v3 增加个性和动作

以下是可选顶层字段示例。使用 `life_1` 时，还需在 `clips` 追加 `"motion.life_1": "MOSS_GROOM"` 并提供对应的独立剪辑。微动节点须存在于实际模型，缺少眼睛或附属结构时省略对应数组即可。

```json
{
  "description": "总喜欢先把头顶的叶片理齐。",
  "personality": {"activity":0.36,"curiosity":0.78,"affinity":0.68,"calm":0.82},
  "stage": {
    "framing":[0.35,0.215,1.7,1.4,0.04],
    "shadow":[1.24,1.16,0.9], "zones":[0.48,0.26],
    "reaction":[0.13,0.08,0.1,0.07],
    "eyes":["LensL","LensR"], "secondary":["Leaf"]
  },
  "motions": {
    "life_1": {"label":"清理叶片","group":"life","seconds":3.5,"loop":false,
               "interrupt":0.55,"weight":1,"cooldown":90,"frame":1099}
  }
}
```

性格四项分别为活跃、好奇、亲近、沉稳，范围 0–1；不设时各取 0.5。上例的取景、阴影、触区与响应数组即默认值。`framing` 是水平角、俯角（弧度）、相对中立包围盒的宽高系数、垂直偏移比例；`shadow` 是宽深系数和强度；`zones` 是头身分界高度比例、相对画布中心的侧区距离（以画布高度为单位，侧区优先）；`reaction` 是水平跟随、垂直跟随、点头、侧倾的弧度幅度。

`motions` 按不含 `motion.` 的键索引；`group` 对应下表。新增剪辑必须填写动作名、实际秒数、是否循环、组、普通打断位置（0–1）、选择权重（建议 0–100）和冷却秒数。`frame` 是 Blender 起帧，供离线制表。宿主请求可立即打断。核心元数据可省略，缺少扩展时只使用已有片段或安静姿态。

| 组 | 动作键 |
|---|---|
| `core` | 上述 12 段 |
| `work` | `working_1` 至 `_3`，`thinking_1` 至 `_3`，`tool_running_1` 至 `_3` |
| `life` | `life_1` 至 `life_8` |
| `touch` | `touch_head`、`touch_body`、`touch_side`、`touch_repeat`、`drag`、`land` |
| `result` | `success_1`、`success_2`、`failed_1`、`failed_2` |
| `transition` | `wake`、`focus`、`settle` |
| `secret` | `secret_1` 至 `secret_3` |

### 3.1 的可选舞台字段

以下扩展字段均放在 `stage` 内。没有对应结构时整项省略。v1 导入时忽略 `stage`、`motions`、`personality`，仍只需原来的 12 段。v3 所引用的节点必须在 GLB 的活动场景里。下例适合有两只镜片、一片头叶的角色，接到上例的 `stage` 即可：

```json
{
  "expression": {
    "style": "crest", "travel": [0.046, 0.032, 0.142], "gain": [0.12, 1.18, 1.14],
    "nodes": {"brows": [], "smiles": [], "cheeks": [], "detail": []},
    "authoredEyes": []
  },
  "finish": {"hover": false, "contacts": []}
}
```

- `expression` 需要 `eyes` 和注视锚点的父关节。`travel` 是眼睛局部横移、纵移及沿面罩退深的斜率，分别在 0–1；`gain` 是眼形开合下限、上限和眼灯亮度倍率上限，各在 0.03–2，下限不大于上限。`nodes` 四个数组依次放眉、笑眼、脸颊、附属关节，每组 0–16 个不重复节点，排列须与结构对应。`authoredEyes` 列出已在剪辑里制作眼形的动作键，如 `["touch_head"]`，必须已映射且不重复；播放该段时保留原眼形。
- `style` 按结构选取：`receiver` 双耳、`treads` 履带夹爪、`foil` 翼片、`sync` 耳机、`sneak` 分节触腕、`crest` 冠羽、`shell` 甲壳、`aperture` 圆形单眼、`fluke` 尾鳍、`brake` 天线、`orbits` 龙须。自制结构可沿用最接近的一种，或省略 `expression` 保留基础注视。
- `finish.hover` 取布尔值，控制悬浮物升降时的阴影变化。`contacts` 为 0–12 个接地点，每个包含节点名 `node`、节点局部坐标 `offset`（三项，各 −4 至 4）和投影宽深 `size`（两项，各 0.01–6）。落地时检查阴影跟随脚、轮或履带，悬空时检查衰减。
- `arrival` 供专门制作的独立登场使用。内置仅衔曦有此项，参考 `characters/helio/character.manifest.json`。`clip` 指向单独的 5.2 秒剪辑，`seconds` 必须为 `5.2`；不要加入 `clips` 或 `motions`。`frame` 记录工程起帧。`groups` 含 6–128 组，每组提供唯一 `node`、`kind` 和秒数 `start`、`end`，起点早于终点，终点不超过 5.2。`claw`、`eye`、`head`、`body`、`tail`、`core` 均须存在，分组起点不得早于 0.4、1.25、1.6、2.15、3.65、3.65 秒。每个网格由自身或最近的祖先分组控制，不能漏网格或留空组。

## 5. 校验及可选的内置发行

使用源码中的 `node scripts/validate_character_packages.mjs --id=moss --external` 可在注册前验收。希望随应用发行时，在 `characters/registry.json` 的 `characters` 数组末尾追加一项，保留其他角色。只有希望改变初始角色时才修改 `default_character`，其值必须是已登记的 ID。

```json
{ "id": "moss", "manifest": "moss/character.manifest.json" }
```

以下命令在源码根目录运行，要求 Node.js 22 和已安装的 `companion` 依赖。内网构建机可使用公司制品库或预置依赖。终端用户运行离线客户端无需安装这些开发工具。

```powershell
npm run validate
npm --prefix companion run dev
```

校验器与桌面端共用 Three.js 的 `GLTFLoader` 和 `AnimationMixer`。它检查注册表、清单、模型摘要、PNG 文件头与尾、网格、材质、锚点、每条轨道的绑定与数值，再以 30 fps 对动作采样，包含首尾两帧。循环和审批衔接按所有节点世界变换矩阵的最大元素差验收，容差为 `0.0001`。`ok: true` 表示通过；失败返回非零退出码，`errors` 按角色标注原因。修复后重新导出、更新摘要并复验。

在开发预览中逐个切换角色与配色，检查正面、侧面、最宽动作和跳跃的构图。试一次审批和选择，在小尺寸桌面模式确认角色不会被卡片遮住。数值校验无法判定轮廓、穿模、动势和动作语义，需结合实际播放检查。完成后停止开发服务器，再运行：

```powershell
npm --prefix companion run build
```

Vite 会把注册表及其引用的清单、模型和 PNG 一并写入 `companion/dist/`，随后按项目发布流程重建桌面包。移除角色时先删除对应注册项并确认默认角色仍存在，再重新构建。
