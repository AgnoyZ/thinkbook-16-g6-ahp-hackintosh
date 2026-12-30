# 测试记录

## 2026-12-30 — NullArc Zero-Daemon EFI sync

- Live-verified `PhxBringup.kext` UUID `1960EE00-7D81-3767-8163-CD87DF22F9B0`, SHA-256 `2b45df32c00ca08e6c878ef3a319da2c5e7c4e51807a1939fa4fe337a6faa571`, CDHash `d458f45e1aea1426409ace476576b26b5ed360e1`; `PhxCPPC.kext` 1.0.4 UUID `4A5E4140-823F-3FEE-8644-9B7F8A9AAF40`, SHA-256 `2232f53f176bd0de059b7f7f7316ef2b43316eed1d608626cdf24743330a2bce`, CDHash `cd8d950aeb448e1094dde8968895c10a0e809fb8`.
- PhxBringup bundles dual-embedded VCN and 9-file/18-slice Boot firmware, autonomous VCN GPUVM bring-up, and `kKextBuild == 36`. PhxCPPC auto-applies CPPC (`enable=1`, `epp=128`, `max=160`) and boot-time DYTC DUPF `0x2B00`, with rescue switches. `SMCPhxSensor` 1.2.1, `NMTrust` 1.0.0, and `SSDT-DYTC-50W.aml` remain live-verified companions.
- Live check `nullarc_health_check.py --strict` passed 8/8, with zero NullArc LaunchDaemons and zero GPU/VCN/SMC/PMF faults. Microsoft/Lenovo assets and live `Misc.Debug` plist differences were excluded. The sanitized repository config remains unchanged.
- Offline signature, UUID and SHA-256 checks passed. No deployment or merge was performed.

## 2026-12-24：Item 271 / NullArc v0.13.0 实机基线同步——`PhxBringup.kext` `2B1E2E5B`（`kKextBuild=36`）（已同步仓库）

- 目标：把 2026-12-23 20:04:14 CST 重启后实机验收并持续运行至 Wave 16/17/17B/18A 的 `PhxBringup.kext`（nullarc PR #218/#219 + PR #222，Mach-O UUID `2B1E2E5B-BDD7-3BDE-B256-EC5FCB62DC83`，`kKextBuild=36`）同步进仓库，并记录 **NullArc v0.13.0 / Wave 18A** 实机基线；`config.plist` 与全部其他 EFI 组件不改动。
- 仓库变更：`EFI/OC/Kexts/PhxBringup.kext/Contents/MacOS/PhxBringup` 由 `45ece138…606ed0`（UUID `3D16E706-5862-353A-A7DF-1F43353C160E`，338,512 字节）替换为 `16285f464e8998fa914344c4f4014e8c299eecbaa32d003fdd5365829e30474d`（UUID `2B1E2E5B-BDD7-3BDE-B256-EC5FCB62DC83`，365,568 字节）；`Info.plist`（SHA-256 `ed2932ef…f26070`）与 `_CodeSignature/CodeResources`（SHA-256 `6686de10…29e9b`）与暂存/实机逐字节一致；CDHash `693127725017664f03b34d83322ddd5b9493e437`，ad-hoc 签名，`codesign --verify --deep --strict` PASS。工作区 bundle 与只读暂存 `PhxBringup.kext` 逐字节一致（`diff -r` 无差异，暂存 `SHA256SUMS.txt` 15/15 OK）。
- 契约（Item 267 + Item 268）：`kKextBuild=36`；256 项 OID sysctl 表，实机 181/256 OID 在线；保留 2 个只读 SMU13 STAPM（`debug.phx_pm_stapm_opn_mw`/`_cur_mw`，按瓦特读取）与 5 个只读 SMU13 ThrottlerStatus OID；新增 9 个只读 SMU13 STT sysctl：`debug.phx_pm_vdd_tdc`、`debug.phx_pm_soc_tdc`、`debug.phx_pm_vdd_edc`、`debug.phx_pm_soc_edc`、`debug.phx_pm_skin_temp`、`debug.phx_pm_device_state`、`debug.phx_pm_cur_temp`、`debug.phx_pm_filter_alpha`、`debug.phx_pm_avg_socket_mw`；Item 268 新增 12 KiB 静态日志环（`PHL1` magic，`g_phxLogRing`）、root-only selector 114 op 1（无需 `phxdebug=1`）、`Refusal::Pt` 页表拒绝计数（`debug.phx_mem_ref_pt`）与 `Space::prepareRange` 夹紧修复；`powerLimitApply` 仍未编译，GFXOFF 默认关闭（`PHX_GFXOFF=0`、`PHX_SDMA_UNHALT=0`）。
- 未变化项（已逐项复核与实机基线一致）：`PhxCPPC.kext` 1.0.4（UUID `48ED9675-DE9A-37A8-915A-0607C3D7415E`，二进制 `01c341e7…c428fd`）、`SMCPhxSensor.kext` 1.2.1（UUID `C2B91AF3-E3A0-359F-AEF8-24EC9407E111`，二进制 `fd81cfe3…284588`）、`NMTrust.kext` 1.0.0（UUID `E5E800F4-1D9D-3636-95B5-68C2C8EA5672`，二进制 `25616cb6…683c9b`）、`SSDT-DYTC-50W.aml`（355 字节，SHA-256 `820a095a…dcec70`）、OpenCore 1.0.8 RELEASE 二进制、UEFI 驱动、`boot-args`（SHA-256 `beb01e5f…22b9`，不含 `phxdebug=1`）与 SIP `0x803`（`csr-active-config=03080000`）。
- 实机验收：Stage 2 原子替换 + 冷回读 PASS 后于 2026-12-23 20:04:14 CST 单次受控重启；Stage 3 只读验收（20:11–20:14 CST）PASS：9 个 STT sysctl 与同 tick 别名一致、60 s 1 Hz 波形 60 样本、`phx_log_dump` root-only gate（非 root rc 77、root rc 0）与 `PHL1` 3 条启动日志、`debug.phx_mem_ref_pt=0`、8 项故障计数全 0、`debug.phx_device_lost=0`、`WindowServer` PID 204 稳定、`disk0s1` `Mounted: No`。Stage 3 同时记录到 `phx_log_dump` 默认 `--max 64`（及 `--max >= 22`）因 64×192 B 回复超过 IOKit 4096 B 内联结构输出上限返回 rc 74，`--max <= 21` 正常；CLI 不在 EFI 仓库内。Wave 18A 重启后 780M 实机验收 **PASS**：32/32 runs、64/64 gates、0 faults；该构建自重启起持续运行于 Wave 16/17/17B/18A。
- NullArc v0.13.0 用户态基线（不在本 EFI 仓库内）：`NVMTLDriver` UUID `31D420D2`、`libnullarc_air_nir` UUID `E9C202C9`、`PhxAccel.kext` 0.3 UUID `FCEA4C07`、`NMTrustList.kext`、Mesa RADV、GPU 固件 / `mesboot`、`phx_log_dump` CLI（SHA-256 `84c48ced…15a3`）；电源侧保持 `DUPF` 开机持久化（`phx-power-tune` `DYTC_BOOT_MODE=dupf` → 单次 `reassert=2`，`CPPC_MAX/EPP=160/160`、`CPPC_BOOST=1`、`PMF_WATCH_WRITE=0`）。
- 校验：`tools/validate_repository.py` 固定 `PhxBringup` 新二进制哈希、`2B1E2E5B` Mach-O UUID、9 个 STT sysctl、日志环符号（`doDbgLogRing`/`phx_log_ring_get_info`/`phx_log_ring_read`）、`Refusal::Pt` 标记（`page-table budget`/`page-table chunk allocation`/`page-table chunk map`/`BoTable10logRefusal`）与 `Space::prepareRange` 符号，并继续要求 `powerLimitApply` 缺席；`tools/test_validate_repository.py` 新增 `2B1E2E5B` 回归测试。离线校验：`plutil -lint EFI/OC/config.plist` OK；`python3 tools/validate_repository.py` 全项 PASS（48 plist / 8 config）；`tools/` 单元测试 41 项 OK；`tests/test_stage_efi_deploy.py` 15 项 OK；`git diff -- EFI/OC/config.plist` 为空、`git diff --check` 干净；隐私审计确认 diff 无真实 SMBIOS/ROM MAC/本地用户路径/密钥。
- 边界：100% 离线，零 `sudo`、零 EFI 挂载（`disk0s1` 保持 `Mounted: No`）、零实机 ACPI/NVRAM/sysctl/EFI 写入；仅开 PR（`AgnoyZ/v0.13.0-efi-sync`）等待协调者/机主审批合并，**未合并、未部署**。

## 2026-12-23：Item 267 实机验收同步——`PhxCPPC.kext` 1.0.4（UUID `48ED9675`）与 355B `SSDT-DYTC-50W.aml`（已同步仓库）

- 目标：把 2026-12-23 22:19:52 CST 重启后实机验收通过的 `PhxCPPC.kext` 1.0.4（nullarc PR #222，Mach-O UUID `48ED9675-DE9A-37A8-915A-0607C3D7415E`）与 355 字节 `SSDT-DYTC-50W.aml`（SHA-256 `820a095a…dcec70`，PR #12 已合并）同步进仓库，并记录 Item 267 根因与 `DUPF` 持久化方案；`config.plist` 与 355B `SSDT-DYTC-50W.aml` 均不改动。
- 仓库变更：`EFI/OC/Kexts/PhxCPPC.kext/Contents/MacOS/PhxCPPC` 由 `f23d886f…572af55`（UUID `ECE7997D-762A-3F75-A707-2724A2841753`，67,360 字节）替换为 `01c341e7…c428fd`（UUID `48ED9675-DE9A-37A8-915A-0607C3D7415E`，71,552 字节）；`Info.plist`（SHA-256 `49c4a62e…bc986c3`）与 `_CodeSignature/CodeResources`（SHA-256 `6686de10…29e9b`）与实机逐字节一致；`codesign --verify --deep --strict` PASS。`config.plist`（SHA-256 `09898376…2447a`）与 `EFI/OC/ACPI/SSDT-DYTC-50W.aml`（355 字节）零改动。
- `PhxCPPC` 1.0.4 `48ED9675` 契约：保留 `debug.phx_cppc_*` 与运行时 ACPI PMF 守卫（`VPC0.DYTC` + `_SB.ALIB(0x0C)`，缓存 `dytc_status` 最多每 5000 ms 刷新）；`debug.phx_pmf_dytc_reassert` 采用严格 OEM 模式白名单 `{0=noop, 1=DUAP, 2=DUPF, 3=DUBT}`，越界或原始 DYTC 字返回 `EINVAL` 且不调用固件，计入 `rejected`；保留 1000 ms 冷却与连续 3 次失败 disarm。
- Item 267 实机验收（`POST-REBOOT-AB-ACCEPTANCE.md`）：`PhxCPPC` `48ED9675` 在线、`PhxBringup` build 36、Wave 16 `nmtrust_hashes == 11`、`SSDT-39` 355B 哈希一致、DUAP `0x0021F501` / `stapm_cur=50`、`nullarc_health_check --strict` 8/8 PASS、`phx_log_dump` 0 error 行、8 项 GPU 故障计数全 0、`disk0s1` `Mounted: No`；`reassert=4` 返回 `EINVAL`（`rejected 0→1`、`applies 0`）。
- Item 267 根因与持久化：移除 `PLVL` 后 DUAP 仍复现 `StapmCurrentLimit` 锯齿（50→8–40→50W）与 `SPL=1`；根因是 DUAP 的 OEM STT 参数集（`XSMU = [50000, 387, 455, 3832, 8960]`，`skin_temp` 约 43.1°C）。`DUPF`（`reassert=2`，`XSMU = [65000, 13, 512, 3751, 10880]`，`dytc_status=0x08212B01`，`dytc_mode=0x2B00`）在相同负载下 41/41s 稳定 `stapm_cur=65`、`SPL=0`，高负载（约 32W 均值、最高 66.3°C）同样平坦；`DUBT`（`reassert=3`）平坦但有效平台约 32W。最终采用 `phx-power-tune` 的 `DYTC_BOOT_MODE=dupf` 在开机时单次应用 `debug.phx_pmf_dytc_reassert=2` 并持久化（保持 `CPPC_MAX/EPP=160/160`、`CPPC_BOOST=1`、`PMF_WATCH_WRITE=0`）；`reassert=1`（`0x000FB001` + `0x00105001`）为已验证回退路径。355B `SSDT-DYTC-50W.aml` 保持不变。
- 校验：`tools/validate_repository.py` 固定 `PhxCPPC` 1.0.4 `48ED9675` 二进制哈希、Mach-O UUID 与 `DUPF` 白名单标记；`tools/test_validate_repository.py` 回归同步更新；`python3 tools/validate_repository.py`、`tools/` 与 `tests/` 单元测试、`git diff --check` 全部通过。
- 边界：100% 离线，零 `sudo`、零 EFI 挂载、零实机 ACPI/NVRAM/sysctl 写入；仅开 PR（`AgnoyZ/item267-sync-phxcppc-48ed9675`）等待机主审批合并，未部署到 ESP。

## 2026-12-23：Item 267 离线暂存与 PR——纯净 355B pre-ALIB `SSDT-DYTC-50W.aml`（移除非 OEM `PLVL` 0x05/0x06/0x07，未部署）

- 目标：按 `CB01-ACPI-DEEP-RCA.md` §2.5/§4.4/§4.5 Option A，把 `EFI/OC/ACPI/SSDT-DYTC-50W.aml` 恢复为 355 字节纯净 pre-ALIB 版本（git `59bb774`，SHA-256 `820a095a…dcec70`），移除 425 字节基线（SHA-256 `c689f091…282d05`）中的非 OEM `PLVL` 17 字节包（tag `0x05/0x06/0x07` = 45000 mW）与 `\_SB.ALIB (0x0C, PLVL)` 调用；保留 `DINI → XINI`、`DYTC(0x000FB001)`、`DYTC(0x00105001)`（OEM DUAP 50W）。
- 离线校验：`iasl 20200925` 从 `59bb774` DSL 编译 0 Errors / 0 Warnings / 0 Remarks / 0 Optimizations，AML 355 字节且与 `59bb774` blob 逐字节一致（`cmp` 干净，校验和 `0x15`）；425 字节版本反汇编对比确认差异仅为 `External (_SB_.ALIB)`、`Name (PLVL, Buffer (0x11))` 与 `If (CondRefOf (\_SB.ALIB)) { \_SB.ALIB (0x0C, PLVL) }` 三处。
- `config.plist` 零改动：`ACPI/Add` 仍为 `SSDT-DYTC-50W.aml`（启用），`ACPI/Patch` 的 `DINI→XINI`（`TableSignature=SSDT`、`OemTableId=CB-01   `、`TableLength=50186`、`Count=1`、`144f1544494e4908`→`144f1558494e4908`）与 `boot-args`（SHA-256 `beb01e5f…22b9`）均不变；仓库 `config.plist` SHA-256 保持 `09898376…2447a`。`PhxCPPC.kext` 未改动：1.0.4，Mach-O UUID `ECE7997D-762A-3F75-A707-2724A2841753`，二进制 SHA-256 `f23d886f…572af55`，与实机 Wave 14E 一致；Item 267 扩展 `PhxCPPC`（PR #214 修复 + 模式白名单 `{1=DUAP, 2=DUPF, 3=DUBT}`）将在实机验收后另行同步。
- 仓库变更：恢复 `EFI/OC/ACPI/SSDT-DYTC-50W.{aml,dsl}`；`tools/validate_repository.py` 改为固定 355 字节干净 blob 并拒绝 `PLVL`/`ALIB(0x0C)` 重新进入；`tools/test_validate_repository.py` 回归同步更新；更新 `README.md`、`docs/COMPONENTS.md` 与本条记录。
- 离线暂存：`/Users/Shared/nullarc-item267-stage-20261223/`（`SSDT-DYTC-50W.aml` 355B、`SSDT-DYTC-50W.aml.baseline-425b` 425B、`SSDT-SHA256SUMS.txt`、`STAGE-SSDT-REPORT.md`）。
- 边界：100% 离线，零 `sudo`、零 EFI 挂载、零实机 ACPI/NVRAM/sysctl 写入；仅开 PR（`AgnoyZ/item267-ssdt-dytc-50w-no-plvl`）等待机主审批，未合并、未部署到 ESP；实际安装与回滚步骤见暂存目录 `STAGE-SSDT-REPORT.md` §6（未执行）。

## 2026-12-23：Wave 14E / NullArc v0.12.0 实机基线同步（已同步仓库）

- 目标：把 Wave 14B 实机部署的 `PhxCPPC.kext` 1.0.4 与 Wave 14C 实机部署的 `SMCPhxSensor.kext` 1.2.1（Wave 14E Stage S2 再次确认在线）同步进仓库，同时保持仓库 SMBIOS 脱敏占位与 `config.plist` 不变。
- 与 `origin/main`（`e4eb5f3`，PR #10 Wave 9B）逐文件比对：`EFI/OC/Kexts/SMCPhxSensor.kext` 与 `EFI/OC/Kexts/PhxCPPC.kext` 的 `Contents/MacOS/*` 与 `Contents/Info.plist` 更新；两者 `Contents/_CodeSignature/CodeResources` 与仓库逐字节一致（SHA-256 `6686de10…29e9b`）；实机 `config.plist` 在 Wave 14B/14C/14E 均未改动（SHA-256 `5ee09ef5…315042`），仓库脱敏副本未改动（SHA-256 `09898376…2447a`，`Kernel/Add` 两处 Comment 仍写 1.0.0/1.0.2，与实机一致）。
- 未变化项：`PhxBringup.kext`（UUID `3D16E706-5862-353A-A7DF-1F43353C160E`，`kKextBuild=36`，实机 139/256 OID 在线）、`NMTrust.kext`（UUID `E5E800F4-1D9D-3636-95B5-68C2C8EA5672`）、全部 ACPI 表（含 425 字节 `SSDT-DYTC-50W.aml`）、OpenCore 1.0.8 RELEASE 二进制、UEFI 驱动、`boot-args`（SHA-256 `beb01e5f…22b9`，不含 `phxdebug=1`）与 SIP `0x803`（`csr-active-config=03080000`）。
- 二进制更新（`codesign --verify --deep --strict` PASS，均为 x86_64 thin Mach-O）：
  - `SMCPhxSensor.kext`：`1.0.0`（UUID `5425B172-CAFB-32D7-846C-59A060F2F3CF`）→ `1.2.1`（UUID `C2B91AF3-E3A0-359F-AEF8-24EC9407E111`）；二进制 SHA-256 `e74f5b29…760ec3` → `fd81cfe3…284588`（72,048 字节），`Info.plist` SHA-256 `3094c2e5…c8d13` → `1b5d7537…7eeef2`；只读契约保持 0 `wrmsr`，新增 `TG0D`/`TG0P`（GPU 温度）、4 字节 `flt ` `PCPG`/`PG0R`（GPU 功耗，与 `debug.phx_smc_gpu_mw` 逐样本一致）与双风扇键 `FNum`/`F0Ac`/`F1Ac`/`F0ID`/`F1ID`（`FNum=2`，空闲 0 RPM 稳定），共 11 个 AppleSMC 键 + 风扇键。
  - `PhxCPPC.kext`：`1.0.2`（UUID `C21B84A9-8BBA-3D35-95DD-92322FE3D8CD`）→ `1.0.4`（UUID `ECE7997D-762A-3F75-A707-2724A2841753`）；二进制 SHA-256 `4b1baffe…e6b3cf` → `f23d886f…572af55`（67,360 字节），`Info.plist` SHA-256 `fcea2877…86e22162` → `49c4a62e…ebc986c3`；保留 `debug.phx_cppc_*` sysctls，保持运行时 ACPI PMF 守卫（`VPC0.DYTC` + `_SB.ALIB(0x0C)`）并把 `debug.phx_pmf_dytc_status` 改为缓存值（最多每 5000 ms 刷新）。
- Wave 14E Stage S2 实机验收摘要（2026-12-23 01:20:55–01:27 CST；源基线 `AgnoyZ/nullarc` `main` `4c3ab7fdd96f16b5fa08d701b2cbf39fe2d68ec4`，PR #204）：
  - Gate S2-0（Boot / AMFI / Trust / Identity / Health Check）**PASS**：`SMCPhxSensor` 1.2.1 `C2B91AF3`、`PhxCPPC` 1.0.4 `ECE7997D`、`PhxBringup` `3D16E706`（`phx-build=36`）、`NMTrust` `E5E800F4`、`PhxAccel` 0.3 `FCEA4C07` 已加载；`debug.nmtrust_hashes=9`、9-CDHash `NMTrustList` CDHash `a263d17e…`、AuxKC 精确 5 个 bundle ID、`nullarc_health_check.py --strict` 8/8 PASS、8 项故障计数全 0、`disk0s1` `Mounted: No`。
  - Gate S2-1（W14-NM2 multiframe E2E Cases A/B/C/D）**PASS**：Case A 60/60 native draws、0 RADV fallbacks、`present_ok=60/60`、`surfshare_live_end == 0`（`releases == exports`）；Case B 动态 256→384→128、`readback_ok=6/6`；Case C compute→render→blit→present、`stages_ok=1/1/1/1`；Case D1/D2 allowlist 与默认环境均通过；21/21 故障检查点干净，WindowServer PID 204 全程不变。
  - Gate S2-2/2-3（全套回归 + 最终健康 / 回滚 dry-run / 不变量）**PASS**：render G2 / present / bus takeover / compute P3 回归通过；用户态 `NVMTLDriver` UUID `6730A68A-AA65-3AC0-89A5-A316AB4ADC8A`（CDHash `0d46e050…`，SHA-256 `2d0f0d06…`）与 9-CDHash `NMTrustList.kext` 不在本 EFI 仓库内，未同步。
- 前置实机验收：`PhxCPPC` 1.0.4 于 Wave 14B（2026-12-22，Gate S2-1 PASS：缓存 `dytc_status` 连续 5 次读取耗时 3.7–9.96 ms，对比直接 ACPI 查询 0.27–3.63 s；`debug.phx_pmf_errors=0`、空闲门控 0 次误触发）部署；`SMCPhxSensor` 1.2.1 于 Wave 14C（2026-12-22，Gate S2-1 PASS：11 个 AppleSMC 键、`PCPG`/`PG0R` 4 字节 `flt ` 浮点与 `debug.phx_smc_gpu_mw` 一致、`FNum=2` 且 2200/1900 RPM 与空闲 0 RPM 两态均记录、官方 `Stats.app` 3.1.5 0 SMC/IOKit 错误）部署。Wave 14B 的 GPU hang/panic 属用户态 `NVMTLDriver` W14-NM1 MSAA 回归，不改变上述 EFI kext 验收结论，且已在后续 Wave 14C/14D/14E 修复并由 14E 全套回归确认。
- 脱敏处理：未从实机 `config.plist` 复制 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`；仓库 `PlatformInfo.Generic` 四项保持为空/零字节占位。未同步 macOS 元数据（`.DS_Store`、`._*` 等）、用户态组件、AuxKC、NVRAM 或 ESP 上的 `Microsoft`/`Lenovo`/`Insyde` 目录。
- 离线校验：`plutil -lint EFI/OC/config.plist` OK；`dwarfdump --uuid` 确认 `C2B91AF3-E3A0-359F-AEF8-24EC9407E111` 与 `ECE7997D-762A-3F75-A707-2724A2841753`；`shasum -a 256` 确认新二进制与 `Info.plist` 哈希；`codesign --verify --deep --strict` PASS；`tools/validate_repository.py` 固定新哈希、SMCPhxSensor 1.2.1 键/风扇/`flt `/`fpe2` 契约与 PhxCPPC 1.0.4 PMF 符号/缓存标记并全项通过；`tools/` 回归测试（40 项）与 `tests/` 部署助手测试（15 项）通过；`git diff --check` 干净；隐私审计确认无真实 SMBIOS/ROM MAC/本地用户路径/密钥。
- 边界：仅读取只读暂存目录与仓库工作区，未挂载/写入 `disk0s1` 或任何 ESP，未访问 `/Volumes`，未运行 `sudo`，未修改实机 `/System`、`/Library`、AuxKC、NVRAM 或 EFI；本次仅开 PR 等待机主审批，未合并。

## 2026-12-21：Wave 9B / NullArc v0.11.0 候选实机基线同步（已同步仓库）

- 目标：把 2026-12-21 Wave 9B Stage S2 实机验收后的 `PhxBringup.kext` 同步进仓库，同时保持仓库 SMBIOS 脱敏占位与 `config.plist` 不变。
- 与 `origin/main`（`0631c7a`）逐文件比对只读快照 `EFI/`：仅 `EFI/OC/Kexts/PhxBringup.kext/Contents/MacOS/PhxBringup` 一处二进制差异；`Contents/Info.plist`（SHA-256 `ed2932ef…26070`）与 `Contents/_CodeSignature/CodeResources`（SHA-256 `6686de10…29e9b`）与仓库逐字节一致；实机 `config.plist` 与 Wave 8 逐字节相同（SHA-256 `5ee09ef5…315042`），仓库脱敏副本未改动（SHA-256 `09898376…2447a`）。
- 未变化项：`SMCPhxSensor.kext`（UUID `5425B172-CAFB-32D7-846C-59A060F2F3CF`）、`PhxCPPC.kext`（UUID `C21B84A9`）、`NMTrust.kext`（UUID `E5E800F4`）、全部 ACPI 表（含 425 字节 `SSDT-DYTC-50W.aml`）、OpenCore 1.0.8 RELEASE 二进制、UEFI 驱动、`boot-args`（SHA-256 `beb01e5f…22b9`，不含 `phxdebug=1`）与 SIP `0x803`（`csr-active-config=03080000`）。
- 二进制更新（`codesign --verify --deep --strict` PASS）：
  - `PhxBringup.kext`：UUID `EF2AD9F4-9844-3BB0-BB36-CB0C62D5D395` → `3D16E706-5862-353A-A7DF-1F43353C160E`；SHA-256 `16dfe0eb…b02e47` → `45ece138…606ed0`（338,512 字节）；`kKextBuild=36` 不变，256 项 OID sysctl 表，实机 139/256 OID 在线（新增 5 个只读 SMU13 ThrottlerStatus OID：`debug.phx_pm_throttler_mask_seen`、`debug.phx_pm_throttler_hard_count`、`debug.phx_pm_edc_gfx_count`、`debug.phx_pm_edc_gfx_consec`、`debug.phx_pm_edc_gfx_max_consec`）；保留只读 `debug.phx_pm_stapm_opn_mw`/`_cur_mw` 遥测；GFXOFF 可选项随镜像提供但默认关闭（`PHX_GFXOFF=0`、`PHX_SDMA_UNHALT=0`）；`powerLimitApply` 仍未编译。
- Wave 9B Stage S2 实机验收摘要（2026-12-21 22:47–22:59 CST；源基线 `AgnoyZ/nullarc` `main` `a354477c21d0`，Wave 9A PR #178/#179/#180）：
  - Gate 1（Boot / AMFI / Trust / Identity / Health Check）**PASS**：`PhxBringup.kext` UUID `3D16E706-5862-353A-A7DF-1F43353C160E` 已加载，`phx-build=36`、`phx-boot-state=2`、SIP `0x803`、`boot-args` 无 `phxdebug=1`、`debug.nmtrust_hashes=9`、AuxKC 精确 5 个 bundle ID、139/256 OID 可读、7+1 故障计数全 0；`nullarc_health_check.py --strict` 预热与测试后均 8/8 PASS。
  - Gate 2（W9-WS IOSurface 根共享）**PASS**：`WindowServer` 记录 `surface root sharing: ON (hotpath=1)`，`debug.phx_mem_ref_host=0` / `debug.phx_mem_ref_cap=0` 全程平坦，`debug.phx_mem_bytes` 819–866 MiB（有界），`waitUntilScheduled` 3.0–3.4%，`nvmtl_vk_image_write` / `nvmtl_vk_image_destroy` 为 0。
  - Gate 3（W9-NATIVE AIR→NIR G2 桥与 Present 契约）**PASS（功能性 / fail-closed）**：G2 Control/Opt-in/AIR→NIR 与 Present Control/Opt-in 共 5 轮探针全部 11/11 场景、`4096/4096` 像素精确、0 故障；`libnullarc_air_nir.dylib`（UUID `CD31CFEF`，Graphics ABI v2）实际编译并缓存 4 条 `.nmisa`；本机活跃桌面下 G2 shadow-diff 未产出 `shadow-diff[g2]: status=exact` 并按 fail-closed 回退 RADV，native present 亦回退 RADV（0 故障、像素精确）。
  - Gate 4（W9-GFXOFF SMU13 Throttler OID + `CPPC_EPP=160` A/B soak）**PARTIAL / 诚实未进入（安全项 PASS）**：5 个新 throttler OID 与 build-36 SDMA/GFXOFF 键全部可读；SDMA0 解除 halt 成功（`debug.phx_gfxoff_sdma_ok=1`、`phx-sdma0-halted=0`、`gfxoff_errors=0`）；20s baseline + 30s soak 正常退出（`exit_code=0`、`abort_reason=""`、`hard_bit_samples=0`），7+1 故障计数全 0、WindowServer PID 204 稳定；因活跃桌面持续合成（`busy≈26.5%`、`zc_flips_delta=2403`）未出现连续 500 ms GPU 空闲，`gfxoff.entries_delta=0`；内核 `debug.phx_pm_edc_gfx_max_consec=4 > max_edc_gfx_consec=2`（`throttler_hard_count` 平坦、温度 33.1–38.8 °C），故 soak `pass=false`；测试后 `debug.phx_gfxoff=0` 已恢复，`PHX_GFXOFF=0` / `PHX_SDMA_UNHALT=0` 保持默认关闭。
  - 用户态组件边界：Stage S2 使用的 `NVMTLDriver` UUID `C5AD9EDF-097D-3945-BDED-3E871DDD7246`、`libnullarc_air_nir.dylib`、9-CDHash `NMTrustList.kext` 与 5-kext AuxKC 均不在本 EFI 仓库内，本次未同步。
- 脱敏处理：未从实机 `config.plist` 复制 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`；仓库 `PlatformInfo.Generic` 四项保持为空/零字节占位。未同步 macOS 元数据（`.DS_Store`、`._*` 等）、用户态组件、AuxKC、NVRAM 或 ESP 上的 `Microsoft`/`Lenovo`/`Insyde` 目录。
- 离线校验：`plutil -lint EFI/OC/config.plist` OK；`dwarfdump --uuid` 确认 `3D16E706-5862-353A-A7DF-1F43353C160E`；`shasum -a 256` 确认 `45ece138…606ed0`；`codesign --verify --deep --strict` PASS；`tools/validate_repository.py` 固定新二进制哈希、5 个 SMU13 throttler OID 符号、OID 表标记与 `powerLimitApply` 缺席并全项通过；`tools/` 回归测试（38 项）与 `tests/` 部署助手测试通过；`git diff --check` 干净；隐私审计确认无真实 SMBIOS/ROM MAC/本地用户路径/密钥。
- 边界：仅读取只读快照与仓库工作区，未挂载/写入 `disk0s1` 或任何 ESP，未访问 `/Volumes`，未运行 `sudo`，未修改实机 `/System`、`/Library`、AuxKC、NVRAM 或 EFI；本次仅开 PR 等待机主审批，未合并。

## 2026-12-21：Wave 8 / NullArc v0.10.0 实机基线同步（已同步仓库）

- 目标：把 2026-12-21 的 Wave 8 / NullArc v0.10.0 实机验证 EFI 快照同步进仓库，同时保持仓库 SMBIOS 脱敏占位不变。
- 与 `origin/main`（`9a68443`）逐文件比对只读快照 `EFI/`：仅两处二进制与一处配置注释有差异——`EFI/OC/Kexts/PhxBringup.kext/Contents/MacOS/PhxBringup`、`EFI/OC/Kexts/SMCPhxSensor.kext/Contents/MacOS/SMCPhxSensor`，以及 `config.plist` 中 `Kernel/Add[5].Comment`（`SMCPhxSensor 1.0.0 (nullarc #85): read-only Zen4 CPU temperature/power VirtualSMC plugin`）。
- 未变化项：`PhxCPPC.kext`（UUID `C21B84A9`）、`NMTrust.kext`（UUID `E5E800F4`）、全部 ACPI 表（含 425 字节 `SSDT-DYTC-50W.aml`）、OpenCore 1.0.8 RELEASE 二进制、UEFI 驱动、`boot-args`（SHA-256 `beb01e5f…22b9`，不含 `phxdebug=1`）与 SIP `0x803`（`csr-active-config=03080000`）。
- 二进制更新（`codesign --verify --strict` 均 PASS）：
  - `PhxBringup.kext`：UUID `33E38673-3A4D-328C-8141-0CB295334D57` → `EF2AD9F4-9844-3BB0-BB36-CB0C62D5D395`；SHA-256 `738c8ac7…3ea24e` → `16dfe0eb…b02e47`；`kKextBuild=36`，256 项 OID sysctl 表（实机 134/256 OID 在线），保留只读 `debug.phx_pm_stapm_opn_mw`/`_cur_mw` 遥测，`powerLimitApply` 仍未编译。
  - `SMCPhxSensor.kext`：UUID `F5883FC8-C8EC-348E-B2BC-789231283CB6` → `5425B172-CAFB-32D7-846C-59A060F2F3CF`；SHA-256 `ce02f263…e11bb` → `e74f5b29…760ec3`；只读契约保持：0 `wrmsr`，7 个 AppleSMC 键（`TC0D/TC0E/TC0F/TC0P/PCPC/PCPT/PSTR`）齐全。
- 脱敏处理：未从实机 `config.plist` 复制 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`；仓库 `PlatformInfo.Generic` 四项保持为空/零字节占位。未同步 macOS 元数据（`.DS_Store`、`._*` 等）或 ESP 上的 `Microsoft`/`Lenovo`/`Insyde` 目录。
- 离线校验：`plutil -lint EFI/OC/config.plist` OK；`tools/validate_repository.py` 固定新的二进制哈希、OID 表标记与 `SMCPhxSensor` 注释并全项通过；`tools/` 回归测试与 `tests/` 部署助手测试通过；`git diff --check` 干净；隐私审计确认无真实 SMBIOS/ROM MAC/本地用户路径/密钥。
- 边界：仅读取只读快照与仓库工作区，未挂载/写入 `disk0s1` 或任何 ESP，未运行 `sudo`，未修改实机 `/System`、`/Library` 或 EFI，未改 NVRAM；本次仅开 PR 等待机主审批，未合并。

## 2026-12-15：Item #90 实机基线（重启验证通过，已同步仓库）

- 目标：确认 `SSDT-DYTC-50W`（425 字节，`ALIB(0x0C)` 45W 限幅）与遥测版 `PhxBringup.kext`（UUID `33E38673`）在实机重启后为可用基线，并把该基线同步进仓库。
- 实机环境：ThinkBook 16 G6+ AHP（`21LG`），Ryzen 7 8845H，macOS Tahoe 26.7.2（`25G332`）/ Darwin 25.6.0，OpenCore 1.0.8 RELEASE，AC 供电。
- 电源调优：`/Library/Preferences/local.nullarc.phx-power-tune.conf` 为 `PM_CG=1`、`PM_MODE=1`、`PM_GFX_MIN=0`、`CPPC_BOOST=1`、`CPPC_MAX=160`、`CPPC_EPP=160`；`debug.phx_cppc_boost=1`、`phx_cppc_max=160`、`phx_cppc_epp=160` 与配置一致。
- 实机结果（机主确认）：持续 50W，全核 4.14–4.17 GHz，`CPPC_BOOST=1` 下**未出现 545 MHz 迟滞悬崖**——45W 的 SMU13 限幅在 EC 50W 墙之前接管了多核突发。
- 本次复核（开机约 13 分钟、AC 供电）：`kextstat` 显示 `org.drip.PhxBringup (1.0.0)` UUID `33E38673-3A4D-328C-8141-0CB295334D57` 已加载；`debug.phx_pm_stapm_opn_mw = 54`（该字段名带 `_mw`，实际按**瓦特**读取，见下），`phx_pm_stapm_cur_mw` 在 17–26 间浮动；`debug.phx_pm_state=1`、`phx_pm_target=50`、`phx_pm_gfxclk=800`、`phx_hang_kills=0`；`pmset -g therm` 无任何温度/性能告警记录。
- 遥测字段语义：`debug.phx_pm_stapm_opn_mw` / `debug.phx_pm_stapm_cur_mw` 读取 `SmuMetrics_t.StapmOpnLimit`（+88）/ `StapmCurrentLimit`（+90）。名字里的 `_mw` 后缀为保持 kext UUID 不变而保留，**实际单位是瓦特**：50W 持续限幅下 `opn` 读到 54、`cur` 读到 50，而同结构里的 `CurrentSocketPower` 是数万（mW）。按瓦特读，不要当毫瓦。
- 仓库同步：`EFI/OC/Kexts/PhxBringup.kext` 换为 `738c8ac7…3ea24e`（UUID `33E38673`，`codesign --verify --deep --strict` PASS）；`tools/validate_repository.py` 固定该二进制的 SHA-256、`Info.plist`、`CodeResources`，并要求镜像内出现两个 `phx_pm_stapm_*` 符号且**不出现** `powerLimitApply`（gate 关闭，写入路径未编译）。
- 离线校验：`plutil -lint` OK；`ocvalidate 1.0.8` `No issues found`；`tools/validate_repository.py` 全项通过；`tools/` 回归 37 项、`tests/` 15 项全部通过；`boot-args` SHA-256 仍为 `beb01e5f…22b9`，SMBIOS/`ROM` 仍为空。
- 边界：本次未改 `disk0s1`（实机 ESP 在上一阶段已同步并验证），未改 NVRAM，未修改 `/Library/Preferences/local.nullarc.phx-power-tune.conf`。

## 2026-12-15：Item #90 Stage 2——ALIB(0x0C) 45W SMU13 限幅 + 遥测 kext 预置（未重启、未推送）

- 目标：在保留 `DUAP` 50W EC 墙的前提下，用本机固件原生 `\_SB.ALIB(0x0C)` 包把 SMU13 的 `STAPM = fPPT = sPPT = 45000 mW` 拉低 5W，让 `CPPC_BOOST=1` 的多核突发先被 SMU13 平滑限幅，不去触发 EC 50W 墙的 545 MHz 迟滞悬崖；同时部署只读遥测版 `PhxBringup.kext`。
- 固件契约复核（`acpi-review/`）：`SSDT-5.aml`（`CB-01   `，33814 字节）的 `\_SB.ALIB`（`Method (ALIB, 2, NotSerialized)`）在 `Arg0 == 0x0C` 分支调用 `A032 (Arg1)`；`A032` 以 `{tag, u32}` 列表遍历，tag `0x05/0x06/0x07` 分别经 `A018` 写入 SMU13 的 STAPM/fPPT/sPPT。OEM 自身 `TCAM()`→`DUAP()` 在 AC 下也用 `STAPM = 0xAFC8`（45000 mW），因此 45W 取值与 OEM 表一致，不是新常量。
- 表改动：`SSDT-DYTC-50W.dsl` 增加 `External (_SB_.ALIB, MethodObj)`，在 `Scope (\_SB.PCI0.LPC0.EC0.VPC0)` 下新增 **scope 级** `Name (PLVL, Buffer (0x11))`（`0x11,0x00` + 三组 `tag,0xC8,0xAF,0x00,0x00`），`DINI` 在 `DYTC(0x000FB001)`、`DYTC(0x00105001)` 之后以 `If (CondRefOf (\_SB.ALIB))` 守卫调用 `\_SB.ALIB (0x0C, PLVL)`。`Name` 放在方法内会触发 iasl Remark 2173（方法内建命名对象低效），故置于 scope 级。
- 编译与字节校验：`iasl 20200925` 编译 **0 Errors / 0 Warnings / 0 Remarks / 0 Optimizations**，AML 425 字节（原 355），`DYTC50W`、校验和为 0；AML 中 17 字节包 `11 00 05 C8 AF 00 00 06 C8 AF 00 00 07 C8 AF 00 00` 逐字节命中，反汇编往返与源等价（`PLVL` 仍在 `Scope` 级、`ALIB(0x0C, PLVL)` 在 `DINI` 内）。
- 遥测 kext：取 nullarc `smu13-power-leveling` 仓库 `a6ac539`（`kKextBuild=36` 不变）的 `build/v2-private/PhxBringup.kext`；`codesign --verify --deep --strict` PASS，Mach-O UUID `33E38673-3A4D-328C-8141-0CB295334D57`，二进制 SHA-256 `738c8ac7…3ea24e`。该构建只新增只读 `debug.phx_pm_stapm_opn_mw` / `debug.phx_pm_stapm_cur_mw` 两个遥测字段，功率限幅写入路径因 gate 关闭而**未编译进二进制**（无 `powerLimitApply` 符号）。
- 离线校验：`plutil -lint` OK；OpenCore 1.0.8 `ocvalidate` `No issues found`（exit 0）；`tools/validate_repository.py` 全项通过；`tools/` 回归 37 项（新增 ALIB 包固定测试）、`tests/test_stage_efi_deploy.py` 15 项全部通过；`boot-args` SHA-256 仍为 `beb01e5f…22b9`，SMBIOS/`ROM` 仍为空。
- 实机 ESP 预置（2026-12-15，`disk0s1`，无重启）：挂载后新建 `/private/var/db/nullarc-item90-leveling-20261215/`，完整备份 live `PhxBringup.kext`（`5d56d730…a288bd`）、`SSDT-DYTC-50W.aml`（`820a095a…dcec70`）、`config.plist`（`5ee09ef5…315042`）并写入 `MANIFEST.sha256`（`shasum -c` 全部 OK）。随后以遥测版 kext（`738c8ac7…3ea24e`，UUID `33E38673`）替换 `Kexts/PhxBringup.kext`、以 425 字节新表（`c689f091…282d05`）替换 `ACPI/SSDT-DYTC-50W.aml`；两者 `root:wheel` 权限保持，部署副本 `codesign --verify --deep --strict` PASS，`strings` 只含两个 `phx_pm_stapm_*_mw` 遥测符号且 `powerLimitApply` 计数为 0。
- live 配置未变：`config.plist` 与备份逐字节相同（`cmp` 一致），`boot-args` SHA-256 仍为 `beb01e5f…22b9`，SMBIOS/`ROM` 未触碰，`plutil -lint` 与 `ocvalidate 1.0.8` 均通过。
- 回滚：`/private/var/db/nullarc-item90-leveling-20261215/rollback-item90.sh`（root、`bash -n` 通过）先校验 `MANIFEST.sha256`，再恢复两个原件与 `config.plist`（live 配置与备份不符时需 `--force`），最后干净卸载。
- 边界：本阶段仅本地提交，**未推送、未开 PR**；ALIB 45W 限幅与遥测 kext 当时为预置状态，随后已由上方 2026-12-15「Item #90 实机基线」条目确认重启验证通过；`disk0s1` 已干净卸载（`Mounted: No`），未改 NVRAM、未修改 `/Library/Preferences/local.nullarc.phx-power-tune.conf`。

## 2026-12-15：Darwin 开机 50W DUAP 解锁（实机重启验证通过，Fn+Q 已按 Plan A 退役）

- 目标：绕过 macOS 无 Lenovo ITS 服务时 BIOS 默认 `ITSM=0x00`（`DUAT`，16" AC SPL 26W）导致的 SMU13 降频（545 MHz / 400 MHz memclk）。
- 固件契约（`acpi-review/` 44 张 AML 表复核）：`\_SB.PCI0._INI` 调用 `^LPC0.EC0.VPC0.DINI()`；Lenovo SSDT `CB-01   ` 的 `DINI` 依据 `ITSM` 初始化，`DYTC` 为原生 v5 处理入口（`0x000FB001` 清 MMC `0x0800`；`0x00105001` → `ITSM=0x05` DUAP 50W；`0x0012B001` → `DUPF` 65W；`0x0013B001` → `DUBT` 22W）。
- **实机重启结果（macOS Tahoe 26.7.2 / Darwin 25.6.0）：开机 50W 解锁成功——持续 SPL 50.00W、突发 fPPT 65.4W、全核约 4.34 GHz（`pst=0`），0 ACPI/GPU 故障。** `Fn+Q` 在本机不产生 EC `_Q3E` 查询，因此 `_Q3E` 处理器与 `_Q3E→XQ3E` 重命名补丁从未触发。
- Plan A（机主批准）：退役 `SSDT-DYTC-FnQ.aml` 与其 `_Q3E` 方法、移除 `EC0._Q3E -> XQ3E` 精确补丁，只保留干净的开机 50W 路径。新表 `EFI/OC/ACPI/SSDT-DYTC-50W.dsl`/`.aml`（OEM Table `TB21`/`DYTC50W`）：仅在 `Scope (\_SB.PCI0.LPC0.EC0.VPC0)` 下提供 `DINI`，先调用改名后的 `XINI`，Darwin 下再执行 `DYTC(0x000FB001)` + `DYTC(0x00105001)`。
- 编译与字节校验：`iasl 20200925` 编译 **0 Errors / 0 Warnings / 0 Remarks / 0 Optimizations**，AML 355 字节、`DYTC50W`、校验和为 0；反汇编往返与源等价。保留的 `DINI→XINI` Find 模式在全部 44 张固件 AML 中仅命中 `SSDT-1.aml` 1 次（`@0x250e`, flags `0x08` Serialized），且只有方法名字节不同。
- 配置：`ACPI/Add` 指向 `SSDT-DYTC-50W.aml`；`ACPI/Patch` 保留两条 DSDT patch 与唯一一条 `TableSignature=SSDT`、`OemTableId=CB-01   `、`TableLength=50186`、`Count=1` 的 `DINI→XINI` 重命名。`boot-args` SHA-256 仍为 `beb01e5f…22b9`，SMBIOS/`ROM` 仍为空。
- 离线校验：`plutil -lint` OK；OpenCore 1.0.8 `ocvalidate` `No issues found`（exit 0）；`tools/validate_repository.py` 全项通过（`dytc_50w_boot_unlock_valid`）；`tools/` 回归 36 项通过。
- 实机 ESP 同步（2026-12-15，`disk0s1`，无重启）：备份沿用 `/private/var/db/nullarc-dytc-fnq-20261215/`（新增 `planA-pre/` 快照：同步前 live `config.plist` 与整个 `ACPI/` 目录），用 `SSDT-DYTC-50W.aml`（SHA-256 `820a095a…dcec70`）替换 `SSDT-DYTC-FnQ.aml`，live `config.plist` 移除 `_Q3E→XQ3E` 补丁并把 `ACPI/Add` 指向新表（同步后 SHA-256 `5ee09ef5…315042`）。live `PlatformInfo`（SMBIOS/6 字节 `ROM`）、`NVRAM`（`boot-args` SHA-256 `beb01e5f…22b9`）、`Kernel`、`DeviceProperties` 均与备份逐项相同，`plutil -lint` 与 `ocvalidate` 通过。
- 回滚：`/private/var/db/nullarc-dytc-fnq-20261215/rollback-dytc-fnq.sh`（root、`bash -n` 通过）挂载 `disk0s1`、校验 live 配置仍等于 `config.plist.deployed` 或 `config.plist.planA`（`--force` 可跳过）、恢复 `config.plist.orig`、删除 `SSDT-DYTC-FnQ.aml` 与 `SSDT-DYTC-50W.aml`、`plutil -lint` 后卸载。
- 边界：`disk0s1` 同步后已干净卸载（`Mounted: No`），未重启、未改 NVRAM、未修改 `/Library/Preferences/local.nullarc.phx-power-tune.conf`。`Fn+Q` 三档循环在本机型不可用（无 EC `_Q3E` 查询）。

## 2026-12-15：Wave 3 Boot 1 & Boot 2 实机验收（100% 通过，已同步仓库）

- 目标：把 2026-12-15 的 Wave 3 Boot 1/Boot 2 实机验证状态同步进仓库：更新 `PhxBringup`/`SMCPhxSensor` 二进制、去掉 `phxdebug=1`、收窄 SIP、记录 7 个 SMC 键与读卡器实机结果。
- 实机环境：ThinkBook 16 G6+ AHP（`21LG`），macOS Tahoe 26.7.2（`25G332`）/ Darwin 25.6.0，OpenCore 1.0.8 RELEASE。
- Boot 1（2026-12-15 14:20）：`PhxBringup.kext` v2（UUID `5EB3B80F-23ED-30E9-8E49-16A7509C5C12`，SHA-256 `5d56d730…a288bd`，`kKextBuild=36`）；`SMCPhxSensor` 首版（`78560B90`）未通过完整键验证，Boot 2 前替换。
- Boot 2（2026-12-15 15:08，commit `bfbd945`）：`SMCPhxSensor.kext` 新二进制 UUID `F5883FC8-C8EC-348E-B2BC-789231283CB6`、SHA-256 `ce02f263…e11bb`、`wrmsr` 计数 0、`codesign --verify --deep --strict` PASS；`PhxBringup` 仍为 `5EB3B80F`/build 36。
- `boot-args`：移除 `phxdebug=1`，最终字符串 `revpatch=cpuname,sbvmm ipc_control_port_options=0 -vi2c-force-polling alcid=11 phx780m=1 phx_uma_vram=2 -btleadv`，SHA-256 `beb01e5f…22b9`。
- SIP：`csr-active-config = 03080000`（`0x803`），`NVRAM Protections` 保持启用；Boot 2 实机验证 PASS。
- 实机结果：零故障，`phxfb-boot=1`，WindowServer 正常运行，故障计数 `uma_vram/hang_kills/soft_resets/pm_errors = 0 0 0 0`；SMCPhxSensor 的 `TC0D`/`TC0E`/`TC0F`/`TC0P`/`PCPC`/`PCPT`/`PSTR` 共 7 键全部在线；RTS522A SD 读卡器可用。
- 离线校验：`plutil -lint` OK；OpenCore 1.0.8 `ocvalidate` `No issues found`（exit 0）；`tools/validate_repository.py` 全项通过；`tools/` 回归 32 项、`tests/test_stage_efi_deploy.py` 全部通过；仓库 `MLB`/`SystemSerialNumber`/`SystemUUID` 为空、`ROM` 为空字节。
- 仓库变更：替换 `EFI/OC/Kexts/{PhxBringup,SMCPhxSensor}.kext`；`config.plist` 去掉 `phxdebug=1`、`csr-active-config` 改 `03080000`、`Kernel/Add` 在 `VirtualSMC` 之后插入 `SMCPhxSensor`；同步更新 `README.md`、`docs/{COMPONENTS,STATUS,GPU-SUPPORT}.md` 与校验/回归测试。
- 边界：仅读取 `disk0s1`（只读挂载后已立即卸载，`Mounted: No`），未写内盘 EFI、未改 NVRAM/AuxKC、未重启；本次只提交本地分支，推送与 PR #6 由协调者处理。

## 2026-12-15：Item #84 Stage 1（OpenCore 1.0.8 RELEASE + 清理 + RTS522A 读卡器，离线）
- 目标：把仓库 EFI 升级为 OpenCore 1.0.8 RELEASE、关闭调试日志、清除禁用/未引用组件、加入 RTS522A 读卡器驱动，并准备 Stage 2 安全部署脚本；本阶段完全离线。
- OpenCore：下载官方 `OpenCore-1.0.8-RELEASE.zip`（`gh release download 1.0.8 -R acidanthera/OpenCorePkg`），只替换 `EFI/BOOT/BOOTx64.efi`、`EFI/OC/OpenCore.efi`、`EFI/OC/Drivers/{OpenRuntime,OpenCanopy,ResetNvramEntry}.efi`；`HfsPlus.efi` 与 `EFI/OC/Resources/` 保持不变（`Misc.Audio.AudioSupport=false`，无需 `Resources/Audio`）。RELEASE 二进制不含 DEBUG 断言字符串（DEBUG 版有 2208 条 DEBUG-only 字符串，RELEASE 版为 0），SHA-256 已固定进 `tools/validate_repository.py`。
- 调试日志：`Misc.Debug.Target 65 → 0`、`AppleDebug true → false`、`ApplePanic true → false`；`DisableWatchDog=false`、`DisplayLevel=0` 保持。
- Kernel/Add：删除全部 19 条禁用条目（Broadcom 四件套、`AMFIPass`、`DebugEnhancer`、`NullEthernet`、`SMCLightSensor`、`UTBDefault`、`USBPorts`、`HoRNDIS`、`RtWlanU*`、旧 `AirportItlwm`/`AirportItlwm-Tahoe`、`IntelBTPatcher-Tahoe`、`VoodooGPIO`、`VoodooPS2` 的 `VoodooInput`/`Mouse`/`Trackpad` 条目）；启用条目顺序不变。
- ACPI：删除 5 张表单（`SSDT-Disable_Network_GPP6`、`SSDT-CPUR`、`SSDT-ALIB`、`SSDT-ALIB-TB21`、`SSDT-BFCOPY`）及 build34 `MOVE→XOVE` patch；仅保留 S5 与 TPDF 两条 DSDT patch。
- `SSDT-BFCOPY` + `phx-legacy-boot` 依据：在 nullarc 源码树（`src/phxbringup/v2/`、`src/phxaccel/` 及其上层目录）递归 `grep -rn` 搜索 `BFCOPY` 与 `phx-legacy-boot` 均无匹配（`grep` 退出码 1），`PhxBringup` v2（`kKextBuild=36`）与 `PhxAccel` 源码及已编译 kext 字符串均不读取，故移除。
- 读卡器：`RealtekCardReader.kext` 0.9.8（`science.firewolf.rtsx`，`IOPCIMatch 0x522A10EC`）+ `RealtekCardReaderFriend.kext` 1.0.5（`science.firewolf.rtsf`，Lilu 插件）；均取自 `0xFireWolf/*` RELEASE 资产，x86_64，Darwin `25.0.0–25.99.99`。v0.9.8 默认使用新的卡信息格式，macOS 26 无需 boot-arg（`-iosdlccd` 只用于旧系统）；Friend 1.0.5 的上游说明明确支持 Tahoe 且要求 Reader 0.9.8。
- 部署助手：新增 `tools/stage_efi_deploy.py`（默认 dry-run；`--apply` 才写入），保留目标 EFI 的 `MLB`/`SystemSerialNumber`/`SystemUUID`、写入 6 字节 `ROM`、要求 `boot-args` 与目标逐字节一致、写入前 `plutil -lint` + 匹配版本 `ocvalidate`、备份目标 EFI 并生成可执行 `rollback-efi.sh`；新增 `tests/test_stage_efi_deploy.py`。
- 校验结果：`plutil -lint` OK；OpenCore 1.0.8 `ocvalidate` 报告 `No issues found`（exit 0）；`tools/validate_repository.py` 全项通过；`tools/` 回归 28 项、`tests/test_stage_efi_deploy.py` 15 项全部通过；`boot-args` 全文 SHA-256 与 `origin/main` `49b0e2c` 完全一致（`de23299a…098cf`）。
- 保留未启用的 bundle：`AMFIPass.kext`、`UTBDefault.kext`、`AirportItlwm-Tahoe.kext`、`IntelBluetoothFirmware.kext`、`IntelBTPatcher.kext` 仍被 `variants/` 中已记录的历史/回退配置引用，故只从主配置移除条目，不删除文件。
- 边界：未挂载/写入 `disk0s1`（`/Volumes/EFI`），未改 NVRAM、`/Users/Shared/phx-v2`、`/Library/Extensions`，未重启，未推送远端；读卡器与 RELEASE 构建尚未实机验证。

## 2026-12-14：Item #59 Stage 2B/2C 实机双满血验收 + Stage 3 仓库同步（已结单）
- 结论：机主实机验收满意，确认**保持当前 ForbiddenItlwm 配置**，并将其同步为仓库脱敏主基线。
- 实机验收（macOS 26.7.2 `25G332`，AX210 `0x2725`）：
  - Wi-Fi：`ForbiddenItlwm 0.7.0-beta.4` + `BTLEAdvFixup 0.9.13` 加载，`AirportItlwm`/`IntelBTPatcher` 已禁用未加载；`en1` 5 GHz 160 MHz ch36 连通，`awdl0` UP/RUNNING。
  - 蓝牙：`BTLEAdvFixup` 的 advertising / scanning / randomAddress / extendedConnection **4/4** `bluetoothd` pattern 均恰好一次匹配并 patch；零本 boot panic。
  - AirDrop：Listener 工作在 **ch149 @ 80 MHz 极速模式**（`country learned: Yes`、`fallbacks=0`、`firmware faults=0`），`check_compat.sh` 第 1–7 项全绿。
  - GPU：780M 零拷贝 `zc_faults=0`/`uma_vram_faults=0`/`hang_kills=0`/`soft_resets=0`，`M2 REARM OK`（`phxfb-boot=1`），未见故障。
- 仓库变更：脱敏主 `EFI/OC/config.plist` 应用最小集合——禁用 `AirportItlwm-Tahoe` 与 `IntelBTPatcher-Tahoe`；在 `Lilu → IntelBluetoothFirmware-Tahoe → BlueToolFixup-Tahoe` 之后启用 `BTLEAdvFixup`、`ForbiddenItlwm`（`x86_64`，Darwin `25.0.0–25.99.99`）；`boot-args` 末尾追加一次 `-btleadv`（原有参数全部保留）。`tools/validate_repository.py` 的 live 基线断言同步更新到本配置。
- 运维提示：
  - **升级 macOS 前先临时移除 `-btleadv`**，确认新系统栈与 `BTLEAdvFixup` 兼容后再恢复。
  - 任何 `boot-args` 改动都必须同步更新 `phx-v2` 密封摘要（`startup-config.{m2,trial}.json` 的 `boot_args_sha256`），否则 `phx_v2_startup.py` 会以 `hidpi-contract-digest-mismatch` 拒绝启动配置。
- 边界：本次仅改仓库脱敏配置/文档/校验脚本，未写入内盘 ESP、未改 `/Library/Extensions`/AuxKC/NVRAM、未重启。

## 2026-12-14：Item #59 Stage 1（ForbiddenItlwm 离线准备，未实机）
- 目标：评估以 `ForbiddenItlwm 0.7.0-beta.4` + `BTLEAdvFixup 0.9.13` 替换 `AirportItlwm-Tahoe` + `IntelBTPatcher-Tahoe`，启用 AWDL/AirDrop。
- 已完成：官方只读兼容检查（AX210 / macOS 26.7.2 `25G332`，无 WARN/FAIL）；`v0.7.0-beta.4` 资产 SHA-256 与结构核验；live 内盘 ESP（`disk0s1`）只读备份（389 文件）后立即卸载；以 live 为基线生成目标配置并完成 `plutil`/`plistlib`/匹配 OpenCore 1.0.8 DEBUG `ocvalidate` 离线校验；新增脱敏变体 `variants/forbiddenitlwm-tahoe`。
- 边界：本阶段未写入内盘 ESP、未改 `/Library/Extensions`/AuxKC/NVRAM、未重启、未推送远端。主 `EFI/OC/config.plist` 未改；live 的 `PhxBringup` 等漂移项保持原样。
- 结论：兼容与离线校验通过，可进入 Stage 2；AWDL/AirDrop、联网、配对与睡眠唤醒尚未实机验证。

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

## 2026-12-02：同步本机现网运行的 macOS 26.7.2 + Radeon 780M NullArc EFI 基线

- 从 2026-12-02 捕获的本机只读快照 `live-efi-snapshot-20261202/EFI` 同步 `EFI/`，未访问 `/dev/disk0s1`、未改动实际启动 EFI 或 Windows EFI。
- 本机运行 macOS Tahoe 26.7.2（Build `25G332`）/ Darwin 25.6.0；OpenCore 1.0.8 DEBUG（`DBG-108-2026-09-27`，`EFI/BOOT/BOOTx64.efi` 和 `EFI/OC/OpenCore.efi` 均与官方 1.0.8 DEBUG 发布包逐字节一致），OpenCanopy `Acidanthera\GoldenGate`，`Timeout=3`、`UIScale=1`。
- 主配置启用 `AirportItlwm-Tahoe.kext` 2.4.0（Tahoe `25.0.0–25.99.99`，实机 `en1`）与 Tahoe 蓝牙三件套 `IntelBluetoothFirmware-Tahoe.kext` 2.5.3、`IntelBTPatcher-Tahoe.kext` 2.5.3、`BlueToolFixup-Tahoe.kext` 2.7.2，并启用 `ExtendBTFeatureFlags=true`；实机蓝牙控制器已开启。
- 主配置同时启用 `PhxBringup.kext` 1.0.0、`PhxCPPC.kext` 1.0.2、`SimpleHDA.kext` 1.0.1、`ItlXhciKick.kext` 0.1.0、`ThinkBookPanelEDID.kext` 1.0.0、`RealtekRTL8111.kext`、VoodooPS2/VoodooI2C、USBToolBox/UTBMap、VirtualSMC/Battery/EC/NVMeFix 等当前基线组件；`UTBDefault.kext`、`VoodooGPIO`、PS2 Mouse/Trackpad 与第二个 `VoodooInput` 保持禁用。
- 实机图形状态：Radeon 780M 以 `PhxBringup`/NullArc 栈工作，Metal 3，4 GB VRAM（High-UMA，`phx_uma_vram=2`，`phx-fb-size=4294967296`，`phx-uma-full-bytes=3959422976`，`phx-uma-alias-matched=Yes 4096/4096`，`debug.phx_mem_cap_mb=6144`），内屏 `2560x1600 @ 120.00 Hz`（`1280x800 HiDPI`），零拷贝 framebuffer（`debug.phxfb_zerocopy=1`），PM 活跃（`debug.phx_pm_mode=1`、`cg=1`、`gfxclk=800`、`phx_hang_kills=0`）。`PhxAccel.kext`、`NVMTLDriver.bundle`、Mesa RADV、GPU 固件与可选电源 LaunchDaemon 属 macOS 用户态/系统组件，不在 EFI 内。
- 同步时排除全部 `.config-before-*`、`Nullarc34Install3Rollback/`、`PhxBringup-HostReadOnly-rollback-*`、`PhxBringup-UMA-backup-*`、`.PhxBringup-before-*`、`*.bak`、`*.hex`、`opencore-*.txt`、`DSDT*` 与 `.DS_Store`/`._*`；移除已不在现网 EFI 的 `RDNA3Driver`、`NootedRed`、`HoRNDIS`、`RtWlanU*`、`Rtl89Driver`、`NullEthernet`、`RealtekBluetoothFirmware`、`RealtekCardReader`、旧 `BlueToolFixup` 2.7.3 及未使用的 `SSDT-ALS0`/`SSDT-EC`/`SSDT-RMNE`/`SSDT-USB-Reset`/`SSDT-XOSI`。
- `EFI/OC/config.plist` 用 `plistlib` 清空全部 `IDENTITY_KEYS`：`SystemSerialNumber`、`MLB`、`SystemUUID` 为空字符串，`ROM`/`PasswordHash`/`PasswordSalt` 为空字节，`bluetoothInternalControllerInfo` 为 14 个零字节；`SystemProductName` 保留 `MacBookPro16,1`，其余 ACPI/Booter/DeviceProperties/Kernel/Misc/NVRAM/PlatformInfo/UEFI 设置与快照逐项一致。`phx-edid` 的 EDID 序列字段为 `00000000`。
- 校验器扩展：新增主基线断言（Tahoe Wi-Fi/蓝牙、核心 kext、UEFI 驱动、ACPI 表、三条 DSDT patch、boot-args、DeviceProperties）、仓库卫生检查（隐藏备份 plist、kext 备份目录、rollback/backup 目录、`.bak`、`.hex`、`.DS_Store`、`._*`）和 OpenCore 1.0.8 DEBUG 二进制哈希检查；保留 AX210 与官方蓝牙固定哈希、Mach-O、冲突、NVRAM 和实验配置自洽检查。回归测试 23 项通过。
- 仍未验证：完整 S3/S0ix 睡眠与休眠、外接 HDMI/USB-C 输出、VCN 硬件编解码、FairPlay/Apple DRM、复杂 Metal 计算边界，以及 AirDrop/AWDL/WPA3-only。
- 已完成全部离线校验（46 个 plist、7 份配置、23 项回归测试、OpenCore 1.0.8 DEBUG 二进制核验、零 SMBIOS/隐私与零回退残余审计）并同步推送至私有仓库远端 `main`。

## 2026-12-14 — Strict AMFI + NMTrust & Hardened PhxBringup v2 (Item #48)

- Enabled `NMTrust.kext` 1.0.0 (`E5E800F4`, after `Lilu.kext`, paired with AuxKC `NMTrustList.kext`) and disabled `AMFIPass.kext`.
- Removed `amfi=0x80`, `amfi_get_out_of_my_way=0x1`, and `-amfipassbeta` from `boot-args` (new `boot_args_sha256` synced to both `/Users/Shared/phx-v2/startup/startup-config.{m2,trial}.json`).
- Updated `PhxBringup.kext` to hardened v2 (`D5FDA1EF`, `kKextBuild=36`, CSPRNG `SurfaceShare` cookie + overflow-safe `BoTable`/`WiredBudget` + selector-22 guard + VCN 4.0.2).
- Live acceptance (Boot `DDEF3DDA`): `debug.nmtrust_routed=2`, `nmtrust_hashes=8`, full 780M zero-copy/hwcursor/VCN 4.0.2 H.264 & HEVC 1080p encode+decode PASS with 0 faults, and 3-way Hardened Runtime Library Validation proof confirmed unlisted and out-of-folder (`/tmp`) dylibs are rejected by AMFI.
