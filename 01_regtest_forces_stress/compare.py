"""Forces and stress of master and PR cp2k/cp2k#6710 against the tight-screening reference.

Reference: EPS_SCHWARZ_FORCES 1e-14 (master and PR agree there). Prints per test the largest
force-component error and the stress-trace error of the default-screening runs of both builds.
"""
import json, pathlib, re, sys

root = pathlib.Path(sys.argv[1])

def read(out):
    text = out.read_text(errors="ignore")
    # last block of "FORCES|  <atom> fx fy fz |f|" lines [hartree/bohr]
    blocks, block = [], []
    for line in text.splitlines():
        m = re.match(r"\s*FORCES\|\s+\d+\s+(\S+)\s+(\S+)\s+(\S+)", line)
        if m:
            block.append([float(x) for x in m.groups()])
        elif block:
            blocks.append(block); block = []
    forces = blocks[-1] if blocks else []
    s = re.findall(r"STRESS\| 1/3 Trace\s+(\S+)", text)
    return forces, (float(s[-1]) if s else None)

def maxdiff(a, b):
    return max(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q))

rows = []
for d in sorted((root / "master").glob("*__default")):
    test = d.name[: -len("__default")]
    row = {"test": test}
    for code in ("master", "pr"):
        row[code] = read(root / code / d.name / "run.out")
    ref = read(root / "master" / f"{test}__tightforce" / "run.out") if (root / "master" / f"{test}__tightforce").exists() else None
    ref_pr = read(root / "pr" / f"{test}__tightforce" / "run.out") if ref is not None else None
    out = {"test": test}
    if ref is not None and ref[0]:
        out["ref_master_vs_pr_force"] = maxdiff(ref[0], ref_pr[0])
        for code in ("master", "pr"):
            out[f"force_err_{code}"] = maxdiff(row[code][0], ref[0])
    elif row["master"][0]:
        out["force_master_vs_pr"] = maxdiff(row["master"][0], row["pr"][0])
    if ref is not None and ref[1] is not None:
        out["stress_ref"] = ref[1]
        for code in ("master", "pr"):
            out[f"stress_err_{code}"] = row[code][1] - ref[1]
    rows.append(out)
    print(json.dumps(out))
(root / "summary.json").write_text(json.dumps(rows, indent=1))
