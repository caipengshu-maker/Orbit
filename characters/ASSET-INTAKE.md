# Orbit 3.0 · 角色美术交接清单

**先选交付方式。** 自有角色可直接在桌面控制台点「导入伙伴」，选择含下文三个文件的普通文件夹。若要随内网安装包分发，再在源码中注册并重建。两种方式共用[角色包规范](../CHARACTER-PACK-SPEC.md)。机械臂参考[铸仔](forge/character.manifest.json)，非人形结构参考[星簇](nova/character.manifest.json)。

## 交给制作团队

- **源工程**：保留部件层级、原点、材质和关键帧，注明软件版本、素材来源和使用范围。脚本生成的工程附生成器、依赖、重建命令及手改差异。先另存手改副本；内置生成器从空场景重建，`all` 和 `model` 会覆盖目标工程。源工程与审核资料放在运行包之外。见 [Blender 制作说明](../BLENDER-RIG-PLAN.md)。
- **表演记录**：为每段标明意图、先动部件、重心或运动路径、落点、触发、循环和可打断时间。长时间轴给出帧率和首尾帧。参照[全员动作索引](../ANIMATION-STATE-DESIGN.md)、[巡风逐段表](../docs/motions/pip.md)和[墨团互动图板](../previews/motions/ink-3.jpg)。计数以独立表演为准，换色、镜像、调速和拆段不增加数量。
- **审看材料**：交正面、侧面或转身画面，默认配色的完整轮廓，小窗中的等待、审批进场接静候、回执、完成和拖放示例。标出已知的遮挡、穿模与取景限制。

## 放入角色包

以 `moss` 为例，目录名使用未占用的稳定 ID。下面的文件放在同一层，直接交文件夹。桌面导入上限为清单 256 KiB、GLB 48 MiB、PNG 8 MiB 且每边不超过 4096 像素。

1. `moss.glb`：GLB 2.0，单一内嵌缓冲区，纯色 PBR，无图片、外置资源或必需解码扩展。最终坐标 Y 向上、+Z 向前、`y=0` 为地面。保留中立姿态，烘焙约束，用各自命名的线性平移、四元数旋转、缩放轨道。每段从 0 秒开始，所有轨道同一时刻结束。
2. `preview.png`：默认配色的完整透明轮廓，内置版本为 720 × 720。缩小到伙伴库卡片大小再看一次眼睛、翼尖和细小零件。
3. `character.manifest.json`：填写角色名、定位、资源版本、`runtime` 文件名及摘要、`anchors`、`materials` 与 `clips`。内置 v3 还包含性格、舞台和动作参数。核对 GLB 实际使用的材质槽 `primary`、`secondary`、`accent`、`eye`；每套配色逐槽填写 `#RRGGBB`，第一套为默认配色。

最终导出后，在源码根目录计算摘要，依次填写 `runtime.sha256`、`runtime.preview_sha256`：

```powershell
(Get-FileHash -Algorithm SHA256 -LiteralPath .\characters\moss\moss.glb).Hash.ToLowerInvariant()
(Get-FileHash -Algorithm SHA256 -LiteralPath .\characters\moss\preview.png).Hash.ToLowerInvariant()
```

## 检查关节与状态

- `gaze` 的父节点接收视线与呼吸，避免挂在带动全身或支撑脚的根节点上。`fx_body` 跟随躯干，为接触阴影提供位置和高度。另设 `fx_head`、`shadow`、`status`，五个锚点分别对应五个唯一节点。将眼部和附属件的实际节点名填入 `stage.eyes`、`stage.secondary`，切换配色时检查眼部发光与情绪表情。
- [兼容样本](../test/fixtures/pip-classic/character.manifest.json)是 `pet.character.v1`，保留 12 段核心。自有 v3 可在 12 段和至少一套配色上增补其他能力；每个新增动作同时提供 `clips` 映射和 `motions` 参数。内置十只采用完整规格：每只 45 段、5 套配色，附逐段帧表、图板和可编辑工程。
- 检查八个可循环素材的首尾和审批进场末姿到静候首姿的无缝切换。确认动作只用于批准回执，避免把点头或庆祝做进等待素材。工作、待机和等待可截取安静姿势，面部与手势在静止时也要清楚。

## 交付前检查

美术自检可先放入 `characters/moss/`，不必提前注册。按[开发说明](../companion/README.md)装好依赖后从源码根目录执行：

```powershell
node scripts/validate_character_packages.mjs --id=moss --external
node scripts/framing.mjs --id=moss --verbose
```

第一条按扩展包要求验证，完整 v3 的 45 段和五套配色检查可去掉 `--external` 再运行。确认报告包含新 ID、`ok: true`，并回看 `review` 中的动作对。第二条对默认镜头中的刚性网格逐帧检查边界和最低点。核对 `stage.framing`、阴影和交互分区，再看侧视、最大展幅、跳跃、足底和接缝。

**本地导入**：在桌面控制台空闲时导入，选择新伙伴，切换每套配色，在本地预览中逐组试演，回到透明小窗检查暗浅背景、触碰与边缘。重启确认角色仍能加载。浏览器开发预览没有文件夹导入入口。

**随产品分发**：在 [registry.json](registry.json) 追加 `{"id":"moss","manifest":"moss/character.manifest.json"}`。只有目录而没有注册项时不会随构建打入。运行 `npm run validate`、`npm run build` 和 `npm run test:desktop`，再按发布流程重建离线包。确认交付的源工程与实机模型匹配，并把重建所需的额外脚本或素材加入[源码打包清单](../scripts/source.py)。
