# Orbit 3.1.0 · Windows x64 制作与验收

2026-12-30 · [GitHub 公仓](https://github.com/caipengshu-maker/Orbit) 的 `v3.1.0` 固定在 `ee68e0d`。本机匿名浅克隆后，正式源码包的 352 个文件全部按路径和 SHA-256 匹配，另有两份 Git 配置。[发布页](https://github.com/caipengshu-maker/Orbit/releases/tag/v3.1.0)提供正式四件和离线总包。[本轮复验与实窗截图](evidence/release-3.1.0/README.md)：独立离线安装依赖，37/37 项通过，重建便携包 130/130 项一致；正式 ZIP 在公开 dsh rc.4 和 rc.5 以虚构请求复验通过。目标内网的 GitHub 通路、公司改版及下列企业项目仍待现场确认。

2026-12-27 · 正式四件已生成并各有整包 SHA-256。在全新临时目录以最终源码和交付 build-kit 做了 npm 离线安装、全套发行和安装器实测；重建便携包 130 项逐名逐摘要一致。源码包包含 11 个 Blender 工程，依赖包 35 项。以下 3.1 数据仅代表本开发机；[企业目标](DELIVERY-QUALITY-GATES.md)中的公司分支、真实工具及策略审计、签名、真实 HKCU 注册与分发、目标设备多屏和长时驻留仍需现场验证。

**体验入口：** [安装与回退](docs/installation.md) · [宿主接入](plugin/README.md) · [离线动作手册](previews/index.html) · [全员同场](previews/Orbit-motion.mp4) · [衔曦破界](previews/Orbit-arrival.mp4) · [日食归环](previews/Orbit-eclipse.mp4) · [控制台和实窗](previews/Orbit-desktop.png) · [美术审片](docs/art-review.md)。直接运行程序是本地预览；选「衔曦」再放到桌面，或在控制台「重播登场」。需要真实事件时按插件说明由同用户交互桌面的 dsh 启动。

## 3.1 实测与发布

- [正式清单](evidence/characters.json)：十一只各 45 段，合计 495 段、56 套色、15,920 轨、47,835 个帧位。逐只 990 对轨道共 10,890 对，无待复核项。88 个循环与 11 处审批衔接最大差分别约 3.35e−7 与 8.32e−8。破界另有 33 组、99 轨、157 帧，接待机最大差约 3.27e−7。保留巡风初代 12 段兼容样本。见 [Blender 工程回读](evidence/blender.json)、[取景](evidence/framing.json)、[表演分层](previews/studies/Pip-layers.jpg)。
- [外部角色导入](evidence/external.json)：按桌面导入规则把衔曦导入空临时库，新建库实例后读回 7,172,204 字节 GLB 与 470,874 字节预览图并重验摘要；同 ID 与 11 只内置清单冲突时拒绝。
- [桌面](evidence/desktop-studio.json)、[重启](evidence/desktop-restart.json)、[破损恢复](evidence/desktop-recover.json)、[强制 150%](evidence/desktop-hidpi.json)、[七阶段中断](evidence/arrival-interrupts.json)全部通过。本地模拟抢占单项复跑，状态切换最多 24 ms，5 次卡片触发到截屏确认最多 122 ms；样本小，非企业端到端时延。首个可见帧、逐段遮挡、换色、跳过和抢占说明见下文。
- [离线手册](evidence/gallery.json)：1280×850、390×844 两档，单只与对照均复验 495 段，33 页图板及 33 页高清帧条。全员预览 68.5 s、巡风实窗 29.13 s、破界 6.57 s、日食归环 8.08 s、离屏传动 6 s，按成片计时。五段本地播放、跳转、暂停均通过，未发起网络请求。
- [自动测试](evidence/tests.json) 37/37 通过。[调度模拟](evidence/simulation.md)每只 7 段 30 分钟与 1 段 8 小时，88 轮显著动作相邻重复为零，抢占和恢复各 1,056 次、确认 264 次。八小时使用模拟时钟。
- **正式四件**：`Orbit-3.1.0-setup-x64.exe`、`Orbit-3.1.0-win-x64.zip`、`Orbit-3.1.0-source.zip`、`Orbit-3.1.0-build-kit-win-x64.zip`。整包摘要见发行件旁的 `Orbit-3.1.0-SHA256SUMS.txt`，最后一次重建的摘要另见 `Orbit-3.1.0-verification.json`。源码中附有[离线依赖和重建步骤](docs/offline-build.md)与[初次重建证据](evidence/rebuild.json)。便携包 130 项，129 份逐文件摘要。用这只正式 ZIP 在公开 dsh [rc.4](evidence/release-0.3.0-rc.4.json) 和 [rc.5](evidence/release-0.3.0-rc.5.json) 的隔离 `DSH_HOME` 内实测真实 EXE 和虚构请求，覆盖链接、配置合并、审批和审计、禁止策略、单选、留存清除、退出与卸载。[安装器](evidence/installer.json)验证文件保护、失败回滚、重装和偏好；卸载注册改用隔离文件。

### 实际运行性能

256×248 窗口，两轮各切换全部角色，几何体及纹理数量逐只相同。巡风和衔曦串行各测 303.03 秒。CPU 是 Electron 进程之和，顺序为待机、工作、工具、专注、减弱动态；驻留数据为 Windows 进程树单点快照。

| 角色 | 平均帧率 fps | 平均 CPU % | 独占驻留 / 含共享页工作集之和 / 专用字节 MiB |
|---|---|---|---|
| [巡风](evidence/performance.json) | 17.04 / 16.86 / 16.15 / 9.73 / 0 | 0.55 / 0.55 / 0.54 / 0.41 / 0.22 | [67.08 / 126.97 / 280.06](evidence/resident-300.json) |
| [衔曦](evidence/performance-helio.json) | 15.17 / 16.20 / 15.48 / 9.49 / 0 | 0.64 / 0.66 / 0.63 / 0.48 / 0.22 | [163.72 / 413.72 / 285.40](evidence/resident-300-helio.json) |

[破界采样](evidence/arrival-metrics.json)：预先连切两轮后，约每 250 ms 取样共 20 次，观测上限 CPU 7.86%、工作集 537.56 MiB、专用字节 744.92 MiB；包含切换后的缓存，非持续值。冷启动从 QA 脚本计时到首个可见截帧约 471 ms，常规窗口首次读到合成帧约 45 ms；三组实窗可见记录的播放时间增量中位数均 35 ms，p95 为 35–69 ms，最大 185 ms，含读回开销，并非物理屏幕刷新时间。[衔曦 GPU](evidence/gpu-helio.json) 148 秒时专用 30.42 MiB、共享 13.98 MiB，未测独立显存峰值。进程工作集受共享页与系统回收影响，不据此宣称达到企业内存和 CPU 峰值目标。

### 3.1 制作过程与返工记录（以下按时间先后）

2026-12-27 · 开工。3.0 四件与原校验文件的大小、SHA-256 均一致；`.work/orbit-3.0-before-31-full.zip`（292 项，含 27 份正式与试制工程）CRC 及逐文件回读一致，SHA-256 `c6c4302e20bdcde67348118e4ebe6b9b584f47c379c62399011c62d8f31e07d4`。保留 3.0 的版本包。审看 `Pip-study.jpg`、`Helio-palette.png`、`Orbit-desktop.png` 与三段影片连续取帧；巡风雪线橙新录 3.0 基线 `.work/review31/pip-30.json`，670 帧 / 29.155 s。首轮关注笑眼深度、暗底关节、脚影随动与首帧遮挡。独立工程输出 `.work/dragon31`、`.work/finish31`，共享生成器已区分独立登场和常规动作。尚未验收 3.1。下一步：`npm run build` 与隔离角色导入、透明窗试片。

### 样板复核

灰模 `library.add()` → 列库 → 读回 468,356 字节 GLB；实际导入控制台后 256×248 透明窗捕获 176 帧，`.work/arrival-study/board.jpg` 首帧空场、三指先于眼、半身未露尾。发现初爪过小、收尾脱节、按钮首帧闪白、内壁细环透出；修正 CSS 和绘制裁剪，重作扣爪与尾节。查看 `.work/dragon31/drive/characters/helio/preview.png`、`proof.png` 及 `.work/acting31/r1/` 盲看图与巡风九宫格。巡风、星簇、铸仔三意图盲判一致；铸仔偏框、星簇压眼返工。新版本清单校验、分层表情、足影、独立入场已接入，窗口换场用合成后回执。尚未全员通过。下一步：`node scripts/check-desktop.mjs arrival` 和正式全员校验。

### 3.1 全员与实录复核

衔曦「御翠鎏金」已内置，11 只 × 45 段、56 色；破界 5.2 秒另计。注册表全量校验、逐顶点取景、Blender 11 个正式工程回读和试渲、37 项测试及调度模拟通过。衔曦最大边界 0.98087。见[分层表演](evidence/acting.json)、[工程](evidence/blender.json)和[拆解](previews/helio/)。已看透明小窗、深浅底双档共 44 格和破界连续取帧。实窗首选 220 帧、冷启动 247 帧、150% 缩放 197 帧：首可见帧未见龙身，先爪再眼和首。七时点抢占、跳过和重播见[实测](evidence/arrival-interrupts.json)，请求为本地模拟。已录[破界](previews/Orbit-arrival.mp4)、[日食归环](previews/Orbit-eclipse.mp4)、[巡风真窗](previews/Orbit-live.mp4)及[全员同场](previews/Orbit-motion.mp4)。离线手册、性能与正式包验证见上方 3.1 表格。

### 离线复测返工

候选源码首次在工程中新目录离线重建，逐文件相同。换盘复测时两次遇到独立小窗提前退出（一次在 4.78 秒检查前出现触摸并回到控制台，另一次 WebContents 已销毁）。测试端为每一轮生成独立完成凭据，缺少成功记录即失败；仅在 `arrival-qa` 的定时抢占场景让鼠标点击穿透，窗口继续正常合成。单项七个时点重新通过，交付版仍可正常触摸、拖动与双击。最终源码另行在全新目录执行完整发行回归。

## 原版与回退

3.0.0 已保留四份带版本号的旧包与校验文件，旧版实测、十位预览和证据保存在 `Orbit-3.0.0-source.zip` 中。回退请按[安装说明](docs/installation.md)逐步执行。原立项记录：[交接](docs/3.1/HANDOFF.md) · [任务书](docs/3.1/BRIEF.md) · [导演表](docs/3.1/HELIO.md)。
