// Requires the exact TPDF._STA -> XSTA rename supplied with this test.
// Preserve the firmware hardware selector and all non-Darwin behavior.
DefinitionBlock ("", "SSDT", 2, "LOCAL", "TBTPDF", 0x00000001)
{
    External (\_SB.I2CA.TPDF, DeviceObj)
    External (\_SB.I2CA.TPDF.XSTA, MethodObj)
    External (\TPID, FieldUnitObj)

    Scope (\_SB.I2CA.TPDF)
    {
        Method (_STA, 0, NotSerialized)
        {
            If (_OSI ("Darwin"))
            {
                If (\TPID == 0x06)
                {
                    Return (0x0F)
                }

                Return (Zero)
            }

            Return (XSTA ())
        }
    }
}
