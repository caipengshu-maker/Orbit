# Orbit · 新会话接手指南

Orbit 是公司内网 dsh（DeepSeek Harness）Agent 的 Windows x64 实时 3D 桌宠。用户离开对话框后，仍能看出工作阶段、看见完成结果，并在需要时直接回答问题或处理一次性审批。用中文协作。用户最在意角色表演、材质灯光、桌面小尺寸下的可读性，以及离线交付是否真的能用。

## 开始工作

- **接手 3.1**：读完 `STATUS.md` 接着读[立项交接](docs/3.1/HANDOFF.md)、[执行任务书](docs/3.1/BRIEF.md)与[衔曦导演表](docs/3.1/HELIO.md)。三份文件中的未完成状态是立项基线，当前验收以 `STATUS.md` 和本版本证据为准。

- 先读 [STATUS.md](STATUS.md) 了解已验收版本和待验证项，再按任务查下方入口。沿用已有设计和实现，不必重新询问平台、技术栈或默认审批规则。
- 3.1.0 的 Windows x64 实机效果见[十一只同场](previews/Orbit-motion.mp4)、[透明窗录像](previews/Orbit-live.mp4)、[破界](previews/Orbit-arrival.mp4)、[日食归环](previews/Orbit-eclipse.mp4)与[实机截图](previews/Orbit-desktop.png)。`.\release\Orbit\Orbit.exe` 是本地模拟预览，不能据此判断宿主是否接通。
- 正式 ZIP 已测公开版 `@deepseek-ai/dsh 0.3.0-rc.4` 和 `0.3.0-rc.5`。需要升级时再核对 npm `latest` 和实际接口。公司改版、真实工具、企业签名和目标机器性能尚未验收。[企业目标清单](DELIVERY-QUALITY-GATES.md)不代表已通过。

## 按任务找入口

- **审片与离线重建**：双击[离线动作手册](previews/index.html)，可以按相同动作键对比十一只、查看帧号和五段视频。索引和高清图的更新方法见[开发说明](companion/README.md)。内网重建前按[离线依赖说明](docs/offline-build.md)准备同版本源码和依赖包。
- **桌宠与控制台**：`companion/src/stage.js` 负责 Three.js 渲染、动作、换色、视角和注视；`companion/src/main.js` 与 `styles.css` 负责交互和卡片；`companion/desktop/` 负责 Electron 透明窗口、托盘、定位和管道。保持资源本地加载。
- **事件与审批**：读 [插件行为](PET-PLUGIN-SPEC.md)、[协议](PET-EVENTS-V1.md) 和 [部署手册](plugin/README.md)。`plugin/index.mjs` 对接 Cordis，`plugin/prompts.mjs` 筛选请求，`plugin/desktop.mjs` 启动 `Orbit.exe --host-stdio`。`src/pet-bridge.mjs` 和 `src/pet-state-machine.mjs` 管理事件、会话和状态优先级。
- **角色与动作**：以 [registry.json](characters/registry.json) 为准。巡风、铸仔、浮光、节拍、墨团、折翼、团子、星簇、鲸落、疾驰各 5 套配色，衔曦 6 套，首选御翠鎏金。每只 45 段，破界在外；桌面入场先空场开缝再现龙爪，紧急卡片立即抢占。[行为引擎](src/behavior.mjs)只负责表演和相处记录，不能决定审批。未注册的历史原型不要替换成品。新角色按[角色包规范](CHARACTER-PACK-SPEC.md)导入；只有内置发行才改注册表并重建。保留 `test/fixtures/pip-classic` 的 12 段兼容样本。
- **Blender**：看[动作帧表](ANIMATION-STATE-DESIGN.md)和[制作说明](BLENDER-RIG-PLAN.md)。本机 Blender 5.1 位于 `D:\Blender\blender.exe`。`blender/studio.py` 从角色脚本重新生成，**不会读取手改的 `.blend`**；`all` 和 `model` 会覆盖工程，先另存手改内容。导出 GLB 后同步清单摘要和预览图。

## 保持这些行为

- 动作要符合各自的机械结构。审批进场接等待时不能跳帧；只有宿主确认批准后才播确认动作。任务结束后恢复待机，结果和时间留到手动清除或新任务开始。减弱动态效果时仍显示文字、倒计时和按钮。
- 权限默认只提醒。只有管理员明确配置的低、中风险工具可拒绝或仅允许一次，最终以 dsh 策略和审计回执为准。超时、断线、撤回和重复点击不能产生授权。简单单选可在桌面答复，复杂问题回宿主。不要把工具参数、凭据或原始会话送入桌宠。
- 本地插件需要 dsh 与桌宠处于同一用户的交互桌面。只有远程网页时须由本地客户端转接。测试用隔离的 `DSH_HOME` 和虚构请求，避免改动用户工作配置。

## 运行与验收

在源码根目录用 PowerShell。已有依赖时无需重装。全新环境按[开发说明](companion/README.md)依次运行 `npm ci`、`npm --prefix companion ci`、`npm --prefix companion run prepare:runtime`。打包需 Python 3.11+。

| 任务 | 命令与检查 |
| --- | --- |
| 改协议或插件 | `npm test`，关注多会话、撤回、超时和回执 |
| 改模型或动作 | `npm run validate`、`node scripts/framing.mjs --verbose`；按[制作说明](BLENDER-RIG-PLAN.md)更新图板、索引和回读证据 |
| 改行为或分层 | `npm test`、`node scripts/simulate.mjs`；复看[调度报告](evidence/simulation.md)和真窗。模拟时间与实机时间分别报告 |
| 看控制台 | `npm --prefix companion run dev` 仅预览网页；实际桌面先 `npm run build`，再 `npm --prefix companion start` |
| 改桌面体验 | 构建后运行 `npm run test:desktop`，看 `.work/qa/` 截图，实际检查透明小窗、卡片和动画过渡 |
| 发布 | `npm run release` 构建便携包；`npm run test:release` 另验正式 ZIP，需预备 `.work/host`；按[开发说明](companion/README.md)复测其他宿主、编译并检验安装器，再执行 `npm run package:source` 和独立重建 |

修改源文件，不直接编辑 `companion/dist/`、`release/` 或 `.work/` 下的构建副本。交付时同步使用说明、预览和摘要。完成阶段性工作后更新 `STATUS.md`，写清实测范围、遗留问题和下一步；长期约定变更再更新本文件。
