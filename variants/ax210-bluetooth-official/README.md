# AX210 官方蓝牙组件 / Tahoe 实验配置

按用户要求，使用 OpenIntelWireless/IntelBluetoothFirmware 与 acidanthera/BrcmPatchRAM 官方发布组件准备蓝牙测试。**本配置基于主 EFI，仅切换蓝牙三件套；Wi-Fi 保持禁用。** 主配置、原 Wi-Fi 实验配置与所有驱动文件不变。

| 启用条目 | 版本 | 来源 |
| --- | --- | --- |
| `IntelBluetoothFirmware.kext` | 2.4.0 | OpenIntelWireless 官方 `v2.4.0` |
| `IntelBTPatcher.kext` | 2.4.0 | 同一官方包 |
| `BlueToolFixup-Tahoe.kext` | 2.7.2 | acidanthera 官方 `2.7.2` RELEASE，内容未修改，仅沿用仓库目录名 |

三者限定 `Arch=x86_64`、Darwin `25.0.0–25.99.99`。沿用先 Lilu、再固件、IntelBTPatcher、BlueToolFixup 的顺序。Intel 2.5.2 Tahoe 分支不在此配置启用列表中，另一份 BlueToolFixup 2.7.3 仍禁用；不启用 IntelBluetoothInjector。

使用完整主 EFI 的备用外置副本，再用此配置替换该副本的 `EFI/OC/config.plist`，恢复自己的机器标识并重新校验。不要将本目录当成完整 EFI，不覆盖工作启动分区，不改 Windows EFI，不 Reset NVRAM。回退使用测试前完整个人 EFI。

当前仅完成离线校验，**没有实机确认官方 Intel 2.4.0 在本机 Tahoe 上可用**。USB 内置端口映射、实际配对、重连、音频和睡眠唤醒均待测。来源、哈希、依赖与操作说明见 [docs/AX210-BLUETOOTH.md](../../docs/AX210-BLUETOOTH.md)。
