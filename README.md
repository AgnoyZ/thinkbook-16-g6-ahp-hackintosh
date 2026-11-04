# ThinkBook 16 G6+ AHP 黑苹果实验 EFI

> 状态截至 2026-11-03：`EFI/` 已切换为 2026-11-02 的 Tahoe 26 测试构建（启用 PhxBringup 与 RealtekRTL8111，AX210 四件套与显卡驱动保持禁用）。
> **该构建尚未在本次同步中做实机启动验证；此前用户确认的是 Sonoma Recovery 基线。**
> USB 外设异常、磁盘服务超时和完整安装均未解决。仓库配置已移除机器唯一标识，不能原样覆盖个人启动配置。

## 设备与目标
- 联想 ThinkBook 16 G6+ AHP（21LG），Ryzen 7 8845H / Radeon 780M。
- 当前采集内核为 Darwin 23.6.0（23G93），macOS Sonoma Recovery。
- 安装目标为 HIKSEMI 256GB 外置 USB SSD；不修改内置 Windows 盘的 EFI。

## 目录
- `EFI/`：2026-11-02 Tahoe 26 测试构建的脱敏副本；含 PhxBringup 与 RealtekRTL8111，启动结果待实机验证。
- `EFI/OC/ACPI/SSDT-TPDF.dsl` / `.aml`：本机触控板局部状态方法补丁，必须配合 config 中的精确重命名。
- `variants/`：EC、低分辨率、内置键盘、修复前 I2C 轮询历史对照；见各目录和 `variants/README.md`。
- `scripts/collect-input.sh`：64 项、10 阶段的本地 Recovery 诊断采集脚本。
- `tools/validate_repository.py`：离线 plist、依赖引用、标识清理、AML 校验检查。
- `docs/STATUS.md`、`docs/COMPONENTS.md`：实测状态与组件启用列表。
- `docs/DIAGNOSTICS.md`：采集、挂载排查及隐私边界。
- `docs/GPU-SUPPORT.md`：780M 实验驱动支持核查、来源及本机未验证边界。
- `variants/ax210-tahoe/`、`docs/AX210-WIFI.md`：AX210 / Tahoe 无线实验配置，已核实 laobamac alpha 7204c69 发布包，仅在实验配置中启用 Wi-Fi；主配置和蓝牙保持不变。
- `variants/ax210-bluetooth-official/`、`docs/AX210-BLUETOOTH.md`：官方 Intel 蓝牙 2.4.0 + BlueToolFixup 2.7.2 的独立 Tahoe 实验，主配置与原 Wi-Fi 实验不变。
- `AGENTS.md`：每次修改必须校验、提交、推送并确认结果的项目规则。

## 实测边界
| 项目 | 状态 |
| --- | --- |
| 进入 Recovery、EC 补丁 | 用户确认；日志支持 |
| 内置键盘 | 用户确认可用，单次按键不连跳 |
| ELAN06FA 触控板 | 用户确认指针移动非常流畅、实体按压点击正常；TPDF、Precision Touchpad、Apple Multitouch 驱动链已出现 |
| 触控板模式 | I2C 轮询；双指滚动尚未测试，轻点点击、其他手势和唤醒未验证 |
| 外接 USB 键鼠 | 用户确认外接鼠标特别卡，与流畅的触控板形成对照；USB 键盘最新状态未确认；日志仍见 HID 服务超时 |
| HIKSEMI 外置盘 | 能识别、手动挂载并写入诊断；仍有 UAS 请求中止及 diskutil list 超时 |
| 低分辨率 | 1366x854 已生效，但用户未观察到卡顿改善 |
| 780M 图形加速 | 本机尚无成功证据；当前 EFI 仅启用 nullarc 的 PhxBringup 辅助驱动，RDNA3Driver、NootedRed 仍禁用，见 GPU-SUPPORT |
| Tahoe 26 测试构建（当前 EFI） | 2026-11-02 打包；PhxBringup 与 RealtekRTL8111 启用，AX210 四件套、显卡驱动禁用；本次未做启动验证 |
| 安装、网络、音频、蓝牙、睡眠 | 未完成验证 |

## 当前补丁和驱动
真实 EC 为 `\_SB.PCI0.LPC0.EC0`；`SSDT-EC-ThinkBook.aml` 仅为 Darwin 添加假 EC，保留真实 EC0。
PS/2 只启用控制器和键盘插件，PS/2 Mouse、Trackpad 与其 VoodooInput 副本保持禁用。
I2C 启用 Services、控制器、其 VoodooInput 和 HID；GPIO 仍禁用，保留 `-vi2c-force-polling`。

`SSDT-TPDF.aml` 配合唯一 33 字节 DSDT 匹配，将本机 TPDF 的 `_STA` 重命名为 `XSTA`。
Darwin 下仅绕过 TPDF 的 Windows TPOS 条件，仍要求原有 TPID=6；其他系统执行原方法。
该补丁不是通用机型方案；BIOS/ACPI 变化后必须重新核对。不能单独复制 AML 或单独启用重命名。

USBToolBox 与 UTBDefault 是临时方案。随附 UTBMap、USBPorts 仍禁用，不代表本机已完成 USB 定制。
当前实验启动参数降低了部分安全限制，不能视为安全的日常生产配置。

2026-11-02 构建新增：`PhxBringup.kext`（nullarc 0.3.0-alpha 辅助驱动，MinKernel 25.0.0）与 `RealtekRTL8111.kext` 启用；`AirportItlwm-Tahoe`、`IntelBluetoothFirmware-Tahoe`、`IntelBTPatcher-Tahoe`、`BlueToolFixup-Tahoe` 随包提供但禁用；`RDNA3Driver`、`NootedRed` 仍禁用。
启动参数改为 `amfi_get_out_of_my_way=0x1` 并加入 `phxdebug=1`，启动菜单分辨率改为 `Max`。只启用 PhxBringup 不等于 nullarc 图形驱动已完成安装，详见 GPU-SUPPORT。

## 部署前

AX210 首次测试使用独立的 [`variants/ax210-tahoe/`](variants/ax210-tahoe/)，仅适用于 Tahoe 26.x / Darwin 25.x。现有 `AirportItlwm-Tahoe.kext` 已与指定 RELEASE 资产逐文件核对，无需再次下载或替换；不需要 HeliPort，不包含蓝牙启用。尚未实机验证，安装、限制和回退见 [`docs/AX210-WIFI.md`](docs/AX210-WIFI.md)。

蓝牙另用 [`variants/ax210-bluetooth-official/`](variants/ax210-bluetooth-official/) 测试：只启用官方 Intel 固件、IntelBTPatcher 和 BlueToolFixup，Wi-Fi 保持禁用，且不混用保留的 Tahoe 2.5.2 分支。安装、依赖与回退见 [`docs/AX210-BLUETOOTH.md`](docs/AX210-BLUETOOTH.md)。

1. 保存实际可启动的完整个人 EFI；仓库同步不等于已经备份实际启动分区。
2. 配置自己的 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`；仓库对应字段为空或零值。
3. 运行 `python tools/validate_repository.py`，再用匹配 OpenCore 版本的 ocvalidate 校验；2026-11-04 已比对确认当前二进制为官方 OpenCore 1.0.8 DEBUG，并用同包 ocvalidate 校验主配置、AX210 Wi-Fi 及官方蓝牙实验配置，均无错误。这不代替个人部署副本的校验或实机测试。
4. 只部署到确认过型号与容量的外置启动分区，结构为根目录 `EFI/BOOT` 与 `EFI/OC`。
5. 不抹整块外置盘，不动 Windows EFI，不自动 Reset NVRAM；测试出问题恢复个人备份。

## 同步和隐私
每个完成的修改批次都同步 GitHub：更新说明、脱敏校验、提交、推送、核对远端。
已验证基线与未验证实验分开记录；推送失败必须明确报告，不把本地提交当成远端成功。
不上传原始诊断、截图、DSDT、个人配置、系统镜像或凭据。第三方许可见 `THIRD_PARTY_NOTICES.md`。
