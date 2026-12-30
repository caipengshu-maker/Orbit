# Orbit · 企业部署前的目标清单

**下文是公司生产部署的目标和后续验收场景，不代表 3.1 已实现或通过。** 本次实测结果见 [STATUS.md](STATUS.md)，运行行为以[插件说明](plugin/README.md)与[事件协议](PET-EVENTS-V1.md)为准。

- 3.1 提供用户级离线安装器和便携包，附逐文件及整包 SHA-256，未做企业签名。安装器已在隔离目录验证重装、文件保护、卸载失败回滚、偏好保留，真实 HKCU 和公司软件分发待验。dsh 另行链接并备份配置，程序和宿主配置不能联合原子回滚。步骤见[安装说明](docs/installation.md)。
- 本地 dsh 通过继承的标准管道通信，不监听端口。超时、撤回、断线不自动授权；最终处理和审计属于 dsh。每个宿主独立启动窗口；同一宿主的多会话在该窗口排队。主动退出不会自动重启。公司分支、企业身份与审计导出需另验。
- 本版静音，支持专注模式、减弱动态效果及可关闭的本地记忆。暂不提供诊断导出、安静时段、全局快捷键或独立低功耗开关。单机 100% / 150% 实窗与约五分钟性能采样另见 [STATUS.md](STATUS.md)。模拟时钟不能用于判定长稳；多屏热插拔、休眠锁屏、125% / 200%、系统高对比度、崩溃恢复、目标机性能与人工审核仍需验收。

## 后续验收目标（规划）

This document defines the release bar for the dsh desktop companion and its dsh bundle. A build is not release-ready until every blocking gate passes on a clean Windows machine and on an installed internal-network machine.

## Product quality bar

- The pet should feel responsive within 100 ms of a local event.
- Ordinary work must remain quiet and low-distraction.
- Approval and failure states must be unmistakable without relying on color alone.
- The companion must survive dsh restarts, network interruptions, monitor changes, DPI changes, sleep/wake, and duplicate launch attempts.
- The user must always be able to hide the pet, mute sound, disable desktop popups, and return to the main dsh window.
- No secret, credential, raw prompt, or unredacted tool argument may appear in the pet, notification, log, crash report, or screenshot artifact.

## Installation, upgrade, rollback, and removal

### Install

- Provide one signed Windows installer or a signed internal package with a checksum manifest.
- Install the dsh bundle and the companion as one product with a single product version.
- Detect the dsh profile and show a clear dry-run result before writing changes.
- Back up the existing dsh profile configuration before adding the bundle.
- Install all model, texture, animation, sound, and runtime assets locally.
- Complete installation without external network access.
- Start the companion once and verify the local handshake with dsh.
- Provide a clear success screen with the profile name, bundle version, companion version, and rollback path.

### Upgrade

- Keep user settings, selected character, color preset, quiet hours, sound state, and window position.
- Run a migration step for every changed configuration schema.
- Never overwrite user-added character packs.
- Keep one known-good previous version for rollback.
- Reconnect an existing running companion after upgrade without leaving two visible pets.

### Rollback and uninstall

- Rollback restores the previous bundle and profile configuration atomically.
- Uninstall stops background processes, removes IPC endpoints, removes the dsh bundle, and leaves user-created logs or exported assets only when the user selects “keep data”.
- Reinstalling after uninstall must produce the same clean state as a first install.

## Runtime resilience

- Start-up must be idempotent: repeated launches result in one companion process and one visible window.
- If dsh is unavailable, show `offline` and retry with bounded exponential backoff.
- If the companion crashes, the supervisor or tray entry should restart it once, then surface a recovery message.
- If the renderer crashes, preserve the dsh event/approval bridge and reopen the renderer without duplicating approval requests.
- Pending approvals must fail closed on timeout, lost authorization, or lost dsh connection.
- Sleep/wake, monitor disconnect, DPI changes, and display scaling must preserve the window location or move it to a visible work area.
- A hung animation or renderer must not block dsh or the approval gate.

## Performance budgets

Measure on the minimum supported corporate laptop, not only the development workstation.

- Companion idle CPU: target under 1.5%.
- Companion active animation CPU: target under 5%.
- GPU memory for the default character pack: target under 256 MB.
- RAM for the companion after five minutes: target under 250 MB.
- Local event-to-state response: p95 under 100 ms.
- Approval card visible after `approval.requested`: p95 under 250 ms.
- Renderer recovery after a crash: under 3 seconds.
- No sustained particle or camera effect in ordinary `working` state.
- Provide low-power mode with reduced particles, shadows, post-processing, and animation rate.

## Approval and privacy gates

- dsh remains the authoritative permission gate.
- The companion must authenticate to the adapter using a local handshake, nonce, and short-lived token or named-pipe identity.
- Bind local network transport to loopback only.
- Validate `request_id`, session, actor, expiry, and duplicate handling before sending a response.
- Send `approve`, `reject`, or `cancel`; timeout and disconnection resolve to `reject`.
- For high-risk operations, support `requires_host_confirmation` and route the second confirmation to the main dsh surface.
- Redact sensitive payloads before they cross into the companion.
- Never log secrets or raw tool arguments.
- Keep an audit record containing request ID, actor, timestamp, decision, result, and failure reason.
- Make audit export explicit and access-controlled.

## Accessibility and control

- Every state must have a shape, motion, icon, and text cue; color alone is insufficient.
- Approval and choice cards must be keyboard navigable with visible focus.
- Provide keyboard shortcuts to show/hide, mute, open dsh, and dismiss non-blocking prompts.
- Respect system reduced-motion and high-contrast settings.
- Ensure text scales with Windows display scaling and remains readable at 100%, 125%, 150%, and 200%.
- Provide a quiet mode and a “never interrupt with sound” mode.
- Do not use rapid flashes that can create discomfort.
- The companion must remain usable without a mouse.

## Observability and supportability

- Use structured logs with rotation and configurable retention.
- Include `session_id`, `run_id`, `event_id`, `request_id`, companion version, dsh version, character ID, and renderer status.
- Provide a redacted diagnostics bundle that excludes secrets and raw prompts.
- Expose a local health view with adapter, transport, renderer, asset, and approval-gate status.
- Track event lag, reconnect count, unknown event count, approval round-trip time, queue depth, crash count, and renderer recovery count.
- Provide an exportable support report that includes configuration and checksums but not sensitive content.

## Character-pack quality

Every character pack must include:

- a manifest with character ID, display name, asset version, supported states, fallback character, and minimum companion version;
- one GLB or equivalent runtime model;
- named animation clips for every supported state;
- material and color presets;
- thumbnail and accessibility description;
- sound cue map;
- performance profile;
- license and internal-use metadata;
- a fallback pose and fallback material.

Missing clips must fall back to a supported generic clip or `idle`; they must never leave the renderer blank.

## QA matrix

### Functional scenarios

1. Clean install and first launch.
2. dsh starts before the companion.
3. Companion starts before dsh.
4. Normal short run.
5. Long-running tool with progress updates.
6. Waiting for user input.
7. Approval request and approve.
8. Approval request and reject.
9. Approval timeout.
10. Approval after dsh restart.
11. Failure and recovery.
12. Offline and reconnect.
13. Duplicate event delivery.
14. Out-of-order event delivery.
15. Unknown event type.
16. Two simultaneous runs.
17. Character switching during idle.
18. Character switching during work.
19. Color preset change.
20. Quiet mode and reduced-motion mode.

### Desktop scenarios

1. Single and multiple monitors.
2. 100–200% display scaling.
3. Full-screen application.
4. Window drag and resize.
5. Sleep/wake.
6. Lock/unlock.
7. DPI or monitor change while an approval card is open.
8. Taskbar and tray interaction.
9. Duplicate launch.
10. Renderer crash and automatic recovery.

### Security scenarios

1. Invalid local token.
2. Expired token.
3. Replayed approval command.
4. Approval for a different session.
5. Malformed or oversized event.
6. Unredacted sensitive payload.
7. Companion launched by a different user.
8. Tampered asset or checksum mismatch.

## Release gates

A release candidate may be promoted only when:

- the clean-install, upgrade, rollback, and uninstall checks pass;
- all blocking functional, desktop, security, and accessibility cases pass;
- performance budgets pass on the minimum supported corporate laptop;
- all initial character packs pass manifest, asset, fallback, and visual review;
- the installer, bundle, companion, and assets have matching version metadata;
- checksums and signatures validate;
- a redacted diagnostics bundle can be exported;
- the deployment guide includes install, upgrade, rollback, and recovery procedures;
- a human reviewer has approved the final character previews and approval interaction.


