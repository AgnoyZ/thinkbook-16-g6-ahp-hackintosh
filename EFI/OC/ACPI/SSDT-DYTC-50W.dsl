/*
 * ThinkBook 16 G6+ AHP (21LG) Darwin-only 50 W boot unlock + 45 W SMU13
 * leveling.
 *
 * Firmware contract (Lenovo SSDT, OEM Table ID "CB-01   "):
 *   \_SB.PCI0._INI calls ^LPC0.EC0.VPC0.DINI(). Under macOS there is no
 *   Lenovo ITS service, so the BIOS default ITSM (0x00 DUAT) caps the 16"
 *   AC SPL at 26 W and SMU13 drops to 545 MHz / 400 MHz memory clocks.
 *   VPC0.DYTC(Arg0) is the native DYTC v5 handler; VPC0.TCAM() applies the
 *   DUAP power table through \_SB.ALIB and XSMU.
 *
 * This table reuses the native handler instead of open-coding EC writes:
 *   VPC0.DINI (Serialized) -> VPC0.XINI() then, on Darwin,
 *                             DYTC(0x000FB001) clear any BIOS MMC override and
 *                             DYTC(0x00105001) enter DUAP (50 W SPL,
 *                             50 W sPPT, 65 W fPPT on AC), then
 *                             ALIB(0x0C, PLVL) level SMU13 to 45 W.
 *   The firmware DINI declaration is renamed XINI by one exact OpenCore
 *   ACPI patch on SSDT "CB-01   "; that patch must stay enabled with this
 *   table.
 *
 * ALIB(0x0C) is this machine's own firmware packet handler: SSDT-5 "CB-01   "
 * A032 walks a {tag, u32 value} list and forwards each entry to A018, which
 * writes the SMU13 mailbox. Tags 0x05/0x06/0x07 are STAPM/fPPT/sPPT in mW.
 * 45000 mW (0xAFC8) sits 5 W below the EC DUAP 50 W wall, so multi-core
 * bursts are capped by SMU13 before the EC can trip its 545 MHz hysteresis
 * cliff, while single/few-core CPPC_BOOST turbo still reaches 5.1 GHz.
 * The firmware TCAM()/DUAP() path passes its own 0x1B-byte XSMU buffer with
 * STAPM = 0xAFC8 on AC, so 0x0C with 0x11 bytes and the same 45 W value
 * matches the OEM shape exactly.
 *
 * Live-verified 2026-12-15 (macOS Tahoe 26.7.2 / Darwin 25.6.0): 50.00 W
 * sustained SPL, 65.4 W burst fPPT, ~4.34 GHz all-core at pst=0, zero
 * ACPI/GPU faults. Fn+Q does not raise an EC _Q3E query on this model, so
 * no _Q3E handler or rename patch ships here. The ALIB 45 W leveling is
 * staged but NOT yet boot-verified.
 */

DefinitionBlock ("", "SSDT", 2, "TB21", "DYTC50W", 0x00000001)
{
    External (_SB_.PCI0.LPC0.EC0_, DeviceObj)
    External (_SB_.PCI0.LPC0.EC0_.VPC0, DeviceObj)
    External (_SB_.PCI0.LPC0.EC0_.VPC0.XINI, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.LPC0.EC0_.VPC0.DYTC, MethodObj)    // 1 Arguments
    External (_SB_.ALIB, MethodObj)    // 2 Arguments

    Scope (\_SB.PCI0.LPC0.EC0.VPC0)
    {
        /* SMU13 power-limit packet for ALIB(0x0C): 0x05 = STAPM, 0x06 = fPPT,
         * 0x07 = sPPT, each 0xAFC8 = 45000 mW. Declared at scope level so the
         * method body allocates nothing (zero iasl remarks). */
        Name (PLVL, Buffer (0x11)
        {
            0x11, 0x00,
            0x05, 0xC8, 0xAF, 0x00, 0x00,
            0x06, 0xC8, 0xAF, 0x00, 0x00,
            0x07, 0xC8, 0xAF, 0x00, 0x00
        })

        Method (DINI, 0, Serialized)
        {
            If (CondRefOf (\_SB.PCI0.LPC0.EC0.VPC0.XINI))
            {
                \_SB.PCI0.LPC0.EC0.VPC0.XINI ()
            }

            If (_OSI ("Darwin"))
            {
                If (CondRefOf (\_SB.PCI0.LPC0.EC0.VPC0.DYTC))
                {
                    /* Drop any BIOS MMC override, then select DUAP. */
                    \_SB.PCI0.LPC0.EC0.VPC0.DYTC (0x000FB001)
                    \_SB.PCI0.LPC0.EC0.VPC0.DYTC (0x00105001)
                }

                If (CondRefOf (\_SB.ALIB))
                {
                    /* Level SMU13 STAPM = fPPT = sPPT = 45 W, 5 W under the
                     * DUAP 50 W EC wall, via the native A032/A018 packet. */
                    \_SB.ALIB (0x0C, PLVL)
                }
            }

            Return (Zero)
        }
    }
}
