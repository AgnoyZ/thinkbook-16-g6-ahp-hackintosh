# ForbiddenItlwm + BTLEAdvFixup / Tahoe 已验收配置（Item #59 Stage 2B/2C）

本目录最初是 Stage 1 的离线实验配置，现已于 **2026-12-14 Stage 2B/2C 实机双满血验收通过**，并同步为
仓库脱敏主基线（`EFI/OC/config.plist`）。它用于把本机 Intel AX210（`pci8086,2725`）的无线栈从
`AirportItlwm-Tahoe.kext` + `IntelBTPatcher-Tahoe.kext` 切换为
[`retropineaple/ForbiddenItlwm`](https://github.com/retropineaple/ForbiddenItlwm)
`v0.7.0-beta.4` 的 `ForbiddenItlwm.kext` + `BTLEAdvFixup.kext`，以启用 AWDL / AirDrop。

> **实机验收（2026-12-14，macOS 26.7.2 `25G332`，AX210 `0x2725`）**：`ForbiddenItlwm 0.7.0` +
> `BTLEAdvFixup 0.9.13` 加载，`AirportItlwm`/`IntelBTPatcher` 禁用未加载；`BTLEAdvFixup` 的 advertising /
> scanning / randomAddress / extendedConnection **4/4** `bluetoothd` pattern 各恰好一次匹配并 patch；
> AirDrop Listener 工作在 **ch149 @ 80 MHz 极速模式**（`country learned: Yes`、`fallbacks=0`、`firmware faults=0`）；
> 780M 零拷贝 `zc_faults=0`/`uma_vram_faults=0`/`hang_kills=0`/`soft_resets=0`，`M2 REARM OK`，0 故障。
> `check_compat.sh` 第 1–7 项全绿。

> **只拿本目录当完整 EFI 使用会失败。** 本目录只提供 `config.plist`，引用仓库 `EFI/OC` 中的组件；
> 部署时请使用完整个人 EFI 的副本，替换其 `EFI/OC/config.plist`，并在副本中补入本实验的两个 kext，
> 再恢复自己的 SMBIOS 标识后重新校验。不要把本配置直接覆盖工作启动分区。

## 目标配置相对主基线的变更（最小集合）

| 变更 | 条目 | 说明 |
| --- | --- | --- |
| 禁用 | `AirportItlwm-Tahoe.kext` | 与 `ForbiddenItlwm.kext` 互斥 |
| 禁用 | `IntelBTPatcher-Tahoe.kext` | **必须禁用**；与 `BTLEAdvFixup.kext` 冲突会触发 Lilu kernel panic |
| 保持启用 | `Lilu.kext`、`IntelBluetoothFirmware-Tahoe.kext`、`BlueToolFixup-Tahoe.kext` | Tahoe 25.x 蓝牙栈 |
| 新增启用 | `BTLEAdvFixup.kext` 0.9.13 | 紧随 `BlueToolFixup-Tahoe.kext`；`Arch=x86_64`，Darwin `25.0.0–25.99.99` |
| 新增启用 | `ForbiddenItlwm.kext` 0.7.0-beta.4 | 紧随 `BTLEAdvFixup.kext`；`Arch=x86_64`，Darwin `25.0.0–25.99.99` |
| boot-args | 末尾追加 `-btleadv` | 原有 `revpatch=`、`amfi=`、`phx780m=1`、`phx_uma_vram=2`、`alcid=11` 等全部保留，无重复 |
| NVRAM | `Delete` 已含 `boot-args` | 重启时 OpenCore 会用新 `boot-args` 覆盖旧 NVRAM 值，不会丢失 `phx*`/`amfi*`/`alcid`/`revpatch` |

加载顺序：`Lilu`(0) → `IntelBluetoothFirmware-Tahoe`(40) → `BlueToolFixup-Tahoe`(42) →
`BTLEAdvFixup`(43) → `ForbiddenItlwm`(44)。

## 组件来源与校验

| 文件 | SHA-256 | 架构 |
| --- | --- | --- |
| `ForbiddenItlwm-0.7.0-beta.4-Tahoe.zip` | `62e6d50abc433e9ae453fc309e046ff63b8cce9452dada64915daddb5ce03fa8` | — |
| `BTLEAdvFixup-0.9.13-Tahoe.zip` | `1dfa5d337fa7f2b1a4845e6417c2211a6c89f9a520cf970eabeb7b99d5baca62` | — |
| `ForbiddenItlwm.kext` | `com.retropineaple.ForbiddenItlwm` 0.7.0 | x86_64（非 fat） |
| `BTLEAdvFixup.kext` | `com.retropineaple.BTLEAdvFixup` 0.9.13 | x86_64（非 fat） |

两个 zip 的 SHA-256 与官方 `SHA256SUMS.txt` 逐字符一致；解压后每个 kext 仅含
`Contents/Info.plist` 与 `Contents/MacOS/*`，无嵌套插件、无符号链接；两者均未签名（OpenCore 注入，
无需签名）。`ForbiddenItlwm` 依赖 `IO80211Family`/`IOSkywalkFamily`，`BTLEAdvFixup` 依赖
`as.vit9696.Lilu >= 1.4.7`。

离线校验（2026-12-14）：`plutil -lint` OK；自写 `plistlib` 校验全部 PASS；匹配的
OpenCore 1.0.8 DEBUG `ocvalidate` 报告 `No issues found`。该配置已在实机通过 Stage 2B/2C 双满血验收
（Wi-Fi / AirDrop / 蓝牙 pattern patch / 780M 零拷贝），并已同步为仓库主 `EFI/OC/config.plist` 的基线。

## 运维提示

- **升级 macOS 前先临时移除 `-btleadv`**，确认新系统栈与 `BTLEAdvFixup` 兼容后再恢复；避免升级后固件/栈
  变更导致蓝牙异常。
- 任何 `boot-args` 改动都必须同步更新 `phx-v2` 密封摘要（`startup-config.{m2,trial}.json` 的
  `boot_args_sha256`），否则 `phx_v2_startup.py` 会以 `hidpi-contract-digest-mismatch` 拒绝启动配置。

## 与仓库主基线的已知漂移

本配置以 2026-12-14 的 **live 现网 EFI** 为权威基线生成。仓库主 `EFI/OC/config.plist` 已同步本目录的
Wi-Fi/蓝牙/boot-args 变更，但在下列 GPU/USB 项上仍存在历史漂移；**部署时不要用仓库 config 在这些项上倒退覆盖 live**：

- live `ItlXhciKick.kext` 为 `Enabled=false`，仓库主配置为 `true`；
- live 多出 3 条 `DeviceProperties`（`PciRoot(0x1)/Pci(0x8,...)` 的 `pci-msi-flags`/`pci-msi-limit`）；
- live `NVRAM` 含 `4D1EDE05-.../UIScale`，`UEFI/Output/UIScale = -1`，仓库为 `1`；
- live `PhxBringup.kext` 可执行文件（245,280 B，`8a39307f…`）与仓库（131,936 B，`5e2f58d1…`）不同，
  且 live `Info.plist` 多一条 `com.apple.iokit.IOSurface` 依赖。该差异疑与本机 GPU/NullArc 工作相关，
  本实验不触碰、不回退这些 live 设置。

本目录 `config.plist` 已按仓库惯例清除 `SystemSerialNumber`/`SystemUUID`/`MLB`/`ROM`；
部署副本必须填写自己的 SMBIOS 标识。

## Item #84（2026-12-15）后的组件变化

仓库主基线已升级为 OpenCore 1.0.8 RELEASE 并移除了 build34 诊断组件。本目录 `config.plist` 同步删除了
`SSDT-BFCOPY.aml` 条目、`MOVE → XOVE` build34 DSDT patch 与 `phx-legacy-boot` 设备属性（`PhxBringup` v2 与
`PhxAccel` 均不读取它们），与主配置的 ACPI/DeviceProperties 保持一致；其余实验差异（ForbiddenItlwm、
BTLEAdvFixup、boot-args）保持不变。历史验收记录中的 `OpenCore 1.0.8 DEBUG ocvalidate` 指 2026-12-14 当时的构建；
当前离线校验请使用 1.0.8 RELEASE 自带的同版本 `ocvalidate`。

## 回退

测试前请完整备份个人 EFI。部署异常时优先用个人完整 EFI 还原；Stage 1 另备有一键回滚脚本说明见
证据目录中的 `STAGE1-COMPAT-AND-STAGED-EFI.md`。Stage 2B/2C 实机回滚资产位于
`/private/var/db/efi-backup-forbiddenitlwm-20261214/`（含 `rollback-efi.sh` 与 `startup-config.{m2,trial}.json.pre-btleadv`）。
