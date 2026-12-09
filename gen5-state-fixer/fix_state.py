#!/usr/bin/env python3
"""
Gen 5 Pokémon save state fixer (melonDS / Delta C-Gear freeze).

Old melonDS builds (used by Delta, Delta Legacy and melonDS for Switch) can get
the emulated Wi-Fi chip stuck in "receiving" mode while the C-Gear is on. The
game then freezes when you save or enter an area. This script resets the
W_RFStatus register in the save state from 1 to 9 (idle), the same change as
the original gen5statefix tool.

Usage:
    python3 fix_state.py STATE [STATE ...]          # writes STATE.fixed copies
    python3 fix_state.py --in-place STATE           # overwrites, keeps STATE.bak
    python3 fix_state.py --check STATE              # only reports, changes nothing
    python3 fix_state.py --force STATE              # fix even if not stuck at 1
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

WIFI_RAM_SIZE = 0x2000
W_RFSTATUS = 0x214
TARGET = WIFI_RAM_SIZE + W_RFSTATUS
STUCK, IDLE = 1, 9
SECTION_HEADER = 16  # magic(4) + length(4) + reserved(8)
FILL = b"\xA5\xA5\x5A\x5A"


def locate_rfstatus(data: bytes):
    """Return (offset, method, version) of the W_RFStatus u16, or None."""
    version = None
    if len(data) >= 16 and data[:4] == b"MELN":
        major, minor = struct.unpack_from("<HH", data, 4)
        version = f"{major}.{minor}"
        p = 16
        while p + SECTION_HEADER <= len(data):
            magic = data[p:p + 4]
            length = struct.unpack_from("<I", data, p + 4)[0]
            if magic == b"WIFI":
                off = p + SECTION_HEADER + TARGET
                if length >= SECTION_HEADER + TARGET + 2 and off + 2 <= len(data):
                    return off, "sections", version
                break
            if length < SECTION_HEADER:
                break
            p += length

    # Fallback: the original tool's approach.
    i = data.find(b"WIFI")
    while i != -1:
        j = data.find(FILL, i + 4, i + 32 + 3)
        if j != -1 and j < i + 32:
            off = j + TARGET
            if off + 2 <= len(data):
                return off, "fallback", version
        i = data.find(b"WIFI", i + 1)
    return None


def process(path: Path, args) -> int:
    data = bytearray(path.read_bytes())
    loc = locate_rfstatus(data)
    if loc is None:
        print(f"{path}: no Wi-Fi data found. Is this a melonDS save state?")
        return 1
    off, method, version = loc
    value = struct.unpack_from("<H", data, off)[0]
    where = f"(melonDS state v{version}, W_RFStatus @ {off:#x} = {value}, {method})" if version else \
            f"(W_RFStatus @ {off:#x} = {value}, {method})"

    if value != STUCK and not args.force:
        print(f"{path}: doesn't have the C-Gear bug, nothing changed {where}")
        return 2
    if args.check:
        print(f"{path}: needs fixing {where}")
        return 0

    struct.pack_into("<H", data, off, IDLE)
    if args.in_place:
        backup = path.with_name(path.name + ".bak")
        shutil.copy2(path, backup)
        path.write_bytes(data)
        print(f"{path}: fixed in place (backup: {backup.name}) {where}")
    else:
        out = path.with_name(path.name + ".fixed")
        out.write_bytes(data)
        print(f"{path}: fixed -> {out.name} {where}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Fix melonDS/Delta Gen 5 Pokémon save states frozen by the C-Gear bug.")
    ap.add_argument("states", nargs="+", type=Path, help="save state file(s)")
    ap.add_argument("--in-place", action="store_true", help="overwrite the file (a .bak copy is kept)")
    ap.add_argument("--check", action="store_true", help="only report, don't write anything")
    ap.add_argument("--force", action="store_true", help="fix even if the status isn't stuck at 1")
    args = ap.parse_args()
    codes = [process(p, args) for p in args.states]
    return max(codes)


if __name__ == "__main__":
    sys.exit(main())
