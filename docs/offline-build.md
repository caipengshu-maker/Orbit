# Orbit 3.1 · Windows x64 离线开发依赖

仅供重建桌面程序使用。日常使用只需安装器或便携包。准备 Windows x64、Node.js 22.22.0、npm 11.11.0 和 Python 3.11+。正式安装器另需 .NET Framework 4.8 的 x64 编译器。Blender、FFmpeg、Pillow 和 dsh 联调环境不在此包内，重建现成模型的客户端不需要它们。

把同版本源码和 `build-kit-win-x64` 两个 ZIP 及各自 `.sha256` 放在同一空目录。用 PowerShell 从该目录执行以下命令，使用一个新终端，结束后关闭。需要普通 Windows 交互桌面与 WebGL 2。请使用默认的 Electron 下载地址设置；自定义镜像、强制刷新或远端校验设置会改变缓存位置或触发联网。

```powershell
$ErrorActionPreference = 'Stop'
foreach ($name in 'Orbit-3.1.0-source','Orbit-3.1.0-build-kit-win-x64') {
    $digest = ((Get-Content -LiteralPath "$name.zip.sha256" -Raw).Trim() -split '\s+')[0]
    if ((Get-FileHash -LiteralPath "$name.zip" -Algorithm SHA256).Hash -ne $digest) { throw "$name 摘要不符" }
    Expand-Archive -LiteralPath "$name.zip" -DestinationPath .
}
$kit = (Resolve-Path '.\Orbit-3.1.0-build-kit-win-x64').Path
$env:npm_config_cache = Join-Path $kit 'npm'
$env:npm_config_offline = 'true'
$env:npm_config_audit = 'false'
$env:electron_config_cache = Join-Path $kit 'electron'
Set-Location -LiteralPath '.\Orbit-3.1.0-source'
npm ci --offline
if ($LASTEXITCODE) { throw '根目录依赖安装失败' }
npm --prefix companion ci --offline
if ($LASTEXITCODE) { throw '桌面依赖安装失败' }
npm run release
if ($LASTEXITCODE) { throw '构建或实窗检查失败' }
node scripts/build-setup.mjs release/Orbit-3.1.0-win-x64.zip --test
if ($LASTEXITCODE) { throw '安装器构建或检查失败' }
```

结果位于源码目录下 `release`。对照两版 `Orbit\SHA256SUMS.txt` 可逐项比对程序，ZIP 的文件时间和重新编译的安装器元数据会影响整包摘要。使用 Windows 建议将项目放在较短的目录下，例如 `D:\Build`。

源码已含 11 只伙伴的 GLB、清单、透明缩略图与 Blender 工程。重建客户端直接使用现成资源；`npm run release` 会验收角色和桌面交互，无需先运行 Blender。检查 `release\Orbit\versions.json`、控制台的 11 只伙伴以及衔曦的 6 套配色，再以减弱动态开关分别试一次桌面入场和审批模拟。若要重渲图板、重录视频或接入真实宿主，请另按源码中的 `companion\README.md` 准备相应工具及隔离宿主。

依赖包包含两份锁文件中适用 Windows x64 的 32 个 npm 项和一个 Electron 运行时。每份归档按锁文件 SHA-512 检查，运行时按锁定的 Electron 包内 `checksums.json` 验证 SHA-256。原始包内保留第三方许可；清单是依赖包根目录的 `inventory.json`。不复制 npm 配置、历史日志、凭据、缓存索引或用户数据。需要重新制作时，在已有对应开发缓存的机器上从源码根目录执行 `python scripts/build-kit.py`。

