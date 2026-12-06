#!/usr/bin/env python3
"""I-0023 / Q-0026 (L3 for the RTL): LUT4, flip-flop and block-RAM counts of the appraisal core and the delta engine after Yosys
synthesis for iCE40 and ECP5, against the capacities fixed in iterations/I-0023.md before the run. Utilisation only.

    python analysis/i0023_fpga_fit.py      writes analysis/results/i0023_summary.csv (needs yosys)
"""
import csv
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RTL = os.path.join(ROOT, "hardware", "rtl")
OUT = os.path.join(ROOT, "analysis", "results", "i0023_summary.csv")
TIMEOUT = 300   # seconds per synthesis; a run that does not finish is reported as not synthesised
DEVICES = {"iCE40_UP5K": ("ice40", 5280, 5280, 30, 8), "iCE40_HX8K": ("ice40", 7680, 7680, 32, 0), "ECP5_25F": ("ecp5", 24288, 24288, 56, 28)}
BLOCKS = [("appraisal_core", "appraisal_core.sv", ""), ("delta_engine_8x16", "delta_engine.sv", "-chparam M 8 -chparam N 16"),
          ("delta_engine_32x64", "delta_engine.sv", "-chparam M 32 -chparam N 64"),
          ("delta_engine_64x1024", "delta_engine.sv", "-chparam M 64 -chparam N 1024")]


def stat(src, top, params, fam):
    mod = "appraisal_core" if top == "appraisal_core" else "delta_engine"
    cmd = "read_verilog -sv %s; hierarchy -top %s %s; synth_%s -top %s; tee -o /dev/stdout stat" % (os.path.join(RTL, src), mod, params, fam, mod)
    try:
        out = subprocess.run(["yosys", "-q", "-p", cmd], capture_output=True, text=True, timeout=TIMEOUT).stdout
    except subprocess.TimeoutExpired:
        return None
    if "Number of cells" not in out and "cells" not in out:
        return None
    cells = {m.group(1): int(m.group(2)) for m in re.finditer(r"^\s+(\S+)\s+(\d+)\s*$", out, flags=re.M)}
    lut = sum(v for k, v in cells.items() if k.startswith(("SB_LUT4", "LUT4", "$lut")))
    ff = sum(v for k, v in cells.items() if k.startswith(("SB_DFF", "TRELLIS_FF", "$_DFF", "$_SDFF", "$_DLATCH")))
    ram = sum(v for k, v in cells.items() if k.startswith(("SB_RAM", "DP16KD", "PDPW16KD", "TRELLIS_DPR16X4")))
    carry = sum(v for k, v in cells.items() if "CARRY" in k or k.startswith("CCU2C"))
    dsp = sum(v for k, v in cells.items() if k.startswith(("MULT18X18D", "SB_MAC16")))
    return lut, ff, ram, carry, dsp


def main():
    rows = []
    for name, src, params in BLOCKS:
        res = {fam: stat(src, name, params, fam) for fam in ("ice40", "ecp5")}
        for dev, (fam, luts, ffs, rams, dsps) in DEVICES.items():
            if res[fam] is None:
                rows.append(dict(block=name, device=dev, lut4="", flip_flops="", ram_blocks="", carry_cells="", dsp_blocks="", cap_lut4=luts, fits="not synthesised"))
                print(rows[-1], flush=True)
                continue
            lut, ff, ram, carry, dsp = res[fam]
            fits = int(lut <= luts and ff <= ffs and ram <= rams and dsp <= dsps)
            rows.append(dict(block=name, device=dev, lut4=lut, flip_flops=ff, ram_blocks=ram, carry_cells=carry, dsp_blocks=dsp, cap_lut4=luts, fits=fits))
            print(rows[-1], flush=True)
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    main()
