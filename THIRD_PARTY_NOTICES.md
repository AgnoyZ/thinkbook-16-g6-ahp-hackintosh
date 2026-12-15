# 第三方组件说明

EFI 内的 OpenCore、kext、固件、图标和其他资源来自用户提供的测试包，各自权利归原作者所有。
本仓库仅作私有实验备份，不声明拥有第三方组件，也不对其统一套用新的开源许可证。
保留包内已有许可与署名；不是所有组件都附带完整许可文本。
如需公开、再分发或用于其他项目，必须逐项核对来源与许可，不能把仓库可访问性视为授权证明。
本次未从 Apple 下载或上传任何 macOS 安装镜像、Recovery 镜像或系统文件。

2026-11-04 核实已有 `AirportItlwm-Tahoe.kext` 来自 `laobamac/itlwm` 的 `v2.4.0-alpha` / `7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e` Tahoe RELEASE 资产，未修改或替换二进制。上游根目录 LICENSE 为 GPL-2.0；OpenIntelWireless、OpenBSD、Intel 固件等原有权利与声明不受本仓库说明影响。源码、发布地址及完整哈希见 [docs/AX210-WIFI.md](docs/AX210-WIFI.md)；不能将此核查解释为所有 EFI 组件采用同一许可。

同日按用户要求准备 OpenIntelWireless 官方 IntelBluetoothFirmware/IntelBTPatcher 2.4.0 与 acidanthera 官方 BlueToolFixup 2.7.2 的独立实验配置，复用已有文件、不修改二进制。对应发布资产、源码提交、许可入口及文件哈希见 [docs/AX210-BLUETOOTH.md](docs/AX210-BLUETOOTH.md)。Intel 固件及上游组件的独立许可与署名仍须保留。

2026-12-02 同步的本机现网 EFI 新增以下第三方组件；仓库未修改其二进制：

- `PhxBringup.kext` 1.0.0 与 `PhxCPPC.kext` 1.0.2：来自 nullarc 项目的 780M bring-up 与 AMD CPPC/EPP 组件。nullarc 上游 `LICENSE` 将项目自写代码标为 MIT 或可选 GPL-2.0-only，同时包含其他许可的第三方部分；具体版本、来源与许可以上游发布包为准。
- `ThinkBookPanelEDID.kext` 1.0.0 与 `ItlXhciKick.kext` 0.1.0：本机/仓库自建或按本机硬件整理的组件，Bundle ID 分别为 `org.local.ThinkBookPanelEDID` 和 `com.itlmt7925.xhcikick`；未声明独立上游许可，再分发前必须自行核实。
- `SimpleHDA.kext` 1.0.1：来自 laobamac 的 SimpleHDA 组件（`cn.laobamac.SimpleHDA`）；其上游许可与署名以其发布页或包内声明为准。
- `IntelBluetoothFirmware-Tahoe.kext` 2.5.3、`IntelBTPatcher-Tahoe.kext` 2.5.3：IntelBluetoothFirmware 的 Tahoe 分支（`com.zxystd.*`）；`BlueToolFixup-Tahoe.kext` 2.7.2 来自 acidanthera BrcmPatchRAM。Intel 固件及上游组件的独立许可与署名仍须保留。
- `OpenCanopy.efi` 与 `EFI/OC/Resources/` 下的图标、标签和字体：来自 Acidanthera OpenCorePkg 1.0.8 发布的 OpenCanopy 资源；OpenCorePkg 的上游许可与包内声明适用。仓库未附带完整许可文本。

2026-12-15（Item #84）新增并替换的第三方组件；仓库未修改其二进制：

- `EFI/BOOT/BOOTx64.efi`、`EFI/OC/OpenCore.efi`、`EFI/OC/Drivers/OpenRuntime.efi`、`OpenCanopy.efi`、`ResetNvramEntry.efi`：取自官方 `acidanthera/OpenCorePkg` `1.0.8` 的 `OpenCore-1.0.8-RELEASE.zip`（`X64/EFI/`），替换此前的 DEBUG 构建。OpenCorePkg 的 BSD-3-Clause 上游许可与包内声明适用；固定 SHA-256 见 `tools/validate_repository.py`。
- `RealtekCardReader.kext` 0.9.8：来自 `0xFireWolf/RealtekCardReader` tag `v0.9.8` 的 `RealtekCardReader_0.9.8_380819f_RELEASE.zip`；包内 `Contents/Resources/LICENSE` 为 BSD 3-Clause（Copyright 2021 FireWolf @ FireWolf Pl.）。
- `RealtekCardReaderFriend.kext` 1.0.5：来自 `0xFireWolf/RealtekCardReaderFriend` tag `v1.0.5` 的 `RealtekCardReaderFriend_1.0.5_fd3ac4b_RELEASE.zip`；包内许可同为 BSD 3-Clause。

以上说明只记录可核对的事实，不构成对所有 EFI 组件统一许可的声明，也不构成再分发授权。公开、再分发或用于其他项目前，必须逐项核对上游来源与许可。
