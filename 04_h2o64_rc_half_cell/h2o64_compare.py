"""H2O-64 PBE0+ADMM, R_c = L/2: timings and force errors of master and PR cp2k/cp2k#6710.

The timing report lists only routines above 2 % of the run, so the force part is taken as qs_forces - qs_energies.
Reference: master with EPS_SCHWARZ_FORCES 1e-10. Usage: python3 h2o64_compare.py <outputs folder>; writes h2o64_summary.json.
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
    return dict(forces=blocks[-1], total=timer("CP2K"), fock=timer("integrate_four_center"),
                force_part=timer("qs_forces") - timer("qs_energies"),
                nscf=int(re.findall(r"SCF run converged in\s+(\d+) steps", text)[-1]),
                images=int(re.findall(r"periodic image cells considered:\s+(\d+)", text)[0]),
                energy=float(re.findall(r"ENERGY\| Total FORCE_EVAL.*\]\s+(\S+)", text)[-1]))

maxdiff = lambda a, b: max(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q))
rows = []
for b in ("dzvp_sr", "tzv2p"):
    names = {k: root / f"h2o64_{b}_{k}" / "run.out" for k in ("default_master", "default_pr", "force6_master", "force6_pr",
                                                                 "tightforce_master", "tightforce_pr")}
    if not all(p.exists() for p in names.values()):
        continue
    runs = {k: read(p) for k, p in names.items()}
    row = {"basis": b}
    for k, r in runs.items():
        row[k] = {x: r[x] for x in ("total", "fock", "force_part", "nscf", "images", "energy")}
        row[k]["force_err"] = maxdiff(r["forces"], runs["tightforce_master"]["forces"])
    rows.append(row)
    print(json.dumps(row, indent=1))
(root.parent / "h2o64_summary.json").write_text(json.dumps(rows, indent=1))
