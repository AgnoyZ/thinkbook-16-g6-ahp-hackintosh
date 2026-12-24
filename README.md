# ThinkBook 16 G6+ AHP 黑苹果实验 EFI

> 状态截至 2026-12-24：`EFI/` 为 **Wave 18A / NullArc v0.13.0 + Item 267/268/271 实机验收版**——`PhxBringup.kext` 1.0.0（UUID `2B1E2E5B`，`kKextBuild=36`，256 项 OID 表、实机 181/256 OID 在线；保留 2 个只读 SMU13 STAPM、5 个只读 SMU13 ThrottlerStatus 与 Item 267 新增的 9 个只读 SMU13 STT sysctl；Item 268 新增 12 KiB 静态日志环、无需 `phxdebug=1` 的 root-only selector 114 op 1 读取、`Refusal::Pt` 页表拒绝计数与 `Space::prepareRange` 夹紧修复；GFXOFF 默认关闭；自 2026-12-23 20:04:14 CST 重启起经 Wave 16/17/17B/18A 实机稳定运行）、`SMCPhxSensor.kext` 1.2.1（UUID `C2B91AF3`，0 `wrmsr`，4 字节 `flt ` `PCPG`/`PG0R`，`TG0D`/`TG0P`，双 ThinkBook EC 风扇 `FNum=2`、空闲 0 RPM 稳定）、`PhxCPPC.kext` 1.0.4（UUID `48ED9675`，nullarc PR #222；运行时 ACPI PMF 守卫 `VPC0.DYTC` + `ALIB(0x0C)`，缓存 `dytc_status`，严格 OEM DYTC 模式白名单 `{1=DUAP, 2=DUPF, 3=DUBT}`）、`NMTrust.kext` 1.0.0（UUID `E5E800F4`）；OpenCore 1.0.8 RELEASE、`Misc.Debug.Target=0`、RTS522A 读卡器、11 个 SMC 键与双风扇在线；`boot-args` 不含 `phxdebug=1`，SIP 收窄为 `0x803`。Stage 3 重启后只读验收 **PASS**：9 个 STT sysctl 与 60 s 波形、`phx_log_dump` `PHL1` 日志环（`--max <= 21`）、8 项故障计数全 0、`WindowServer` PID 204 稳定；Wave 18A 重启后 780M 实机验收 **PASS**：32/32 runs、64/64 gates、0 faults。用户态 `NVMTLDriver` 31D420D2、`libnullarc_air_nir` E9C202C9、`PhxAccel` 0.3 FCEA4C07、`NMTrustList` 不在本 EFI 仓库内。详见 `docs/STATUS.md`。
> 仓库副本已清空全部 SMBIOS 标识（序列号、MLB、UUID、ROM）。部署前必须填写自己的标识，不能原样覆盖个人启动配置。
> 本分支另含 Darwin 专用的 `SSDT-DYTC-50W`（355 字节纯净 pre-ALIB 版本，`820a095a…dcec70`，2026-12-23 重启后实机确认在线；开机调用 `DYTC(0x000FB001)` + `DYTC(0x00105001)` 进入 `DUAP`，不含非 OEM `ALIB(0x0C)`/`PLVL` 包）与一条精确 SSDT `DINI→XINI` 重命名补丁。Item 267 实机 A/B 根因：DUAP 的 OEM STT 参数集导致 `StapmCurrentLimit` 锯齿与 `SPL=1`；`DUPF`（65W OEM 表，`reassert=2`）完全消除该现象，现通过 `phx-power-tune` 的 `DYTC_BOOT_MODE=dupf` 在开机时单次应用并持久化（`CPPC_MAX/EPP=160/160`、`CPPC_BOOST=1`、`PMF_WATCH_WRITE=0` 不变）；`reassert=1` 为已验证回退路径。
> 睡眠/休眠、外接显示、硬件视频编解码、FairPlay 等仍未验证，见“工作与限制”。

## 设备与系统

- 联想 ThinkBook 16 G6+ AHP（`21LG`）；AMD Ryzen 7 8845H（Hawk Point，8C/16T）；AMD Radeon 780M（`1002:1900`，rev `0x00cc`）；Intel AX210 Wi-Fi/蓝牙；Realtek RTS522A（`10ec:522a`）SD 读卡器；CSO1615 `2560x1600 @ 120 Hz` 内屏；ELAN06FA I2C Precision Touchpad；Realtek RTL8111 以太网。
- macOS Tahoe 26.7.2（`25G332`）/ Darwin 25.6.0，安装在内置 NVMe APFS。
- OpenCore 1.0.8 **RELEASE**（`OpenCore-1.0.8-RELEASE.zip`，`BOOTx64.efi`、`OpenCore.efi` 与三个 OpenCore 驱动均取自该发布包），`Misc.Debug.Target=0` 关闭屏幕/文件调试日志；OpenCanopy `Acidanthera\GoldenGate` 图形选择器，`Timeout=3`，`UIScale=1`。
- SMBIOS 为 `MacBookPro16,1`；个人序列号、MLB、UUID、ROM 只存在于本机 EFI，不在仓库中。

## 目录

- `EFI/`：Wave 18A / NullArc v0.13.0 实机验收的 OpenCore 1.0.8 RELEASE 版（Tahoe 26.7.2 + Radeon 780M NullArc + RTS522A 读卡器 + SMCPhxSensor），已脱敏，不含任何禁用 Kernel/ACPI 条目。
- `EFI/OC/ACPI/SSDT-DYTC-50W.dsl` / `.aml`（355 字节，SHA-256 `820a095a…dcec70`）：Darwin 专用开机功耗解锁——先调用改名后的 `XINI`，再执行 `DYTC(0x000FB001)` + `DYTC(0x00105001)` 进入 `DUAP`（AC 50W SPL / 50W sPPT / 65W fPPT），复用固件原生 `VPC0.DYTC`，不直接写 EC、不发送非 OEM `ALIB(0x0C)` 包（Item 267 RCA 确认 tag `0x05/0x06/0x07` 非 CB-01 OEM 路径且对 `StapmCurrentLimit` 无持续影响，已移除 425 字节版本的 17 字节 `PLVL` 包；355 字节版本已于 2026-12-23 22:19:52 CST 重启后实机验收在线）。必须配合 `config.plist` 中那条 `TableSignature=SSDT`、`OemTableId=CB-01   ` 的精确 `DINI→XINI` 重命名补丁。本机 `Fn+Q` 不产生 EC `_Q3E` 查询，因此不包含 `_Q3E` 处理器或对应补丁；DUAP 的 STT 锯齿由 `phx-power-tune` 开机单次 `DUPF`（`DYTC_BOOT_MODE=dupf` → `reassert=2`）解决，不改动本表。
- `variants/`：历史诊断节点与 2026-11-04 AX210 单项对照配置；当前主 EFI 已直接启用 Wi-Fi 和蓝牙，这些目录只作历史参考。
- `tools/validate_repository.py`：离线 plist、标识、依赖引用、AML 校验和、Mach-O 架构、kext 冲突、固定哈希、OpenCore RELEASE 二进制与仓库卫生检查。
- `tools/test_validate_repository.py`：上述检查的回归测试。
- `tools/stage_efi_deploy.py`：Stage 2 离线部署助手（默认 dry-run），保留 live SMBIOS、写入 6 字节 `ROM`、拒绝任何 `boot-args` 漂移、部署前备份并生成 `rollback-efi.sh`。
- `tests/test_stage_efi_deploy.py`：部署助手的离线单元测试（不接触真实 ESP/NVRAM）。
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
| Wi-Fi | 实机工作：`ForbiddenItlwm.kext` 0.7.0 + `BTLEAdvFixup.kext` 0.9.13，AWDL/AirDrop（ch149 @ 80 MHz），接口 `en1` |
| 蓝牙 | 实机工作：IntelBluetoothFirmware 2.5.3 + BlueToolFixup 2.7.2 + BTLEAdvFixup 0.9.13（`IntelBTPatcher` 禁用）+ `ExtendBTFeatureFlags=true` |
| 以太网 | 实机工作：`RealtekRTL8111.kext`，接口 `en0` |
| 音频 | 实机工作：Built-in Output、Built-in Microphone、Built-in Line-In |
| 键盘 / 触控板 | 实机工作：VoodooPS2 2.3.8 + VoodooI2C 2.9.1 + `SSDT-TPDF` 精确补丁 |
| USB | 实机工作：USBToolBox + 21LG 13 端口 `UTBMap` + `ItlXhciKick` 1 ms xHCI kick |
| 电池 / EC / NVMe / 关机 | 实机工作：VirtualSMC、SMCBatteryManager、`SSDT-EC-ThinkBook`、NVMeFix、S5 `_PTS(5)` 补丁 |
| CPU 温度 / 功耗 / 风扇 | 实机工作：`SMCPhxSensor.kext` 1.2.1（`C2B91AF3`，0 `wrmsr`），`TC0D/E/F/P`、`TG0D/TG0P`、`PCPC/PCPT/PSTR` 与 4 字节 `flt ` `PCPG/PG0R` 共 11 键在线，`FNum=2`（`F0Ac`/`F1Ac` `fpe2`，空闲 0 RPM 稳定），Wave 14C 验收、Wave 14E 沿用 |
| 性能模式（开机 DYTC） | 实机工作：355 字节 `SSDT-DYTC-50W` 开机解锁 `DUAP`（2026-12-15 验证 50W、全核 4.14–4.17 GHz；2026-12-23 重启后确认纯净 355B 表在线）。Item 267 实机 A/B 根因：DUAP 的 OEM STT 参数集（`XSMU = [50000, 387, 455, 3832, 8960]`）导致 `StapmCurrentLimit` 锯齿（50→8–40→50W）与 `SPL=1`，`skin_temp` 约 43°C；移除 `PLVL` 不能解决。`DUPF`（65W OEM 表，`reassert=2`）在相同负载下 41/41s 稳定 `stapm_cur=65`、`SPL=0`，现通过 `phx-power-tune` 的 `DYTC_BOOT_MODE=dupf` 开机单次应用并持久化（`CPPC_BOOST=1` / `CPPC_MAX=160` / `CPPC_EPP=160`、`PMF_WATCH_WRITE=0` 不变）；`reassert=1` 为已验证回退路径。`Fn+Q` 在本机不产生 EC `_Q3E` 查询，故不支持三档循环 |
| SD 读卡器 | 实机工作：`RealtekCardReader.kext` 0.9.8 + `RealtekCardReaderFriend.kext` 1.0.5（`10ec:522a`），Wave 3 验收 |
| 睡眠 / 休眠（S3/S0ix） | 未验证 |
| 外接 HDMI / USB-C 显示 | 未验证 |
| 硬件视频解码 / 编码（VCN） | 未验证 |
| FairPlay / Apple DRM 播放 | 未验证 |
| 复杂 Metal 计算边界 | 上游 nullarc 仍在开发，未做完整验证 |
| AirDrop / AWDL / WPA3-only | AirportItlwm 不支持或未验证 |

## EFI 与 macOS 系统组件边界

**EFI 内（本仓库同步）**：`PhxBringup.kext` 1.0.0 v2（build 36，UUID `2B1E2E5B`，Item #48 加固版 + Item #90 只读 SMU13 STAPM 遥测 `debug.phx_pm_stapm_opn_mw`/`_cur_mw`，按瓦特读取；Wave 8 起为 256 项 OID 表，Wave 9B 新增 5 个只读 SMU13 ThrottlerStatus OID，Item 271 / NullArc v0.13.0 实机 181/256 OID 在线；Item 267 新增 9 个只读 SMU13 STT sysctl：`debug.phx_pm_vdd_tdc`/`soc_tdc`/`vdd_edc`/`soc_edc`、`skin_temp`、`device_state`、`cur_temp`、`filter_alpha`、`avg_socket_mw`；Item 268 新增 12 KiB 静态日志环与 root-only selector 114 op 1（无需 `phxdebug=1`）、`Refusal::Pt` 页表拒绝计数与 `Space::prepareRange` 夹紧修复；GFXOFF 默认关闭）、`SMCPhxSensor.kext` 1.2.1（VirtualSMC 只读 CPU/GPU 温度与功耗、双风扇插件，`C2B91AF3`，0 `wrmsr`）、`PhxCPPC.kext` 1.0.4（nullarc #21/#196 + PR #222；AMD CPPC/EPP sysctls + 运行时 ACPI PMF 守卫 `VPC0.DYTC`/`ALIB(0x0C)`、缓存 `dytc_status`、严格 OEM DYTC 模式白名单 `{1=DUAP, 2=DUPF, 3=DUBT}`，`48ED9675`）、`NMTrust.kext` 1.0.0（`E5E800F4`）、`ThinkBookPanelEDID.kext` 1.0.0（CSO1615 EDID）、`RealtekCardReader.kext` 0.9.8 + `RealtekCardReaderFriend.kext` 1.0.5（RTS522A）、`BrightnessKeys.kext` 1.0.4、`SSDT-PNLF.aml`、`DeviceProperties`（`phx-edid`）以及 `boot-args` 中的 `phx780m=1 phx_uma_vram=2`（Wave 3 起不再含 `phxdebug=1`）。

**不在 EFI 内，必须在 macOS 系统中按 nullarc 指南另行安装**：`PhxAccel.kext`（0.3，UUID `FCEA4C07`，通过 AuxKC 加载）、`/Library/GPUBundles/NVMTLDriver.bundle`（UUID `31D420D2`）、`libnullarc_air_nir.dylib`（UUID `E9C202C9`）、`NMTrustList.kext`、Mesa RADV Vulkan 库、GPU 固件 / `mesboot`、`/Library/Application Support/Nullarc/phx_log_dump` CLI，以及可选的电源持久化 LaunchDaemon `/Library/LaunchDaemons/local.nullarc.phx-power-tune.plist`（`DYTC_BOOT_MODE=dupf`）。

只启用 `PhxBringup.kext` 不等于完成图形加速安装；仓库不包含上述 macOS 用户态组件，也不包含 Apple 系统文件。

## 安全边界

当前为 Tahoe + NullArc 实验配置：`csr-active-config=03080000`（SIP `0x803`，Wave 3 实机验证值）、`SecureBootModel=Disabled`，AMFI 放行由 `NMTrust.kext` 的 CDHash 允许清单承担（不再使用 `AMFIPass.kext` 与 `amfi_get_out_of_my_way` 启动参数）。这些设置仍降低系统完整性保护，不能视为安全的日常生产配置。

## 部署前

1. 保存实际可启动的完整个人 EFI；仓库同步不等于已经备份实际启动分区。
2. 仓库 `EFI/OC/config.plist` 有意保持 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM` 为空。不要手工覆盖 —— 用部署助手把 live 标识合并回去：

   ```sh
   # 默认 dry-run：只打印计划，不写目标 EFI
   python3 tools/stage_efi_deploy.py --source-efi EFI --target-efi /Volumes/EFI/EFI \
       --backup-dir /private/var/db/efi-backup --ocvalidate /path/to/matching/ocvalidate

   # 确认计划无误后再写入；--rom-mac 省略时读取 live en0 MAC
   python3 tools/stage_efi_deploy.py --source-efi EFI --target-efi /Volumes/EFI/EFI \
       --backup-dir /private/var/db/efi-backup --ocvalidate /path/to/matching/ocvalidate --apply
   ```

   助手会保留目标 EFI 的 `MLB`/`SystemSerialNumber`/`SystemUUID`、写入 6 字节 `ROM`、要求 `boot-args` 与目标配置逐字节一致、在写入前用 `plutil -lint` 与 `ocvalidate` 校验合并结果，并生成备份与可执行 `rollback-efi.sh`。
3. 运行离线检查：

   ```sh
   python3 tools/validate_repository.py
   python3 -m unittest discover -s tools -p 'test_*.py' -v
   python3 -B -m unittest -v tests/test_stage_efi_deploy.py
   git diff --check
   ```

4. 再用与实际 OpenCore 构建匹配的 `ocvalidate` 校验个人副本；仓库检查不代替 `ocvalidate` 或实机测试。本仓库当前版本为 OpenCore 1.0.8，请使用同版本 `ocvalidate`。
5. 只部署到确认过型号与容量的启动分区，结构为根目录 `EFI/BOOT` 与 `EFI/OC`；不覆盖内置 Windows EFI，不抹盘，不自动 Reset NVRAM。
6. 出问题时恢复测试前的完整个人 EFI（或执行部署助手生成的 `rollback-efi.sh --yes`），不要用关闭更多安全机制代替排查。

## 同步和隐私

每个完成的修改批次都同步 GitHub：更新说明、脱敏校验、提交、推送、核对远端。已验证基线与未验证实验分开记录；推送失败必须明确报告，不把本地提交当成远端成功。
不上传原始诊断、OpenCore 日志、照片、原始固件/DSDT、个人配置、系统镜像、凭据或唯一机器标识。第三方许可见 `THIRD_PARTY_NOTICES.md`。
