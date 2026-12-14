# 历史对照与实验配置

以下配置包含历史诊断节点和明确标注的未验证实验，不是同时启用的配置；只使用一个 `config.plist`，并先恢复自己的机器唯一标识。
每个配置都引用仓库 EFI 中的组件；未启用的新增文件不会自动加载。

| 目录 | 相对历史阶段 | 用户反馈/边界 |
| --- | --- | --- |
| ec-recovery | 早期 EC 修复，原高分辨率 | 可进入 Recovery；内置键盘、触控板驱动未启用 |
| low-resolution | EC 基础上改为 1366x854 | 日志确认生效，卡顿无明显改善；其他输入驱动仍禁用 |
| keyboard-only | 增加 PS/2 控制器与键盘 | 内置键盘可用、不连跳；I2C 仍禁用 |
| touchpad-polling | 增加 I2C 驱动和轮询参数，无 TPDF ACPI 补丁 | 触控板尚不能移动，是修复前对照 |
| ax210-tahoe | 2026-11-04 历史配置：当时主 EFI 仅启用 AirportItlwm-Tahoe，限定 Darwin 25.x | 历史 Wi-Fi 单项对照；当前主 EFI 已直接启用 Wi-Fi，见 AX210-WIFI |
| ax210-bluetooth-official | 2026-11-04 历史配置：当时主 EFI 切换并启用官方 Intel 2.4.0 + BlueToolFixup 2.7.2，限定 Darwin 25.x | 历史蓝牙单项对照；当前主 EFI 使用 Tahoe 2.5.3 栈，此目录保留为官方 2.4.0 回退参考，见 AX210-BLUETOOTH |
| forbiddenitlwm-tahoe | 2026-12-14 Stage 2B/2C 已验收：ForbiddenItlwm 0.7.0 + BTLEAdvFixup 0.9.13，禁用 AirportItlwm-Tahoe 与 IntelBTPatcher-Tahoe，限定 Darwin 25.x | 实机双满血通过（AX210 `0x2725`、macOS 26.7.2 `25G332`、AirDrop ch149 @ 80 MHz、780M 零拷贝 0 故障）；已同步为主基线，见目录 README |
| 主 `EFI/OC/config.plist` | 2026-12-14 本机现网 macOS Tahoe 26.7.2 + ForbiddenItlwm 0.7.0 + BTLEAdvFixup 0.9.13 + Radeon 780M NullArc 基线 | 已实机验收；仓库副本已脱敏，部署前必须填写自己的 SMBIOS |

`ax210-tahoe` 与 `ax210-bluetooth-official` 是 2026-11-04 的单项对照配置，不是当前主配置的替代品。当前主 EFI 已使用 ForbiddenItlwm + BTLEAdvFixup（Wi-Fi/AirDrop）与 Tahoe 蓝牙栈；若要使用这两个历史配置，应按各自 README 恢复到独立的个人副本，不要把历史配置覆盖到当前工作 EFI。

不要以历史配置覆盖当前工作版本后期待保留后续修复。回退优先使用自己的完整个人 EFI 备份。
