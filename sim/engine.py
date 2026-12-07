"""Scenario engine: deterministic synthetic streams through the block graph, counted MACs and bytes per time bin.

The operator costs are those of the earlier iterations (analysis/i0003_bounded_delta.py, i0007_speech_commands.py:run_clip, the byte model of
I-0002 and I-0029); the weight width and residency adjust the weight bytes exactly as analysis/i0030_genome.py does. Nothing here is measured."""
import copy
import json
import os
import re
import sys

import numpy as np

from . import energy as EN

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0007_speech_commands as A  # noqa: E402

B, C, M = A.B, A.C, A.M
SCENARIOS = os.path.join(HERE, "scenarios")
NBINS = 100
OPERATORS = {"dense": None, "exact_delta": (1, False), "thr2_delta": (2, True)}
KINDS = ("touch", "audio", "vision")
PROFILES = ("constant", "grip", "silence_then_command")
WIDTHS = (2, 4, 8)
# Assumed downstream blocks (fidelity "assumed"): a 2-class linear head on the operator outputs, and fixed small traffic for the rest.
HEAD_OUT = 2
APPRAISAL_BYTES, SUPERVISOR_BYTES, ACTUATOR_BYTES = 8.0, 6.0, 2.0
SCENARIO_KEYS = {"id", "title", "description", "seed", "duration_s", "decision_hz", "sensors", "operator"}
SENSOR_KEYS = {"id", "kind", "inputs", "rate_hz", "profile", "activity"}
OPERATOR_KEYS = {"mode", "weight_bits", "resident"}


def validate_scenario(sc):
    """Returns the scenario with defaults filled in; raises ValueError for an unknown key or a value out of range."""
    if not isinstance(sc, dict):
        raise ValueError("a scenario is an object")
    extra = set(sc) - SCENARIO_KEYS
    if extra:
        raise ValueError("unknown scenario fields: %s" % sorted(extra))
    sc = copy.deepcopy(sc)
    for k in ("id", "title", "description", "seed", "duration_s", "sensors", "operator"):
        if k not in sc:
            raise ValueError("missing scenario field %s" % k)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", str(sc["id"])):
        raise ValueError("bad scenario id %r" % (sc["id"],))
    if not isinstance(sc["seed"], int) or isinstance(sc["seed"], bool):
        raise ValueError("seed is an integer")
    if not (1 <= float(sc["duration_s"]) <= 120):
        raise ValueError("duration_s is in [1, 120]")
    sc["decision_hz"] = float(sc.get("decision_hz", 20))
    if not (1 <= sc["decision_hz"] <= 200):
        raise ValueError("decision_hz is in [1, 200]")
    if not isinstance(sc["sensors"], list) or not (1 <= len(sc["sensors"]) <= 2):
        raise ValueError("one or two sensors")
    seen = set()
    for s in sc["sensors"]:
        extra = set(s) - SENSOR_KEYS
        if extra:
            raise ValueError("unknown sensor fields: %s" % sorted(extra))
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,15}", str(s.get("id", ""))) or s["id"] in seen:
            raise ValueError("bad or repeated sensor id %r" % (s.get("id"),))
        seen.add(s["id"])
        if s.get("kind") not in KINDS or s.get("profile") not in PROFILES:
            raise ValueError("sensor kind %r or profile %r unknown" % (s.get("kind"), s.get("profile")))
        if not (1 <= int(s.get("inputs", 0)) <= 4096) or not (1 <= float(s.get("rate_hz", 0)) <= 1000):
            raise ValueError("inputs in [1, 4096], rate_hz in [1, 1000]")
        s["activity"] = float(s.get("activity", 0.1))
        if not (0.0 <= s["activity"] <= 1.0):
            raise ValueError("activity in [0, 1]")
    op = sc["operator"]
    extra = set(op) - OPERATOR_KEYS
    if extra:
        raise ValueError("unknown operator fields: %s" % sorted(extra))
    if op.get("mode") not in OPERATORS or op.get("weight_bits") not in WIDTHS or not isinstance(op.get("resident"), bool):
        raise ValueError("operator needs mode in %s, weight_bits in %s and a boolean resident" % (sorted(OPERATORS), WIDTHS))
    return sc


def list_scenarios():
    out = []
    for name in sorted(os.listdir(SCENARIOS)):
        if name.endswith(".json"):
            with open(os.path.join(SCENARIOS, name), encoding="utf-8") as f:
                out.append(validate_scenario(json.load(f)))
    return out


def load_scenario(sid):
    for sc in list_scenarios():
        if sc["id"] == sid:
            return sc
    raise KeyError(sid)


def activity_profile(profile, base, u):
    """Fraction of inputs that change at normalised time u in [0, 1)."""
    if profile == "constant":
        return base
    if profile == "grip":                      # quiet, a grip, quiet, a release, quiet
        return 0.9 if (0.25 <= u < 0.35 or 0.65 <= u < 0.75) else 0.02
    return 0.8 if 0.4 <= u < 0.6 else 0.02    # silence, a command, silence


def make_stream(sensor, seed, duration_s, index):
    """Integer random-walk stream (steps, inputs): at each step every input changes with the profile's probability by +-1..8."""
    n, rate = int(sensor["inputs"]), float(sensor["rate_hz"])
    steps = int(round(duration_s * rate))
    rng = np.random.default_rng([seed, index, n, steps])
    u = np.arange(steps) / steps
    a = np.array([activity_profile(sensor["profile"], sensor["activity"], x) for x in u])
    change = rng.random((steps, n)) < a[:, None]
    mag = rng.integers(1, 9, size=(steps, n)) * rng.choice(np.array([-1, 1]), size=(steps, n))
    return np.cumsum(np.where(change, mag, 0), axis=0).astype(np.int64), a


def operator_counts(mode, X, bits, resident):
    """(macs, bytes, other, weights) per step of the operator on stream X. `bytes` is the traffic of the byte model (weights only when streamed);
    `other` is the input, reference, accumulator and state traffic; `weights` the weight bytes touched, whatever their residency."""
    steps, n = X.shape
    if mode == "dense":
        macs = np.full(steps, float(M * n))
        byt = np.full(steps, float(n * B.B_IN + M * n * C.BW4 + M * B.B_OUT))
    else:
        thr, refresh = OPERATORS[mode]
        _, macs, byt = A.run_clip(X, B.int4(B.weights(n)), thr, None, refresh)
    other = byt - macs * C.BW4
    weights = macs * bits / 8.0
    return macs, other + (0.0 if resident else weights), other, weights


def _bins(per_step, rate, duration_s):
    """Sum of a per-step array in each of NBINS bins, divided by the bin width (a rate per second)."""
    bin_s = duration_s / NBINS
    idx = np.minimum(NBINS - 1, np.floor(np.arange(len(per_step)) / rate / bin_s + 1e-9).astype(int))   # the epsilon keeps 0.3/0.1 in bin 3
    return np.bincount(idx, weights=per_step, minlength=NBINS) / bin_s


def _r(a):
    return [round(float(x), 3) for x in a]


def _block(macs, byt, pw=None, terms=None):
    out = {"macs_per_s": _r(macs), "bytes_per_s": _r(byt), "avg_macs_per_s": round(float(np.mean(macs)), 3),
           "avg_bytes_per_s": round(float(np.mean(byt)), 3), "peak_macs_per_s": round(float(np.max(macs)), 3),
           "peak_bytes_per_s": round(float(np.max(byt)), 3)}
    pw = np.zeros(NBINS) if pw is None else pw
    out.update({"power_pw": _r(pw), "avg_power_pw": round(float(np.mean(pw)), 3), "peak_power_pw": round(float(np.max(pw)), 3),
                "power_terms_pw": {k: round(float(np.mean(v)), 3) for k, v in (terms or {"mac": 0, "state": 0, "weight": 0}).items()}})
    return out


def _flow(byt):
    return {"bytes_per_s": _r(byt), "avg": round(float(np.mean(byt)), 3)}


def build_graph(sensors):
    ns = len(sensors)
    mid = 40 + (ns - 1) * 65
    nodes, edges = [], []
    col = {"s": 0, "f": 190, "o": 380, "net": 600, "app": 790, "sup": 980, "act": 1170}

    def node(i, label, kind, x, y, fidelity, note):
        nodes.append({"id": i, "label": label, "kind": kind, "x": x, "y": y, "w": 150, "h": 70, "fidelity": fidelity, "note": note})
    for i, s in enumerate(sensors):
        y = 40 + i * 130
        node("s%d" % i, "Sensor: %s" % s["id"], "sensor", col["s"], y, "synthetic", "seeded random-walk stream, %d inputs at %g Hz" % (s["inputs"], s["rate_hz"]))
        node("f%d" % i, "Front end", "frontend", col["f"], y, "assumed", "pass-through; the reductions of I-0028 are not wired in yet")
        node("o%d" % i, "Operator", "operator", col["o"], y, "counted", "dense or delta operator, counted MACs and bytes of the earlier iterations")
        edges += [{"id": "e_s%d_f%d" % (i, i), "from": "s%d" % i, "to": "f%d" % i}, {"id": "e_f%d_o%d" % (i, i), "from": "f%d" % i, "to": "o%d" % i},
                  {"id": "e_o%d_net" % i, "from": "o%d" % i, "to": "net"}]
    node("net", "Classifier head", "network", col["net"], mid, "assumed", "2-class linear head on the operator outputs; the network of I-0016 is not wired in yet")
    node("app", "Appraisal core", "appraisal", col["app"], mid, "assumed", "RTL exists (D-0010, C-0038) but is not simulated in the loop yet")
    node("sup", "Safety supervisor", "supervisor", col["sup"], mid, "assumed", "RTL exists (SAFETY.md, C-0037) but is not simulated in the loop yet")
    node("act", "Actuator", "actuator", col["act"], mid, "assumed", "command sink")
    edges += [{"id": "e_net_app", "from": "net", "to": "app"}, {"id": "e_app_sup", "from": "app", "to": "sup"}, {"id": "e_sup_act", "from": "sup", "to": "act"}]
    groups = [{"id": "g_sense", "label": "Sensors", "nodes": ["s%d" % i for i in range(ns)]},
              {"id": "g_perc", "label": "Perception", "nodes": ["f%d" % i for i in range(ns)] + ["o%d" % i for i in range(ns)] + ["net"]},
              {"id": "g_dec", "label": "Decision and safety", "nodes": ["app", "sup"]},
              {"id": "g_act", "label": "Actuator", "nodes": ["act"]}]
    return {"nodes": nodes, "edges": edges, "groups": groups}


def simulate(sc, overrides=None, coeffs=None):
    """Runs a validated scenario. `overrides` may set operator mode, weight_bits and resident (a design under test); `coeffs` the energy
    coefficients of sim/energy.py. Power is the energy per second of the assumed model, in pW (pJ per second)."""
    sc = validate_scenario(sc)
    if overrides:
        sc["operator"].update(overrides)
        sc = validate_scenario(sc)
    c = EN.coefficients(coeffs)
    op, dur, tick = sc["operator"], float(sc["duration_s"]), sc["decision_hz"]
    sensors = sc["sensors"]
    graph = build_graph(sensors)
    blocks, flows, activity = {}, {}, {}
    zeros = np.zeros(NBINS)
    ones = np.ones(NBINS)
    e_buf = EN.tier_pj(8 * 1024, c)               # the small blocks hold their few bytes in the smallest tier
    for i, s in enumerate(sensors):
        n, rate = int(s["inputs"]), float(s["rate_hz"])
        X, a = make_stream(s, sc["seed"], dur, i)
        macs, byt, other, wts = operator_counts(op["mode"], X, op["weight_bits"], op["resident"])
        frame = np.full(len(X), float(n * B.B_IN))
        e_state = EN.tier_pj(n * B.B_IN + n * B.B_STATE + M * B.B_OUT, c)
        e_w = EN.weight_pj(M * n * op["weight_bits"] / 8.0, op["resident"], c)
        terms = {"mac": _bins(macs * c["e_mac_pj"], rate, dur), "state": _bins(other * e_state, rate, dur), "weight": _bins(wts * e_w, rate, dur)}
        blocks["s%d" % i] = _block(zeros, _bins(frame, rate, dur))                      # the transducer is outside the model (C-0055)
        fb = _bins(2 * frame, rate, dur)
        blocks["f%d" % i] = _block(zeros, fb, fb * EN.tier_pj(n * B.B_IN, c), {"mac": zeros, "state": fb * EN.tier_pj(n * B.B_IN, c), "weight": zeros})
        blocks["o%d" % i] = _block(_bins(macs, rate, dur), _bins(byt, rate, dur), sum(terms.values()), terms)
        flows["e_s%d_f%d" % (i, i)] = _flow(_bins(frame, rate, dur))
        flows["e_f%d_o%d" % (i, i)] = _flow(_bins(frame, rate, dur))
        flows["e_o%d_net" % i] = _flow(ones * tick * M * B.B_OUT)
        activity["s%d" % i] = _r(_bins(np.count_nonzero(np.diff(X, axis=0, prepend=0), axis=1) / n, rate, dur) / rate)
    k = len(sensors)
    w = op["weight_bits"] / 8.0
    head_macs = float(HEAD_OUT * M * k)
    head_other = float(M * B.B_OUT * k + HEAD_OUT * B.B_OUT)
    head_bytes = head_other + (0.0 if op["resident"] else head_macs * w)
    hterms = {"mac": ones * tick * head_macs * c["e_mac_pj"], "state": ones * tick * head_other * EN.tier_pj(head_other, c),
              "weight": ones * tick * head_macs * w * EN.weight_pj(head_macs * w, op["resident"], c)}
    blocks["net"] = _block(ones * tick * head_macs, ones * tick * head_bytes, sum(hterms.values()), hterms)
    for bid, nbytes in (("app", APPRAISAL_BYTES), ("sup", SUPERVISOR_BYTES), ("act", ACTUATOR_BYTES)):
        pw = ones * tick * nbytes * e_buf
        blocks[bid] = _block(zeros, ones * tick * nbytes, pw, {"mac": zeros, "state": pw, "weight": zeros})
    flows["e_net_app"] = _flow(ones * tick * HEAD_OUT * B.B_OUT)
    flows["e_app_sup"] = _flow(ones * tick * APPRAISAL_BYTES)
    flows["e_sup_act"] = _flow(ones * tick * ACTUATOR_BYTES)
    tm = sum(np.array(b["macs_per_s"]) for b in blocks.values())
    tb = sum(np.array(b["bytes_per_s"]) for b in blocks.values())
    tp = sum(np.array(b["power_pw"]) for b in blocks.values())
    terms = {k: round(sum(b["power_terms_pw"][k] for b in blocks.values()), 3) for k in ("mac", "state", "weight")}
    return {"scenario": sc["id"], "title": sc["title"], "description": sc["description"], "duration_s": dur, "bin_s": dur / NBINS, "nbins": NBINS,
            "design": dict(op), "graph": graph, "blocks": blocks, "flows": flows, "activity": activity,
            "totals": {"macs_per_s": _r(tm), "bytes_per_s": _r(tb), "avg_macs_per_s": round(float(tm.mean()), 3), "avg_bytes_per_s": round(float(tb.mean()), 3),
                       "peak_macs_per_s": round(float(tm.max()), 3), "peak_bytes_per_s": round(float(tb.max()), 3),
                       "power_pw": _r(tp), "avg_power_pw": round(float(tp.mean()), 3), "peak_power_pw": round(float(tp.max()), 3)},
            "power": {"model": EN.MODEL, "label": EN.label(c), "coefficients": c, "unit": "pW (pJ per second), dynamic energy only", "avg_terms_pw": terms},
            "level": "L1 counted MACs and bytes; modelled energy (assumed, not measured); no timing"}
