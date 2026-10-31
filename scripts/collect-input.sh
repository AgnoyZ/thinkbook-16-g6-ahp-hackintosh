#!/bin/sh
# Local, read-only hardware queries. Writes only beside this script.
umask 077
LC_ALL=C
export LC_ALL
VERSION=2.0
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 1
OUTPUT_ROOT=
SKIP_STORAGE=0
MAX_FILE_BLOCKS=65536

usage() {
    echo "Usage: sh collect-input.sh [--out DIRECTORY] [--skip-storage]" >&2
    echo "  --out DIRECTORY   write the new report under an existing writable volume" >&2
    echo "  --skip-storage    skip disk/APFS/NVMe probes if Recovery storage services hang" >&2
}

while [ "$#" -gt 0 ]; do
    case "$1" in
        --out)
            [ "$#" -ge 2 ] || { usage; exit 64; }
            OUTPUT_ROOT=$2
            shift 2
            ;;
        --skip-storage)
            SKIP_STORAGE=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            usage
            exit 64
            ;;
    esac
done

if [ -n "$OUTPUT_ROOT" ]; then
    case "$OUTPUT_ROOT" in
        /*) OUT="$OUTPUT_ROOT" ;;
        *) OUT="$SCRIPT_DIR/$OUTPUT_ROOT" ;;
    esac
    case "$OUT" in
        */.|*/..|*/../*|*/./*) echo "Output path must not contain . or .. components." >&2; exit 64 ;;
    esac
else
    OUT="$SCRIPT_DIR/hackintosh-diagnostics-$(date +%Y%m%d-%H%M%S)-$$"
fi
ACTIVE_JOB=
ACTIVE_WATCH=
COUNT=0
OK=0
FAILED=0
MISSING=0
TIMEDOUT=0

cleanup() {
    if [ -n "$ACTIVE_WATCH" ]; then
        kill "$ACTIVE_WATCH" 2>/dev/null
        wait "$ACTIVE_WATCH" 2>/dev/null
    fi
    if [ -n "$ACTIVE_JOB" ]; then
        kill -TERM "$ACTIVE_JOB" 2>/dev/null
        kill -KILL "$ACTIVE_JOB" 2>/dev/null
        wait "$ACTIVE_JOB" 2>/dev/null
    fi
}
trap cleanup 0
trap 'echo "Interrupted. Partial results remain in: $OUT"; exit 130' INT TERM HUP

capture() {
    LABEL=$1
    LIMIT=$2
    shift 2
    COUNT=$((COUNT + 1))
    FILE="$OUT/$LABEL.txt"
    printf '  [%s] %s\n' "$COUNT" "$LABEL"
    printf '%s\t' "$LABEL" >> "$OUT/commands.tsv"
    printf '%s ' "$@" >> "$OUT/commands.tsv"
    printf '\n' >> "$OUT/commands.tsv"
    if ! command -v "$1" >/dev/null 2>&1; then
        printf 'Unavailable command: %s\n' "$1" > "$FILE"
        printf '%s\tMISSING\t127\n' "$LABEL" >> "$OUT/status.tsv"
        MISSING=$((MISSING + 1))
        return 0
    fi
    # Limit each command's output and runtime; preserve errors and partial output.
    (ulimit -f "$MAX_FILE_BLOCKS" 2>/dev/null; exec "$@") > "$FILE" 2>&1 &
    ACTIVE_JOB=$!
    (
        CHILD_SLEEP=
        trap 'if [ -n "$CHILD_SLEEP" ]; then kill "$CHILD_SLEEP" 2>/dev/null; wait "$CHILD_SLEEP" 2>/dev/null; fi; exit 0' TERM INT HUP
        sleep "$LIMIT" &
        CHILD_SLEEP=$!
        wait "$CHILD_SLEEP"
        CHILD_SLEEP=
        if kill -0 "$ACTIVE_JOB" 2>/dev/null; then
            : > "$OUT/$LABEL.timeout"
            kill -TERM "$ACTIVE_JOB" 2>/dev/null
            sleep 2 &
            CHILD_SLEEP=$!
            wait "$CHILD_SLEEP"
            CHILD_SLEEP=
            kill -KILL "$ACTIVE_JOB" 2>/dev/null
        fi
    ) &
    ACTIVE_WATCH=$!
    wait "$ACTIVE_JOB" 2>/dev/null
    RC=$?
    kill "$ACTIVE_WATCH" 2>/dev/null
    wait "$ACTIVE_WATCH" 2>/dev/null
    ACTIVE_JOB=
    ACTIVE_WATCH=
    if [ -f "$OUT/$LABEL.timeout" ]; then
        STATE=TIMEOUT
        TIMEDOUT=$((TIMEDOUT + 1))
    elif [ "$RC" -eq 0 ]; then
        STATE=OK
        OK=$((OK + 1))
    else
        STATE=ERROR
        FAILED=$((FAILED + 1))
    fi
    printf '%s\t%s\t%s\n' "$LABEL" "$STATE" "$RC" >> "$OUT/status.tsv"
}

capture_skipped() {
    LABEL=$1
    REASON=$2
    COUNT=$((COUNT + 1))
    printf '%s\n' "Skipped: $REASON" > "$OUT/$LABEL.txt"
    printf '%s\tSKIPPED\t0\n' "$LABEL" >> "$OUT/status.tsv"
}

# Collection starts here.
if [ "$(uname -s)" != Darwin ]; then
    echo "Run this script in macOS Recovery or macOS, not Windows/Linux."
    exit 1
fi
if ! mkdir "$OUT"; then
    echo "Cannot create output beside this script. Use a writable external volume."
    exit 1
fi
printf 'label\tstatus\texit_code\n' > "$OUT/status.tsv"
printf 'label\tcommand\n' > "$OUT/commands.tsv"
cp "$0" "$OUT/collector-used.sh" 2>/dev/null
cat > "$OUT/READ-ME.txt" <<'NOTES'
PRIVATE LOCAL DIAGNOSTICS. Do not upload this folder publicly without review.
Hardware identifiers, disk/volume names, IP/MAC addresses and log text may appear.
No browsing history, documents, passwords or Wi-Fi credentials are requested.
No upload, download, disk mounting, EFI edits, NVRAM writes or kext loading occurs.
Commands unavailable in Recovery, access errors and timeouts are recorded.
An empty ioreg result does not prove a device is unsupported.
ACPI files are registry snapshots, not a complete raw BIOS ACPI-table dump.
Full I/O Registry files may be large. Command output is size limited.
Timeouts use the running system's timing and may be inaccurate if it is faulty.
The timer check requires an independent phone stopwatch to assess elapsed time.
Script timeout signals target only processes launched by this script.
Firmware EFI/configuration files are NOT automatically mounted or copied.
Keep the currently working EFI and pair this folder with its OpenCore log.
NOTES
cat > "$OUT/user-observations.txt" <<'NOTES'
Please fill in after collection (or send these details in chat):
Recovery or installed macOS:
EFI test-folder/config version used:
Built-in keyboard behavior:
Touchpad pointer / physical click / two-finger scroll:
External mouse model, physical port, hub/dock if any:
External keyboard model, physical port, hub/dock if any:
HIKSEMI boot SSD physical port (do not unplug it):
AC adapter connected or battery:
Phone stopwatch duration during the final 10-second timer:
Whether input is slow in OpenCore menu, Recovery, or both:
Last visible step if collection was interrupted:
NOTES
echo "Hackintosh diagnostics v$VERSION: $OUT"
echo "Queries are read-only. Some tools may be unavailable in Recovery."

echo "1/10: System, CPU and boot state"
capture system-version 10 sw_vers
capture kernel-version 10 uname -a
capture uptime 10 uptime
capture cpu-and-timing 15 sysctl kern.boottime kern.osversion kern.version hw.model hw.ncpu hw.physicalcpu hw.logicalcpu hw.cpufrequency hw.memsize hw.busfrequency machdep.cpu.brand_string machdep.cpu.family machdep.cpu.model machdep.cpu.features machdep.cpu.extfeatures machdep.cpu.leaf7_features machdep.tsc.frequency
capture boot-args 10 nvram boot-args
capture sip-status 10 csrutil status
capture authenticated-root-status 10 csrutil authenticated-root status
capture memory-statistics 10 vm_stat

echo "2/10: Complete registry and ACPI visibility"
capture ioreg-service 30 ioreg -p IOService -l -w0
capture ioreg-service-xml 30 ioreg -a -p IOService -l
capture ioreg-device-tree 25 ioreg -p IODeviceTree -l -w0
capture ioreg-acpi-plane 25 ioreg -p IOACPIPlane -l -w0
capture pci-devices 20 ioreg -r -c IOPCIDevice -l -w0

echo "3/10: Touchpad, PS/2, GPIO and HID"
for NAME in I2CA I2CD TPDF ELAN06FA GPIO KBC0 EC0; do
    capture "device-$NAME" 10 ioreg -r -n "$NAME" -l -w0
done
for CLASS in VoodooI2CACPIController VoodooI2CDeviceNub VoodooI2CHIDDevice VoodooI2CHIDEventDriver VoodooGPIO VoodooInput ApplePS2Controller IOHIDSystem IOHIDDevice; do
    capture "class-$CLASS" 10 ioreg -r -c "$CLASS" -l -w0
done
capture hid-device-list 15 hidutil list

echo "4/10: USB controllers, ports and devices"
capture usb-tree 20 ioreg -p IOUSB -l -w0
capture usb-host-controllers 15 ioreg -r -c IOUSBHostController -l -w0
capture usb-host-ports 15 ioreg -r -c IOUSBHostPort -l -w0
capture usb-profiler 30 system_profiler -timeout 20 -detailLevel mini SPUSBDataType

echo "5/10: Display, audio and hardware overview"
capture graphics-accelerators 15 ioreg -r -c IOAccelerator -l -w0
capture display-framebuffers 15 ioreg -r -c IOFramebuffer -l -w0
capture audio-devices 15 ioreg -r -c IOAudioDevice -l -w0
capture display-audio-profiler 40 system_profiler -timeout 25 -detailLevel mini SPDisplaysDataType SPAudioDataType
capture hardware-pci-profiler 30 system_profiler -timeout 20 -detailLevel mini SPHardwareDataType SPPCIDataType

echo "6/10: Network and Bluetooth (no connection or active scan)"
capture network-interfaces 10 ifconfig -a
capture network-hardware-ports 15 networksetup -listallhardwareports
capture network-state 10 scutil --nwi
capture network-registry 15 ioreg -r -c IONetworkInterface -l -w0
capture bluetooth-registry 15 ioreg -r -c IOBluetoothHCIController -l -w0
capture bluetooth-profiler 25 system_profiler -timeout 15 -detailLevel mini SPBluetoothDataType

echo "7/10: Battery, power and thermal state (no sleep or settings changes)"
capture battery-status 10 pmset -g batt
capture power-settings 10 pmset -g custom
capture power-assertions 15 pmset -g assertions
capture thermal-status 10 pmset -g therm
capture battery-registry 15 ioreg -r -c AppleSmartBattery -l -w0
capture power-root-domain 15 ioreg -r -c IOPMrootDomain -l -w0

echo "8/10: Storage layout and mounted filesystems (no mount or repair)"
if [ "$SKIP_STORAGE" -eq 1 ]; then
    capture_skipped disk-list "--skip-storage requested"
    capture_skipped apfs-layout "--skip-storage requested"
    capture mounted-filesystems 10 mount
    capture disk-free-space 10 df -h
    capture_skipped nvme-registry "--skip-storage requested"
    capture_skipped storage-profiler "--skip-storage requested"
else
    capture disk-list 20 diskutil list
    capture apfs-layout 20 diskutil apfs list
    capture mounted-filesystems 10 mount
    capture disk-free-space 10 df -h
    capture nvme-registry 15 ioreg -r -c IONVMeController -l -w0
    capture storage-profiler 30 system_profiler -timeout 20 -detailLevel mini SPNVMeDataType SPSerialATADataType
fi

echo "9/10: Loaded drivers, runtime errors and brief load samples"
capture loaded-kexts 25 kextstat
capture loaded-kernel-collections 25 kmutil showloaded
capture kernel-messages 15 dmesg
capture kernel-recent-log 35 log show --last 10m --style compact --info --predicate 'process == "kernel"'
capture recent-system-errors 25 log show --last 5m --style compact --predicate 'messageType == error OR messageType == fault'
capture cpu-process-sample 15 top -l 2 -s 1 -n 15 -o cpu
capture io-statistics 15 iostat -w 1 -c 3
grep -Ei 'Voodoo|I2C|ELAN|GPIO|XHC|USB|TSC|Forged|interrupt|timeout|timed out|stall|AMDI|AMD|Noot|RDNA|NVMe|AppleALC|SMC|ACPI.*(error|fail)' "$OUT/kernel-messages.txt" "$OUT/kernel-recent-log.txt" > "$OUT/kernel-hardware-filtered.txt" 2>/dev/null

echo "10/10: Start a phone stopwatch NOW. Expected wait: about 10 seconds."
date '+start %Y-%m-%d %H:%M:%S %z' > "$OUT/timer.txt"
sleep 10 &
ACTIVE_JOB=$!
wait "$ACTIVE_JOB"
ACTIVE_JOB=
date '+end   %Y-%m-%d %H:%M:%S %z' >> "$OUT/timer.txt"
echo "STOP stopwatch. Note actual seconds in user-observations.txt or chat."
{
    printf 'Collector version: %s\n' "$VERSION"
    date
    printf 'Queries: %s; OK: %s; errors: %s; missing: %s; timeouts: %s; skipped-storage: %s\n' "$COUNT" "$OK" "$FAILED" "$MISSING" "$TIMEDOUT" "$SKIP_STORAGE"
    printf 'OK means command exited successfully, not that hardware works.\n'
    printf 'Review status.tsv for gaps; keep partial output from failed commands.\n'
    printf 'No real-time input event recording, benchmarks or stress tests were run.\n'
    printf 'Hardware, driver, disk, EFI and NVRAM settings were not modified.\n'
} > "$OUT/SUMMARY.txt"
cksum "$OUT"/*.txt "$OUT"/*.tsv "$OUT/collector-used.sh" > "$OUT/checksums.cksum" 2>/dev/null
echo "Finished. Results: $OUT"
echo "Copy this entire folder back to your Windows efi ts folder."
echo "Keep it private: no automatic upload and no automatic redaction."
