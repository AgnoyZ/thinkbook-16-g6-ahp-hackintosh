// Local test for ThinkBook 21LG; verified Windows/DSDT path: PCI0.LPC0.EC0.
// Add only a Darwin-visible dummy EC; never disable or rename the real EC0.
DefinitionBlock ("", "SSDT", 2, "LOCAL", "TBEC", 0x00000001)
{
    External (_SB_.PCI0.LPC0, DeviceObj)

    Scope (\_SB.PCI0.LPC0)
    {
        Device (EC)
        {
            Name (_HID, "ACID0001")
            Method (_STA, 0, NotSerialized)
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
