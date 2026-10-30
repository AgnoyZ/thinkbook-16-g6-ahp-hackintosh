# ThinkBook 16 G6+ AHP 黑苹果实验 EFI

> 实验存档，不是安装成功或完整硬件支持的承诺。状态截至 2026-10-30。
> **用户已确认进入 macOS Recovery，但界面非常卡；尚未确认完成安装。**
> 仓库配置已移除 SMBIOS 唯一标识，不能当作原始个人配置直接覆盖使用。

## 设备与安装目标
- 联想 ThinkBook 16 G6+ AHP，型号 21LG。
- AMD Ryzen 7 8845H，Radeon 780M 核显。
- 日志内核为 Darwin 23.6.0，当前测试为 macOS Sonoma Recovery。
- 计划将 macOS 安装到 HIKSEMI 256GB 外置 USB SSD，而非内置 Windows 盘。
- 内置 YMTC 1TB NVMe Windows 启动分区不属于部署目标。

## 目录
- `EFI/`：基于已能进入 Recovery 的 EC 测试版，保持原有高分辨率设置。
- `EFI/OC/ACPI/SSDT-EC-ThinkBook.dsl`：本机路径适配的补丁源文件。
- `variants/low-resolution/config.plist`：仅将分辨率改为 1366x854 的可选测试配置；尚无效果反馈。
- `docs/STATUS.md`：实测边界与排障过程。
- `docs/COMPONENTS.md`：随附组件与启用状态。
- `THIRD_PARTY_NOTICES.md`：第三方文件归属与分发边界。

## 已验证与未验证
| 项目 | 状态 |
| --- | --- |
| OpenCore 进入 Sonoma 内核 | 已由日志确认 |
| 新 EC 补丁注入 | 已由日志确认 |
| 进入 Recovery 界面 | 用户已确认 |
| Recovery 流畅度 | 用户报告严重卡顿，未解决 |
| macOS 安装完成 | 未验证 |
| 780M 图形加速 | 未验证，当前图形驱动未启用 |
| 内置键盘 / 触控板 | I2C、PS/2 驱动当前禁用，需外接输入设备 |
| 音频、无线、蓝牙、睡眠 | 未完成验证 |

## 关键配置
真实 EC 路径经 Windows PnP 与本机 DSDT 核对为 `\_SB.PCI0.LPC0.EC0`。
新增 `SSDT-EC-ThinkBook.aml` 在 `PCI0.LPC0` 下添加仅 Darwin 可见的假 EC；不关闭、不重命名真实 EC0。
旧参考配置中指向 `PCI0.SBRG` 的 `SSDT-EC.aml` 仍保持禁用，不应混用。

`USBToolBox.kext` 与 `UTBDefault.kext` 已启用，作为临时 USB 方案。
`UTBMap.kext`、`USBPorts.kext` 仍禁用，不应把随附参考映射视为本机定制结果。
`RDNA3Driver.kext` 与 `NootedRed.kext` 仍禁用；文件存在不代表已适配或提供加速。
源码配置使用调试输出及降低系统安全限制的实验参数，不能视为安全的日常生产配置。

## 使用前必须完成
1. 备份自己的、已经能启动的完整 EFI。
2. 检查 `PlatformInfo/Generic`；自行配置属于自己的 `SystemSerialNumber`、`MLB`、`SystemUUID` 和 `ROM`。
   仓库内这些项目为空或占位零值，禁止复制他人的标识。
3. 使用与 OpenCore 版本匹配的 ocvalidate 检查配置；本次归档尚未执行 ocvalidate。
4. 只部署到确认过型号与容量的外置盘 EFI 分区，不要误写 Windows EFI。
5. 目录结构应为启动分区根目录下 `EFI/BOOT` 和 `EFI/OC`，不要嵌套成 `EFI/EFI`。
6. 不要抹整块外置盘：测试介质的 EFI、Recovery 与拟安装分区位于同一设备。

## 低分辨率对照
确认主配置可以启动后，将自己配置好的唯一标识同步到可选配置，再单独替换 `EFI/OC/config.plist`。
该版本唯一功能变化是 `UEFI/Output/Resolution: Max -> 1366x854`。
它不提供显卡加速，也不保证 Recovery 沿用该分辨率；尚未验证性能改善。
保留 `SSDT-EC-ThinkBook.aml`，不要同时改其他驱动、接口或 BIOS 设置。

## 隐私与恢复
本仓库不包含 OpenCore 运行日志、屏幕照片、原始 DSDT、个人配置备份或 macOS 安装镜像。
平台唯一标识及蓝牙控制器信息已从发布配置中清除。
本地原始测试包未修改；仓库为独立副本。
第三方组件的许可归各自作者所有；本仓库不为其重新授权，详见 THIRD_PARTY_NOTICES.md。
