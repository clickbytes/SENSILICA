"""I-0023 (Q-0026, level L3 for the RTL): the counts of analysis/results/i0023_summary.csv, written by analysis/i0023_fpga_fit.py
(Yosys synth_ice40 and synth_ecp5; utilisation only). Regeneration needs yosys and takes about fifteen minutes."""
import csv
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "analysis", "results", "i0023_summary.csv")


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {(r["block"], r["device"]): r for r in csv.DictReader(f)}


class I0023(unittest.TestCase):
    def test_small_blocks_fit_and_larger_engine_does_not(self):
        """C-0041: the appraisal core (123 LUT4 on iCE40, 43 on ECP5, 27 flip-flops) and the delta engine 8x16 (4,334 LUT4 on iCE40,
        8 LUT4 with 16 block RAMs and 8 DSP blocks on ECP5) fit all three devices; the engine 32x64 fits none (30,108 LUT4 on iCE40; 32 DSP
        blocks against 28 on the ECP5-25F); 64x1024 did not finish synthesis in 300 seconds."""
        r = rows()
        for dev in ("iCE40_UP5K", "iCE40_HX8K", "ECP5_25F"):
            self.assertEqual(r[("appraisal_core", dev)]["fits"], "1")
            self.assertEqual(r[("delta_engine_8x16", dev)]["fits"], "1")
            self.assertEqual(r[("delta_engine_64x1024", dev)]["fits"], "not synthesised")
        self.assertEqual(r[("appraisal_core", "iCE40_HX8K")]["lut4"], "123")
        self.assertEqual(r[("appraisal_core", "ECP5_25F")]["lut4"], "43")
        self.assertEqual(r[("delta_engine_8x16", "iCE40_HX8K")]["lut4"], "4334")
        self.assertEqual(r[("delta_engine_8x16", "ECP5_25F")]["dsp_blocks"], "8")
        self.assertEqual(r[("delta_engine_32x64", "iCE40_HX8K")]["fits"], "0")
        self.assertEqual((r[("delta_engine_32x64", "ECP5_25F")]["fits"], r[("delta_engine_32x64", "ECP5_25F")]["dsp_blocks"]), ("0", "32"))


if __name__ == "__main__":
    unittest.main()
