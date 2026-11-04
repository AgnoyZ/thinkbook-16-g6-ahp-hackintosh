# 组件清单

二进制来自 2026-11-02 Tahoe 26 测试构建；相较 Sonoma 基线，新增 PhxBringup、RealtekRTL8111 及 AX210 四件套（后四者禁用），未升级其余第三方驱动。下表状态与当前 `EFI/OC/config.plist` 一致。

| Kernel/Add 路径 | Bundle ID | Version | 状态 |
| --- | --- | --- | --- |
| `Lilu.kext` | as.vit9696.Lilu | 1.7.3 | 启用 |
| `AMFIPass.kext` | com.dhinakg.AMFIPass | 1.4.1 | 启用 |
| `VirtualSMC.kext` | as.vit9696.VirtualSMC | 1.3.9 | 启用 |
| `PhxBringup.kext` | org.drip.PhxBringup | 1.0.0 | 启用（MinKernel 25.0.0；nullarc 实验件） |
| `RDNA3Driver.kext` | org.luuumi.driver.RDNA3Driver | 1.0.0 | 禁用 |
| `DebugEnhancer.kext` | as.lvs1974.DebugEnhancer | 1.0.8 | 禁用 |
| `NootedRed.kext` | org.ChefKiss.NootedRed | 0.8.10 | 禁用 |
| `AppleALC.kext` | as.vit9696.AppleALC | 1.9.9 | 启用 |
| `AppleMCEReporterDisabler.kext` | org.xlnc.disabler.MCEReporter | 1.2 | 启用 |
| `BlueToolFixup.kext` | as.acidanthera.BlueToolFixup | 2.7.3 | 禁用 |
| `BrightnessKeys.kext` | as.acidanthera.BrightnessKeys | 1.0.4 | 启用 |
| `ForgedInvariant.kext` | org.ChefKiss.ForgedInvariant | 1.5.0 | 启用 |
| `NVMeFix.kext` | org.acidanthera.NVMeFix | 1.1.4 | 启用 |
| `NullEthernet.kext` | org.rehabman.driver.NullEthernet | 1.0.6 | 禁用 |
| `RealtekBluetoothFirmware.kext` | org.thegwchr.RealtekBluetoothFirmware | 1.0.2 | 禁用 |
| `RealtekCardReader.kext` | science.firewolf.rtsx | 0.9.7 | 禁用 |
| `RestrictEvents.kext` | as.vit9696.RestrictEvents | 1.1.7 | 启用 |
| `SMCBatteryManager.kext` | ru.usrsse2.SMCBatteryManager | 1.3.9 | 启用 |
| `SMCLightSensor.kext` | ru.usrsse2.SMCLightSensor | 1.3.9 | 禁用 |
| `USBToolBox.kext` | com.dhinakg.USBToolBox.kext | 1.2.0 | 启用 |
| `UTBDefault.kext` | com.dhinakg.USBToolBox.injector | 1.0 | 启用 |
| `UTBMap.kext` | com.dhinakg.USBToolBox.map | 1.1 | 禁用 |
| `VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext` | com.alexandred.VoodooI2CServices | 1 | 启用 |
| `VoodooI2C.kext/Contents/PlugIns/VoodooGPIO.kext` | org.coolstar.VoodooGPIO | 1.1 | 禁用 |
| `VoodooI2C.kext` | com.alexandred.VoodooI2C | 2.9.1 | 启用 |
| `VoodooI2C.kext/Contents/PlugIns/VoodooInput.kext` | me.kishorprins.VoodooInput | 1.1.7 | 启用 |
| `VoodooI2CHID.kext` | com.alexandred.VoodooI2CHID | 1 | 启用 |
| `VoodooPS2Controller.kext` | as.acidanthera.voodoo.driver.PS2Controller | 2.3.8 | 启用 |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooInput.kext` | me.kishorprins.VoodooInput | 1.1.7 | 禁用 |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Keyboard.kext` | as.acidanthera.voodoo.driver.PS2Keyboard | 2.3.8 | 启用 |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Mouse.kext` | as.acidanthera.voodoo.driver.PS2Mouse | 2.3.8 | 禁用 |
| `VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Trackpad.kext` | as.acidanthera.voodoo.driver.PS2Trackpad | 2.3.8 | 禁用 |
| `HoRNDIS.kext` | com.joshuawise.kexts.HoRNDIS | 9.3 | 禁用 |
| `RtWlanU.kext` | com.realtek.driver.RtWlanU | 1830.32.b27 | 禁用 |
| `RtWlanU1827.kext` | com.realtek.driver.RtWlanU1827 | 1827.4.b36 | 禁用 |
| `USBPorts.kext` | com.Headsoft.USBPorts | 1.0 | 禁用 |
| `RealtekRTL8111.kext` | com.insanelymac.RealtekRTL8111 | 3.0.4 | 启用（未实机验证） |
| `AirportItlwm-Tahoe.kext` | com.zxystd.AirportItlwm | 2.4.0 | 禁用（MinKernel 25） |
| `IntelBluetoothFirmware-Tahoe.kext` | com.zxystd.IntelBluetoothFirmware | 2.5.2 | 禁用（MinKernel 25） |
| `IntelBTPatcher-Tahoe.kext` | com.zxystd.IntelBTPatcher | 2.5.2 | 禁用（MinKernel 25） |
| `BlueToolFixup-Tahoe.kext` | as.acidanthera.BlueToolFixup | 2.7.2 | 禁用（MinKernel 25） |

2026-11-04 核验：`AirportItlwm-Tahoe.kext` 的 Info.plist 与可执行文件均与 laobamac `v2.4.0-alpha` / `7204c69` 的 Tahoe RELEASE 资产一致，未替换二进制。仅在新增 `variants/ax210-tahoe/config.plist` 中启用，限制 `25.0.0–25.99.99`；上表仍描述主配置。蓝牙维持禁用，来源、依赖和验证边界见 [AX210-WIFI.md](AX210-WIFI.md)。

用户随后要求使用官方蓝牙来源：新增 `variants/ax210-bluetooth-official/config.plist`，复用未修改的 `IntelBluetoothFirmware.kext` 2.4.0、`IntelBTPatcher.kext` 2.4.0、`BlueToolFixup-Tahoe.kext` 2.7.2，仅在该实验配置启用并限定 Darwin 25.x；现有 Tahoe 2.5.2 分支保留、不混用。主配置和原 Wi-Fi 实验仍禁用蓝牙。完整来源、依赖、哈希与实机边界见 [AX210-BLUETOOTH.md](AX210-BLUETOOTH.md)。

## 启用的 ACPI 表

- `SSDT-PLUG-ALT.aml`：SSDT-PLUG-ALT.aml generated from ThinkBook ACPI
- `SSDT-PNLF.aml`：SSDT-PNLF.aml generated from ThinkBook ACPI
- `SSDT-USBX.aml`：SSDT-USBX.aml generated from ThinkBook ACPI
- `SSDT-EC-ThinkBook.aml`：ThinkBook 21LG: Darwin-only dummy EC at verified PCI0.LPC0; preserve real EC0
- `SSDT-TPDF.aml`：ELAN06FA only: bypass Windows TPOS gate on Darwin; preserve TPID selector and original non-Darwin status
