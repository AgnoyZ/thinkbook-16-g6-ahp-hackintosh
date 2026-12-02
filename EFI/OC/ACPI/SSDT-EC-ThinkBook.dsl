/*
 * ThinkBook 16 G6+ AHP (21LG).
 * Source recovered from the existing SSDT-EC-ThinkBook.aml on 2026-11-12.
 * Recompiled AML payload was checked byte-for-byte; deployed AML is unchanged.
 */

DefinitionBlock ("", "SSDT", 2, "LOCAL", "TBEC", 0x00000001)
{
    External (_SB_.PCI0.LPC0, DeviceObj)

    Scope (\_SB.PCI0.LPC0)
    {
        Device (EC)
        {
            Name (_HID, "ACID0001")  // _HID: Hardware ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (_OSI ("Darwin"))
                {
                    Return (0x0F)
                }

                Return (Zero)
            }
        }
    }
}
