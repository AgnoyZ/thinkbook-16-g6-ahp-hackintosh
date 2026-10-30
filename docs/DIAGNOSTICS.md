# Recovery 诊断采集

将 scripts/collect-input.sh 放在确认可写的外置数据卷根目录，不是 EFI/OC。
在 Recovery 终端根据实际挂载路径运行，例如：

    sh /Volumes/RECOVERY/collect-input.sh

若已手动挂载为 /Volumes/usb，则改用：

    sh /Volumes/usb/collect-input.sh

## 范围和结果
64 项查询、10 阶段：系统/CPU、IORegistry/ACPI、触控板/键盘、USB、显示/音频、网络/蓝牙、电源/电池、存储、内核/驱动日志以及 10 秒独立计时对照。
脚本不改 EFI、不写 NVRAM、不挂载磁盘、不加载驱动、不联网；只在脚本所在卷创建结果目录。
有命令级限时及输出大小限制；缺失工具、错误和超时保留状态与部分输出。
限时使用本机时钟，若计时异常也可能不准；最终 10 秒需手机秒表对照。
已通过 shell 语法、模拟全流程、超时处理测试，并在本机 Recovery 成功保存两轮结果。

结果目录 hackintosh-diagnostics-* 包括 SUMMARY.txt、status.tsv、完整原始输出和 user-observations.txt。
回 Windows 后整目录保存到本地诊断区。结果可能含序列号、IP/MAC 地址、卷名和日志文本，未自动脱敏，不能提交本仓库。

## 卷不出现或 diskutil 卡住
- /Volumes 下存在目录不等于对应卷已挂载；先查看 mount。
- ioreg -p IOUSB -w0 可以提供 USB 枚举信息；设备出现不等于所有存储/输入请求正常。
- 确认块设备归属、容量、分区类型后才手动挂载；不要照搬历史 disk20 编号。
- 本机历史 disk20s2 是 Microsoft reserved，不是 FAT32/exFAT 数据卷；对它强制 FAT 挂载产生的报错不能直接证明磁盘损坏。
- diskutil 卡住时先中止，不反复叠加请求，不随意格式化、修复磁盘或重启服务。
- 不拔正在使用的启动 SSD，不改内置 Windows 分区。

## 解读边界
Recovery 内可能没有 system_profiler、top 等工具；缺失不自动说明镜像损坏。
ACPI 注册表不是原始 BIOS 表。驱动被注入、加载、附着到设备以及实际可用是不同阶段。
完整系统里的手势、睡眠、网络、音频和硬件加速必须另行验证。
