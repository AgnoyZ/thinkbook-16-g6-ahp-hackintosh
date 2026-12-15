/*
 * ThinkBook 16 G6+ AHP (21LG) Darwin-only 50 W boot unlock.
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
 *                             50 W sPPT, 65 W fPPT on AC).
 *   The firmware DINI declaration is renamed XINI by one exact OpenCore
 *   ACPI patch on SSDT "CB-01   "; that patch must stay enabled with this
 *   table.
 *
 * Live-verified 2026-12-15 (macOS Tahoe 26.7.2 / Darwin 25.6.0): 50.00 W
 * sustained SPL, 65.4 W burst fPPT, ~4.34 GHz all-core at pst=0, zero
 * ACPI/GPU faults. Fn+Q does not raise an EC _Q3E query on this model, so
 * no _Q3E handler or rename patch ships here.
 */

DefinitionBlock ("", "SSDT", 2, "TB21", "DYTC50W", 0x00000001)
{
    External (_SB_.PCI0.LPC0.EC0_, DeviceObj)
    External (_SB_.PCI0.LPC0.EC0_.VPC0, DeviceObj)
    External (_SB_.PCI0.LPC0.EC0_.VPC0.XINI, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.LPC0.EC0_.VPC0.DYTC, MethodObj)    // 1 Arguments

    Scope (\_SB.PCI0.LPC0.EC0.VPC0)
    {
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
            }

            Return (Zero)
        }
    }
}