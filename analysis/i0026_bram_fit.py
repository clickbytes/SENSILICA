#!/usr/bin/env python3
"""I-0026 / Q-0008 (memory part, L3 for the RTL): synthesis counts (Yosys synth_ecp5) and place-and-route (nextpnr-ecp5, LFE5U-25F,
CABGA256, unconstrained pins) of hardware/rtl/delta_engine_bram.sv at M = 64, N = 1024; with the default multiplier mapping and with
-nodsp (a variant added after the first run showed 64 multiplier blocks against 28). Utilisation and completion only: the frequency
nextpnr prints for an unconstrained clock is recorded as printed and not interpreted.

    python analysis/i0026_bram_fit.py      writes analysis/results/i0026_summary.csv (needs yosys and nextpnr-ecp5)
"""
import csv
import os
import re
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RTL = os.path.join(ROOT, "hardware", "rtl", "delta_engine_bram.sv")
OUT = os.path.join(ROOT, "analysis", "results", "i0026_summary.csv")
VARIANTS = [("default_dsp", ""), ("nodsp_posthoc", "-nodsp")]


def run(label, flag):
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "n.json")
        st = subprocess.run(["yosys", "-q", "-p", "read_verilog -sv %s; synth_ecp5 %s -top delta_engine_bram -json %s; tee -o %s stat" %
                             (RTL, flag, js, os.path.join(d, "stat.txt"))], capture_output=True, text=True)
        stat = open(os.path.join(d, "stat.txt")).read()
        cnt = lambda name: int((re.search(r"^\s+%s\s+(\d+)\s*$" % name, stat, flags=re.M) or [0, 0])[1])  # noqa: E731
        p = subprocess.run(["nextpnr-ecp5", "--25k", "--package", "CABGA256", "--json", js, "--lpf-allow-unconstrained", "--seed", "1"],
                           capture_output=True, text=True)
        log = p.stdout + p.stderr
        util = lambda name: (re.search(r"%s:\s+(\d+)/\s*(\d+)" % name, log) or [None, "", ""])  # noqa: E731
        fmax = re.search(r"Max frequency for clock '[^']*': ([\d.]+) MHz", log)
        return dict(variant=label, yosys_lut4=cnt("LUT4"), yosys_l6mux21=cnt("L6MUX21"), yosys_pfumx=cnt("PFUMX"), flip_flops=cnt("TRELLIS_FF"),
                    dp16kd=cnt("DP16KD"), mult18x18d=cnt("MULT18X18D"), nextpnr_lut4=util("Total LUT4s")[1], nextpnr_dp16kd=util("DP16KD")[1],
                    nextpnr_mult18x18d=util("MULT18X18D")[1], nextpnr_io=util("TRELLIS_IO")[1],
                    pnr_completed=int(p.returncode == 0 and "Routing complete" in log), pnr_error=("" if p.returncode == 0 else
                        (re.search(r"ERROR: (.*)", log) or [None, "unknown"])[1][:120]), reported_mhz_unconstrained=fmax.group(1) if fmax else "")


def main():
    rows = [run(*v) for v in VARIANTS]
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
