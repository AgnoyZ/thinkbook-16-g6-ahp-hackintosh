# Radeon 780M 支持核查

## 2026-12-21：Wave 9B / NullArc v0.11.0 候选实机基线（延续 2026-12-02 Radeon 780M NullArc 加速现状）

本机 Lenovo ThinkBook 16 G6+ AHP（`21LG`，Ryzen 7 8845H，Radeon 780M `1002:1900` rev `0x00cc`）已安装并运行 macOS Tahoe 26.7.2（Build `25G332`，Darwin 25.6.0）。2026-12-21 Wave 9B / NullArc v0.11.0 候选实机验收使用 nullarc 的 `PhxBringup.kext` 1.0.0 v2（`kKextBuild=36`，UUID `3D16E706-5862-353A-A7DF-1F43353C160E`，二进制 SHA-256 `45ece138…606ed0`，256 项 OID 表、实机 139/256 OID 在线，新增 5 个只读 SMU13 ThrottlerStatus OID，并保留两个只读 SMU13 STAPM sysctl），并与 `PhxCPPC.kext` 1.0.2（nullarc #21 AMD CPPC/EPP sysctls，UUID `C21B84A9`）、`NMTrust.kext` 1.0.0（UUID `E5E800F4`）配合；`SMCPhxSensor.kext` 1.0.0 沿用 UUID `5425B172-CAFB-32D7-846C-59A060F2F3CF`。在 macOS 侧安装 NullArc 用户态组件后取得以下实机状态。

### Wave 9B Stage S2 实机验收摘要（2026-12-21 22:47–22:59 CST）

- 源基线 `AgnoyZ/nullarc` `main` `a354477c21d0`（Wave 9A PR #178 W9-WS + #179 W9-NATIVE + #180 W9-GFXOFF）；用户态 `NVMTLDriver` UUID `C5AD9EDF-097D-3945-BDED-3E871DDD7246`、`libnullarc_air_nir.dylib` UUID `CD31CFEF`（Graphics ABI v2）不在本 EFI 仓库内。
- Gate 1（Boot / AMFI / Trust / Identity / Health Check）**PASS**：`PhxBringup.kext` UUID `3D16E706-5862-353A-A7DF-1F43353C160E` 加载、`phx-build=36`、SIP `0x803`、`boot-args` 无 `phxdebug=1`、`debug.nmtrust_hashes=9`、AuxKC 5 个 bundle ID、139/256 OID 可读、7+1 故障计数全 0、`nullarc_health_check.py --strict` 8/8 PASS。
- Gate 2（W9-WS IOSurface 根共享）**PASS**：`surface root sharing: ON (hotpath=1)`，`debug.phx_mem_ref_host=0` / `debug.phx_mem_ref_cap=0` 全程平坦，`debug.phx_mem_bytes` 819–866 MiB，`waitUntilScheduled` 3.0–3.4%，`nvmtl_vk_image_write` / `nvmtl_vk_image_destroy` 为 0。
- Gate 3（W9-NATIVE AIR→NIR G2 桥与 Present 契约）**PASS（功能性 / fail-closed）**：5 轮探针全部 11/11 场景、`4096/4096` 像素精确、0 故障；`libnullarc_air_nir.dylib` ABI v2 实际编译并缓存 4 条 `.nmisa`；本机 G2 shadow-diff 与 native present 按 fail-closed 回退 RADV，未产生 `shadow-diff[g2]: status=exact`。
- Gate 4（W9-GFXOFF SMU13 Throttler OID + `CPPC_EPP=160` A/B soak）**PARTIAL / 诚实未进入（安全项 PASS）**：5 个新 throttler OID 与 build-36 SDMA/GFXOFF 键全部可读，SDMA0 解除 halt 成功（`sdma_ok=1`），20s baseline + 30s soak 正常退出、7+1 故障计数全 0、WindowServer PID 204 稳定；因活跃桌面持续合成（`busy≈26.5%`），`gfxoff.entries_delta=0`（未连续空闲 500 ms），且内核 `edc_gfx_max_consec=4 > 2`，故 soak `pass=false`；测试后 `debug.phx_gfxoff=0` 已恢复，`PHX_GFXOFF=0` / `PHX_SDMA_UNHALT=0` 保持默认关闭。

### 实机验证结果

- 显卡识别为 `AMD Radeon 780M`，Metal 3 可用。
- 显存 4 GB，High-UMA：`phx_uma_vram=2`、`phx-fb-size=4294967296`、`phx-uma-full-bytes=3959422976`、`phx-uma-alias-matched=Yes 4096/4096`、`debug.phx_mem_cap_mb=6144`。
- 内屏 CSO1615 `2560x1600 @ 120.00 Hz`，HiDPI `1280x800`。
- 零拷贝 framebuffer：`debug.phxfb_zerocopy=1`。
- 电源管理活跃：`debug.phx_pm_mode=1`、`cg=1`、`gfxclk=800`、`phx_hang_kills=0`。
- 以上是 2026-12-02 本机运行状态，不是对所有 780M 机型或所有 Tahoe 版本的兼容性承诺。

### EFI 内的 GPU/显示组件

| 组件 | 版本/说明 |
| --- | --- |
| `PhxBringup.kext` | 1.0.0 v2，build 36（Item #48 加固版 + Item #90 SMU13 STAPM 遥测 + Wave 8 256 项 OID 表 + Wave 9B 5 个只读 SMU13 ThrottlerStatus OID），`kKextBuild=36`，UUID `3D16E706` |
| `SMCPhxSensor.kext` | 1.0.0，VirtualSMC 只读 AMD Zen 4 温度/功耗插件（`5425B172`，0 `wrmsr`） |
| `PhxCPPC.kext` | 1.0.2，nullarc #21 AMD CPPC/EPP sysctls |
| `ThinkBookPanelEDID.kext` | 1.0.0，CSO1615 EDID |
| `BrightnessKeys.kext` | 1.0.4 |
| `SSDT-PNLF.aml` | 背光设备 |
| `DeviceProperties` | `phx-edid`（`phx-legacy-boot` 已于 Item #84 移除：`PhxBringup` v2 与 `PhxAccel` 都不读取它） |
| `boot-args` | `phx780m=1 phx_uma_vram=2`（Wave 3 起不再含 `phxdebug=1`） |

### macOS 系统/用户态组件（不在 EFI 内）

以下组件必须按 nullarc 指南在 macOS 中另行安装，仓库不包含它们：

- `PhxAccel.kext`（通过 AuxKC 加载）。
- `/Library/GPUBundles/NVMTLDriver.bundle`。
- Mesa RADV Vulkan 库。
- GPU 固件 / `mesboot`。
- 可选的电源持久化 LaunchDaemon：`/Library/LaunchDaemons/local.nullarc.phx-power-tune.plist`。

“EFI 已同步”只表示上表中的内核扩展、ACPI、DeviceProperties 和 boot-args 已进入仓库；不表示 `PhxAccel`、Metal 插件或 GPU 固件已随仓库分发。

### 仍未验证/限制

- 完整系统 S3/S0ix 睡眠与休眠。
- 外接 HDMI/USB-C 显示输出。
- 硬件视频解码/编码（VCN）。
- FairPlay / Apple DRM 播放。
- 复杂 Metal 计算边界；上游 nullarc 仍在活跃开发。
- 以上结论不适用于其他 780M 机型、其他 BIOS 或其他 macOS 版本。

## 2026-10-30：历史核查记录

> 以下“结论”“本机证据”“官方项目核查”“本机下一步边界”“参照 NootedRed 自行适配”等章节是 2026-10-30 的历史记录，保留用于对照当时的 Sonoma Recovery 状态、nullarc v0.3.0-alpha 资料和开发路线判断；其中“本机尚无加速”等描述已被 2026-12-02 的实机结果取代，不应再作为当前状态引用。

## 结论
不能再笼统地把 780M 描述为没有任何加速尝试：已有公开的实验性 nullarc 项目。
但没有证据表明本机已实现加速，也不能保证目前的 Sonoma Recovery 直接加载一个 kext 就能修复。
本轮仅核查和同步文档，没有下载、安装、启用或替换显卡驱动，没有修改 EFI 或系统安全设置。

## 本机证据
- 最近实机采集为 Darwin 23.6.0 / 23G93，即当前 Sonoma Recovery；不沿用早期 Tahoe 测试的旧结论。
- IORegistry 实测显卡为 AMD 1002:1900，与 Ryzen 7 8845H / Radeon 780M 配置一致。
- 当前显示节点为 IONDRVFramebuffer，IOAccelerator 查询为空；没有当前硬件加速已工作的证据。
- 触控板指针很流畅、外接鼠标严重卡顿是用户实测，不能把该差异当成显卡加速成功或把 USB 故障全部归因于显卡。
- 仓库原有 RDNA3Driver.kext 版本 1.0.0，标识 org.luuumi.driver.RDNA3Driver，匹配项包含 0x19001002；仍保持禁用。
- 本地二进制写有“native-sonoma-tahoe-accel”等字符串，或注册表显示显卡名称，均不能单独作为实际 Metal 加速证据。

## 官方项目核查
### NootedRed
本次读取了官方 GitHub README，但官网支持页面返回 403，无法在该页面复核完整支持列表。
没有取得它支持本机 780M 的新证据；继续保持禁用，不把重新启用 NootedRed 当作已验证修复。

### nullarc
截至核查时，GitHub releases API 最新公开发布为 v0.3.0-alpha，发布日期 2026-10-21，明确标为 prerelease。
核查 main 提交：cbb08ddf517c009255a74ad0fbc2cd7e0d6fa339（2026-10-21）。

作者报告参考机器上可用的内容包括 GPU 合成内屏桌面、浏览器/应用中的 Metal 和显示器休眠后唤醒。
这属于作者报告的单机实验进展，不是本机实测，也不应改写为全机型稳定支持。
作者参考硬件为 Firebat U6C、Ryzen 7 H 255 + 780M，运行 Tahoe 26.6.2（25G83）。
安装指南列出 Phoenix/Hawk Point 的 780M/760M，PCI ID 为 1002:15bf 或 1002:1900，但明确只有 Firebat U6C 实测。
本机 8845H 的型号、BIOS和面板并未得到该项目验证；设备 ID 相同也不足以确认显示、电源管理及系统集成兼容。

安装指南要求已安装且可启动的 macOS Tahoe 26.6（实测 26.6.2）；Sonoma 等其他系统没有该指南的支持保证。
项目要求 PhxBringup.kext、PhxAccel.kext、NVMTLDriver.bundle、Mesa RADV、GPU 固件和启动服务等配套组件，而不是只启用现有 RDNA3Driver.kext。
作者明确尚未支持外接显示、硬件视频编解码和背光控制；新着色器首次编译会短暂停顿，部分后台神经网络工作仍强制用 CPU，GPU 挂起可能触发回退/重启。
安装还涉及放宽 AMFI、关闭系统级库验证，并影响 FairPlay 播放；这些不能未经评估直接套到当前工作环境。

## 本机下一步边界
1. 保留当前能启动、触控板可移动和点击的个人 EFI 基线；仓库副本已脱敏，不能原样覆盖。
2. 如用户决定做显卡实验，先单独规划 Tahoe 测试环境、空间及回退方式，再审核该发布包和安装步骤；本次不开始安装或改分区。
3. 不混用旧 RDNA3Driver 与 nullarc 栈，不因设备 ID 匹配就自动启用，不改 BIOS 来碰运气。
4. 验证必须包括实际 Metal 设备/负载、WindowServer 行为、视频及稳定性；仅名称、显存值或桌面流畅不足以定论。
5. GPU 实验与外接 USB 鼠标卡顿分开测试；目前仍优先保留可用输入和可回退启动能力。

## 一手来源
- NootedRed 官方 README：https://github.com/ChefKissInc/NootedRed（官网支持页本次返回 403）。
- nullarc 源码和项目状态（本次核查提交）：https://github.com/luuumi-dev/nullarc/tree/cbb08ddf517c009255a74ad0fbc2cd7e0d6fa339
- 安装指南及硬件要求：https://github.com/luuumi-dev/nullarc/blob/cbb08ddf517c009255a74ad0fbc2cd7e0d6fa339/docs/INSTALL.md
- 项目状态和未支持功能：https://github.com/luuumi-dev/nullarc/blob/cbb08ddf517c009255a74ad0fbc2cd7e0d6fa339/README.md
- 发布页：https://github.com/luuumi-dev/nullarc/releases/tag/v0.3.0-alpha

## 参照 NootedRed 自行适配：可行性与开发路线

2026-10-30 补充：可以借鉴其方法，但把 780M 加入设备匹配表不等于实现加速。
本节是源码级可行性判断，不是已完成驱动、工期承诺或本机运行结果。

### 本次源码证据
- NootedRed 核查提交：`9ff85a6636a3f01d3d1dc02ae09d057605b76c3c`。
- `NootedRed/NRed.cpp` 的设备分支包含 15D8、15DD、164C、1636、15E7、1638，对应 Picasso/Raven/Renoir/Green Sardine 路径；未见本机 1900 的适配分支。
- `NootedRed/Kexts.cpp` 定位 Apple 的 AMDRadeonX5000、AMDRadeonX5000HWLibs 和 AMDRadeonX6000Framebuffer。
- `NootedRed/X5000.cpp` 解析并路由 AMDGFX9、AMDVega10、PM4/SDMA 及显示相关符号。这不是独立实现任意 AMD GPU 的通用 Metal 驱动。
- nullarc README 标明 780M 路径为 RDNA3、GC 11.0.1/gfx1103，使用独立 bring-up、RADV 和 Metal 翻译栈；这些与上述 GFX9 路径不能只靠更改名称或匹配 ID 互换。

可借鉴的是驱动匹配、分版本补丁、硬件信息核对、分层调试与显示初始化的研究方法。
需要另行实现或采用经过验证的 RDNA3 实现的部分包括固件加载、GPUVM、队列/调度/同步、GPU 指令与着色器后端、显示控制及 macOS 用户态接口。
由此判断：仅 fork NootedRed 后补上 1900 是不充分的；继续扩展最终可能变成另一套完整驱动工程。

### 建议选路
1. 优先审计、复现并适配已有 nullarc 的 780M 路径，而不是从 NootedRed 零起点重新实现 RDNA3。
2. Tahoe 机型适配和 Sonoma 系统移植是两个独立目标。当前指南要求已安装且可启动的 Tahoe；本机只有 Sonoma Recovery 的现有证据，不能宣称可以直接运行。
3. 如坚持 Sonoma，应单独核查内核 SDK/符号、IOAccelerator/Metal 插件接口和 WindowServer 集成；删除 MinKernel 限制不是移植。
4. 阅读/复用前核查所选提交与每个组件的许可证；本轮只写评估，不复制第三方实现或二进制。

### 拟议验收关卡（均未在本机完成）
| 阶段 | 必须取得的证据 | 不通过时的处理 |
| --- | --- | --- |
| 只读硬件与接口审计 | PCI/BAR、可用固件/显存布局、面板 EDID、系统版本与参考实现差异；敏感原始数据不入库 | 明确缺失项，不写寄存器、不加载实验驱动 |
| 隔离实验与构建 | 可复现构建、独立实验 EFI、已验证回退入口、明确系统与安全设置变更清单 | 保留当前启动/触控板基线；不动内置 Windows EFI |
| GPU 初始化与命令 | 初始化日志、最小提交/fence 完成、GPU 计算结果与 CPU 预期一致 | 停在当前关卡，不以设备枚举成功替代加速 |
| 内屏显示 | 模式设置/scan-out 与 vblank 可验证，重复启动不黑屏 | 不默认套用参考机面板/电源参数 |
| Metal 与桌面合成 | 最小 Metal 测试正确、真实 GPU 工作量证据、WindowServer GPU 合成稳定 | 名称、显存数字或单独出现 IOAccelerator 不算验收 |
| 稳定性与功能边界 | 持续负载、重启、显示休眠/唤醒、内存压力；单列视频/外屏/背光限制 | 不把桌面成功宣称为全功能驱动完成 |

当前最合适的下一项是只读差异审计，而不是立即安装或更换系统。
外接鼠标卡顿继续作为独立 USB/HID 问题跟踪，不能承诺通过 GPU 适配解决。

### 本节一手源码
- https://github.com/ChefKissInc/NootedRed/blob/9ff85a6636a3f01d3d1dc02ae09d057605b76c3c/NootedRed/NRed.cpp
- https://github.com/ChefKissInc/NootedRed/blob/9ff85a6636a3f01d3d1dc02ae09d057605b76c3c/NootedRed/Kexts.cpp
- https://github.com/ChefKissInc/NootedRed/blob/9ff85a6636a3f01d3d1dc02ae09d057605b76c3c/NootedRed/X5000.cpp
- nullarc 架构与安装边界见本文件前述固定提交 README、docs/INSTALL.md。