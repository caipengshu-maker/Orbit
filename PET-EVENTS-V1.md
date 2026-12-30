# Orbit × dsh · 桌宠事件协议 v1

使用原版 dsh 插件时，按 [plugin/README.md](plugin/README.md) 安装和设置即可。公司内网若修改了 dsh 的事件名、审批流程或启动方式，可按本文适配 `plugin/index.mjs`，保留桌面端与角色包。审批结果由宿主决定。

## 建立连接

1. 每个 dsh 宿主以子进程启动 `Orbit.exe --host-stdio`，使用继承的标准输入和输出，不需要端口、HTTP 服务或心跳。
2. 等待桌面端在标准输出写入 `{"type":"ready"}`。宿主通过子进程的标准输入发送事件，通过标准输出读取用户指令。双方使用 UTF-8，每个 JSON 对象独占一行，以换行符结束。每行控制在 16,384 个 UTF-16 码元以内，勿把日志混入标准输出。
3. 首次就绪或重启后，宿主发送每个活动会话最后的工作状态，若无活动会话则发 `session.started`。不要重放审批、选项、旧点击或对话记录。
4. 关闭输入管道时桌面端退出。内置适配器在子进程异常退出或启动超过 20 秒时会有限重试；用户正常退出后不会强制拉起。断连会撤销未完成的桌面请求。

## 消息载体

```json
{
  "schema_version": "pet.events.v1",
  "event_id": "evt-1",
  "sequence": 1,
  "emitted_at": "2026-12-25T00:00:00.000Z",
  "session": { "session_id": "s1" },
  "type": "run.started",
  "payload": {}
}
```

示例时间仅用于说明。实际发送时生成当前 UTC 时间及新的有效期。标识符须非空，不能带首尾空白或控制字符。`event_id` 在整个事件流中唯一，最长 128；`session.session_id` 最长 256。`sequence` 是非负安全整数，在同一会话内严格递增，可跳号。内置适配器用随机 UUID 和全局递增序号。`emitted_at` 仅作时间标注，不参与排序。

未知类型、重复事件、过期请求及不匹配的回执被忽略。桌面端保留最近 2,048 条事件 ID、已关闭请求和会话序号的历史记录，仅在本进程有效。适配器始终应自行校验请求及有效期。不要转发原始会话对象、工具参数、执行结果、审批理由或环境变量。

## 从 dsh 事件到动画

| dsh 信号或条件 | 发送的 `type` | 桌面状态 |
| --- | --- | --- |
| 就绪且无活动会话 | `session.started` | `idle` 待机 |
| `turn/start` | `run.started` | `working` 工作中，重置计时 |
| `step/start` | `agent.thinking` | `thinking` 思考中 |
| `tool/call` | `tool.started` | `tool_running` 调用工具 |
| `tool/result` | `tool.finished` | `working` 工作中 |
| `approval/asked` 与 `approval/request` 匹配 | `approval.requested` | `requesting_approval`，进场后维持等待动作 |
| `approval/decided` | `approval.resolved` | 允许则 `approved`，拒绝或撤销则 `idle` |
| `user-questions/request` | `input.requested` | `waiting_for_input` 等待选择 |
| 问题流程结束 | `input.resolved` | `working` |
| `turn/end` 且 `reason.kind` 为 `completed` | `run.succeeded` | `success`，1.8 秒后待机 |
| 其他 `turn/end` 或运行中 `session/disposed` | `run.failed` | `failed`，1.9 秒后待机 |

扩展适配器还可发送 `tool.progress`（保持调用工具）、`session.sleep`（休眠）及 `connection.changed`（`payload.online` 为布尔值，离线时清空会话和卡片）。连接事件使用固定会话 ID 和递增序号；重连后重新发送当前状态。内置管道断开时子进程直接退出。

多会话共用一个伙伴。在线时优先显示可回答的卡片，按到达顺序排队，已提交和仅宿主可处理的卡片排在其后。没有卡片时依次显示单次动作、工作状态、休眠、待机；同级优先最近更新的会话。批准动作保留 1.2 秒，期间记录最新工作状态，播完后切换。结束或新开回合会撤下该会话的全部旧卡片。

## 审批往返示例

下面三行分别是请求、用户点击产生的指令、宿主的最终回执。宿主须为每次请求生成新的 `request_id`，并用 `session_id` 和 `request_id` 定位原请求。收到指令时校验请求仍在等待、未过期、类型匹配、选项存在，且宿主策略依然允许。禁止用 `command_id` 或点击本身代替宿主授权。

```jsonl
{"schema_version":"pet.events.v1","event_id":"evt-2","sequence":2,"session":{"session_id":"s1"},"type":"approval.requested","payload":{"approval":{"request_id":"r1","risk":"low","summary":"读取本项目的构建结果","expires_at":"2026-12-25T00:02:00Z","options":[{"id":"reject","label":"拒绝"},{"id":"approve","label":"仅允许一次"}]}}}
{"schema_version":"pet.commands.v1","command_id":"cmd-1","session":{"session_id":"s1"},"command":"approval.respond","request_id":"r1","decision":"approve","sent_at":"2026-12-25T00:00:05Z"}
{"schema_version":"pet.events.v1","event_id":"evt-3","sequence":3,"session":{"session_id":"s1"},"type":"approval.resolved","payload":{"request_id":"r1","decision":"approve"}}
```

- 只有管理员为具体工具设置 `low` 或 `medium` 风险、提供完整可信的简短摘要（最多 56 个 UTF-16 码元）且审计记录能唯一匹配时，内置适配器才接管审批。桌面按钮固定为 `reject` 和 `approve`；同意仅对应 dsh 的 `allowed-once`。
- 不能交给桌面的请求可发送 `{ "request_id": "r2", "expires_at": "…", "options": [], "requires_host_confirmation": true }` 作为 `payload.approval` 或 `payload.choice`。桌面只提示回到 dsh，宿主继续原流程。不要将复杂权限压缩为有歧义的简短说明。
- 用户点击后按钮立即锁定，仅发一次指令。宿主最终回执 `decision` 可以是 `approve`、`reject` 或 `cancel`，即使与点击不同也以回执为准。桌面只在有效请求收到 `approve` 回执后才显示已批准。

## 选择题往返示例

```jsonl
{"schema_version":"pet.events.v1","event_id":"evt-4","sequence":4,"session":{"session_id":"s1"},"type":"input.requested","payload":{"choice":{"request_id":"r3","summary":"需要哪一种报告？","expires_at":"2026-12-25T00:03:00Z","options":[{"id":"o1","label":"简报"},{"id":"o2","label":"完整报告"}]}}}
{"schema_version":"pet.commands.v1","command_id":"cmd-2","session":{"session_id":"s1"},"command":"choice.respond","request_id":"r3","option_id":"o2","sent_at":"2026-12-25T00:01:10Z"}
{"schema_version":"pet.events.v1","event_id":"evt-5","sequence":5,"session":{"session_id":"s1"},"type":"input.resolved","payload":{"request_id":"r3","option_id":"o2"}}
```

内置适配器只接受一题单选、2–3 个不同选项、无额外说明或原生计时的简短问题。标题与问题组合最多 64 个 UTF-16 码元，选项标签最多 16。宿主根据 `option_id` 查回原标签，不接受桌面提供的自由文本。交回 dsh 处理或撤销时，回执的 `option_id` 为 `null`。设 `choices: false` 可让所有问题留在 dsh。

内置卡片默认 120 秒有效，`timeoutSeconds` 限制在 15–300 秒。到期立即关闭桌面请求，迟到点击与回执失效。桌面已接管的审批到期或断线时返回 `unavailable`，不会授予权限；未答的普通问题交回 dsh。仅提示的卡片消失不影响 dsh 原有的审批时限。

## 从源码验证

在源码根目录使用 Node.js 22 运行，不会调用真实工具或向 dsh 申请权限：

```powershell
node src/demo.mjs
node src/bridge-demo.mjs
node --test test/state.test.mjs plugin/test/adapter.test.mjs
```

第一条演示审批、执行、完成和状态切换；第二条使用内置 `Prompts` 与桌面状态机在进程内完成选择和回执。第三条覆盖并发、超时、重复、断线和宿主策略等边界。使用真实 dsh 服务做集成验证的方法见 [插件说明](plugin/README.md)。
