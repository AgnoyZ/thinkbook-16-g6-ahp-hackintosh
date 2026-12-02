/*
 * ThinkBook 16 G6+ AHP (21LG) — \_SB.ALIB 本机版桩方法 (TB21-ALIB-STUB)
 *
 * 本机实况（依据 hardware-local\DSDT.aml，47947 字节，与启动日志中 DSDT 长度一致）：
 *   - 固件 DSDT 偏移 0x468 处是 AmlExternalOp(0x15)：
 *     External (_SB_.ALIB, MethodObj, 2 args) —— 固件自己声明“这个方法在别的表里”，本机并不定义它。
 *   - 唯一调用点：ACAD._PSR（DSDT.dsl 第 10787 行） ALIB (One, BUFF)，
 *     参数是 One 与 3 字节缓冲区 BUFF，**不是参考机的 0x0C + Package**；返回值未被使用。
 *   - 启动日志中 34 张固件 SSDT 全部被 ALIB→XLIB 补丁扫过，全部 replaced 0 of 0，
 *     证明本机任何表都没有定义 \_SB.ALIB。
 *
 * 结论：参考包（Firebat U6C）的 SSDT-ALIB 不适用——它假定的入口 (0x0C, Package) 本机不存在，
 * 依赖的 External (_SB_.XLIB) 本机也不存在；注入后只会把“ALIB 未定义”换成“XLIB 未定义”。
 *
 * 本文件给最小可用定义：2 个参数（与固件 External 声明的 ArgCount=2 一致），直接返回 Zero。
 * 作用仅是让 ACAD._PSR 的调用有目标，不再产生 AE_NOT_FOUND；不涉及任何 0x0C / APU 逻辑。
 */

DefinitionBlock ("", "SSDT", 2, "TB21", "ALIBSTUB", 0x00000000)
{
    Scope (\_SB)
    {
        Method (ALIB, 2, NotSerialized)
        {
            Return (Zero)
        }
    }
}
