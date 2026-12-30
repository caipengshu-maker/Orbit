# Orbit 3.1 · 接入内网 dsh

桌宠和 dsh 宿主需要运行在**同一台 Windows 电脑、同一位登录用户的交互桌面**。若内网只提供一个浏览器网页，`dsh` 实际在远程服务器运行，不能直接在这台电脑弹窗。此时由公司的本地客户端按下方协议启动 Orbit，权限校验和审计留在服务器端。

## 安装与验证

1. 先按[离线安装说明](../docs/installation.md)安装至 `%LOCALAPPDATA%\Programs\Orbit`，或将**完整便携包**解压到长期保留的目录，如 `D:\Tools\Orbit`。目录内有 `Orbit.exe`、桌面程序资源和 `plugin\install.ps1`。安装使用本地链接，安装后请保留该目录。源码目录里单独的 `plugin` 文件夹不包含桌面程序。
2. 在能运行公司 `dsh` 的 Windows PowerShell 中，进入发行包根目录。默认使用 `web`，使用终端版请改成 `tui`，自定义 profile 使用实际名称。若使用 `desktop`，先启动过一次官方桌面程序，再将它完全退出。安装前关闭对应 profile 的宿主。
3. 运行下面的命令。第一行只预览目标；第二行注册本地插件；第三行只筛选插件名称，完整配置可能含有公司内部信息。

```powershell
.\plugin\install.ps1 -Profile web -WhatIf
.\plugin\install.ps1 -Profile web
dsh --profile web --dump-config | Select-String 'name: dsh-orbit-companion'
```

重新启动原来的 dsh（例如 `dsh web`）。插件会自动启动桌宠。用一次普通任务观察工作、工具调用和完成状态；再让 Agent 发出一道没有详情、没有限时的二选一问题，确认选择结果回到原会话。**默认的权限审批只在桌面提醒，仍需回到 dsh 处理**。管理员可以按下一节开放指定工具的单次审批。

双击伙伴进入控制台，确认顶部显示「dsh 已连接」。手动启动 `Orbit.exe` 显示「本地预览」，不能据此判断插件接通。可在隔离环境选用衔曦，在破界登场中发出测试问题，确认登场立即让位、答复只回到发起会话；再开启「减弱动态效果」复查文字、按钮与倒计时。表情和登场都由客户端本地计算，无需向 `pet.events.v1` 添加动作或角色字段。

本插件只有 Node 内置依赖。离线安装要求公司已经部署可运行的 dsh、所需的 Node、pnpm 和 profile 其余依赖的本地缓存。安装脚本调用 `dsh plugin --profile <名称> add "link:<本地插件目录>" --offline`；若缺少 pnpm 或缓存，请先补齐公司发行环境。插件不需要桌宠专用的网络端口或账号。

## 修改审批与提问范围

设置写在 `DSH_HOME\profiles\<名称>\cordis.patch.yml`，未设置 `DSH_HOME` 时根目录为 `%USERPROFILE%\.dsh`。在原有 YAML 顶层列表中添加这一项；如果原来只有空列表 `[]`，直接用下方内容替换 `[]`。保留其他插件的条目。修改后重启宿主。

```yaml
- id: orbit-companion
  config:
    timeoutSeconds: 95
    choices: true
    permissions:
      read_status:
        risk: low
        summary: 查看当前构建状态
```

- `read_status` 只是示例，请换成内网工具注册名，按完整名称匹配。只配置**每次调用的权限范围都能由同一句话完整说明**的工具。若权限随文件、账号、参数、命令或目标环境变化，就留在 dsh 里核对。`summary` 来自管理员配置，最长 56 个 UTF-16 码元，`risk` 只接受 `low` 和 `medium`。插件不估算工具风险。
- 只有 dsh 自己发起审批且能匹配到唯一待处理审计记录时，才可能出现“拒绝 / 仅允许一次”。工具不在白名单、描述不合要求或风险不明确时，桌宠只提醒。缺少审计记录、记录有歧义、桌宠尚未连上时，直接交给原答复链。`never` 策略优先；没有永久允许。点击后须等宿主写入 `approval/decided` 才确认结果。
- `choices` 默认 `true`。只有一道普通、完整、无时限的单选题才会显示：标题和问题合计最多 64 个 UTF-16 码元，2–3 项互不相同的选项，每项最多 16 个码元。带详情、选项描述、多选、审批意图、计划审阅、敏感格式等情况回到主界面。屏幕可能被旁人看见时可设 `choices: false`，只显示通用提醒；如还希望权限也只提醒，请省略 `permissions`。
- `timeoutSeconds` 默认 120，限制在 15–300 秒。桌宠已经接手的审批超时或断线时，向 dsh 返回 `unavailable`，不授予权限；普通选择超时时交回原答复链。`requires_host_confirmation` 类提醒到期只收起桌面卡片，不改变原宿主的处理时限。

## 升级、回滚与卸载

先退出使用该版本的宿主和预览。安装版运行新版安装程序升级，保留原程序路径。便携版解压到**新目录**，在新目录重新运行安装命令。保留旧版目录或安装程序，回滚时恢复旧程序，再到对应目录重新链接插件。安装和卸载在修改已有 profile 前，将现有 `package.json`、`cordis*.yml`、`pnpm-lock.yaml`、`pnpm-workspace.yaml` 中的标准配置文件备份到 `DSH_HOME\orbit-backups\<名称>\<UTC 时间>`，终端会显示具体路径。备份可能包含内部配置，请留在受控目录。备份不包括桌宠资源、会话历史及 `node_modules`。

卸载时先去掉上面手动添加的 `orbit-companion` 配置项，退出使用该 profile 的宿主，在发行包目录运行：

```powershell
.\plugin\install.ps1 -Profile web -Uninstall
```

重启宿主验证，确认其他 profile 也不再使用这套资源后再移除发行包。若升级失败，优先在旧版目录重新链接；手工恢复配置前先比对备份与现状，避免覆盖安装后对其他插件所做的修改。

## 内网改版对接

`index.mjs` 的 `apply(ctx, config)` 是 Cordis 入口。公开版回归基线为 `@deepseek-ai/dsh 0.3.0-rc.4` 与 `0.3.0-rc.5`。公司分支先在独立 `DSH_HOME` 用虚构请求验证四个监听点、审批审计与 `never` 策略，再核对实际工具名称和权限范围。若换了事件名，优先修改 `attach()`：

| dsh 入口 | 作用 |
| --- | --- |
| `session/event` | 映射 `turn/start`、`step/start`、`tool/call`、`tool/result`、`turn/end`，关联 `approval/asked` 与 `approval/decided` |
| `session/disposed` | 丢弃该会话的待处理项与运行状态 |
| `approval/request` | 只答复明确允许的请求，其余调用 `next()` |
| `user-questions/request` | 把短单选题的选项 ID 换回原始选项标签，其余调用 `next()` |

`desktop.mjs` 以普通子进程启动 `Orbit.exe --host-stdio`。通信只用继承的标准输入输出管道，UTF-8 JSON 每行一条。桌宠输出 `{"type":"ready"}` 后，宿主才能发事件。断开标准输入时桌宠应退出。单条回包不超过 16,384 个 UTF-16 码元。20 秒内未就绪或非正常退出，依次等待 1、2、4、8、16 秒，最多重试五次；连续稳定 60 秒才重置次数。重连只重放活动状态。

宿主发出的事件示例（每次生成新的 `event_id`，`sequence` 单调递增，时间按实际发送时刻生成）：

```json
{"schema_version":"pet.events.v1","event_id":"evt-1","sequence":1,"emitted_at":"2026-12-25T00:00:00Z","session":{"session_id":"s1"},"type":"approval.requested","payload":{"approval":{"request_id":"r1","summary":"查看当前构建状态","risk":"low","expires_at":"2026-12-25T00:02:00Z","options":[{"id":"reject","label":"拒绝"},{"id":"approve","label":"仅允许一次"}]}}}
```

桌宠回复 `approval.respond` 的 `decision`，或 `choice.respond` 的 `option_id`。宿主按请求 ID、会话、请求类别、有效期和原选项校验，且只接受一次。审计确认后，宿主发 `approval.resolved`，`payload` 为 `{"request_id":"r1","decision":"approve"}`。普通选择对应 `input.requested`（`payload.choice`）与 `input.resolved`。不要将宿主完整会话、工具参数或原始报错传给桌宠。

## 开发验证

从源码根目录运行。第二条要求测试目录已装有发布版 `@deepseek-ai/dsh` 且可以解析其 Cordis 和 dsh 服务依赖，使用满足该版本要求的 Node 运行。

```powershell
node --test plugin/test/adapter.test.mjs
node plugin/test/host-smoke.mjs D:\Test\dsh-fixture
node plugin/test/host-smoke.mjs D:\Test\dsh-fixture --window
```

第一条验证管道、会话隔离、并发与撤销。第二条使用真实 dsh 服务和 Orbit 状态机，以代码模拟点击。第三条还要求已在 Windows 上安装 `companion` 开发依赖并构建 `companion/dist`。它用独立的临时 Electron 配置启动隐身窗口，在测试会话点击“仅允许一次”和“英文”，检查实际的双向通信、审批审计、`never` 策略与原问题答案。测试只使用虚构请求，不执行工具。发行包不需要 `plugin/test`。正式部署时仍需联调公司实际的服务和工具。
