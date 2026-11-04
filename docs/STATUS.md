# 测试记录

## 2026-10-30：已确认的进展
1. 启用 USBToolBox / UTBDefault 后仍不能进入 Recovery，不能把启动最后一行直接当根因。
2. 核对真实 EC 路径后加入 SSDT-EC-ThinkBook；用户确认可以进入 Recovery。
3. 将分辨率设为 1366x854；日志确认生效，用户反馈卡顿无明显改善。
4. 启用 PS/2 控制器和键盘插件；用户确认内置键盘工作且不连跳。
5. 启用 I2C 驱动及轮询后，触控板仍无反应；完整注册表确认 I2CA 已附着，但 TPDF 缺席。
6. 排除把 I2CD/AI5K 的 IDEA5003 HID 误当触控板；为 ELAN06FA 的 TPDF 状态方法准备局部 ACPI 补丁。
7. 用户确认触控板可以移动。新日志显示 TPDF 的 _STA=15、Polling，以及 Precision Touchpad -> VoodooInput -> Apple Multitouch 驱动链。

## 仍需解决/验证
- 用户进一步确认实体按压点击正常；双指滚动明确尚未测试，轻点点击、其他手势和睡眠唤醒仍未验证。
- 新旧 dmesg 窗口均见 10 条 user-server timeout、3 条 HIKSEMI abort；不是统一时长错误率，不能据此比较体验强弱。
- HIKSEMI 已产生块设备/分区，RECOVERY 可手动挂载并写入日志；diskutil list 仍超时，USB/磁盘服务问题未解决。
- 首轮采集 64 项：48 成功、4 错误、10 缺失、2 超时；触控板成功后：47 成功、4 错误、10 缺失、3 超时。
- 新 IOService XML 被标为超时，但退出码 0 且 XML 可解析；触控板结论另由独立 TPDF 输出和用户实测共同支持。
- 用户明确未用手机测量最后的 10 秒等待；计时文件仅是系统时间，不能据此断言时钟正常或异常。
- IOAccelerator 无匹配；图形加速、网络、音频、蓝牙和完整安装没有成功结论。

## 验证边界
主配置来自已能移动触控板的个人测试版本，但已清空机器标识，发布副本不能原样部署。
已验证源配置差异、精确 DSDT 单次匹配、SSDT 校验和、iASL 编译零错误/警告和仓库文件引用。
未完成 ocvalidate、完整安装或长期稳定性测试。本次同步不修改实际启动 EFI，不上传原始日志。

## 本轮用户补充反馈
- 实体按压点击正常；双指滚动未测试。
- 外接鼠标仍卡；外接 USB 键盘是否仍连跳没有本轮答案，保留待确认状态。
- 没有手机秒表计时；不以缺失测量作为更换时钟驱动的依据。
- 当前只更新状态和排查顺序，不修改 config、ACPI、USB 映射或驱动。

## 新的同界面对照结果
- 用户确认：触控板移动指针非常流畅，外接鼠标特别卡。
- 结合实体按压正常，保留当前 TPDF ACPI 补丁及 I2C 轮询配置，不继续变更触控板驱动。
- 该对照优先指向外接鼠标/接收器、USB 控制器路径或 HID 处理差异，不能简单归因为整个界面都卡，也不能单凭此排除所有时序问题。
- 最近一次注册表中的外接设备为 2.4G Mouse，经 GP17/XHC0/AppleUSB20XHCIPort 附着到 IOUSBHostHIDDevice 和 IOHIDEventDriver。该路径名称不等于已完成物理端口定制。
- USB 枚举与 HID 附着存在，不代表输入报告处理正常；静态计数也不足以单独证明丢包或根因。
- 未确认硬件加速，不能把触控板流畅误写为显卡加速已修复。

## 下一步：一次只替换鼠标
1. 如果手边已有有线 USB 鼠标，拔下 2.4G 接收器，把有线鼠标接到同一个物理 USB 口；保持 EFI、启动 SSD、其余设备和测试窗口不变。
2. 对比有线鼠标是否流畅。若正常，优先继续检查无线鼠标/接收器及其特定兼容性；若仍卡，再调查共同的 USB/HID 路径。两种结果都不直接等于定因。
3. 如果没有有线鼠标，不要求购买；再安排仅改变接收器端口的独立测试，不同时调整配置。
4. 双指滚动、外接键盘新状态及手机秒表对照仍待确认；不要求现在重跑完整采集。
5. 本轮只同步说明，不修改 config、ACPI、USB 映射或时钟驱动。

## 2026-10-30：780M 驱动支持核查
- 当前本机仍是 Sonoma Recovery、IONDRVFramebuffer，尚无 IOAccelerator 匹配或 Metal 加速成功证据。
- 本次没有取得 NootedRed 支持本机 780M 的新证据，保持禁用。
- 查到 nullarc v0.3.0-alpha（2026-10-21 预发布）；作者在另一台 780M 参考机报告 Metal 和 GPU 合成桌面实验进展，硬件视频编解码尚未支持。
- 该项目安装指南面向已安装的 Tahoe；本机 8845H 属未验证候选，不能把同一设备 ID 当成成功证明。
- 完整支持范围、风险和来源见 GPU-SUPPORT.md；本次只更新文档，不修改 EFI、不启用驱动、不升级系统。

## 2026-11-03：EFI 切换为 Tahoe 26 测试构建
- 按用户要求，`EFI/` 已整体替换为本地 `Desktop/EFI`（2026-11-02 16:50 打包的 Tahoe 26 测试版），并清除 MLB、ROM、SystemSerialNumber、SystemUUID。
- 新增随包驱动：`PhxBringup.kext`（启用）、`RealtekRTL8111.kext`（启用）、`AirportItlwm-Tahoe`、`IntelBluetoothFirmware-Tahoe`、`IntelBTPatcher-Tahoe`、`BlueToolFixup-Tahoe`（均禁用）。
- 启动参数改为 `amfi_get_out_of_my_way=0x1 ... phxdebug=1`，启动菜单分辨率改为 `Max`；RDNA3Driver、NootedRed 仍禁用。
- 保留了仓库原有的 `SSDT-EC-ThinkBook.dsl`、`SSDT-TPDF.dsl` 源码；对应 AML 未变化。移除了 `PhxBringup.kext` 内误嵌套的重复 bundle。
- 本地包说明称该构建尚未实机启动测试；本次同步只做离线校验（`tools/validate_repository.py` 通过），不代表已能引导或达到此前 Sonoma Recovery 基线的可用状态。

## 2026-11-04：AX210 / Tahoe Wi-Fi 实验配置（MIRA-31）
- 实时核对用户指定的 laobamac/itlwm 发布页，选择 `v2.4.0-alpha` / `7204c69` 的 Tahoe RELEASE 资产；下载包 SHA-256 与 GitHub digest 一致。
- 仓库已有的 `AirportItlwm-Tahoe.kext` 两个文件均与该资产逐字节一致，不重复添加、不替换二进制。
- 新增 `variants/ax210-tahoe/config.plist`，相对主配置仅将此 Wi-Fi 条目的 `Enabled` 改为 `true`，限定 Darwin `25.0.0–25.99.99`；主配置、历史配置、蓝牙、HE、安全设置均不变。
- 离线检查覆盖全部配置、固定文件哈希、AX210 PCI 匹配、Mach-O 架构、内核范围、同 Bundle ID 冲突及独立 itlwm 冲突；这不等于在本机成功加载、联网或通过睡眠唤醒测试。
- 8 项回归测试通过，错误内核范围、配置漂移、双驱动冲突和二进制损坏可被拒绝。与官方 1.0.8 DEBUG 包逐字节比对确认 OpenCore 版本，使用同包 ocvalidate 校验主配置与 AX210 实验配置，均无错误。来源、依赖、安装、验收和回退见 [AX210-WIFI.md](AX210-WIFI.md)。

## 2026-11-04：按用户要求准备官方蓝牙实验配置（MIRA-31）
- 用户指定 OpenIntelWireless/IntelBluetoothFirmware 与 acidanthera/BrcmPatchRAM 官方来源并要求修改推送；下载并核验官方 Intel 2.4.0、BrcmPatchRAM 2.7.2 RELEASE 包，包内三个组件的全部六个文件均与仓库已有副本一致，无需更换二进制。
- 新增 `variants/ax210-bluetooth-official/config.plist`，基于主配置，仅切换到 `IntelBluetoothFirmware.kext` 2.4.0、`IntelBTPatcher.kext` 2.4.0 并启用，再启用 `BlueToolFixup-Tahoe.kext` 2.7.2；限定 Darwin 25.x，沿用 Lilu 1.7.3 和现有两项蓝牙 NVRAM 数据。
- 主配置、历史配置、原 Wi-Fi 实验配置、所有驱动文件、启动参数及安全设置不变。该新配置中 Wi-Fi 仍禁用，不混用 Intel 2.5.2 分支或 BlueToolFixup 2.7.3，不启用 IntelBluetoothInjector。
- 离线校验通过：53 个 plist / 7 份配置，16 项回归测试，主配置及两个 AX210 实验配置均通过匹配的 OpenCore 1.0.8 ocvalidate。新增检查覆盖官方文件哈希、AX210 USB 匹配、Lilu 版本/顺序、NVRAM 长度、双版本冲突与实验隔离。
- 未写入实际启动分区，未做本机蓝牙配对、重连、音频或睡眠唤醒测试；USB 端口仍需实机核查，不宣称官方 Intel 2.4.0 已在 Tahoe 上通过验收。完整来源、哈希和安装回退见 [AX210-BLUETOOTH.md](AX210-BLUETOOTH.md)。
