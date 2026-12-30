# Orbit 3.1.0 · 2026-12-30 开发机复验

Windows x64，版本 `v3.1.0`，提交 `ee68e0d9c33091b819ee92105f15dae4a30cf2b2`。从公开仓库关闭凭据助手后重新浅克隆；除 `.gitignore` 和 `.gitattributes` 外，352 个文件与正式源码包逐名、逐 SHA-256 一致，含 11 个 Blender 工程。

| 检查 | 结果 |
| --- | --- |
| 独立重建 | 另盘新目录解压正式源码与依赖包。无上级 node_modules，清空 NODE_PATH，隔离 npm 配置；两个项目执行 `npm ci --offline`，再运行 `npm run release`。37 项测试通过，零跳过。未在操作系统层禁网。 |
| 便携与安装 | 重建 ZIP 的 130 个文件与正式 ZIP 逐名、逐 SHA-256 一致。重建的[安装器](rebuilt-installer.json)在注册表重定向下通过文件保护、失败回滚、重装与卸载；记录中的预期拒绝来自故障注入。容器时间及编译元数据可改变整包摘要，分发用正式四件。 |
| 宿主 | 正式便携版在公开 dsh [rc.4](release-0.3.0-rc.4.json) / [rc.5](release-0.3.0-rc.5.json) 通过。隔离 DSH_HOME，真实 EXE 与虚构请求，覆盖安装、启动、配置合并、一次审批、审计、禁止策略、单选、留存清除与卸载。 |
| 桌面 | [控制台](desktop-studio.json)、[重启](desktop-restart.json)、[恢复](desktop-recover.json)、[150% 缩放](desktop-hidpi.json)、[登场中断](desktop-arrival-qa.json)、[透明窗](desktop-arrival.json)通过。 |
| 离线预览 | [手册](gallery.json)在 1280×850 和 390×844 两档检查 495 段动作和五段影片，未发起网络请求。 |

[破界真窗](arrival.json)采集 216 帧，第一帧主体像素为零。按动画时钟，爪、眼、首、身、尾、核依次出现于 0.420、1.515、1.862、2.418、3.772、4.084 秒。[七时点抢占](arrival-interrupts.json)由本地模拟触发，状态切换最大 5 ms，五次卡片截屏确认最大 109 ms；这些数值不代表企业宿主端到端时延。

![衔曦破界透明窗采样](arrival-frames.png)

待现场确认：公司 dsh 分支、真实工具和策略审计、企业签名、真实 HKCU 注册与分发、目标机器性能、多屏与长时间运行。
