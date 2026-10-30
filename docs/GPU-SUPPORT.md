# Radeon 780M 支持核查（2026-10-30）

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