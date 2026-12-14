# 组件清单

本表对应 2026-12-14 本机现网运行的 macOS Tahoe 26.7.2（`25G332`）/ Darwin 25.6.0 EFI（ForbiddenItlwm + BTLEAdvFixup 基线），也就是仓库当前 `EFI/OC/config.plist`。版本与 Bundle ID 读取自各 bundle 的 `Contents/Info.plist`；状态、`Arch`、`MinKernel`、`MaxKernel` 读取自 `Kernel/Add`。

`—` 表示该条目在配置中留空，或该 bundle 未随当前 EFI 提供。旧 Broadcom/Realtek/Android 网络条目仍以禁用形式保留在配置中，但对应目录已不在现网 EFI；它们不会加载。

| Kernel/Add 路径 | Bundle ID | Version | 状态 | Arch | MinKernel | MaxKernel |
| --- | --- | --- | --- | --- | --- | --- |
| `Lilu.kext` | as.vit9696.Lilu | 1.7.3 | 启用 | Any | — | — |
| `BrcmPatchRAM3.kext` | — | — | 禁用 | x86_64 | 19.0.0 | — |
| `BrcmFirmwareData.kext` | — | — | 禁用 | x86_64 | 19.0.0 | — |
| `BrcmBluetoothInjector.kext` | — | — | 禁用 | x86_64 | 19.0.0 | 20.99.99 |
| `BlueToolFixup.kext` | — | — | 禁用 | x86_64 | 21.0.0 | — |
| `AMFIPass.kext` | com.dhinakg.AMFIPass | 1.4.1 | 启用 | Any | 20.0.0 | — |
| `VirtualSMC.kext` | as.vit9696.VirtualSMC | 1.3.9 | 启用 | Any | — | — |
| `PhxBringup.kext` | org.drip.PhxBringup | 1.0.0 | 启用 | x86_64 | 25.0.0 | — |
| `PhxCPPC.kext` | org.drip.PhxCPPC | 1.0.2 | 启用 | x86_64 | 25.0.0 | — |
| `DebugEnhancer.kext` | as.lvs1974.DebugEnhancer | 1.0.8 | 禁用 | x86_64 | — | — |
| `AppleALC.kext` | as.vit9696.AppleALC | 1.9.9 | 启用 | Any | 19.0.0 | — |
| `SimpleHDA.kext` | cn.laobamac.SimpleHDA | 1.0.1 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `AppleMCEReporterDisabler.kext` | org.xlnc.disabler.MCEReporter | 1.2 | 启用 | Any | — | — |
| `BrightnessKeys.kext` | as.acidanthera.BrightnessKeys | 1.0.4 | 启用 | Any | — | — |
| `ForgedInvariant.kext` | org.ChefKiss.ForgedInvariant | 1.5.0 | 启用 | Any | — | — |
| `NVMeFix.kext` | org.acidanthera.NVMeFix | 1.1.4 | 启用 | Any | 18.0.0 | — |
| `NullEthernet.kext` | — | — | 禁用 | Any | — | — |
| `RealtekCardReader.kext` | — | — | 禁用 | Any | 18.0.0 | 23.99.99 |
| `RestrictEvents.kext` | as.vit9696.RestrictEvents | 1.1.7 | 启用 | Any | — | — |
| `SMCBatteryManager.kext` | ru.usrsse2.SMCBatteryManager | 1.3.9 | 启用 | Any | — | — |
| `SMCLightSensor.kext` | ru.usrsse2.SMCLightSensor | 1.3.9 | 禁用 | Any | — | — |
| `USBToolBox.kext` | com.dhinakg.USBToolBox.kext | 1.2.0 | 启用 | Any | — | — |
| `UTBDefault.kext` | com.dhinakg.USBToolBox.injector | 1.0 | 禁用 | Any | — | — |
| `UTBMap.kext` | com.dhinakg.USBToolBox.map | 1.2 | 启用 | Any | — | — |
| `VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext` | com.alexandred.VoodooI2CServices | 1 | 启用 | Any | — | — |
| `VoodooI2C.kext/Contents/PlugIns/VoodooGPIO.kext` | org.coolstar.VoodooGPIO | 1.1 | 禁用 | Any | — | — |
| `VoodooI2C.kext` | com.alexandred.VoodooI2C | 2.9.1 | 启用 | Any | — | — |
| `VoodooI2C.kext/Contents/PlugIns/VoodooInput.kext` | me.kishorprins.VoodooInput | 1.1.7 | 启用 | Any | — | — |
| `VoodooI2CHID.kext` | com.alexandred.VoodooI2CHID | 1 | 启用 | Any | — | — |
| `VoodooPS2Controller.kext` | as.acidanthera.voodoo.driver.PS2Controller | 2.3.8 | 启用 | Any | — | — |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooInput.kext` | me.kishorprins.VoodooInput | 1.1.7 | 禁用 | Any | — | — |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Keyboard.kext` | as.acidanthera.voodoo.driver.PS2Keyboard | 2.3.8 | 启用 | Any | — | — |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Mouse.kext` | as.acidanthera.voodoo.driver.PS2Mouse | 2.3.8 | 禁用 | Any | — | — |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Trackpad.kext` | as.acidanthera.voodoo.driver.PS2Trackpad | 2.3.8 | 禁用 | Any | — | — |
| `HoRNDIS.kext` | — | — | 禁用 | Any | — | — |
| `RtWlanU.kext` | — | — | 禁用 | Any | — | — |
| `RtWlanU1827.kext` | — | — | 禁用 | Any | — | — |
| `USBPorts.kext` | com.Headsoft.USBPorts | 1.0 | 禁用 | Any | — | — |
| `RealtekRTL8111.kext` | com.insanelymac.RealtekRTL8111 | 3.0.4 | 启用 | x86_64 | — | — |
| `AirportItlwm-Tahoe.kext` | com.zxystd.AirportItlwm | 2.4.0 | 禁用 | x86_64 | 25.0.0 | 25.99.99 |
| `IntelBluetoothFirmware-Tahoe.kext` | com.zxystd.IntelBluetoothFirmware | 2.5.3 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `IntelBTPatcher-Tahoe.kext` | com.zxystd.IntelBTPatcher | 2.5.3 | 禁用 | x86_64 | 25.0.0 | 25.99.99 |
| `BlueToolFixup-Tahoe.kext` | as.acidanthera.BlueToolFixup | 2.7.2 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `BTLEAdvFixup.kext` | com.retropineaple.BTLEAdvFixup | 0.9.13 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `ForbiddenItlwm.kext` | com.retropineaple.ForbiddenItlwm | 0.7.0 | 启用 | x86_64 | 25.0.0 | 25.99.99 |
| `ItlXhciKick.kext` | com.itlmt7925.xhcikick | 0.1.0 | 启用 | x86_64 | 21.0.0 | — |
| `ThinkBookPanelEDID.kext` | org.local.ThinkBookPanelEDID | 1.0.0 | 启用 | x86_64 | 25.0.0 | 25.99.99 |

## 启用的 ACPI 表

| 路径 | 状态 | 说明 |
| --- | --- | --- |
| `SSDT-PLUG-ALT.aml` | 启用 | 由 ThinkBook ACPI 生成的 CPU 电源管理定义 |
| `SSDT-PNLF.aml` | 启用 | 由 ThinkBook ACPI 生成的背光设备 |
| `SSDT-USBX.aml` | 启用 | 由 ThinkBook ACPI 生成的 USB 供电属性 |
| `SSDT-EC-ThinkBook.aml` | 启用 | 21LG：在已验证的 `PCI0.LPC0` 下为 Darwin 提供假 EC，保留真实 EC0 |
| `SSDT-TPDF.aml` | 启用 | 仅 ELAN06FA：Darwin 下绕过 Windows TPOS 条件，保留 TPID 选择器与非 Darwin 原状态 |
| `SSDT-BFCOPY.aml` | 启用 | build34 局部日志缓冲区复制实验，配合下方精确 DSDT patch |

其余随包 ACPI（`SSDT-CPUR.aml`、`SSDT-Disable_Network_GPP6.aml`、`SSDT-ALIB.aml`、`SSDT-ALIB-TB21.aml`）均保持禁用。

## 启用的 ACPI patch

1. ThinkBook S5 关机修复：在 `_PTS(5)` 中跳过固件 `PWDE=One` 唤醒布置（`Find` 6 字节，`Count=1`，`TableSignature=DSDT`）。
2. ELAN06FA 精确 33 字节 `TPDF._STA -> XSTA`：`TableSignature=DSDT`、`Count=1`，`Find[2:6] == b'_STA'`、`Replace[2:6] == b'XSTA'`，其余字节一致；必须配合 `SSDT-TPDF.aml`。
3. build34 local log-buffer copy：精确 7 字节 `Find`/`Replace`，`TableSignature=DSDT`、`Count=1`。

`SSDT-XOSI.aml` 与 ALIB -> XLIB 重命名 patch 均未启用。

## UEFI 驱动

| 路径 | 状态 |
| --- | --- |
| `HfsPlus.efi` | 启用 |
| `OpenRuntime.efi` | 启用 |
| `OpenCanopy.efi` | 启用 |
| `ResetNvramEntry.efi` | 启用 |

## DeviceProperties

| 设备路径 | 属性 |
| --- | --- |
| `PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x0)` | `phx-edid`：CSO1615 面板 EDID，128 字节；EDID 序列字段为 `00000000` |
| `PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x6)` | `layout-id = 11`（AppleALC / SimpleHDA 音频布局） |
| `PciRoot(0x1)/Pci(0x8,0x1)/Pci(0x0,0x0)` | `phx-legacy-boot`：128 字节 NullArc 启动参数 |

## boot-args 与安全设置

当前 `boot-args`：

```text
revpatch=cpuname,sbvmm ipc_control_port_options=0 amfi=0x80 amfi_get_out_of_my_way=0x1 -amfipassbeta -vi2c-force-polling phxdebug=1 alcid=11 phx780m=1 phx_uma_vram=2
```

- `-vi2c-force-polling` 只出现一次；`alcid=11`、`phx780m=1`、`phx_uma_vram=2` 为当前实机验证值。
- `csr-active-config = 7F080000`，`SecureBootModel = Disabled`，`AMFIPass.kext` 启用；这是实验性安全放宽，不是生产配置。
- `ExtendBTFeatureFlags = True`；`bluetoothExternalDongleFailed` 为 1 个零字节，`bluetoothInternalControllerInfo` 为 14 个零字节。

2026-11-04 的 `variants/ax210-tahoe/` 与 `variants/ax210-bluetooth-official/` 是历史单项对照配置，不再是主配置状态；来源、哈希与边界见 [AX210-WIFI.md](AX210-WIFI.md) 和 [AX210-BLUETOOTH.md](AX210-BLUETOOTH.md)。

### Code Signing & Security

- `NMTrust.kext` 1.0.0 (Lilu plugin): per-CDHash + root-only `PhxGPU`/`GPUBundles` allow-list preserving macOS AMFI Library Validation without `AMFIPass` or `amfi_get_out_of_my_way=0x1`.
- `PhxBringup.kext` 1.0.0 (`D5FDA1EF`, `kKextBuild=36`): hardened v2 AMD Radeon 780M driver (CSPRNG cookie, overflow-safe MM quotas, VCN 4.0.2).
