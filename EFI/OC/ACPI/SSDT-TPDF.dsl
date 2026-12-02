/*
 * ThinkBook 16 G6+ AHP (21LG).
 * Source recovered from the existing SSDT-TPDF.aml on 2026-11-12.
 * Recompiled AML payload was checked byte-for-byte; deployed AML is unchanged.
 */

DefinitionBlock ("", "SSDT", 2, "LOCAL", "TBTPDF", 0x00000001)
{
    External (_SB_.I2CA.TPDF, DeviceObj)
    External (_SB_.I2CA.TPDF.XSTA, MethodObj)    // 0 Arguments
    External (TPID, FieldUnitObj)

    Scope (\_SB.I2CA.TPDF)
    {
        Method (_STA, 0, NotSerialized)  // _STA: Status
        {
            If (_OSI ("Darwin"))
            {
                If ((\TPID == 0x06))
                {
                    Return (0x0F)
                }

                Return (Zero)
            }

            Return (XSTA ())
        }
    }
}
