# Orbit 3.1 · 接手便笺 / 2026-12-27

> **完工归档。** 3.1 Windows x64 离线包、安装器、源码和依赖包已通过本机复验。本便笺记录开工时的状态，不是剩余待办；当前结果与未验范围以 [STATUS.md](../../STATUS.md) 和 发行目录的 `Orbit-3.1.0-verification.json` 为准。

工作区 `D:\pet-design`，中文。下一会话要执行开发。先读根目录 AGENTS.md、STATUS.md，再完整读 `docs/3.1/BRIEF.md` 和 `docs/3.1/HELIO.md`。完整启动词在 `docs/3.1/START.md`。所有路径相对项目根目录。

- 3.0 是基线，发行物核验记录在 `release/Orbit-3.0.0-verification.json`。本次只做设计、实验、资料与交接。注册表仍是十只，未建衔曦成品、未集成 3.1 或重发 3.0。`.work/orbit-before-31-handoff.zip` 只保护这次编辑涉及的旧文档和试片，不是全项目快照。
- 用户最后两次补充已纳入 HELIO：专属配色与先爪后身的桌面登场是硬要求。看 `previews/studies/Helio-palette.png`，源在 `studies/helio/palette.py`。这是色彩意向。先锁真窗第一帧与遮挡，再雕鳞片。检查 `companion/src/stage.js` 的 `load` 和 `draw`、窗口显示顺序及海报回退。
- 看 `previews/studies/Pip-study.jpg` 与 `Pip-study.mp4`（同目录），再对照 `previews/Orbit-live.mp4`。实验源在 `studies/pip/`；`study.html` 复用 Stage，`snap.cjs` 取帧，`board.py` 合成。是固定时间离屏试样，尚未接事件。勿整段覆盖产品：笑眼不仅需缩放还需从面罩后移出；脚影要跟随关节并做离地衰减。原始定时眨眼在 `Stage.draw`，情绪来源见 `docs/behavior.md`。
- 先按 BRIEF 做备份、接口分工和样板。可按需用 ui-animation 推敲节奏、computer-use 检查实窗、playwright 验离线手册；Blender 可用本地后台进程。交付时回写 STATUS；本便笺仅记录接手一刻。
