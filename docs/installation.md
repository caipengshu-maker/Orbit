# Orbit 3.1 · Windows 离线安装

使用 Windows x64 的交互桌面和当前登录用户。安装版需要 .NET Framework 4.8 和 Windows 快捷方式组件 `WScript.Shell`，不需要管理员权限、外网、Python 或开发工具。受管电脑如禁用这些组件，可选用完整便携 ZIP。请保留上一版安装包及其摘要。

## 第一次安装

1. 从可信分发渠道取得 `Orbit-3.1.0-setup-x64.exe` 和同名 `.sha256`，比对渠道提供的 SHA-256。摘要只验证文件一致性，不能替代企业签名。不要绕过公司应用控制。
2. 双击安装程序，选择“安装”，完成后选择“打开 Orbit”。也可以从开始菜单打开“Orbit 桌面伙伴”。程序安装到 `%LOCALAPPDATA%\Programs\Orbit`。
3. 先用本地预览切换伙伴、试演动作。选衔曦，点「放到桌面」，确认透明小窗内能看见龙爪、眼睛、龙首依次穿出。若已开「减弱动态效果」，应直接出现完整角色。**从开始菜单打开的窗口是本地预览**。接入 dsh 后，请让宿主启动桌宠。

在安装包所在目录打开 PowerShell，检查交付文件：

```powershell
$setup = (Resolve-Path '.\Orbit-3.1.0-setup-x64.exe').Path
$expected = ((Get-Content -LiteralPath "$setup.sha256" -Raw).Trim() -split '\s+')[0]
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $setup).Hash -ne $expected) {
    throw '安装包摘要不符，请重新获取。'
}
```

使用便携包时，核验 `Orbit-3.1.0-win-x64.zip` 后将整个 `Orbit` 文件夹解压到独立目录，例如 `D:\Tools\Orbit-3.1.0\Orbit`，双击 `Orbit.exe`。保留所有子目录；不要把便携文件复制进安装版目录。

## 连接内网 dsh

先关闭预览和目标 profile 的宿主。在公司已有 dsh、Node、pnpm 和离线缓存的同一用户桌面，用 PowerShell 执行。便携版请把第一行改成实际程序目录。`web` 可改为实际 profile。

```powershell
$orbitDir = Join-Path $env:LOCALAPPDATA 'Programs\Orbit'
Set-Location -LiteralPath $orbitDir
.\plugin\install.ps1 -Profile web -WhatIf
.\plugin\install.ps1 -Profile web
dsh --profile web --dump-config | Select-String 'name: dsh-orbit-companion'
```

重启宿主，用一次普通任务验证状态变化。安装器不会自动修改 dsh 配置。权限默认只提醒；允许一次需管理员明确配置，并由宿主确认。远程网页需要本地客户端转接。详见程序目录 `plugin\README.md` 或[插件部署手册](../plugin/README.md)。

## 更新、回退和卸载

- **更新安装版**：退出使用 Orbit 的全部 dsh 宿主，再从托盘退出预览。备份 `%APPDATA%\Orbit`，运行新版安装程序，选择“更新”。新版先在同级临时目录验包，再替换程序，已有插件路径不变。重启宿主验证；如需更换插件链接，重新运行上述接入命令。准备好容纳新旧两套文件的空间。
- **安装失败**：查看 `%LOCALAPPDATA%\Orbit-Setup.log`。新增文件、用户修改过的程序文件和文件系统链接会阻止替换，先另存后移出；缺少普通程序文件可用同版本安装包恢复。若校验清单或维护标记已损坏，先退出宿主并将原文件夹整体另存，确认备份完好后重装。安装器不会自动合并手改文件。若旧文件因占用保留，日志会列出路径。
- **回退**：关闭宿主和预览，备份当前数据。旧版若同样使用此安装器，可重新运行旧包；若仅有便携版，解压到新目录并在旧版目录重新链接插件。历史版本可能不认识新版数据，必要时在退出后恢复与该版本相符的备份。便携版升级也用不同目录，验证后再处理旧目录。
- **卸载**：先退出所有使用该安装的 dsh 宿主，按[部署手册](../plugin/README.md)去掉手动添加的插件配置。在程序目录逐个 profile 执行 `.\plugin\install.ps1 -Profile web -Uninstall`。退出预览和占用该目录的终端，再从 Windows“已安装的应用”卸载 Orbit，或运行 `Uninstall.exe`。便携版解除链接后可直接移除其单独目录。

升级和卸载会保留 `%APPDATA%\Orbit` 中的偏好、陪伴记忆和自定义角色，也会保留安装日志及 dsh 侧的配置备份。直接运行 `Uninstall.exe` 时，Windows 会锁住运行中的文件，安装器将它移到临时目录 `Orbit-Remove-*.tmp`，可随系统临时文件一起清理。用下方外部安装包卸载无需保留此临时副本。

## 静默部署

在**目标用户自己的会话**中执行。静默安装不会自动打开桌宠。以下两条按需分别执行，`$setup` 使用前文已核验的完整路径。退出码 `0` 成功，`1` 操作失败，`2` 参数错误或用户取消。

```powershell
# 安装或更新
$job = Start-Process -FilePath $setup -ArgumentList '--silent' -Wait -PassThru
if ($job.ExitCode -ne 0) { throw "安装失败：$($job.ExitCode)" }
```

```powershell
# 卸载（先解除所有 dsh 插件链接）
$job = Start-Process -FilePath $setup -ArgumentList '--uninstall','--silent' -Wait -PassThru
if ($job.ExitCode -ne 0) { throw "卸载失败：$($job.ExitCode)" }
```

## 从源码构建和验收

在 Windows x64 源码根目录先按开发说明生成正式便携包。使用系统 .NET Framework 4.x 的 x64 `csc.exe`、Node 和 Python 3.11+，执行：

```powershell
node scripts/build-setup.mjs .\release\Orbit-3.1.0-win-x64.zip --test
```

输出同目录 `Orbit-3.1.0-setup-x64.exe` 及 `.sha256`。`--test` 会先在 `.work` 独立目录实测安装、逐文件检验、真实快捷方式目标、文件保护、故障回滚、重装修复、数据保留和两种卸载路径。测试把开始菜单重定向到夹具，使用 JSON 代替真实 HKCU 卸载记录，不启动用户桌宠。安装系统的实际卸载列表、公司安全策略、企业签名、公司 dsh 分支及目标机器仍需现场验收。

