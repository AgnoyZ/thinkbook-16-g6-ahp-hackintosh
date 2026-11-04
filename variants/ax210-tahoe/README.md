# AX210 / Tahoe 无线实验配置

此目录的 `config.plist` 以当前主 EFI 为基础，**仅将 `AirportItlwm-Tahoe.kext` 的 `Enabled` 改为 `true`**。主 `EFI/OC/config.plist`、驱动二进制、蓝牙、启动参数、安全设置和其他设备配置均不变。未经过本机启动或联网验证，不是已确认基线。

- 目标：macOS Tahoe 26.x / Darwin `25.0.0–25.99.99`，x86_64。
- 引用：主 EFI 中已有的 `EFI/OC/Kexts/AirportItlwm-Tahoe.kext`，已逐文件核对指定上游发布包。
- 不适用于 Sonoma Recovery（Darwin 23）或 Sequoia（Darwin 24）；在这些内核上本条目不会加载。
- 部署时复制完整主 EFI 到备用外置启动介质，再用本目录配置替换该副本的 `EFI/OC/config.plist`，恢复自己的机器标识。不要把本目录当成完整 EFI，也不要直接覆盖工作启动分区。
- 回退：恢复测试前的完整个人 EFI；仓库的主配置仍禁用 Wi-Fi，且不包含个人机器标识。

来源、哈希、依赖、限制、安装与实机验证步骤见 [`docs/AX210-WIFI.md`](../../docs/AX210-WIFI.md)。首次测试不要同时启用蓝牙、`itlwm_he=1` 或其他网络驱动。
