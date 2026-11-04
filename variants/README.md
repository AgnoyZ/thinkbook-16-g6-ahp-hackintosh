# 历史对照与实验配置

以下配置包含历史诊断节点和明确标注的未验证实验，不是同时启用的配置；只使用一个 config.plist，并先恢复自己的机器唯一标识。
每个配置都引用仓库 EFI 中的组件，未启用的新增文件不会自动加载。

| 目录 | 相对历史阶段 | 用户反馈/边界 |
| --- | --- | --- |
| ec-recovery | 早期 EC 修复，原高分辨率 | 可进入 Recovery；内置键盘、触控板驱动未启用 |
| low-resolution | EC 基础上改为 1366x854 | 日志确认生效，卡顿无明显改善；其他输入驱动仍禁用 |
| keyboard-only | 增加 PS/2 控制器与键盘 | 内置键盘可用、不连跳；I2C 仍禁用 |
| touchpad-polling | 增加 I2C 驱动和轮询参数，无 TPDF ACPI 补丁 | 触控板尚不能移动，是修复前对照 |
| ax210-tahoe | 当前主 EFI 上仅启用 AirportItlwm-Tahoe，限定 Darwin 25.x | 新增未验证实验；主 EFI 和蓝牙不变，见目录说明及 AX210-WIFI |
| ax210-bluetooth-official | 当前主 EFI 上仅切换并启用官方 Intel 2.4.0 + BlueToolFixup 2.7.2，限定 Darwin 25.x | 未验证蓝牙实验；Wi-Fi 保持禁用，不混用 Tahoe 2.5.2 分支，见 AX210-BLUETOOTH |
| 主 EFI/OC/config.plist | 当前为 2026-11-02 Tahoe 测试构建，保留 TPDF 精确修复 | 此 Tahoe 构建未实机验证；此前 Sonoma 触控板移动已确认，见主 README |

不要以历史配置覆盖当前工作版本后期待保留后续修复。回退优先使用自己的完整个人 EFI 备份。
