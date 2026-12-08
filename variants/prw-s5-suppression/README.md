# S5 `_PRW` 唤醒抑制实验（Item #41 / Option C）

未实机验证的离线变体。基线 `EFI/OC/config.plist` 未改动；本目录只提供一份完整配置，
相对 2026-12-02 现网基线只增加 ACPI `_PRW` 抑制。部署前必须填写自己的 SMBIOS，
并按本仓库约定保留回退。

## 目标

macOS 关机后电源灯短暂熄灭又立即上电。`UEFI Power Off` 可以保持关机，说明书/EC 能停在 S5，
因此问题更可能是 macOS 关机路径留下了已布防的唤醒 GPE，而不是 S5 进入失败。
本实验按“每次只改一个变量”的原则，仅移除下列设备在 Darwin 下的 S3/S4/S5 唤醒能力：

| 设备 | 表 | GPE | 原 `_PRW` |
| --- | --- | --- | --- |
| `\_SB.PCI0.GPP0` | DSDT | `0x08` | `GPRW(0x08, 0x04)` 或 `GPRW(0x08, 0)` |
| `\_SB.PCI0.GPP1` | SSDT-21 | `0x08` | `{0x08, 0x04}` |
| `\_SB.PCI0.GPP8` | SSDT-21 | `0x08` | `{0x08, 0x04}` |
| `\_SB.PCI0.GPP2`（LAN） | SSDT-21 | `0x0F` | `{0x0F, 0x05}`（`WKOL != 0` 时）或 `{0x0F, 0}` |
| `\_SB.PCI0.GPP5` | SSDT-21 | `0x02` | `{0x02, 0x03}` |
| `\_SB.PCI0.GP17.XHC0` | SSDT-28 | `0x19` | `{0x19, 0x03}` |
| `\_SB.PCI0.GP17.XHC1` | SSDT-28 | `0x19` | `{0x19, 0x03}` |
| `\_SB.PCI0.GP19.XHC2` | SSDT-27 | `0x1A` | `{0x1A, 0x03}` |
| `\_SB.PCI0.GP19.XHC3` | SSDT-27 | `0x1A` | `{0x1A, 0x03}` |
| `\_SB.PCI0.GP19.XHC4` | SSDT-27 | `0x1A` | `{0x1A, 0x03}` |
| `\_SB.PCI0.GP19.NHI0` | SSDT-27 | `0x1A` | `{0x1A, 0x04}` |
| `\_SB.PCI0.GP19.NHI1` | SSDT-27 | `0x1A` | `{0x1A, 0x04}` |

`\_SB.PWRB` 在本固件中没有 `_PRW`，电源键走 FADT 固定事件，未被本变体触碰。

## 文件与实现

- `EFI/OC/ACPI/SSDT-S5-PRW.dsl` / `.aml`（新表，OEM Table ID `TBS5PRW`）：
  对上述 12 个设备注入 `_PRW`。Darwin 下返回 `{GPE, Zero}`；非 Darwin 下调用被改名的
  `XPRW()`，保持原厂行为（经 OpenCore 引导 Windows 时不受影响）。
- `variants/prw-s5-suppression/config.plist`：相对主配置仅新增以下 5 项。

四条重命名 patch（`Find`/`Replace` 均为 4 字节 `_PRW -> XPRW`，`Replace` 与 `Find` 等长）：

| patch | 签名 | OemTableId | TableLength | Skip | Count | 命中 |
| --- | --- | --- | --- | --- | --- | --- |
| DSDT `_PRW`（NotSerialized 标志 `0x00`） | `DSDT` | `CB-01   ` | 47947 | 0 | 1 | GPP0 |
| SSDT-21 `_PRW`（`0x00`） | `SSDT` | `CB-01   ` | 1765 | 0 | 4 | GPP1/GPP8/GPP2/GPP5 |
| SSDT-27 `_PRW`（Serialized 标志 `0x08`） | `SSDT` | `CB-01   ` | 38183 | 0 | 5 | XHC2/XHC3/XHC4/NHI0/NHI1 |
| SSDT-28 `_PRW`（`0x08`） | `SSDT` | `CB-01   ` | 20459 | 0 | 2 | XHC0/XHC1 |

一条 `ACPI/Add`：启用 `SSDT-S5-PRW.aml`。原有的 `PWDE`、`TPDF`、`BFCOPY` 三条 DSDT patch
全部保持不变。

### 为什么用 `TableLength` + `Count`

固件把 `_PRW` 分散在 4 张表。用 `TableSignature + OemTableId + TableLength` 把每条 patch
限定到单一固件表；`Find` 带方法标志字节（`0x00`/`0x08`），因此只命中 `Method (_PRW, 0, ...)`
的声明，不会误改 M460 调试字符串里的 "`_PRW ()`" 文本。离线对原始 AML 逐表模拟 OpenCore
patch 引擎，命中数与预期完全一致：DSDT 1、SSDT-21 4、SSDT-27 5、SSDT-28 2。

SSDT-27 的 9 个 Serialized `_PRW` 按字节顺序为
XHC2、XHC3、XHC4、NHI0、NHI1、GP11、GP11.SWUS、GP12、GP12.SWUS；本变体只重命名前 5 个。
**GP11、GP11.SWUS、GP12、GP12.SWUS 仍保留原 `_PRW`，同样挂在 GPE `0x1A` 上。**
这不在 Item #41 明确列出的设备内，但如果首次测试仍自动上电，下一步应把 SSDT-27 的
`Count` 从 5 改为 9，并在 SSDT 中补上这 4 个 Scope（同样返回 `{0x1A, Zero}`）。

## 安装（待 P0 图形项 #40 释放重启/ESP 锁后进行）

1. 复制整个 `EFI` 到个人测试盘/分区，填写自己的 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`。
2. 将 `EFI/OC/ACPI/SSDT-S5-PRW.aml` 放入目标 `EFI/OC/ACPI/`（仓库已包含）。
3. 用本目录 `config.plist` 覆盖目标 `EFI/OC/config.plist`。
4. 用与实际 OpenCore 构建匹配的 `ocvalidate` 校验个人副本。
5. 保留可启动的旧 EFI 副本；回退即恢复原 `config.plist` 并删除 `SSDT-S5-PRW.aml`。

不要覆盖内置 Windows EFI，不要重置 NVRAM，不要把仓库脱敏配置直接当作个人配置部署。

## 离线验证结果（2026-12-08）

- `iasl` 20200925：`Compilation successful. 0 Errors, 0 Warnings, 0 Remarks, 0 Optimizations`；
  AML 1204 字节，OEM ID `LOCAL`，Table ID `TBS5PRW`，校验和正确。
- OpenCore 1.0.8 官方包内 `ocvalidate`：主配置与本变体均 `No issues found`。
- `python3 tools/validate_repository.py`：47 个 plist / 8 份配置全部通过。
- `python3 -m unittest test_validate_repository`：23 项通过。
- 未部署、未挂载 ESP、未写 NVRAM/pmset、未关机或重启；以上都不替代实机测试。

## 受控测试步骤

先做零编辑对照，再做单一变量 ACPI 测试：

1. **Option B 零编辑对照（无需改 EFI）**：完全关机前拔掉所有 USB 设备、断开网线、关闭 Wi-Fi；
   执行关机，观察是否仍自动上电。目的只是缩小范围，不改变任何配置。
2. **本变体（Option C）**：仅应用本变体的 4 条 `_PRW` 重命名 + `SSDT-S5-PRW.aml`，其他变量不动。
   关机后至少观察 60 秒，记录电源灯/风扇/键盘背光是否重新上电。
3. 若仍上电：先把 SSDT-27 的 `Count` 改为 9 并补齐 GP11/GP11.SWUS/GP12/GP12.SWUS（仍只改
   这一个变量），再测。
4. 若仍上电：按顺序单独测试以下变量，每次只改一项并重启后再关机：
   - `Kernel/Quirks/DisableRtcChecksum = true`（当前为 `false`）；
   - 禁用 `ItlXhciKick.kext`（当前启用，1 ms xHCI kick）；
   - 分析/隔离 `_PTS(5)` 的 `BSMI(0)`、`GSMI(3)`（SMI `0xBE`/`0xE4`）与 `EC0.S5ST = One`
     （见下文风险说明，暂不提供启用补丁）。
5. 每次测试同时记录 OpenCore debug 日志与是否出现 GPE/PME 唤醒，避免只凭观感下结论。

## `_PTS(5)` 后续分析（本变体未修改）

固件 S5 分支依次执行：`S80H(0x55)` → `If (WKPM == One) { PWDE = One }` → `BCMD = 0x90`
→ `BSMI(0)`（SMI `0xBE`）→ `GSMI(3)`（SMI `0xE4`）→ `EC0.S5ST = One` → `EC0.OSFG = Zero`
→ `TPM2.PTS(5)` → `APTS(5)` → `MPTS(5)`。现有 `PWDE` patch 只覆盖第二步；SMI 与 EC
唤醒位没有被覆盖。跳过 `BSMI`/`GSMI` 或清 EC 唤醒位需要单独的 DSDT patch/SSDT，
风险是破坏 EC 电源时序，因此只作为 A–C 全部失败后的独立实验，必须保留恢复路径。

## 风险与边界

- `_PRW` 抑制只影响 S3/S4/S5 唤醒能力；S0 下设备仍可正常唤醒/工作。
- 非 Darwin 路径回退到原 `XPRW()`，但前提是四条重命名 patch 已启用；单独删除 patch 而保留
  SSDT 会导致 `XPRW` 不存在，非 Darwin 调用报错（Darwin 分支不调用它）。
- 本变体不修改主基线、不改 `EFI/OC/config.plist`、不改 Windows EFI。
- `PWDE` patch 已应用但仍自动上电，不能把该 patch 描述为已修复关机问题。
