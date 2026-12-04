"""H2O-32 PBE0+ADMM: timings, force and stress errors of master and PR cp2k/cp2k#6710.

Reference: EPS_SCHWARZ_FORCES 1e-12 run of the same build. Writes admm_summary.json.
"""
import json, pathlib, re, sys

root = pathlib.Path(sys.argv[1])

def read(out):
    text = out.read_text(errors="ignore")
    blocks, block = [], []
    for line in text.splitlines():
        m = re.match(r"\s*FORCES\|\s+\d+\s+(\S+)\s+(\S+)\s+(\S+)", line)
        if m:
            block.append([float(x) for x in m.groups()])
        elif block:
            blocks.append(block); block = []
    timer = lambda name: float(re.findall(rf"^ {name}\s+\d+\s.*\s(\S+)\s*$", text, re.M)[0])
    stress = re.findall(r"STRESS\| 1/3 Trace\s+(\S+)", text)
    return dict(forces=blocks[-1], stress=float(stress[-1]), total=timer("CP2K"),
                fock=timer("integrate_four_center"), deriv=timer("derivatives_four_center"),
                nscf=len(re.findall(r"^\s+\d+ OT ", text, re.M)),
                energy=float(re.findall(r"ENERGY\| Total FORCE_EVAL.*\]\s+(\S+)", text)[-1]))

maxdiff = lambda a, b: max(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q))
rows = []
for b in ("dzvp_sr", "tzv2p"):
    try:
        runs = {(v, c): read(root / f"w32_{b}_admm_{v}_{c}" / "run.out")
                for v in ("default", "tightforce") for c in ("master", "pr")}
    except FileNotFoundError:  # TZV2P runs not finished yet
        continue
    ref = runs[("tightforce", "master")]
    row = {"basis": b, "ref_master_vs_pr_force": maxdiff(ref["forces"], runs[("tightforce", "pr")]["forces"])}
    for (v, c), r in runs.items():
        row[f"{v}_{c}"] = {k: r[k] for k in ("total", "fock", "deriv", "nscf", "energy", "stress")}
        row[f"{v}_{c}"]["force_err"] = maxdiff(r["forces"], ref["forces"])
        row[f"{v}_{c}"]["stress_err"] = r["stress"] - ref["stress"]
    rows.append(row)
    print(json.dumps(row, indent=1))
(root / "admm_summary.json").write_text(json.dumps(rows, indent=1))
