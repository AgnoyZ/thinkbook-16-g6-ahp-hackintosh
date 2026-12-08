# ThinkBook 16 G6+ AHP 黑苹果实验 EFI

> 状态截至 2026-12-02：`EFI/` 已同步自本机现网运行的 macOS Tahoe 26.7.2（Build 25G332，Darwin 25.6.0）EFI，Radeon 780M NullArc 图形栈已在本机实机工作。
> 仓库副本已清空全部 SMBIOS 标识（序列号、MLB、UUID、ROM）。部署前必须填写自己的标识，不能原样覆盖个人启动配置。
> 睡眠/休眠、外接显示、硬件视频编解码、FairPlay 等仍未验证，见“工作与限制”。

## 设备与系统

- 联想 ThinkBook 16 G6+ AHP（`21LG`）；AMD Ryzen 7 8845H（Hawk Point，8C/16T）；AMD Radeon 780M（`1002:1900`，rev `0x00cc`）；Intel AX210 Wi-Fi/蓝牙；CSO1615 `2560x1600 @ 120 Hz` 内屏；ELAN06FA I2C Precision Touchpad；Realtek RTL8111 以太网。
- macOS Tahoe 26.7.2（`25G332`）/ Darwin 25.6.0，安装在内置 NVMe APFS。
- OpenCore 1.0.8 DEBUG（`DBG-108-2026-09-27`，与官方 1.0.8 DEBUG 发布二进制逐字节一致），OpenCanopy `Acidanthera\GoldenGate` 图形选择器，`Timeout=3`，`UIScale=1`。
- SMBIOS 为 `MacBookPro16,1`；个人序列号、MLB、UUID、ROM 只存在于本机 EFI，不在仓库中。

## 目录

- `EFI/`：2026-12-02 本机实机运行的 Tahoe 26.7.2 + Radeon 780M NullArc 基线，已脱敏。
- `variants/`：历史诊断节点与 2026-11-04 AX210 单项对照配置；当前主 EFI 已直接启用 Wi-Fi 和蓝牙，这些目录只作历史参考。
- `tools/validate_repository.py`：离线 plist、标识、依赖引用、AML 校验和、Mach-O 架构、kext 冲突、固定哈希、OpenCore 二进制与仓库卫生检查。
- `tools/test_validate_repository.py`：上述检查的回归测试。
- `docs/STATUS.md`：按日期记录的实机状态与验证边界。
- `docs/COMPONENTS.md`：当前 `config.plist` 的 Kernel/Add、ACPI、UEFI 驱动、DeviceProperties 与 boot-args 清单。
- `docs/GPU-SUPPORT.md`：780M NullArc 的实机证据、EFI 与 macOS 用户态边界及剩余限制。
- `docs/AX210-WIFI.md`、`docs/AX210-BLUETOOTH.md`：AX210 驱动的来源、哈希、验证与回退说明。
- `docs/DIAGNOSTICS.md`：诊断采集的隐私边界。
- `scripts/collect-input.sh`：本地只读诊断采集脚本。

## 工作与限制

| 项目 | 状态 |
| --- | --- |
| 内屏显示 | 实机工作：CSO1615 `2560x1600 @ 120.00 Hz`，`1280x800 HiDPI` |
| Radeon 780M 图形 | 实机工作：Metal 3，4 GB VRAM（High-UMA），零拷贝 framebuffer，PM 活跃 |
| Wi-Fi | 实机工作：`AirportItlwm-Tahoe.kext` 2.4.0，原生 AirPort，接口 `en1` |
| 蓝牙 | 实机工作：Intel Tahoe 2.5.3 三件套 + `ExtendBTFeatureFlags=true`，控制器已开启 |
| 以太网 | 实机工作：`RealtekRTL8111.kext`，接口 `en0` |
| 音频 | 实机工作：Built-in Output、Built-in Microphone、Built-in Line-In |
| 键盘 / 触控板 | 实机工作：VoodooPS2 2.3.8 + VoodooI2C 2.9.1 + `SSDT-TPDF` 精确补丁 |
| USB | 实机工作：USBToolBox + 21LG 13 端口 `UTBMap` + `ItlXhciKick` 1 ms xHCI kick |
| 电池 / EC / NVMe | 实机工作：VirtualSMC、SMCBatteryManager、`SSDT-EC-ThinkBook`、NVMeFix |
| 关机（S5） | 未解决：能进入 S5 并断电，但 macOS 关机后会立即自动上电；`_PTS(5)` `PWDE` patch 已应用但未消除问题（Item #41）。离线 `_PRW` 抑制实验见 `variants/prw-s5-suppression` |
| 睡眠 / 休眠（S3/S0ix） | 未验证 |
| 外接 HDMI / USB-C 显示 | 未验证 |
| 硬件视频解码 / 编码（VCN） | 未验证 |
| FairPlay / Apple DRM 播放 | 未验证 |
| 复杂 Metal 计算边界 | 上游 nullarc 仍在开发，未做完整验证 |
| AirDrop / AWDL / WPA3-only | AirportItlwm 不支持或未验证 |

## EFI 与 macOS 系统组件边界

**EFI 内（本仓库同步）**：`PhxBringup.kext` 1.0.0（build 34 `E3`，UUID `4A5DC6E3`）、`PhxCPPC.kext` 1.0.2（nullarc #21 AMD CPPC/EPP sysctls，UUID `C21B84A9`）、`ThinkBookPanelEDID.kext` 1.0.0（CSO1615 EDID）、`BrightnessKeys.kext` 1.0.4、`SSDT-PNLF.aml`、`SSDT-BFCOPY.aml` 与 build34 ACPI patch、`DeviceProperties`（`phx-edid`、`phx-legacy-boot`）以及 `boot-args` 中的 `phxdebug=1 phx780m=1 phx_uma_vram=2`。

**不在 EFI 内，必须在 macOS 系统中按 nullarc 指南另行安装**：`PhxAccel.kext`（通过 AuxKC 加载）、`/Library/GPUBundles/NVMTLDriver.bundle`、Mesa RADV Vulkan 库、GPU 固件 / `mesboot`，以及可选的电源持久化 LaunchDaemon `/Library/LaunchDaemons/local.nullarc.phx-power-tune.plist`。

只启用 `PhxBringup.kext` 不等于完成图形加速安装；仓库不包含上述 macOS 用户态组件，也不包含 Apple 系统文件。

## 安全边界

当前为 Tahoe + NullArc 实验配置，启用了 `csr-active-config=7F080000`、`amfi=0x80`、`amfi_get_out_of_my_way=0x1`、`-amfipassbeta`、`SecureBootModel=Disabled` 和 `AMFIPass.kext`。这些设置降低系统完整性保护，不能视为安全的日常生产配置。

## 部署前

1. 保存实际可启动的完整个人 EFI；仓库同步不等于已经备份实际启动分区。
2. 填写自己的 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`；仓库对应字段为空或零值。
3. 运行离线检查：

   ```sh
   python3 tools/validate_repository.py
   python3 -m unittest discover -s tools -p 'test_*.py' -v
   git diff --check
   ```

4. 再用与实际 OpenCore 构建匹配的 `ocvalidate` 校验个人副本；仓库检查不代替 `ocvalidate` 或实机测试。
5. 只部署到确认过型号与容量的启动分区，结构为根目录 `EFI/BOOT` 与 `EFI/OC`；不覆盖内置 Windows EFI，不抹盘，不自动 Reset NVRAM。
6. 出问题时恢复测试前的完整个人 EFI，不要用关闭更多安全机制代替排查。

## 同步和隐私

每个完成的修改批次都同步 GitHub：更新说明、脱敏校验、提交、推送、核对远端。已验证基线与未验证实验分开记录；推送失败必须明确报告，不把本地提交当成远端成功。
不上传原始诊断、OpenCore 日志、照片、原始固件/DSDT、个人配置、系统镜像、凭据或唯一机器标识。第三方许可见 `THIRD_PARTY_NOTICES.md`。
