"""The assumed energy model of the simulator (decision D-0013): dynamic energy only, 45 nm at 0.9 V.

Energy of a block per second = MACs x e_mac + state bytes x e_state + weight bytes touched x e_weight, in pJ per second (= pW).
  e_mac     0.3 pJ        the 8-bit multiply (0.2 pJ) plus the 32-bit add (0.1 pJ) of S-0027 Figure 1.1.9   (C-0053)
  e_state   by tier       the size of the memory that holds the data: <= 8 KB 1.25 pJ/B, <= 32 KB 2.5, <= 1 MB 12.5, else DRAM 244   (C-0054)
  e_weight  streamed: the tier of the block's total weight bytes; resident: e_resident, 0 pJ/B by default (an optimistic bound)   (C-0055)
No leakage, clock, control, sensor or I/O energy. Nothing here is measured."""
import math

TIERS = ((8 * 1024, 1.25), (32 * 1024, 2.5), (1024 * 1024, 12.5), (math.inf, 244.0))   # pJ per byte; 10, 20, 100 pJ and 1.95 nJ per 64-bit access over 8 bytes
DEFAULTS = {"e_mac_pj": 0.3, "e_resident_pj_per_byte": 0.0, "e_mem_scale": 1.0}
MODEL = "assumed 45 nm dynamic-energy model (D-0013; C-0053, C-0054, C-0055; source S-0027)"


def coefficients(overrides=None):
    """The defaults updated by `overrides`; raises ValueError for an unknown name or a value out of range."""
    c = dict(DEFAULTS)
    for k, v in (overrides or {}).items():
        if k not in DEFAULTS:
            raise ValueError("unknown energy coefficient %s" % k)
        c[k] = float(v)
    if not (0.0 <= c["e_mac_pj"] <= 1000.0) or not (0.0 <= c["e_resident_pj_per_byte"] <= 1000.0) or not (0.0 < c["e_mem_scale"] <= 1000.0):
        raise ValueError("energy coefficients out of range")
    return c


def label(c):
    return "assumed model" if all(c[k] == DEFAULTS[k] for k in DEFAULTS) else "own assumption"


def tier_pj(size_bytes, c):
    for limit, pj in TIERS:
        if size_bytes <= limit:
            return pj * c["e_mem_scale"]


def weight_pj(weight_size_bytes, resident, c):
    return c["e_resident_pj_per_byte"] if resident else tier_pj(weight_size_bytes, c)
