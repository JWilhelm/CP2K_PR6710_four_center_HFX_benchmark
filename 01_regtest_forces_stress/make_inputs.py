"""Regtest inputs of PR cp2k/cp2k#6710 whose references change, as single ENERGY_FORCE runs.

Variant 'default': input as in the regtest (only RUN_TYPE -> ENERGY_FORCE).
Variant 'tightforce': additionally EPS_SCHWARZ_FORCES 1.0E-14 in every &SCREENING block
(the reference for the HFX force/stress integrals at the same SCF density).
"""
import pathlib, re, shutil, sys

source, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
tests = ["mp2-grad-1/H2O_grad_gpw", "ri-rpa-grad/RI_RPA_grad_MP2_H2O", "mp2-lr-stress/CH_mp2_lr",
         "hfx-stress/ch4-admm", "hfx-stress/h2o", "ri-laplace-mp2-cubic-2/H2O_dh_stress",
         "hfx-periodic/H2O-trunc-auto-md", "tddfpt-force-3/h2o_f23", "admm-4/MD-1", "mp2-admm-grad/H2O_grad_admm"]
for t in tests:
    group, name = t.split("/")
    src = source / "tests/QS" / f"regtest-{group}"
    text = (src / f"{name}.inp").read_text()
    text = re.sub(r"(?im)^(\s*RUN_TYPE)\s+\w+", r"\1 ENERGY_FORCE", text)
    # print the atomic forces of the force evaluation
    text = re.sub(r"(?im)^(\s*)&FORCE_EVAL\b.*\n", lambda m: m.group(0) + m.group(1)
                  + "  &PRINT\n" + m.group(1) + "    &FORCES ON\n" + m.group(1) + "    &END FORCES\n"
                  + m.group(1) + "  &END PRINT\n", text, count=1)
    for variant in ("default", "tightforce"):
        body = text
        if variant == "tightforce":
            body = re.sub(r"(?im)^\s*EPS_SCHWARZ_FORCES.*\n", "", body)
            body = re.sub(r"(?im)^(\s*)&SCREENING\b.*\n", lambda m: m.group(0) + m.group(1) + "  EPS_SCHWARZ_FORCES 1.0E-14\n", body)
            # &HF sections without a &SCREENING block get one
            body = re.sub(r"(?ims)^(\s*)&HF\b[^\n]*\n(?:(?!^\s*&END\s+HF).)*?^\s*&END\s+HF\b",
                          lambda m: m.group(0) if "&SCREENING" in m.group(0).upper() else
                          m.group(0).replace("\n", "\n" + m.group(1) + "  &SCREENING\n" + m.group(1)
                                             + "    EPS_SCHWARZ_FORCES 1.0E-14\n" + m.group(1) + "  &END SCREENING\n", 1), body)
        d = out / f"{group}__{name}__{variant}"
        shutil.copytree(src, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.inp", "TEST_FILES*"))
        (d / "run.inp").write_text(body)
        print(d.name, body.upper().count("&SCREENING"), "screening blocks")
