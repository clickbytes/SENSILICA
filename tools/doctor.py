#!/usr/bin/env python3
"""Report which tools of the programme are present on this machine. Standard library only.

    python tools/doctor.py               every tool, with its version and the roadmap stages it serves
    python tools/doctor.py --stage 13    only what the stages up to 13 need
    python tools/doctor.py --json        the same, machine-readable
    python tools/doctor.py --self-test   its own test

It changes nothing and always exits 0, except on a bad argument: a missing tool is information, not an error.
The list below and the table in docs/TOOLCHAIN.md state the same thing; change them together (D-0005).
"""

import importlib
import json
import os
import shutil
import subprocess
import sys

# (name, kind, probe, first roadmap stage that needs it, what it is for)
# kind "bin": an executable and the arguments that print its version; kind "py": an importable module.
TOOLS = [
    ("python3", "bin", ["python3", "--version"], 1, "framework, analyses"),
    ("python", "bin", ["python", "--version"], 1, "the commands in the docs say `python`; an alias of python3 is enough"),
    ("git", "bin", ["git", "--version"], 1, "records, branches, the commit gate"),
    ("pandoc", "bin", ["pandoc", "--version"], 1, "typesetting build/paper.md to HTML and PDF"),
    ("uv", "bin", ["uv", "--version"], 4, "locked Python environment"),
    ("pytest", "bin", ["pytest", "--version"], 4, "tests (unittest also works)"),
    ("ruff", "bin", ["ruff", "--version"], 4, "lint and format of analysis code"),
    ("numpy", "py", "numpy", 4, "workloads, reference models"),
    ("scipy", "py", "scipy", 4, "workloads, signal processing"),
    ("matplotlib", "py", "matplotlib", 4, "figures generated from data"),
    ("pandas", "py", "pandas", 5, "result tables"),
    ("torch", "py", "torch", 5, "baselines, training, quantisation"),
    ("onnx", "py", "onnx", 5, "exchange of baseline models"),
    ("gcc", "bin", ["gcc", "--version"], 12, "C99 fixed-point golden model"),
    ("make", "bin", ["make", "--version"], 12, "building the golden model and RTL tests"),
    ("cmake", "bin", ["cmake", "--version"], 12, "Verilator and third-party builds"),
    ("verilator", "bin", ["verilator", "--version"], 13, "RTL simulation and lint"),
    ("iverilog", "bin", ["iverilog", "-V"], 13, "second RTL simulator, for differential checks"),
    ("cocotb", "py", "cocotb", 13, "Python testbenches for RTL"),
    ("gtkwave", "bin", ["gtkwave", "--version"], 13, "waveform inspection"),
    ("yosys", "bin", ["yosys", "-V"], 14, "logic synthesis, gate-level netlists"),
    ("sby", "bin", ["sby", "--help"], 14, "SymbiYosys, formal checks of the safety supervisor"),
    ("ngspice", "bin", ["ngspice", "--version"], 16, "transistor-level characterisation"),
    ("klayout", "bin", ["klayout", "-v"], 17, "layout viewing, DRC"),
    ("magic", "bin", ["magic", "--version"], 17, "layout, extraction"),
    ("netgen", "bin", ["netgen", "-batch", "quit"], 17, "LVS"),
    ("openroad", "bin", ["openroad", "-version"], 17, "place and route, STA"),
    ("nextpnr-ice40", "bin", ["nextpnr-ice40", "--version"], 18, "open FPGA flow (iCE40); one option, see T-0009"),
    ("nextpnr-ecp5", "bin", ["nextpnr-ecp5", "--version"], 18, "open FPGA flow (ECP5); one option, see T-0009"),
    ("docker", "bin", ["docker", "--version"], 14, "pinned container image for the EDA flow, if chosen (T-0009)"),
]


LOCAL_BIN = os.path.join(os.path.expanduser("~"), ".local", "bin")   # tools built without root (sby, magic)
OPENROAD_IMAGE = "openroad/orfs@sha256:3f81fd68d5041cdd5d61b70b7f2ced9f48952f2b33d0061f8e6cc56c769f6090"
OPENROAD_BIN = "/OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad"
VENV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".venv", "bin")


def probe(tool):
    name, kind, how, stage, why = tool
    row = {"tool": name, "stage": stage, "why": why, "present": False, "version": ""}
    if kind == "py":
        try:
            mod = importlib.import_module(how)
            row["present"], row["version"] = True, str(getattr(mod, "__version__", "") or "")
            return row
        except Exception:
            pass
        py = os.path.join(VENV, "python")          # the project's own environment, if there is one
        if os.path.isfile(py):
            r = subprocess.run([py, "-c", "import %s as m; print(getattr(m, '__version__', ''))" % how],
                               capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
            if r.returncode == 0:
                row["present"], row["version"] = True, (r.stdout.strip() + " (.venv)").strip()
        return row
    found = shutil.which(how[0]) or shutil.which(how[0], path=VENV) or shutil.which(how[0], path=LOCAL_BIN)
    if found is None and how[0] == "openroad" and shutil.which("docker"):    # pinned container image (D-0005)
        try:
            r = subprocess.run(["docker", "run", "--rm", "--entrypoint", "", OPENROAD_IMAGE, OPENROAD_BIN, "-version"],
                               capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
            if r.returncode == 0:
                row["present"], row["version"] = True, r.stdout.strip().splitlines()[0][:50] + " (container)"
        except Exception:
            pass
        return row
    if found is None:
        return row
    how = [found] + list(how[1:])
    row["present"] = True
    try:
        r = subprocess.run(how, capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        out = (r.stdout or r.stderr).strip().splitlines()
        row["version"] = out[0][:70] if out else ""
    except Exception:
        row["version"] = "(version not readable)"
    return row


def report(stage=None):
    rows = [probe(t) for t in TOOLS if stage is None or t[3] <= stage]
    return sorted(rows, key=lambda r: (r["stage"], r["tool"]))


def render(rows):
    lines = ["%-5s %-14s %-8s %s" % ("stage", "tool", "status", "version / what it is for")]
    for r in rows:
        lines.append("%-5s %-14s %-8s %s" % (r["stage"], r["tool"], "ok" if r["present"] else "MISSING",
                                             r["version"] if r["present"] else r["why"]))
    missing = [r for r in rows if not r["present"]]
    if missing:
        first = min(r["stage"] for r in missing)
        lines.append("")
        lines.append("%d of %d missing; the earliest roadmap stage that one of them blocks is %d." % (len(missing), len(rows), first))
    else:
        lines.append("")
        lines.append("All %d present. Versions are not pinned by this script: pin them in docs/TOOLCHAIN.md." % len(rows))
    return "\n".join(lines)


def self_test():
    rows = report()
    assert len({r["tool"] for r in rows}) == len(TOOLS), "a tool is listed twice"
    assert all(isinstance(r["present"], bool) for r in rows)
    assert [r["tool"] for r in report(1)] and all(r["stage"] <= 1 for r in report(1))
    assert probe(("no-such-tool-xyz", "bin", ["no-such-tool-xyz"], 1, ""))["present"] is False
    assert probe(("no_such_module_xyz", "py", "no_such_module_xyz", 1, ""))["present"] is False
    assert probe(("json", "py", "json", 1, ""))["present"] is True
    print("doctor: self-test passed")
    return 0


def main(argv):
    stage, as_json = None, False
    i = 0
    while i < len(argv):
        if argv[i] == "--self-test":
            return self_test()
        if argv[i] == "--json":
            as_json = True
        elif argv[i] == "--stage" and i + 1 < len(argv) and argv[i + 1].isdigit():
            stage = int(argv[i + 1])
            i += 1
        else:
            print(__doc__)
            return 1
        i += 1
    rows = report(stage)
    print(json.dumps(rows, indent=1) if as_json else render(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
