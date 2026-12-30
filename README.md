# ThinkBook 16 G6+ AHP · OpenCore EFI

![OpenCore 1.0.8 RELEASE](https://img.shields.io/badge/OpenCore-1.0.8_RELEASE-blue)
![macOS Tahoe 26.7.2 (25G332)](https://img.shields.io/badge/macOS-Tahoe_26.7.2_%2825G332%29-blue)
![CPU Ryzen 7 8845H](https://img.shields.io/badge/CPU-Ryzen_7_8845H-red)
![GPU Radeon 780M (NullArc)](https://img.shields.io/badge/GPU-Radeon_780M_%28NullArc%29-red)
![Baseline Zero-Daemon (2026-12-30)](https://img.shields.io/badge/Baseline-Zero--Daemon_%282026--12--30%29-green)

[硬件配置](#硬件配置) · [工作与限制](#工作与限制) · [核心组件](#efi-核心组件) · [部署与回滚](#部署与回滚) · [目录索引](#目录索引)

> [!NOTE]
> `EFI/` 对应 2026-12-30 实机验证的 **NullArc Zero-Daemon** 基线。`PhxBringup`（`1960EE00`）、`PhxCPPC` 1.0.4（`4A5E4140`）、`SMCPhxSensor` 1.2.1、`NMTrust` 1.0.0 和 355 字节 `SSDT-DYTC-50W` 随 EFI 提供。实机 macOS 侧的 `PhxAccel` UUID 为 `06B4E45B`。NullArc LaunchDaemons 为 **0**，strict health check **8/8 PASS**，GPU/VCN/SMC/PMF 故障计数均为 0。详见 [实机记录](docs/STATUS.md)与 [PR #15](https://github.com/AgnoyZ/thinkbook-16-g6-ahp-hackintosh/pull/15)。

> [!WARNING]
> 仓库 EFI 已清空序列号、MLB、系统 UUID 和 ROM。部署时须用部署助手合并个人标识，并事先备份可启动 EFI。本实验配置使用 SIP `0x803` 和 `SecureBootModel=Disabled`，会降低系统完整性保护。详见[安全边界](#安全边界)。

## 硬件配置

| 项目 | 本机配置 |
| --- | --- |
| 机型 | Lenovo ThinkBook 16 G6+ AHP（`21LG`） |
| 处理器 | AMD Ryzen 7 8845H（Hawk Point，8 核 16 线程） |
| 核显 / 显存 | AMD Radeon 780M（`1002:1900`、rev `0x00cc`），High-UMA 4 GB（`phx_uma_vram=2`） |
| 内屏 | CSO1615，`2560 × 1600 @ 120 Hz` |
| 无线网卡 / 蓝牙 | Intel AX210 |
| 有线网卡 | Realtek RTL8111 |
| SD 读卡器 | Realtek RTS522A（`10ec:522a`） |
| 触控板 | ELAN06FA I2C Precision Touchpad |
| 音频 | 内建输出、麦克风和线路输入（`alcid=11`） |
| 存储 / 系统 | 内置 NVMe APFS，macOS Tahoe 26.7.2（`25G332`，Darwin 25.6.0） |
| SMBIOS | `MacBookPro16,1` |
| 引导 | OpenCore 1.0.8 RELEASE，OpenCanopy `Acidanthera\GoldenGate`，`Timeout=3`、`UIScale=1`、`Misc.Debug.Target=0` |

## 工作与限制

✅ 实机工作 · ⚠️ 部分支持或有前提 · ❌ 未验证或暂不支持（各行注明）

| 项目 | 状态 | 验证范围与限制 |
| --- | --- | --- |
| 内屏显示 | ✅ 实机工作 | CSO1615 原生 `2560 × 1600 @ 120 Hz`、`1280 × 800` HiDPI、亮度控制、零拷贝 framebuffer 与硬件光标。 |
| 10-bit SDR / HDR10 | ⚠️ 部分支持 | 10-bit SDR 默认关闭（`debug.phxfb_10bit=0`），可按需通过该 sysctl 置为 `1`；HDR10 暂不支持。 |
| Radeon 780M 图形 | ✅ 实机工作 | Metal 3、High-UMA 4 GB、GPU 电源管理、异步零拷贝（`debug.phxfb_zc_async=1`）、Native G1 与多进程同步。Zero-Daemon 下 `PhxBringup` 为 `1960EE00`，macOS 侧 `PhxAccel` 为 `06B4E45B`，strict health check 8/8 PASS。 |
| 硬件视频解码 / 编码（VCN） | ✅ 实机工作 | Item #48 实测 VCN 4.0.2 的 H.264、HEVC 1080p 硬件编码和解码均通过，故障计数为 0。Zero-Daemon 的 `PhxBringup`（`1960EE00`）提供双内嵌 VCN 固件和自主 VCN GPUVM 初始化。12 月 30 日健康检查的 VCN 故障计数为 0。其他编码格式、分辨率、应用与高延迟场景尚无完整验收记录。 |
| Wi-Fi / AirDrop / AWDL | ✅ 实机工作 | `ForbiddenItlwm` 0.7.0（实机记录为 0.7.0-beta.4）配合 `BTLEAdvFixup` 0.9.13 与 `-btleadv`。Wi-Fi 为 `en1`，`awdl0` 已运行，双向 AirDrop 可用，监听信道实测 ch149 @ 80 MHz。 |
| WPA3-only / 强制 PMF | ❌ 未验证 | 当前 ForbiddenItlwm 基线暂无这两种网络设置的实机验收记录。 |
| macOS 升级 | ⚠️ 有前提 | 升级前在个人 EFI 临时移除 `-btleadv`，确认新系统栈与 `BTLEAdvFixup` 兼容后再恢复。部署助手要求 `boot-args` 与目标逐字节一致。 |
| 蓝牙 | ✅ 实机工作 | `IntelBluetoothFirmware-Tahoe` 2.5.3、`BlueToolFixup-Tahoe` 2.7.2、`BTLEAdvFixup` 0.9.13，`ExtendBTFeatureFlags=true`。`IntelBTPatcher` 未加载；Item #59 验证 `bluetoothd` 四个补丁点均命中。 |
| 以太网 | ✅ 实机工作 | `RealtekRTL8111.kext` 3.0.4，接口 `en0`。 |
| 音频 | ✅ 实机工作 | `AppleALC` 1.9.9 与 `SimpleHDA` 1.0.1（layout 11）。内建输出、内建麦克风、内建线路输入可用。 |
| 键盘 / 触控板 | ✅ 实机工作 | `VoodooPS2Controller` 2.3.8 和 `VoodooI2C` 2.9.1，配合 `VoodooI2CHID`、`SSDT-TPDF` 与精确的 `_STA → XSTA` 补丁。 |
| USB | ✅ 实机工作 | `USBToolBox` 1.2.0、21LG 13 端口 `UTBMap` 1.2 与 `ItlXhciKick` 0.1.0（1 ms xHCI kick）。 |
| 电池 / EC / NVMe / 关机 | ✅ 实机工作 | `VirtualSMC` 和 `SMCBatteryManager` 均为 1.3.9，配合 `SSDT-EC-ThinkBook`；`NVMeFix` 1.1.4；S5 `_PTS(5)` 补丁。 |
| CPU 温度 / 功耗 / 风扇 | ✅ 实机工作 | `SMCPhxSensor` 1.2.1（`C2B91AF3`）只读，0 `wrmsr`。11 个 CPU/GPU 温度与功耗键在线，含 4 字节 `flt ` 类型的 `PCPG`、`PG0R`。双风扇 `FNum=2`，空闲 0 RPM 时读数稳定。 |
| 性能模式（开机 DYTC / CPPC） | ✅ 实机工作 | 保留 355 字节 `SSDT-DYTC-50W`。`PhxCPPC` 1.0.4（`4A5E4140`）开机自动应用 CPPC（`enable=1`、`epp=128`、`max=160`）和 `DYTC=DUPF`（`0x2B00`），保留救援参数。Item 267 在相同负载下验证了 DUPF 的 65 W STAPM 平台与 `SPL=0`。 |
| Fn+Q 三档切换 | ❌ 暂不支持 | 本机 `Fn+Q` 不产生 EC `_Q3E` 查询，因此主配置不含对应处理器和重命名补丁。 |
| SD 读卡器 | ✅ 实机工作 | Wave 3 验收通过。RTS522A 使用 `RealtekCardReader` 0.9.8 与 `RealtekCardReaderFriend` 1.0.5。 |
| 睡眠 / 休眠（S3/S0ix） | ❌ 未验证 | 完整系统睡眠、唤醒与休眠流程待验证。 |
| 外接 HDMI / USB-C 显示 | ❌ 未验证 | 外接显示输出待验证。 |
| FairPlay / Apple DRM 播放 | ❌ 未验证 | DRM 播放待验证。 |
| 复杂 Metal 计算 / 原生后端 | ⚠️ 部分验证 | 实机记录覆盖所测多帧渲染及 compute→render→blit→present 路径。复杂 Metal 计算覆盖有限，P4 零依赖全栈无本机部署验收记录。 |
| 安全启动 / SIP | ⚠️ 实验配置 | `SecureBootModel=Disabled`，SIP `0x803`。适用范围见[安全边界](#安全边界)。 |

实机结果适用于本机型和记录中的系统版本。12 月 24 日的 Wave 18A 图形验收为 32/32 runs、64/64 gates、0 faults。亮度控制、10-bit SDR、异步零拷贝、Native G1、多进程同步和双向 AirDrop 由机主补充确认。分日期记录见 [实机记录](docs/STATUS.md)、[GPU 支持](docs/GPU-SUPPORT.md)、[AX210 Wi-Fi](docs/AX210-WIFI.md)、[AX210 蓝牙](docs/AX210-BLUETOOTH.md)。

## EFI 核心组件

| 组件 | 版本 / UUID 前缀 | 作用 |
| --- | --- | --- |
| `PhxBringup.kext` | 1.0.0，`1960EE00` | Radeon 780M 初始化，build 36，9 文件 / 18 分片启动固件，双内嵌 VCN 4.0.2 固件和自主 VCN GPUVM 初始化。 |
| `PhxCPPC.kext` | 1.0.4，`4A5E4140` | 开机自动应用 CPPC 与 OEM DYTC DUPF，附运行时 PMF 守卫与救援参数。 |
| `SMCPhxSensor.kext` | 1.2.1，`C2B91AF3` | VirtualSMC 的 CPU/GPU 温度、功耗与双风扇只读传感器插件。 |
| `NMTrust.kext` | 1.0.0，`E5E800F4` | 配合 macOS 侧 `NMTrustList.kext` 以 CDHash 允许清单放行组件。 |
| `ThinkBookPanelEDID.kext` / `BrightnessKeys.kext` | 1.0.0 / 1.0.4 | CSO1615 内屏 EDID 和亮度快捷键。 |

- `SSDT-DYTC-50W.aml`（355 字节，SHA-256 `820a095a…dcec70`）配合 `CB-01` SSDT 的精确 `DINI → XINI` 补丁。Darwin 开机时先复用原始 `XINI`，再经固件 `VPC0.DYTC` 设置 DUAP（AC 50 W SPL / 50 W sPPT / 65 W fPPT）。该表不直接写 EC，也不发送非 OEM `ALIB(0x0C)` / `PLVL` 包。Zero-Daemon 随后由 `PhxCPPC` 应用 DUPF。
- `SSDT-EC-ThinkBook`、`SSDT-TPDF`、`SSDT-PNLF`、`SSDT-USBX` 和 `SSDT-PLUG-ALT` 分别配套 EC、ELAN06FA 触控板、内屏背光、USB 供电及 CPU 电源管理。组件版本、加载顺序、ACPI 补丁与启动参数详见[组件清单](docs/COMPONENTS.md)。

## EFI 与 macOS 系统组件边界

完整图形加速还需要在 macOS 按 NullArc 指南另行安装 `PhxAccel.kext`（UUID `06B4E45B`，通过 AuxKC 加载）、`/Library/GPUBundles/NVMTLDriver.bundle`（12 月 24 日系统侧记录为 `31D420D2`）、`libnullarc_air_nir.dylib`（同批记录为 `E9C202C9`）、`NMTrustList.kext`、Mesa RADV Vulkan 库及所需 GPU 固件 / `mesboot`。诊断工具 `phx_log_dump` CLI 也位于 macOS 侧。以上组件和 Apple 系统文件均不随 EFI 分发。详见 [GPU 支持](docs/GPU-SUPPORT.md)。

旧版 `local.nullarc.phx-power-tune.plist` 曾用于开机应用 DUPF。Zero-Daemon 由 `PhxCPPC` 接管，实测 NullArc LaunchDaemons 为 0。

## 安全边界

实验配置的 `csr-active-config=03080000`（SIP `0x803`）和 `SecureBootModel=Disabled` 会降低系统保护，不宜用于要求完整安全保护的生产环境。AMFI 放行由 `NMTrust` 的 CDHash 允许清单管理，主配置已移除 `AMFIPass.kext` 和 `amfi_get_out_of_my_way`。

`PhxCPPC` 的救援开关包括 `-phxdytc=`、`-phxpmf_off`、`-phxoff`、`-phxpm_off`、`-phxselfstart_off`。它们保留在构建中，无需加入默认 `boot-args`。Item 267 记录了通过 `debug.phx_pmf_dytc_reassert=1` 回退 DUAP 的实机结果。详见[实机记录](docs/STATUS.md)和[离线校验器](tools/validate_repository.py)。

## 部署与回滚

1. 保存实际可启动的完整个人 EFI。核对启动分区的型号、容量及其根目录下的 `EFI/BOOT`、`EFI/OC` 布局。避免覆盖内置 Windows EFI、抹盘或自动 Reset NVRAM。
2. 在仓库根目录运行离线检查。

   ```sh
   python3 tools/validate_repository.py
   python3 -m unittest discover -s tools -p 'test_*.py' -v
   python3 -B -m unittest -v tests/test_stage_efi_deploy.py
   git diff --check
   ```

3. 使用 **OpenCore 1.0.8** 的 `ocvalidate`。将下例目标和工具路径替换为实际路径，先运行 dry-run 并核对目标、备份位置及校验结果。这些检查无法替代实机测试。

   ```sh
   python3 tools/stage_efi_deploy.py --source-efi EFI --target-efi /Volumes/EFI/EFI \
       --backup-dir /private/var/db/efi-backup --ocvalidate /path/to/1.0.8/ocvalidate
   ```

4. 确认计划后再执行 `--apply`。助手保留目标的 `MLB`、`SystemSerialNumber`、`SystemUUID`，写入 6 字节 `ROM`（省略 `--rom-mac` 时读取本机 `en0`），要求目标与待部署配置的 `boot-args` 逐字节一致，并用 `plutil -lint`、`ocvalidate` 校验合并结果。

   ```sh
   python3 tools/stage_efi_deploy.py --source-efi EFI --target-efi /Volumes/EFI/EFI \
       --backup-dir /private/var/db/efi-backup --ocvalidate /path/to/1.0.8/ocvalidate --apply
   ```

5. 如需回滚，恢复测试前的完整个人 EFI，或从助手生成的备份目录执行 `./rollback-efi.sh --yes`。

## 目录索引

| 路径 | 用途 |
| --- | --- |
| [EFI/](EFI/) | 已脱敏的 Zero-Daemon 实机基线，OpenCore 1.0.8 RELEASE。 |
| [variants/](variants/) | 历史诊断配置及 AX210 单项对照。 |
| [docs/STATUS.md](docs/STATUS.md) · [docs/COMPONENTS.md](docs/COMPONENTS.md) · [docs/GPU-SUPPORT.md](docs/GPU-SUPPORT.md) | 分日期验收、当前组件和 GPU 配套边界。 |
| [docs/AX210-WIFI.md](docs/AX210-WIFI.md) · [docs/AX210-BLUETOOTH.md](docs/AX210-BLUETOOTH.md) | 驱动来源、历史对照与回退。 |
| [tools/](tools/) · [tests/](tests/) | 仓库离线校验、部署助手及回归测试。 |
| [scripts/collect-input.sh](scripts/collect-input.sh) · [docs/DIAGNOSTICS.md](docs/DIAGNOSTICS.md) | 本地只读诊断采集和隐私边界。 |

## 同步、隐私与致谢

每批完成的变更都更新文档、校验、审查脱敏与 diff、提交、推送并核对远端提交。实机基线与未验证实验分别记录。推送失败时记录本地提交和阻塞原因。

仓库配置只保留脱敏副本。禁止上传原始诊断、OpenCore 日志、照片、原始固件或 DSDT、个人配置备份、macOS 镜像、凭据和唯一机器标识。采集边界见[诊断文档](docs/DIAGNOSTICS.md)。

感谢 OpenCore、NullArc 及各驱动项目的贡献。上游来源及许可证见[第三方声明](THIRD_PARTY_NOTICES.md)。
