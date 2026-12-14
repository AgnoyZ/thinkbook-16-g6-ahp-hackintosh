# Intel AX210 官方蓝牙组件：Tahoe 独立实验

> **当前状态（2026-12-14，Item #59）**：主配置保留 `IntelBluetoothFirmware-Tahoe` + `BlueToolFixup-Tahoe`，但已禁用 `IntelBTPatcher-Tahoe` 并新增 `BTLEAdvFixup.kext`（`-btleadv`）以启用 AirDrop。下文记录的是此前的官方 Tahoe 2.5.3 蓝牙实验过程，作为历史参考仍保留。

## 2026-12-02：主 EFI 已切换至 Tahoe 2.5.3 并实机验证

2026-12-02 同步的本机现网 EFI 已在主配置 `EFI/OC/config.plist` 中启用 Tahoe 蓝牙栈：

| 顺序 | BundlePath | 版本 | 状态 |
| --- | --- | --- | --- |
| 前置 | `Lilu.kext` | 1.7.3 | 启用 |
| 1 | `IntelBluetoothFirmware-Tahoe.kext` | 2.5.3 | 启用 |
| 2 | `IntelBTPatcher-Tahoe.kext` | 2.5.3 | 启用 |
| 3 | `BlueToolFixup-Tahoe.kext` | 2.7.2 | 启用 |

三者均为 `Arch=x86_64`、Darwin `25.0.0–25.99.99`，并启用 `ExtendBTFeatureFlags=true`；`bluetoothExternalDongleFailed` 为 1 个零字节，`bluetoothInternalControllerInfo` 为 14 个零字节。本机 macOS Tahoe 26.7.2（`25G332` / Darwin 25.6.0）实机运行中蓝牙控制器已开启。

`variants/ax210-bluetooth-official/config.plist` 保留为 2026-11-04 的官方 Intel 2.4.0 + BlueToolFixup 2.7.2 单蓝牙历史对照配置，不再代表当前主配置；它继续作为官方 2.4.0 的可回退参考，并由校验器检查其固定哈希和自洽性。

## 2026-11-04：历史实验记录

> 以下“改动范围”至“离线检查与边界”为 2026-11-04 的原始记录，保留当时的官方 2.4.0 实验边界；主配置状态已由上面的 2026-12-02 记录取代。

## 改动范围

2026-11-04（MIRA-31），按用户指定的两个官方来源准备蓝牙实验配置：`variants/ax210-bluetooth-official/config.plist`。基于当时的主配置，仅将原 Intel 固件/补丁条目切换至官方 2.4.0 的现有目录并启用，再启用现有的官方 BlueToolFixup 2.7.2。所有 kext 文件均复用仓库已有副本，未修改二进制。

主 `EFI/OC/config.plist`、历史配置和 `variants/ax210-tahoe/config.plist` 不变。本实验是**仅蓝牙**配置，Wi-Fi 保持禁用；原 `ax210-tahoe` 则是仅 Wi-Fi 配置，蓝牙保持禁用。一次使用一个配置，先分别验证，不把两个实验文件当成可以叠加加载的插件。

## 官方来源与版本

| 项目 | Intel 固件及补丁 | BlueToolFixup |
| --- | --- | --- |
| 上游 | OpenIntelWireless/IntelBluetoothFirmware | acidanthera/BrcmPatchRAM |
| 发布版本 | `v2.4.0`（2024-02-27） | `2.7.2`（2026-03-20） |
| 源码提交 | `b9127f5e1ede477577470cc4d4f55134a2901f5b` | `aef376bb1e7e27cabc61da7edfb1a88fac7f7acc` |
| 发布资产 | `IntelBluetooth-v2.4.0.zip` | `BrcmPatchRAM-2.7.2-RELEASE.zip` |
| GitHub asset ID | `153735873` | `377958503` |
| 包大小 | `11440164` 字节 | `5422378` 字节 |
| 下载包 SHA-256 | `78418daa11f620012fc53ba68cbd643c2642a45f2f96c594fd01aaf2bc68fe2b` | `e1c1c55347526d031a8ae2fdd1f52efa3019161e497fb38e1cfa809752f8af21` |

两个 ZIP 的 CRC 检查均通过。BrcmPatchRAM 下载包的 SHA-256 与 GitHub API digest 一致；Intel 旧资产的 API digest 为空，上表记录的是本次官方资产下载后的实测值。包内两个 Intel bundle 和 BlueToolFixup 的全部六个文件均与仓库副本逐字节一致。

仓库固定文件 SHA-256（由离线校验器检查）：

| 文件（相对 `EFI/OC/Kexts/`） | SHA-256 |
| --- | --- |
| `IntelBluetoothFirmware.kext/Contents/Info.plist` | `11ab8f27d377b4d5d1546fa3dbb4b01b6847576fd0156f98a758b85242d5c928` |
| `IntelBluetoothFirmware.kext/Contents/MacOS/IntelBluetoothFirmware` | `e2b5ae657b93c5d746acaa40652f6af96a305a892111f1dd0c8ea6a717a6c109` |
| `IntelBTPatcher.kext/Contents/Info.plist` | `c452e60a4655b8189719d7cd96b0e49499cb9144e568c4990041dfd23acbe4d5` |
| `IntelBTPatcher.kext/Contents/MacOS/IntelBTPatcher` | `a0f75047d3f33dcd6143bb3200a5a4ef99f163bb3435dd04757bd68547259322` |
| `BlueToolFixup-Tahoe.kext/Contents/Info.plist` | `a0fcdb909add9c5201f1b188f0a8a70ded80a29f29b9b8a74960cc2aff8ed85a` |
| `BlueToolFixup-Tahoe.kext/Contents/MacOS/BlueToolFixup` | `f3244382a43866138ff449b14f1e54fb069ad3e4b14cbc753858650efdbbce52` |

Intel 2.4.0 是此次核查时的官方最新正式发布，**不是**当时仓库保留的 Tahoe 分支 2.5.2（当前主配置已使用 2.5.3）。BlueToolFixup 2.7.2 发布说明明确增加 macOS 26 的 `bluetoothd` 补丁；这不构成官方 Intel 2.4.0 已在本机 Tahoe 通过验证的证据。

来源与源码许可：

- [Intel 官方发布](https://github.com/OpenIntelWireless/IntelBluetoothFirmware/releases/tag/v2.4.0)、[对应源码及 LICENSE](https://github.com/OpenIntelWireless/IntelBluetoothFirmware/tree/b9127f5e1ede477577470cc4d4f55134a2901f5b)。
- [BrcmPatchRAM 2.7.2 官方发布](https://github.com/acidanthera/BrcmPatchRAM/releases/tag/2.7.2)、[对应源码及 LICENSE](https://github.com/acidanthera/BrcmPatchRAM/tree/aef376bb1e7e27cabc61da7edfb1a88fac7f7acc)。
- [Intel 官方 FAQ：Monterey 及更新系统](https://openintelwireless.github.io/IntelBluetoothFirmware/FAQ.html#what-additional-steps-should-i-do-to-make-bluetooth-work-on-macos-monterey-and-newer)、[BlueToolFixup 官方说明](https://github.com/acidanthera/BrcmPatchRAM#bluetoolfixupkext)。

## 启用条目与依赖

| 顺序 | BundlePath | 版本 | 作用 |
| --- | --- | --- | --- |
| 前置 | `Lilu.kext` | 1.7.3，原已启用 | IntelBTPatcher、BlueToolFixup 的依赖 |
| 1 | `IntelBluetoothFirmware.kext` | 2.4.0 | Intel 蓝牙固件加载 |
| 2 | `IntelBTPatcher.kext` | 2.4.0 | Intel 蓝牙兼容补丁 |
| 3 | `BlueToolFixup-Tahoe.kext` | 2.7.2 | macOS 蓝牙栈兼容补丁 |

三个蓝牙条目使用 `Arch=x86_64`、`MinKernel=25.0.0`、`MaxKernel=25.99.99`。各 `ExecutablePath` 为 `Contents/MacOS/` 下的原始可执行文件名，`PlistPath` 均为 `Contents/Info.plist`。本配置只限定 Tahoe 测试范围，不把官方固件本身称为仅支持 Tahoe 的特殊构建。

按 Intel FAQ，Lilu 至少 1.6.2；现有 1.7.3 满足此要求。固件包含 USB `8087:0032` 匹配项，但仍须确认本机实际蓝牙 USB 设备和端口枚举。已有两项 NVRAM 数据原样沿用：`bluetoothExternalDongleFailed` 为一个零字节，`bluetoothInternalControllerInfo` 为 **14 个零字节**。无需为此次实验额外降低安全设置或添加启动参数。

不启用 `IntelBluetoothInjector.kext`，不启用同包面向博通设备的 BrcmPatchRAM/BrcmFirmwareData，也不同时启用当时的 Intel 2.5.2 分支或另一份 BlueToolFixup 2.7.3。Lilu 必须在 IntelBTPatcher 和 BlueToolFixup 之前。目录的 `-Tahoe` 后缀仅用于区分仓库版本，不代表该 BlueToolFixup 文件经过修改。

## 部署、验收与回退

1. 先保存实际可启动的完整个人 EFI。把完整仓库 EFI 放到备用外置启动介质，再将本实验配置放入该副本的 `EFI/OC/config.plist`；不要直接覆盖工作启动分区或内置 Windows EFI。
2. 在个人副本中恢复序列号、MLB、UUID、ROM 等本机字段；仓库仍保持脱敏。确认目标为 Tahoe / Darwin 25，并用匹配的 OpenCore 1.0.8 ocvalidate 重新校验个人副本。
3. 确认 AX210 蓝牙 USB 功能可枚举，并核实所在物理端口的 USB 映射。当前 USBToolBox/UTBDefault 仍是临时方案；此修改不宣称已经完成本机 USB 定制，也不借用其他电脑的端口位置。
4. 启动后用 `kmutil showloaded` 核对三个预期 Bundle ID，分别为 `com.zxystd.IntelBluetoothFirmware`、`com.zxystd.IntelBTPatcher`、`as.acidanthera.BlueToolFixup`；不应加载同 ID 的第二份驱动。用 `system_profiler SPBluetoothDataType` 检查控制器、固件及开关状态，不公开完整原始输出中的地址或设备信息。
5. 使用实际耳机、鼠标或键盘测试扫描、配对、断开重连、开关蓝牙、重启与睡眠唤醒；只有出现图标或可扫描不能视为已通过验收。音频播放与麦克风需分别测试。
6. 失败时恢复测试前的完整个人 EFI；不抹盘，不 Reset NVRAM，不同时启用另一套蓝牙驱动碰运气。先记录系统 build、驱动版本和 USB 枚举情况，再判断是固件、兼容补丁还是端口问题。

## 离线检查与边界

```sh
python tools/validate_repository.py
python -m unittest discover -s tools -p 'test_*.py' -v
git diff --check
```

检查覆盖全部 plist/配置、个人标识、引用、AML、驱动文件固定哈希、x86_64 Mach-O、固件 USB 匹配、Lilu 版本/加载顺序、NVRAM、同 ID 冲突和实验配置隔离。回归测试包括错误内核范围、双蓝牙版本、Wi-Fi/安全设置漂移、加载顺序与错误 NVRAM 长度。

本轮离线校验通过：53 个 plist、7 份配置、16 项回归测试。匹配的 OpenCore 1.0.8 ocvalidate 对主配置、原 Wi-Fi 实验配置和新蓝牙实验配置均报告 `No issues found`。上述均为离线检查；本次未部署实际启动分区，未验证本机配对、联网、音频、重连或睡眠唤醒。
