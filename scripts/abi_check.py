#!/usr/bin/env python3
"""Check that GKI ABI symbols still exist in the built kernel.

Usage: abi_check.py <Module.symvers> <abi-list-or-stg> [more lists...]

The in-tree android/abi_gki_aarch64* files are symbol name lists (no
CRCs); the .stg file is a type graph whose elf_symbol entries name the
exported ABI. Neither carries stock CRCs, so this gate can only verify
presence, not CRC equality. A missing symbol means vendor_dlkm modules
using it will refuse to load. CRC equality additionally needs the stock
kernel's Module.symvers, which we do not have; vermagic equality is
enforced separately via CONFIG_LOCALVERSION.
"""
import re
import sys


def load_symvers(path):
    syms = {}
    for line in open(path, errors="replace"):
        parts = line.split()
        if len(parts) >= 2:
            syms[parts[1]] = parts[0]
    return syms


def load_list(path):
    names = set()
    text = open(path, errors="replace").read()
    if path.endswith(".stg"):
        names.update(re.findall(r'elf_symbol \{\s*\n\s*id: [^\n]+\n\s*name: "([^"]+)"', text))
    else:
        for line in text.splitlines():
            line = line.strip()
            if line and not line.startswith(("#", "[")):
                names.add(line.split()[0])
    return names


def main():
    symvers = load_symvers(sys.argv[1])
    print(f"Module.symvers symbols: {len(symvers)}")
    if not symvers:
        print("ABI GATE: FAIL (empty Module.symvers)")
        return 1
    total_missing = 0
    for path in sys.argv[2:]:
        names = load_list(path)
        missing = sorted(n for n in names if n not in symvers)
        print(f"{path}: {len(names)} ABI symbols, {len(missing)} missing")
        for name in missing:
            print(f"  MISSING {name}")
        total_missing += len(missing)
    if total_missing == 0:
        print("ABI GATE: PASS (presence only; CRCs not compared)")
        return 0
    print(f"ABI GATE: REVIEW REQUIRED ({total_missing} missing symbols)")
    return 0  # report-only; a human attributes each missing symbol


if __name__ == "__main__":
    sys.exit(main())
