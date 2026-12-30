# Orbit 3.1 · 源码构建与验收

以下命令在**源码包根目录**运行。直接使用便携版请看[快速开始](../README.md)。桌面端使用 Electron 45、Three.js 和 Vite；运行时只读取已打包的本地资源，开发机需另外准备构建依赖。

## 开发与预览

本次构建环境为 Windows x64、Node.js 22.22.0、npm 11.11.0、Python 3.13。Python 的 ZIP 脚本要求 3.11 或更新版本。根目录和 `companion` 各有一份锁文件。公司构建机可使用同版本的[离线依赖包](../docs/offline-build.md)，或配置内部 npm 镜像和 Electron 二进制缓存。离线使用者无需安装这些开发依赖。

```powershell
npm ci
npm --prefix companion ci
npm --prefix companion run prepare:runtime
npm run build
npm --prefix companion start
```

只调试控制台可用 `npm --prefix companion run dev`，打开终端显示的本地地址。这种模式没有原生透明窗、托盘和宿主。调整原生窗口或审批交互要重新构建后在 Electron 中检查。

| 模块 | 职责 |
| --- | --- |
| `companion/src/stage.js` | GLB 摘要、材质、视角、动画、注视和接触阴影 |
| `companion/src/main.js` | 控制台、桌面模式、倒计时、卡片、交互与偏好 |
| `companion/desktop/` | 置顶窗口、屏幕定位、托盘、IPC 和宿主管道 |
| `companion/desktop/library.mjs`、`pack.mjs` | 本地角色安装、资源校验和隔离 |
| `src/behavior.mjs` | [行为调度](../docs/behavior.md)、互动和本地记忆 |
| `src/pet-bridge.mjs`、`pet-state-machine.mjs` | 事件归一化、多会话排序和答复约束 |
| `plugin/` | Cordis 插件、宿主策略、安装与卸载 |

## 验收与分发

```powershell
npm run release
```

依次执行 `test`、`validate`、`build`、`prepare:runtime`、`test:desktop` 和 `package`。需要 Windows 交互桌面及 WebGL 2。`release/Orbit/` 是便携目录，旁边有 ZIP 和 SHA-256。重新打包会把旧便携产物放到 `release/.previous-*`。已安装的机器应先退出正在运行的程序，按[部署手册](../plugin/README.md)使用独立目录升级。桌面测试会故意损坏隔离目录中导入的旧 GLB，请以 `PASS: recover` 判断回退是否成功。

正式 ZIP 的 dsh 往返验收使用独立的测试环境。每个测试目录下应预置 `engine/node_modules/node-win-x64/bin/node.exe`（本次 24.24.0）、带有 `@deepseek-ai/dsh` 和可解析服务包的 `full/node_modules`、已为 dsh 准备好离线缓存的 `pm-temp`（PNPM_HOME）。本次 pnpm 为 11.22.0。机器需允许 PowerShell 执行本地脚本，并提供 Windows UI Automation。两个版本分别放在 `.work/host`（0.3.0-rc.4）和 `.work/host5`（0.3.0-rc.5）。依次执行：

```powershell
npm run test:release
node scripts/release-check.mjs .\release\Orbit-3.1.0-win-x64.zip .work/host5
node scripts/build-setup.mjs .\release\Orbit-3.1.0-win-x64.zip --test
```

脚本仅用于自己构建的发行包。它会在 `.work/release-qa` 下解压新副本，创建独立的 `DSH_HOME`，验证安装、配置、入口加载、模拟答复和卸载。测试窗口可能短暂可见；自动化仅匹配本次解压的程序和进程号。测试目录留作排查，不进入交付包。

第三条使用 .NET Framework x64 编译器及隔离测试目录，见[安装器说明](../docs/installation.md)。确认 `evidence/release-*.json` 和 `.work/qa/setup/evidence.json` 与实际发行摘要一致，再将脱敏安装记录归档到 `evidence/installer.json`。`npm run package:source` 按 `scripts/source.py` 的白名单独立生成源码 ZIP；内含可编辑工程、脚本、v1 兼容样本、预览和证据，不含 `node_modules`、运行时、宿主夹具或用户配置。

## 美术和预览

修改角色请从[角色规范](../CHARACTER-PACK-SPEC.md)、[动作表](../ANIMATION-STATE-DESIGN.md)及[源工程](../BLENDER-RIG-PLAN.md)开始。下面的命令在依赖与运行时就绪、客户端已经构建后按需执行。截图和录像需要 Windows 字体、Pillow，视频编码需 `ffmpeg`。录制和性能采样期间不要并行操作其他测试窗口。

| 目的 | 根目录命令 |
| --- | --- |
| 30 分钟与 8 小时模拟 | `node scripts/simulate.mjs`，详见[回放记录](../evidence/simulation.md) |
| 轨道与取景 | `node scripts/validate_character_packages.mjs --all` 的 JSON 存入 `evidence/characters.json`；`node scripts/framing.mjs --verbose` 生成 `evidence/framing.json` |
| 逐段索引与[离线手册](../previews/index.html) | `node scripts/motion-index.mjs` 从清单生成 Markdown 和自含数据的 HTML；双击 HTML 浏览，无需启动服务器 |
| 对比图板与高清帧条 | `node scripts/film/render.cjs --boards` 和 `node scripts/film/render.cjs --detail`；两条都可加 `--id=pip` 指定一只。渲染顺序跟随清单，改动后两套图都需刷新 |
| 十一只同场短片 | `node scripts/film/render.cjs --proof` 生成审片帧；去掉 `--proof` 编码影片和海报 |
| 衔曦结构 | `node scripts/film/mechanics.cjs` 生成五张 2880 × 1620 结构图和六秒三机位传动片。取自离屏渲染，检查轮系和龙身传动 |
| 实窗截图 | `npm run test:desktop` 后 `python scripts/preview.py`；专项采集归入 `.work/<模式名>/` |
| 实窗录像 | `node scripts/check-desktop.mjs capture` 后 `python scripts/live.py`。按 `capturePage` 时间戳合成，输入及回执为本地模拟 |
| 离线手册验收 | 图板、高清帧条、四段主片和传动片全部就绪后运行 `node scripts/film/check.cjs`。用两种画幅检查切换、图像解码和逐片播放，结果写入 `evidence/gallery.json` |

## 3.1 表情、登场和实机复核

在动作库切换「试演时叠加微表情」比较原片和叠加效果。用 `& .\companion\node_modules\electron\dist\electron.exe studies/31/inspect.cjs --out=study` 和 `python studies/31/boards.py study` 离屏重采，结果在 `.work/acting31/study/`。追加 `--full` 可保留第 180–325 帧，`--familiar` 模拟熟悉后。历史对照需另备 3.0 源码和 Three.js 依赖，放在 `.work/review31/base/`，再加 `--compare`。参见[同机位样片](../previews/studies/)和[取样记录](../evidence/acting.json)。

衔曦在允许登场的状态下切到桌面，播放 5.2 秒 `HELIO_ARRIVAL`。逐条执行以下命令，前两项复核请求抢占、重播、跳过和冷启动，其余采集 100% 与 150% 视图及日食彩蛋。最后一步合成[破界](../previews/Orbit-arrival.mp4)、[日食归环](../previews/Orbit-eclipse.mp4)两段真实透明窗录像与双档肖像图。

```powershell
node scripts/check-desktop.mjs arrival-qa
node scripts/check-desktop.mjs arrival-cold
node scripts/check-desktop.mjs arrival
node scripts/check-desktop.mjs arrival-hidpi
node scripts/check-desktop.mjs portraits
node scripts/check-desktop.mjs portraits-hidpi
node scripts/check-desktop.mjs eclipse
python scripts/spotlight.py
```

逐帧看开场无整龙轮廓，爪尖先出现，露眼探首，最后才全身落位。等待问题、审批、结果或离线状态到来时，登场必须立即结束。点「跳过登场」只结束表演。参见[抢占时点与卡片采样](../evidence/arrival-interrupts.json)。

**实机性能**：依次执行 `node scripts/check-desktop.mjs performance` 和 `node scripts/check-desktop.mjs performance-helio`，分别采样巡风和衔曦约五分钟。每轮先遍历全部伙伴两次，再分别记录待机、工作、工具、专注、减弱动态；脚本会自动调用 `scripts/resident.ps1`，在进程运行满 300 秒后抽取驻留快照。实机 CPU、驻留与帧率单独报告，不与模拟时钟或录像帧率合并。
