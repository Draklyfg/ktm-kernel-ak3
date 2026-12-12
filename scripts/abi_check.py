#!/usr/bin/env python3
"""Compare Module.symvers CRCs against the in-tree GKI ABI list (.stg).

Report-only: prints every symbol whose CRC differs or that is missing,
so a human can attribute each difference before flashing. Vendor modules
in vendor_dlkm were built against the stock kernel; a changed CRC on a
symbol they use means the module will refuse to load.
"""
import sys

def load_stg(path):
    crc = {}
    for line in open(path, errors="replace"):
        parts = line.split()
        # .stg lines look like: 'symbol' = { crc = 0x..., type = ... }
        if len(parts) >= 5 and parts[1] == "=" and parts[3] == "crc":
            name = parts[0].strip("'")
            crc[name] = parts[5].rstrip(",")
    return crc

def load_symvers(path):
    crc = {}
    for line in open(path, errors="replace"):
        parts = line.split()
        if len(parts) >= 2:
            crc[parts[1]] = parts[0]
    return crc

def main():
    stg = load_stg(sys.argv[1])
    sym = load_symvers(sys.argv[2])
    print(f"ABI list symbols: {len(stg)}, Module.symvers symbols: {len(sym)}")
    diff = missing = 0
    for name, want in sorted(stg.items()):
        got = sym.get(name)
        if got is None:
            print(f"MISSING {name} (abi {want})")
            missing += 1
        elif int(got, 16) != int(want, 16):
            print(f"CRC-DIFF {name} abi={want} built={got}")
            diff += 1
    print(f"Summary: {diff} CRC differences, {missing} missing symbols")
    if diff == 0 and missing == 0:
        print("ABI GATE: PASS")
    else:
        print("ABI GATE: REVIEW REQUIRED (see lines above)")

if __name__ == "__main__":
    main()
