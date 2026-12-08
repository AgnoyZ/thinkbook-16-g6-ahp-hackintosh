/*
 * ThinkBook 16 G6+ AHP (21LG), firmware DSDT OemTableId "CB-01   ".
 *
 * Offline experiment "S5 _PRW suppression" (Item #41).
 *
 * Firmware spreads _PRW methods across four tables:
 *   DSDT       -> \_SB.PCI0.GPP0
 *   SSDT-21    -> \_SB.PCI0.GPP1, GPP8, GPP2, GPP5
 *   SSDT-27    -> \_SB.PCI0.GP19.XHC2, XHC3, XHC4, NHI0, NHI1
 *                 (GP11/GP12/SWUS also carry _PRW and are intentionally left alone)
 *   SSDT-28    -> \_SB.PCI0.GP17.XHC0, XHC1
 *
 * Each original _PRW method is renamed to XPRW by an OpenCore ACPI patch
 * (see variants/prw-s5-suppression/config.plist).  This SSDT then provides a
 * Darwin-only _PRW that reports wake capability Zero, so macOS never arms the
 * corresponding GPE for S3/S4/S5.  Non-Darwin boot calls the original XPRW,
 * preserving firmware behaviour for Windows.
 *
 * \_SB.PWRB has no _PRW in this firmware; power-button wake uses the fixed
 * FADT PM1 event and is deliberately untouched.
 */

DefinitionBlock ("", "SSDT", 2, "LOCAL", "TBS5PRW", 0x00000001)
{
    External (_SB_.PCI0.GPP0, DeviceObj)
    External (_SB_.PCI0.GPP0.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GPP1, DeviceObj)
    External (_SB_.PCI0.GPP1.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GPP2, DeviceObj)
    External (_SB_.PCI0.GPP2.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GPP5, DeviceObj)
    External (_SB_.PCI0.GPP5.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GPP8, DeviceObj)
    External (_SB_.PCI0.GPP8.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GP17.XHC0, DeviceObj)
    External (_SB_.PCI0.GP17.XHC0.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GP17.XHC1, DeviceObj)
    External (_SB_.PCI0.GP17.XHC1.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GP19.XHC2, DeviceObj)
    External (_SB_.PCI0.GP19.XHC2.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GP19.XHC3, DeviceObj)
    External (_SB_.PCI0.GP19.XHC3.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GP19.XHC4, DeviceObj)
    External (_SB_.PCI0.GP19.XHC4.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GP19.NHI0, DeviceObj)
    External (_SB_.PCI0.GP19.NHI0.XPRW, MethodObj)    // 0 Arguments
    External (_SB_.PCI0.GP19.NHI1, DeviceObj)
    External (_SB_.PCI0.GP19.NHI1.XPRW, MethodObj)    // 0 Arguments

    Scope (\_SB.PCI0.GPP0)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x08,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GPP1)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x08,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GPP2)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x0F,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GPP5)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x02,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GPP8)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x08,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GP17.XHC0)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x19,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GP17.XHC1)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x19,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GP19.XHC2)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x1A,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GP19.XHC3)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x1A,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GP19.XHC4)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x1A,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GP19.NHI0)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x1A,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }

    Scope (\_SB.PCI0.GP19.NHI1)
    {
        Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
        {
            If (_OSI ("Darwin"))
            {
                Return (Package (0x02)
                {
                    0x1A,
                    Zero
                })
            }

            Return (XPRW ())
        }
    }
}
