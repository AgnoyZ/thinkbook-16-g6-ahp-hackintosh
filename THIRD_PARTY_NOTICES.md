# 第三方组件说明

EFI 内的 OpenCore、kext、固件、图标和其他资源来自用户提供的测试包，各自权利归原作者所有。
本仓库仅作私有实验备份，不声明拥有第三方组件，也不对其统一套用新的开源许可证。
保留包内已有许可与署名；不是所有组件都附带完整许可文本。
如需公开、再分发或用于其他项目，必须逐项核对来源与许可，不能把仓库可访问性视为授权证明。
本次未从 Apple 下载或上传任何 macOS 安装镜像、Recovery 镜像或系统文件。

2026-11-04 核实已有 `AirportItlwm-Tahoe.kext` 来自 `laobamac/itlwm` 的 `v2.4.0-alpha` / `7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e` Tahoe RELEASE 资产，未修改或替换二进制。上游根目录 LICENSE 为 GPL-2.0；OpenIntelWireless、OpenBSD、Intel 固件等原有权利与声明不受本仓库说明影响。源码、发布地址及完整哈希见 [docs/AX210-WIFI.md](docs/AX210-WIFI.md)；不能将此核查解释为所有 EFI 组件采用同一许可。

同日按用户要求准备 OpenIntelWireless 官方 IntelBluetoothFirmware/IntelBTPatcher 2.4.0 与 acidanthera 官方 BlueToolFixup 2.7.2 的独立实验配置，复用已有文件、不修改二进制。对应发布资产、源码提交、许可入口及文件哈希见 [docs/AX210-BLUETOOTH.md](docs/AX210-BLUETOOTH.md)。Intel 固件及上游组件的独立许可与署名仍须保留。
