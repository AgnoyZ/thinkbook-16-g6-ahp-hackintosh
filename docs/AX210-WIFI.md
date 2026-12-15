# Intel AX210 Wi-Fi：Tahoe 实验配置

> **当前状态（2026-12-14，Item #59）**：主配置已改用 `ForbiddenItlwm 0.7.0` + `BTLEAdvFixup 0.9.13` 提供 Wi-Fi/AWDL/AirDrop，`AirportItlwm-Tahoe` 已禁用。下文记录的是此前的 AX210 Wi-Fi 实验过程，作为历史参考仍保留。

## 2026-12-02：主 EFI 已启用并实机验证

2026-12-02 同步的本机现网 EFI 已在主配置 `EFI/OC/config.plist` 中启用 `AirportItlwm-Tahoe.kext` 2.4.0（`com.zxystd.AirportItlwm`，`Arch=x86_64`，`MinKernel=25.0.0`、`MaxKernel=25.99.99`，`ExecutablePath=Contents/MacOS/AirportItlwm`）。本机 macOS Tahoe 26.7.2（`25G332` / Darwin 25.6.0）实机运行中，原生 AirPort Wi-Fi 已工作，接口为 `en1`；蓝牙同时在主配置中启用。

`variants/ax210-tahoe/config.plist` 保留为 2026-11-04 的单 Wi-Fi 历史对照配置（当时主配置仍禁用该驱动），不再代表当前主配置。其固定哈希、依赖、限制和安装步骤仍然有效；`docs` 与校验器继续检查该变体的自洽性。

## 2026-11-04：历史实验记录

> 以下“本次改动与适用范围”至“实机验收与当前验证边界”为 2026-11-04 的原始记录，保留当时的实验边界；主配置状态已由上面的 2026-12-02 记录取代。

## 本次改动与适用范围

核查日期：2026-11-04（MIRA-31）。当时主 EFI 是尚未实机确认的 Tahoe 26 测试构建；此前确认能进入的 Sonoma Recovery 不是同一个系统目标。

主 EFI 原已包含禁用的 `AirportItlwm-Tahoe.kext`。从用户指定的 laobamac 发布页下载并核验后，确认其 Info.plist 和可执行文件均与 Tahoe RELEASE 包逐字节一致，因此无需重复添加或替换驱动。新增 `variants/ax210-tahoe/config.plist`，仅启用这个现有条目；当时主配置、历史配置及其他驱动均保留。

该实验配置面向 **macOS Tahoe 26.x / Darwin 25.x / x86_64 / Intel AX210**。上游匹配表包含 AX210 的 PCI ID `8086:2725`；源码还包含对应 AX210 硬件配置。但这不证明本机装入的网卡型号、子系统 ID 或实际联网已经验证，首次测试仍需确认硬件。不要据此声称支持 6 GHz 或整套 Wi-Fi 6E 功能。

## 已核实的发布来源

| 项目 | 固定值 |
| --- | --- |
| 发布仓库 | `laobamac/itlwm`（OpenIntelWireless itlwm 的分支） |
| Tag / 状态 | `v2.4.0-alpha` / prerelease，非稳定正式版 |
| 源码提交 | `7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e` |
| 发布页时间 | 2026-10-11；该 alpha 发布可能更新资产，不能只依赖日期或 tag |
| 选择的资产 | `AirportItlwm-Tahoe-v2.4.0-RELEASE-alpha-7204c69.zip` |
| GitHub asset ID | `697926746` |
| 下载包大小 | `15099363` 字节 |
| 下载包 SHA-256 | `a5d098e6752592435c021aa6e8d08c64ee6aab9f2786660a6c72d7af1218fcf9` |
| Bundle ID / 版本 | `com.zxystd.AirportItlwm` / `2.4.0`（预发布属性见 tag，plist 版本不带 alpha） |
| Info.plist SHA-256 | `7c40b4f5357b2285ddba9d2f650d639aed13fbb2b046fb3746be98ebaf258770` |
| 可执行文件 SHA-256 | `34e757cd087673e341f070a7af801db947d8607269b2862f5933bbf81836b06c` |

下载包内名称为 `AirportItlwm.kext`；仓库将其命名为 `AirportItlwm-Tahoe.kext` 以区分旧版，内部可执行文件仍为 `Contents/MacOS/AirportItlwm`。未修改 bundle 内容。离线校验会检查这两个文件的固定哈希。

一手来源：

- 发布页：<https://github.com/laobamac/itlwm/releases/tag/v2.4.0-alpha>
- 固定资产：<https://github.com/laobamac/itlwm/releases/download/v2.4.0-alpha/AirportItlwm-Tahoe-v2.4.0-RELEASE-alpha-7204c69.zip>
- 对应 README（系统与功能范围）：<https://github.com/laobamac/itlwm/blob/7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e/README.md>
- 对应匹配表与依赖：<https://github.com/laobamac/itlwm/blob/7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e/AirportItlwm/WCL/Info.plist>
- AX210 硬件配置：<https://github.com/laobamac/itlwm/blob/7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e/itlwm/hal_iwx/ItlIwx.cpp>
- 源码及许可：<https://github.com/laobamac/itlwm/tree/7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e>；根目录 LICENSE 为 GPL-2.0，组件内其他声明亦需保留。

## OpenCore 配置、依赖与冲突

实验配置中的唯一新增启用项沿用现有顺序，在 `RealtekRTL8111.kext` 之后、三个禁用的 Tahoe 蓝牙条目之前：

| 字段 | 值 |
| --- | --- |
| `BundlePath` | `AirportItlwm-Tahoe.kext` |
| `ExecutablePath` | `Contents/MacOS/AirportItlwm` |
| `PlistPath` | `Contents/Info.plist` |
| `Arch` | `x86_64` |
| `Enabled` | `true`（仅实验配置） |
| `MinKernel` / `MaxKernel` | `25.0.0` / `25.99.99` |

该 bundle 声明依赖系统原生 `corecapture`、`IO80211Family`、`IOSkywalkFamily`、`IONetworkingFamily`、`IOPCIFamily` 和 KPI。未声明对 Lilu 或蓝牙驱动的依赖；当前 Lilu 等条目的原有顺序不变。这是原生 Wi-Fi 界面的 AirportItlwm 路线，**不需要 HeliPort**，也不同时安装/启用独立 `itlwm.kext`。

本次不引入 OCLP 根补丁、旧版 IO80211/IOSkywalk 替换、系统 kext 阻止或额外安全设置调整；所选分支直接针对 Tahoe ABI 构建。当时主配置已有的 AMFIPass、SIP、AMFI、SecureBootModel 设置原样继承，不把它们解释为本驱动普遍要求，也不据此保证所有系统依赖会成功加载。若实机日志显示原生依赖缺失，先记录当前系统 build 和依赖错误，另行核查，不盲目套用其他 AirportItlwm 版本的补丁教程。

旧 `AirportItlwm.kext`（2.3.0）虽在磁盘中，但不在实验配置的启用列表；不得与 Tahoe 版本同时加载。不要启用另一份相同 Bundle ID 的驱动，或同时加载 `itlwm.kext`。蓝牙的 `IntelBluetoothFirmware[-Tahoe]`、`IntelBTPatcher[-Tahoe]`、`BlueToolFixup[-Tahoe]` 维持原状态，Wi-Fi 成功不等于蓝牙成功。

## 上游功能限制

- 支持原生扫描、连接、网络切换与私有 Wi-Fi 地址；仍需在本机验证。
- Wi-Fi 6 / HE 默认关闭。`itlwm_he=1` 是可选实验参数，本次不添加；应在基本连接稳定后单独测试。
- 先用 WPA2-Personal 或 PMF 可选的 WPA2/WPA3 混合网络；不支持 WPA3-only、强制 PMF、AWDL/AirDrop、MLO。
- Sequoia 15.2+ 有独立发布资产，不能把 Sequoia 包改名用于 Tahoe；Sonoma Recovery（Darwin 23）亦不适用本包。此次未添加跨系统驱动。

## 安装与回退

1. 保留实际可启动的完整个人 EFI，并准备可回退的外置启动介质；不修改内置 Windows EFI，不抹盘、不 Reset NVRAM。
2. 在本地确认硬件确为 Intel AX210。进入目标 macOS 后运行 `sw_vers`、`uname -r`，核对 Tahoe 26.x / Darwin 25.x；若仍是 Sonoma Recovery，停止本项测试。
3. 将仓库的完整 `EFI/` 复制到备用外置启动介质，再以 `variants/ax210-tahoe/config.plist` 替换该副本的 `EFI/OC/config.plist`。该文件引用主 EFI 的 Kexts/ACPI/Drivers，本目录不能单独引导。
4. 在这个个人副本中恢复自己的 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`；不要提交这些值。保留原个人配置的其他必要本机设置，避免将脱敏配置直接覆盖工作版本。
5. 在仓库运行 `python tools/validate_repository.py`、`git diff --check`。部署副本还须运行与实际 OpenCore 构建匹配的 `ocvalidate`；修改个人字段后再次检查。
6. 首次仅验证 Wi-Fi，不同时启用蓝牙、HE 或显卡实验驱动；保持端口、启动盘和其他变量一致。失败时恢复测试前的完整个人 EFI，不以关闭更多安全机制代替排查。

## 实机验收与当前验证边界

进入完整 Tahoe 系统后，在终端执行：

```sh
sw_vers
uname -r
kmutil showloaded | grep -i -E 'AirportItlwm|itlwm'
networksetup -listallhardwareports
```

应仅加载一个 `com.zxystd.AirportItlwm`。从 `networksetup` 输出确认 Wi-Fi 对应接口，不能预设一定为 `en0`。在系统 Wi-Fi 界面依次测试扫描、连接 WPA2 网络、获取 DHCP 地址、访问路由器、DNS 与 HTTPS、断线重连和网络切换；记录 2.4/5 GHz 连接情况。休眠唤醒、长时间传输、HE 和其他频段均须另测。Recovery 的工具与界面可能不齐全，不能将其表现等同完整系统验收。

本次完成发布资产、字节哈希、plist 解析、AX210 匹配项、配置差异、路径引用、内核范围、依赖声明和冲突的静态检查；8 项回归测试包含错误内核范围、蓝牙/安全设置漂移、同 ID 双驱动、AirportItlwm/itlwm 冲突与损坏二进制的拒绝检查。可复跑：

```sh
python tools/validate_repository.py
python -m unittest discover -s tools -p 'test_*.py' -v
git diff --check
```

OpenCore 虽带 `DBG-XXX-YYYY-MM-DD` 字符串，但不能仅凭这个字符串判断为自定义版本：本次下载[官方 OpenCore 1.0.8 DEBUG 包](https://github.com/acidanthera/OpenCorePkg/releases/tag/1.0.8)逐字节比对，确认仓库 `EFI/OC/OpenCore.efi` 与包内 `X64/EFI/OC/OpenCore.efi` 完全一致，SHA-256 为 `11ba0b763d765fb82187214d1fa2ee5a9330f851461c12e34d532b7b91097875`。使用同包的 `Utilities/ocvalidate/ocvalidate.exe` 校验主配置和 AX210 实验配置，均报告 `No issues found`，属于版本匹配的 ocvalidate 检查。工具与下载包未加入 EFI 或仓库。

> 2026-12-15（Item #84）更新：仓库已把上面这套 1.0.8 **DEBUG** 二进制替换为官方 **RELEASE** 构建（`OpenCore-1.0.8-RELEASE.zip`），`OpenCore.efi` 当前 SHA-256 为 `9ef21f9d…b14d4`。上述 DEBUG 比对与哈希只描述 2026-12-02 的历史状态。`AirportItlwm-Tahoe.kext` 文件仍保留在 `EFI/OC/Kexts/` 供 `variants/ax210-tahoe` 历史配置使用，但已从主配置移除。

上述均为离线验证；未执行本机启动、实际网卡识别、联网或睡眠测试。

分享结果时隐去序列号、UUID、ROM、MAC、SSID、IP 及凭据；不要把原始诊断或个人 EFI 上传仓库。
