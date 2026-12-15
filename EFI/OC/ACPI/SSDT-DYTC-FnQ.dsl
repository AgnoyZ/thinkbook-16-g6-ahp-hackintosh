/*
 * ThinkBook 16 G6+ AHP (21LG) Darwin-only thermal-mode bridge.
 *
 * Firmware contract (Lenovo SSDT, OEM Table ID "CB-01   "):
 *   \_SB.PCI0._INI calls ^LPC0.EC0.VPC0.DINI(). Under macOS there is no
 *   Lenovo ITS service, so the BIOS default ITSM (0x00 DUAT) caps the 16"
 *   AC SPL at 26 W and SMU13 drops to 545 MHz / 400 MHz memory clocks.
 *   VPC0.DYTC(Arg0) is the native DYTC v5 handler; VPC0.TCAM() applies
 *   DUAP/DUPF/DUBT power tables through \_SB.ALIB and XSMU.
 *
 * This table reuses the native handler instead of open-coding EC writes:
 *   VPC0.DINI (Serialized)  -> VPC0.XINI() then, on Darwin,
 *                              DYTC(0x000FB001) clear MMC override and
 *                              DYTC(0x00105001) enter DUAP (50 W SPL,
 *                              50 W sPPT, 65 W fPPT on AC). Replaces the
 *                              firmware DINI, which is renamed XINI by an
 *                              exact OpenCore ACPI patch.
 *   EC0._Q3E (Serialized)   -> Fn+Q cycle on Darwin, using root ITSM as
 *                              the current-mode indicator:
 *                                0x05 -> DYTC(0x0012B001) DUPF (65 W AC)
 *                                0x15 -> DYTC(0x0013B001) DUBT (22 W AC)
 *                                else -> DYTC(0x000FB001) then
 *                                        DYTC(0x00105001) DUAP (50 W AC)
 *                              Non-Darwin falls through to XQ3E(), the
 *                              renamed firmware Fn+Q handler.
 *   The firmware DINI/_Q3E declarations are renamed by two exact AML
 *   patches in config.plist; both must stay enabled with this table.
 */

DefinitionBlock ("", "SSDT", 2, "TB21", "DYTCFNQ", 0x00000001)
{
    External (_SB_.PCI0.LPC0.EC0_, DeviceObj)
    External (_SB_.PCI0.LPC0.EC0_.VPC0, DeviceObj)
    External (_SB_.PCI0.LPC0.EC0_.VPC0.XINI, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.LPC0.EC0_.VPC0.DYTC, MethodObj)    // 1 Arguments
    External (_SB_.PCI0.LPC0.EC0_.XQ3E, MethodObj)         // 0 Arguments
    External (ITSM, IntObj)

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

    Scope (\_SB.PCI0.LPC0.EC0)
    {
        Method (_Q3E, 0, Serialized)
        {
            If (_OSI ("Darwin"))
            {
                If (CondRefOf (\_SB.PCI0.LPC0.EC0.VPC0.DYTC))
                {
                    If ((ITSM == 0x05))
                    {
                        /* DUAP 50 W -> DUPF 65 W */
                        \_SB.PCI0.LPC0.EC0.VPC0.DYTC (0x0012B001)
                    }
                    ElseIf ((ITSM == 0x15))
                    {
                        /* DUPF 65 W -> DUBT 22 W */
                        \_SB.PCI0.LPC0.EC0.VPC0.DYTC (0x0013B001)
                    }
                    Else
                    {
                        /* DUBT 22 W / BIOS default -> DUAP 50 W */
                        \_SB.PCI0.LPC0.EC0.VPC0.DYTC (0x000FB001)
                        \_SB.PCI0.LPC0.EC0.VPC0.DYTC (0x00105001)
                    }
                }

                Return (Zero)
            }

            If (CondRefOf (\_SB.PCI0.LPC0.EC0.XQ3E))
            {
                \_SB.PCI0.LPC0.EC0.XQ3E ()
            }

            Return (Zero)
        }
    }
}