/*
 * ThinkBook 16 G6+ AHP (21LG).
 * Source recovered from the existing SSDT-PNLF.aml on 2026-11-12.
 * Recompiled AML payload was checked byte-for-byte; deployed AML is unchanged.
 */

DefinitionBlock ("", "SSDT", 2, "CORP", "PNLF", 0x00000000)
{
    Device (PNLF)
    {
        Name (_HID, EisaId ("APP0002"))  // _HID: Hardware ID
        Name (_CID, "backlight")  // _CID: Compatible ID
        Name (_UID, 0x13)  // _UID: Unique ID
        Method (_STA, 0, NotSerialized)  // _STA: Status
        {
            If (_OSI ("Darwin"))
            {
                Return (0x0B)
            }
            Else
            {
                Return (Zero)
            }
        }
    }
}
