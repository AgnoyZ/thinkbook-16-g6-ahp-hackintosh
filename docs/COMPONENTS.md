# 组件清单

## 2026-12-30 Zero-Daemon live baseline

`PhxBringup.kext` UUID `1960EE00-7D81-3767-8163-CD87DF22F9B0`, SHA-256 `2b45df32c00ca08e6c878ef3a319da2c5e7c4e51807a1939fa4fe337a6faa571`, CDHash `d458f45e1aea1426409ace476576b26b5ed360e1`; dual-embedded VCN, 9-file/18-slice Boot firmware, autonomous VCN GPUVM bring-up, `kKextBuild == 36`. `PhxCPPC.kext` UUID `4A5E4140-823F-3FEE-8644-9B7F8A9AAF40`, SHA-256 `2232f53f176bd0de059b7f7f7316ef2b43316eed1d608626cdf24743330a2bce`, CDHash `cd8d950aeb448e1094dde8968895c10a0e809fb8`; CPPC auto-apply and boot-time `DYTC=DUPF` with rescue switches.

本表对应 **2026-12-24 Item 271 / NullArc v0.13.0 实机验收版**（Wave 18A + 355B `SSDT-DYTC-50W` + `PhxCPPC` 1.0.4 `48ED9675` + `PhxBringup` 1.0.0 `2B1E2E5B`）`EFI/OC/config.plist`：配置结构沿用 2026-12-15 Wave 3 Boot 1 & Boot 2 实机验收版（Tahoe 26.7.2（`25G332`）/ Darwin 25.6.0，ForbiddenItlwm + BTLEAdvFixup + Radeon 780M NullArc，OpenCore 1.0.8 RELEASE 二进制、关闭调试日志、无禁用条目、RTS522A 读卡器）；Wave 8 同步替换了 `PhxBringup.kext` 与 `SMCPhxSensor.kext` 二进制并更新 `Kernel/Add` 中 `SMCPhxSensor` 的注释，Wave 9B 同步仅替换 `PhxBringup.kext` 二进制，Wave 14E 同步仅替换 `SMCPhxSensor.kext` 1.2.1（Wave 14C 实机部署）与 `PhxCPPC.kext` 1.0.4（Wave 14B 实机部署）二进制，Item 267 同步仅替换 `PhxCPPC.kext` 二进制为实机验收的 `48ED9675` 构建并恢复 355 字节 `SSDT-DYTC-50W.aml`，Item 271 同步仅替换 `PhxBringup.kext` 二进制为实机验收的 `2B1E2E5B`（`kKextBuild=36`）构建，`config.plist` 未改动（实机 `config.plist` 与 Wave 8 逐字节一致，SHA-256 `5ee09ef5…315042`；仓库脱敏副本 SHA-256 `09898376…2447a`，`Kernel/Add` 中两处 Comment 仍写 1.0.0/1.0.2，与实机一致）；`boot-args` 不含 `phxdebug=1`，SIP `0x803`。版本与 Bundle ID 读取自各 bundle 的 `Contents/Info.plist`；`Arch`、`MinKernel`、`MaxKernel` 读取自 `Kernel/Add`。

`Kernel/Add`、`ACPI/Add`、`ACPI/Patch` 中**不再保留任何 `Enabled=false` 条目**；`tools/validate_repository.py` 会拒绝重新引入禁用条目。表中全部启用条目均已在实机验收中加载：Wave 3 的零故障、零 `phxdebug=1`、SIP `0x803` 与 RTS522A 读卡器可用继续沿用；Wave 8 实机基线中 `PhxBringup` 为 256 项 OID 表、134/256 OID 在线；Wave 9B 实机基线中 `PhxBringup` 为同一 256 项 OID 表、139/256 OID 在线（新增 5 个只读 SMU13 ThrottlerStatus OID）；Wave 14E 实机基线中 `SMCPhxSensor` 1.2.1 提供 11 个 AppleSMC 键与双风扇（`FNum=2`），`PhxCPPC` 1.0.4 运行时 PMF 守卫通过，7+1 故障计数全 0、`nullarc_health_check.py --strict` 8/8 PASS；Item 267 实机基线中 `PhxCPPC` 1.0.4 `48ED9675` 与 355 字节 `SSDT-DYTC-50W.aml` 在线，`nullarc_health_check --strict` 8/8 PASS，`phx_log_dump` 0 error 行，DYTC 模式白名单守卫（`reassert=4` → `EINVAL`）通过；Item 271 / NullArc v0.13.0 实机基线中 `PhxBringup` `2B1E2E5B`（`kKextBuild=36`）在线，256 项 OID 表实机 181/256 OID 在线，9 个只读 SMU13 STT sysctl 与 12 KiB 日志环可用，Stage 3 只读验收 PASS，Wave 18A 重启后 780M 实机验收 32/32 runs、64/64 gates、0 faults。

| Kernel/Add 路径 | Bundle ID | Version | 状态 | Arch | MinKernel | MaxKernel |
| --- | --- | --- | --- | --- | --- | --- |
| `Lilu.kext` | as.vit9696.Lilu | 1.7.3 | 启用 | Any | — | — |
| `RealtekCardReader.kext` | science.firewolf.rtsx | 0.9.8 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `RealtekCardReaderFriend.kext` | science.firewolf.rtsf | 1.0.5 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `NMTrust.kext` | com.nullarc.NMTrust | 1.0.0 | 启用 | x86_64 | — | — |
| `VirtualSMC.kext` | as.vit9696.VirtualSMC | 1.3.9 | 启用 | Any | — | — |
| `SMCPhxSensor.kext` | com.nullarc.SMCPhxSensor | 1.2.1 | 启用 | x86_64 | — | — |
| `PhxBringup.kext` | org.drip.PhxBringup | 1.0.0 | 启用 | x86_64 | 25.0.0 | — |
| `PhxCPPC.kext` | org.drip.PhxCPPC | 1.0.4 | 启用 | x86_64 | 25.0.0 | — |
| `AppleALC.kext` | as.vit9696.AppleALC | 1.9.9 | 启用 | Any | 19.0.0 | — |
| `SimpleHDA.kext` | cn.laobamac.SimpleHDA | 1.0.1 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `AppleMCEReporterDisabler.kext` | org.xlnc.disabler.MCEReporter | 1.2 | 启用 | Any | — | — |
| `BrightnessKeys.kext` | as.acidanthera.BrightnessKeys | 1.0.4 | 启用 | Any | — | — |
| `ForgedInvariant.kext` | org.ChefKiss.ForgedInvariant | 1.5.0 | 启用 | Any | — | — |
| `NVMeFix.kext` | org.acidanthera.NVMeFix | 1.1.4 | 启用 | Any | 18.0.0 | — |
| `RestrictEvents.kext` | as.vit9696.RestrictEvents | 1.1.7 | 启用 | Any | — | — |
| `SMCBatteryManager.kext` | ru.usrsse2.SMCBatteryManager | 1.3.9 | 启用 | Any | — | — |
| `USBToolBox.kext` | com.dhinakg.USBToolBox.kext | 1.2.0 | 启用 | Any | — | — |
| `UTBMap.kext` | com.dhinakg.USBToolBox.map | 1.2 | 启用 | Any | — | — |
| `VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext` | com.alexandred.VoodooI2CServices | 1 | 启用 | Any | — | — |
| `VoodooI2C.kext` | com.alexandred.VoodooI2C | 2.9.1 | 启用 | Any | — | — |
| `VoodooI2C.kext/Contents/PlugIns/VoodooInput.kext` | me.kishorprins.VoodooInput | 1.1.7 | 启用 | Any | — | — |
| `VoodooI2CHID.kext` | com.alexandred.VoodooI2CHID | 1 | 启用 | Any | — | — |
| `VoodooPS2Controller.kext` | as.acidanthera.voodoo.driver.PS2Controller | 2.3.8 | 启用 | Any | — | — |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Keyboard.kext` | as.acidanthera.voodoo.driver.PS2Keyboard | 2.3.8 | 启用 | Any | — | — |
| `RealtekRTL8111.kext` | com.insanelymac.RealtekRTL8111 | 3.0.4 | 启用 | x86_64 | — | — |
| `IntelBluetoothFirmware-Tahoe.kext` | com.zxystd.IntelBluetoothFirmware | 2.5.3 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `BlueToolFixup-Tahoe.kext` | as.acidanthera.BlueToolFixup | 2.7.2 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `BTLEAdvFixup.kext` | com.retropineaple.BTLEAdvFixup | 0.9.13 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `ForbiddenItlwm.kext` | com.retropineaple.ForbiddenItlwm | 0.7.0 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `ItlXhciKick.kext` | com.itlmt7925.xhcikick | 0.1.0 | 启用 | x86_64 | 21.0.0 | — |
| `ThinkBookPanelEDID.kext` | org.local.ThinkBookPanelEDID | 1.0.0 | 启用 | x86_64 | 25.0.0 | 25.99.99 |

加载顺序（与 `Kernel/Add` 一致，依赖在前）：`Lilu` → 读卡器两件套 → `NMTrust` → `VirtualSMC` → `SMCPhxSensor` → `PhxBringup` → `PhxCPPC` → `AppleALC`/`SimpleHDA` → 电池/输入/USB → `RealtekRTL8111` → Tahoe 蓝牙栈 → `BTLEAdvFixup` → `ForbiddenItlwm` → `ItlXhciKick` → `ThinkBookPanelEDID`。

## 2026-12-15 移除的条目（Item #84）

| 类别 | 移除项 | 依据 |
| --- | --- | --- |
| Kernel/Add + bundle | `AirportItlwm.kext`（非 Tahoe）、`DebugEnhancer.kext`、`SMCLightSensor.kext`、`USBPorts.kext`、`IntelBTPatcher-Tahoe.kext` | 已无任何配置启用；主配置改由 `ForbiddenItlwm`/`BTLEAdvFixup` 承担 |
| Kernel/Add 条目 | `BrcmPatchRAM3`、`BrcmFirmwareData`、`BrcmBluetoothInjector`、`BlueToolFixup`、`AMFIPass`、`NullEthernet`、`UTBDefault`、`HoRNDIS`、`RtWlanU`、`RtWlanU1827`、`AirportItlwm-Tahoe.kext`，以及 `VoodooI2C` 的 `VoodooGPIO`、`VoodooPS2` 的 `VoodooInput`/`VoodooPS2Mouse`/`VoodooPS2Trackpad` 禁用条目 | 硬件不符或已被替代；bundle 目录按需保留（见下） |
| ACPI + 文件 | `SSDT-Disable_Network_GPP6`、`SSDT-CPUR`、`SSDT-ALIB`、`SSDT-ALIB-TB21`、`SSDT-BFCOPY`（`.aml`/`.dsl`） | 全部禁用或仅 build34 诊断试验使用 |
| ACPI patch | build34 `MOVE→XOVE` 局部日志缓冲区 patch、ALIB→XLIB 禁用 patch | 唯一读取方为 `SSDT-BFCOPY`，随表移除 |
| DeviceProperties | `PciRoot(0x1)/Pci(0x8,0x1)/Pci(0x0,0x0)` → `phx-legacy-boot` | `PhxBringup` v2（`kKextBuild=36`）与 `PhxAccel` 源码中无任何引用 |

保留但未在主配置启用的 bundle：`AMFIPass.kext`、`UTBDefault.kext`、`AirportItlwm-Tahoe.kext`、`IntelBluetoothFirmware.kext`、`IntelBTPatcher.kext`。它们只被 `variants/` 下 2026-11-04 历史对照配置引用（`ax210-tahoe` 启用 `AirportItlwm-Tahoe.kext`，`ax210-bluetooth-official` 启用官方 2.4.0 蓝牙三件套，其余历史节点启用 `AMFIPass`/`UTBDefault`），删除会破坏这些已记录的回退路径，因此保留文件、仅从发布主配置移除条目。

## 启用的 ACPI 表

| 路径 | 状态 | 说明 |
| --- | --- | --- |
| `SSDT-PLUG-ALT.aml` | 启用 | 由 ThinkBook ACPI 生成的 CPU 电源管理定义 |
| `SSDT-PNLF.aml` | 启用 | 由 ThinkBook ACPI 生成的背光设备 |
| `SSDT-USBX.aml` | 启用 | 由 ThinkBook ACPI 生成的 USB 供电属性 |
| `SSDT-EC-ThinkBook.aml` | 启用 | 21LG：在已验证的 `PCI0.LPC0` 下为 Darwin 提供假 EC，保留真实 EC0 |
| `SSDT-TPDF.aml` | 启用 | 仅 ELAN06FA：Darwin 下绕过 Windows TPOS 条件，保留 TPID 选择器与非 Darwin 原状态 |
| `SSDT-DYTC-50W.aml` | 启用 | Darwin 专用开机功耗解锁：进入 `DUAP`（AC 50W SPL / 50W sPPT / 65W fPPT）；调用固件原生 `VPC0.DYTC`（`0x000FB001` + `0x00105001`）。Item 267 起为 355 字节纯净 pre-ALIB 版本（SHA-256 `820a095a…dcec70`），移除 425 字节版本的 `\_SB.ALIB(0x0C)` 45W 限幅包；2026-12-23 22:19:52 CST 重启后实机确认在线（`SSDT-39` len 355 / SHA-256 匹配）。50W DUAP 解锁已实机重启验证：持续 50W、全核 4.14–4.17 GHz、`CPPC_BOOST=1` 下无 545 MHz 迟滞悬崖；Item 267 A/B 发现 DUAP 的 OEM STT 参数集导致 `StapmCurrentLimit` 锯齿，现由 `phx-power-tune` 开机单次 `DUPF`（`DYTC_BOOT_MODE=dupf` → `reassert=2`）持久化解决 |

## 启用的 ACPI patch

1. ThinkBook S5 关机修复：在 `_PTS(5)` 中跳过固件 `PWDE=One` 唤醒布置（`Find` 6 字节，`Count=1`，`TableSignature=DSDT`）。
2. ELAN06FA 精确 33 字节 `TPDF._STA -> XSTA`：`TableSignature=DSDT`、`Count=1`，`Find[2:6] == b'_STA'`、`Replace[2:6] == b'XSTA'`，其余字节一致；必须配合 `SSDT-TPDF.aml`。
3. DYTC 精确 8 字节 `VPC0.DINI -> XINI`：`TableSignature=SSDT`、`OemTableId=CB-01   `、`TableLength=50186`、`Count=1`，`Find=144f1544494e4908`、`Replace=144f1558494e4908`；仅在 `SSDT-1.aml` 全局命中 1 次（44 张固件 AML 表中）。

第 3 条必须与 `SSDT-DYTC-50W.aml` 同时启用：补丁把固件 `DINI` 改名为 `XINI`（保留原逻辑），SSDT 再提供 Darwin 下的 `DINI` 入口——先调用原 `XINI`，再清除 BIOS MMC 覆盖并执行 `DYTC(0x000FB001)`、`DYTC(0x00105001)`（`ITSM=0x05`，DUAP）。

Item 267 已将 `SSDT-DYTC-50W.aml` 恢复为 355 字节纯净 pre-ALIB 版本（git `59bb774`，SHA-256 `820a095a…dcec70`）：不再包含 425 字节版本（Item #90）的 `PLVL` 0x11 字节包与 `\_SB.ALIB (0x0C, PLVL)` 调用。RCA（`CB01-ACPI-DEEP-RCA.md` §2.5/§4.4）确认 tag `0x05/0x06/0x07` 不是 CB-01 OEM 路径、实机探针未观察到对 `StapmCurrentLimit` 的持续影响，故按 Option A 移除；该 355 字节表已于 2026-12-23 22:19:52 CST 重启后实机验收在线，`config.plist` 无需改动。

Item 267 实机 A/B 根因与持久化：移除 `PLVL` 后 DUAP 仍复现 `StapmCurrentLimit` 锯齿（50→8–40→50W）与 `SPL=1`；根因是 DUAP 的 OEM STT 参数集（`XSMU = [50000, 387, 455, 3832, 8960]`，`skin_temp` 约 43.1°C）。`DUPF`（`reassert=2`，`XSMU = [65000, 13, 512, 3751, 10880]`，`dytc_status=0x08212B01`，`dytc_mode=0x2B00`）在相同负载下 41/41s 稳定 `stapm_cur=65`、`SPL=0`，高负载（约 32W 均值、最高 66.3°C）同样平坦；`DUBT`（`reassert=3`）也平坦但有效平台约 32W。最终方案：保持 355B 表不变，由 `phx-power-tune` 的 `DYTC_BOOT_MODE=dupf` 在开机时单次应用 `debug.phx_pmf_dytc_reassert=2` 并持久化（保持 `CPPC_MAX/EPP=160/160`、`CPPC_BOOST=1`、`PMF_WATCH_WRITE=0`），`reassert=1`（`0x000FB001` + `0x00105001`）为已验证回退路径。

已退役（Plan A，2026-12-15 实机）：原 `SSDT-DYTC-FnQ.aml` 与第 4 条 `EC0._Q3E -> XQ3E` 精确补丁。实机重启证明开机 50W 解锁生效，但本机 `Fn+Q` 不产生 EC `_Q3E` 查询，`_Q3E` 处理器与对应重命名补丁无法触发，故一并移除，只保留干净的开机 50W 路径。

## UEFI 驱动与 OpenCore 构建

| 路径 | 状态 | 来源 |
| --- | --- | --- |
| `HfsPlus.efi` | 启用 | 既有文件（未随 Item #84 替换） |
| `OpenRuntime.efi` | 启用 | `OpenCore-1.0.8-RELEASE.zip` → `X64/EFI/OC/Drivers/` |
| `OpenCanopy.efi` | 启用 | 同上；`EFI/OC/Resources/` 自定义图标/标签保持不变 |
| `ResetNvramEntry.efi` | 启用 | 同上 |

`EFI/BOOT/BOOTx64.efi` 与 `EFI/OC/OpenCore.efi` 同样取自官方 1.0.8 RELEASE 包（SHA-256 见 `tools/validate_repository.py` 的固定哈希）。RELEASE 包不含任何 DEBUG 断言字符串；`Misc.Audio.AudioSupport=false`，因此无需 OpenCorePkg 的 `Resources/Audio` 目录。

## DeviceProperties

| 设备路径 | 属性 |
| --- | --- |
| `PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x0)` | `phx-edid`：CSO1615 面板 EDID，128 字节；EDID 序列字段为 `00000000` |
| `PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x6)` | `layout-id = 11`（AppleALC / SimpleHDA 音频布局） |

## Misc.Debug

| 键 | 值 | 说明 |
| --- | --- | --- |
| `Target` | `0` | 关闭屏幕与 `EFI` FAT32 文件调试日志（原 `65`） |
| `AppleDebug` | `False` | 原 `True` |
| `ApplePanic` | `False` | 原 `True` |
| `DisableWatchDog` | `False` | 保持 |
| `DisplayLevel` | `0` | 保持 |

`Misc.Security`、`Booter.Quirks`、`Kernel.Quirks`、24 条 AMD `Kernel.Patch`、`NVRAM` 全部未改。`Booter.Quirks.ResizeGpuBars` 与 `ResizeAppleGpuBars` 均为 `-1`。

## boot-args 与安全设置

当前 `boot-args`：

```text
revpatch=cpuname,sbvmm ipc_control_port_options=0 -vi2c-force-polling alcid=11 phx780m=1 phx_uma_vram=2 -btleadv
```

- Wave 3 Boot 2 实机验收版移除了 `phxdebug=1`：128→129 in-kernel 选择器启动路径（selector 129+128 bootstrap）是 release 树里唯一的调试入口。当前字符串 SHA-256 为 `beb01e5fbeaa4d5ee3b1e3adfde61a419a855582b438c01287896f65100a22b9`。
- `-vi2c-force-polling`、`-btleadv` 各出现一次；`alcid=11`、`phx780m=1`、`phx_uma_vram=2` 为当前实机验证值。
- `csr-active-config = 03080000`（SIP `0x803`，最小放宽），`SecureBootModel = Disabled`；`csr-active-config` 同时列入 `NVRAM/Delete`，确保注入值生效。AMFI 放行由 `NMTrust.kext` 承担，不使用 `AMFIPass.kext` 或 `amfi_get_out_of_my_way` 参数。`NVRAM Protections` 保持启用，Boot 2 实机验证 PASS。
- `ExtendBTFeatureFlags = True`；`bluetoothExternalDongleFailed` 为 1 个零字节，`bluetoothInternalControllerInfo` 为 14 个零字节。

## CPU 温度/功耗/风扇传感器（Wave 3 新增，Wave 14C 升级 1.2.1）

| 组件 | 版本 | Bundle ID | 说明 |
| --- | --- | --- | --- |
| `SMCPhxSensor.kext` | 1.2.1 | `com.nullarc.SMCPhxSensor` | VirtualSMC 只读插件，UUID `C2B91AF3-E3A0-359F-AEF8-24EC9407E111`，二进制 SHA-256 `fd81cfe3…284588`，`Info.plist` SHA-256 `1b5d7537…7eeef2`，`CodeResources` SHA-256 `6686de10…29e9b` |

- 只读契约：镜像内 0 处 `wrmsr`，不写 SMU/MP1 mailbox，不做任何 P-state 或 CPB 写操作。
- 提供 11 个 AppleSMC 键：`TC0D`/`TC0E`/`TC0F`/`TC0P`（CPU 温度，`sp78`）、`TG0D`/`TG0P`（GPU 温度，`sp78`）、`PCPC`/`PCPT`/`PSTR`（封装功耗，`sp96`）、`PCPG`/`PG0R`（GPU 功耗，4 字节 `flt `，与 `debug.phx_smc_gpu_mw` 逐样本一致）。
- 风扇键：`FNum`（`ui8 `，空闲 0 RPM 时仍稳定 `2`）、`F0Ac`/`F1Ac`（`fpe2` RPM，与 `debug.phx_smc_fan0_rpm`/`fan1_rpm` 一致）、`F0ID`/`F1ID`（`CPU Fan` / `System Fan`）；另有 `F0Mn/F0Mx/F0Sf/F0Tg`、`F1Mn/F1Mx/F1Sf/F1Tg`、`F0Md/F1Md` 键。
- 诊断 sysctl：`debug.phx_smc_temp_mc`、`_pkg_mw`、`_gpu_temp_mc`、`_gpu_mw`、`_samples`、`_errors`、`_fan_count`、`_fan0_rpm`、`_fan1_rpm`、`_fan_samples`、`_fan_errors`。
- 加载顺序固定在 `VirtualSMC.kext` 之后、`PhxBringup.kext` 之前；`Arch=x86_64`，`MinKernel`/`MaxKernel` 为空以覆盖全部 Darwin 25 内核。
- Wave 14C 实机验收（2026-12-22）：`fan_count=2`、`fan0=2200`/`fan1=1900` 旋转与空闲 0 RPM 两态均记录在案；官方 `Stats.app` 3.1.5 运行 0 SMC/IOKit 错误；Wave 14E 沿用；`codesign --verify --deep --strict` PASS。

## AMD CPPC/EPP 与运行时 PMF 守卫（PhxCPPC 1.0.4）

| 组件 | 版本 | Bundle ID | 说明 |
| --- | --- | --- | --- |
| `PhxCPPC.kext` | 1.0.4 | `org.drip.PhxCPPC` | nullarc #21/#196 + PR #222（Item 267），UUID `48ED9675-DE9A-37A8-915A-0607C3D7415E`，二进制 SHA-256 `01c341e7…c428fd`（71,552 字节），`Info.plist` SHA-256 `49c4a62e…bc986c3`，`CodeResources` SHA-256 `6686de10…29e9b` |

- 保留 `debug.phx_cppc_*` AMD CPPC/EPP sysctls（`enable`/`epp`/`min`/`max`/`apply`/`boost`/`dump`），默认不改变任何状态，直到显式设置 `debug.phx_cppc_enable=1`。
- 运行时 ACPI PMF 守卫：定位 `VPC0.DYTC` 与 `\_SB.ALIB`，提供 `debug.phx_pmf_supported`、`dytc_ver`、`dytc_status`、`dytc_mode`、`dytc_reassert`、`alib_mw`、`applies`、`errors`、`rejected`、`disarmed`、`last_err` 等只读 sysctl；`debug.phx_pmf_dytc_status` 为缓存值，最多每 5000 ms 刷新一次。
- Item 267 模式白名单：`debug.phx_pmf_dytc_reassert` 仅接受 `{0=noop, 1=DUAP, 2=DUPF, 3=DUBT}`，映射为固定命令序列（DUAP：`0x000FB001` + `0x00105001`；DUPF：`0x0012B001`；DUBT：`0x0013B001`），越界或原始 DYTC 字（如 `4`、`0x0012B001`）返回 `EINVAL` 且不调用固件，计入 `rejected`；保留 1000 ms 冷却、连续 3 次失败自动解除（disarm）与 `applies`/`errors`/`rejected` 计数。
- 实机验收：Wave 14B（2026-12-22，Gate S2-1 PASS）：连续 5 次读取 `dytc_status` 耗时 3.7–9.96 ms（对比 Wave 13B 直接 ACPI 查询 0.27–3.63 s），`debug.phx_pmf_errors=0`；Item 267（2026-12-23 22:19:52 CST 重启后）`PhxCPPC` 1.0.4 `48ED9675` 在线，`reassert=4` 守卫返回 `EINVAL`（`rejected 0→1`、`applies 0`），`reassert=2` 进入 DUPF（`dytc_status=0x08212B01`、`dytc_mode=0x2B00`），`reassert=1` 回退 DUAP（`0x0021F501` / `0xF500`），`nullarc_health_check --strict` 8/8 PASS，8 项 GPU 故障计数全 0；`codesign --verify --deep --strict` PASS；`Arch=x86_64`，`MinKernel=25.0.0`。
- `Kernel/Add` 中该条目的 Comment 仍写 `1.0.2`，因为实机 `config.plist` 在 Wave 14B/14C/14E 与 Item 267 均未改动。

2026-11-04 的 `variants/ax210-tahoe/` 与 `variants/ax210-bluetooth-official/` 是历史单项对照配置，不再是主配置状态；来源、哈希与边界见 [AX210-WIFI.md](AX210-WIFI.md) 和 [AX210-BLUETOOTH.md](AX210-BLUETOOTH.md)。

## SD 读卡器（Item #84 新增，Wave 3 实机确认可用）

| 组件 | 版本 | Bundle ID | 来源 |
| --- | --- | --- | --- |
| `RealtekCardReader.kext` | 0.9.8 | `science.firewolf.rtsx` | `0xFireWolf/RealtekCardReader` tag `v0.9.8` RELEASE 资产（`RealtekCardReader_0.9.8_380819f_RELEASE.zip`） |
| `RealtekCardReaderFriend.kext` | 1.0.5 | `science.firewolf.rtsf` | `0xFireWolf/RealtekCardReaderFriend` tag `v1.0.5` RELEASE 资产（`RealtekCardReaderFriend_1.0.5_fd3ac4b_RELEASE.zip`） |

- PCI 匹配：`RealtekRTS522AController` 的 `IOPCIMatch = 0x522A10EC`，即本机 `10ec:522a`。
- `RealtekCardReaderFriend` 是 Lilu 插件（`OSBundleLibraries.as.vit9696.Lilu >= 1.4.7`），必须排在 `Lilu.kext` 之后；两个 bundle 均为 x86_64（非 fat），依赖公开的 `IOPCIFamily`/`IOStorageFamily`/`IOUSBHostFamily`。
- macOS 26（Darwin 25）无需任何 boot-arg：v0.9.8 默认使用新的卡信息格式；`-iosdlccd` 仅用于更早的 macOS。其余 `rtsx*` 参数为可选调优，本仓库未添加。
- 两个 bundle 均未签名（OpenCore 注入，无需签名），`Contents/Resources/LICENSE` 为 BSD 3-Clause。
- Wave 3 Boot 2 实机验收中 RTS522A 读卡器已加载并可用（`10ec:522a`），不再是“待实机”状态。

## PhxBringup 与日志环（Item 271 / NullArc v0.13.0）

| 组件 | 版本 | Bundle ID | 说明 |
| --- | --- | --- | --- |
| `PhxBringup.kext` | 1.0.0 | `org.drip.PhxBringup` | nullarc PR #218/#219 + PR #222 实机基线，`kKextBuild=36`，UUID `2B1E2E5B-BDD7-3BDE-B256-EC5FCB62DC83`，二进制 SHA-256 `16285f46…30474d`（365,568 字节），`Info.plist` SHA-256 `ed2932ef…f26070`，`CodeResources` SHA-256 `6686de10…29e9b`，CDHash `69312772…e437`，ad-hoc 签名，`codesign --verify --deep --strict` PASS |

- 只读遥测契约：256 项 OID sysctl 表（实机 181/256 OID 在线），保留 `debug.phx_pm_stapm_opn_mw`/`_cur_mw`（按瓦特读取）与 5 个只读 SMU13 ThrottlerStatus OID，并新增 Item 267 的 9 个只读 SMU13 STT sysctl：`debug.phx_pm_vdd_tdc`、`debug.phx_pm_soc_tdc`、`debug.phx_pm_vdd_edc`、`debug.phx_pm_soc_edc`、`debug.phx_pm_skin_temp`、`debug.phx_pm_device_state`、`debug.phx_pm_cur_temp`、`debug.phx_pm_filter_alpha`、`debug.phx_pm_avg_socket_mw`；`powerLimitApply` 仍未编译，GFXOFF 可选项默认关闭（`PHX_GFXOFF=0`、`PHX_SDMA_UNHALT=0`）。
- Item 268 日志环与修复：12 KiB 静态日志环（`PHL1` magic），root-only selector 114 op 1 可在不启用 `phxdebug=1` 的情况下只读读取；`Refusal::Pt` 页表拒绝计数（`debug.phx_mem_ref_pt`）与 `Space::prepareRange` 夹紧修复随镜像提供。配套 CLI `/Library/Application Support/Nullarc/phx_log_dump`（SHA-256 `84c48ced…15a3`）不在 EFI 仓库内；Stage 3 记录到默认 `--max 64`（及 `--max >= 22`）因超过 IOKit 4096 B 内联结构输出上限返回 rc 74，`--max <= 21` 读取 PASS。
- 实机验收：自 2026-12-23 20:04:14 CST 重启起在线，Stage 3 只读验收确认 `phx-build=36`、`debug.phx_mem_ref_pt=0`、8 项故障计数全 0、`WindowServer` PID 204 稳定、`disk0s1` `Mounted: No`；Wave 18A 重启后 780M 实机验收 **PASS**（32/32 runs、64/64 gates、0 faults）。

### Code Signing & Security

- `NMTrust.kext` 1.0.0 (Lilu plugin): per-CDHash + root-only `PhxGPU`/`GPUBundles` allow-list preserving macOS AMFI Library Validation without `AMFIPass` or `amfi_get_out_of_my_way=0x1`.
- `PhxBringup.kext` 1.0.0 (`2B1E2E5B`, `kKextBuild=36`, UUID `2B1E2E5B-BDD7-3BDE-B256-EC5FCB62DC83`, 二进制 SHA-256 `16285f46…30474d`, 365,568 字节, CDHash `69312772…e437`): hardened v2 AMD Radeon 780M driver (CSPRNG cookie, overflow-safe MM quotas, VCN 4.0.2) with the 256-entry OID sysctl table (181/256 OIDs live, adding the five read-only SMU13 ThrottlerStatus sysctls `debug.phx_pm_throttler_mask_seen` / `debug.phx_pm_throttler_hard_count` / `debug.phx_pm_edc_gfx_count` / `debug.phx_pm_edc_gfx_consec` / `debug.phx_pm_edc_gfx_max_consec`), the Item #90 read-only SMU13 STAPM telemetry sysctls `debug.phx_pm_stapm_opn_mw` / `debug.phx_pm_stapm_cur_mw` (raw `SmuMetrics_t` fields read as **watts** despite the `_mw` suffix, kept to preserve the UUID) and the Item 267 nine read-only SMU13 STT sysctls (`vdd_tdc`, `soc_tdc`, `vdd_edc`, `soc_edc`, `skin_temp`, `device_state`, `cur_temp`, `filter_alpha`, `avg_socket_mw`). Item 268 adds the 12 KiB static log ring (`PHL1`; root-only selector 114 op 1 without `phxdebug=1`), `Refusal::Pt` page-table refusal accounting (`debug.phx_mem_ref_pt`) and the `Space::prepareRange` clamp fix. The opt-in GFXOFF sysctls ship default-OFF (`PHX_GFXOFF=0`, `PHX_SDMA_UNHALT=0`); the gated power-limit transmit path is not compiled in (`powerLimitApply` absent).