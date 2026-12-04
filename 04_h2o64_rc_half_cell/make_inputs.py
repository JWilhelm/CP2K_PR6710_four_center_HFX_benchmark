"""H2O-64 PBE0+ADMM inputs for PR cp2k/cp2k#6710, built from CP2K benchmarks/QS_single_node/H2O-hyb.inp.

Changes to the benchmark: truncation radius 6.2 A (half of the 12.4138 A cell instead of 2.0 A), MOLOPT orbital
basis with the matching BASIS_ADMM_UZH auxiliary basis, GTH-PBE potentials, EPS_SCF 1e-6 (forces), forces printed, diagonalisation with Broyden mixing
(OT DIIS stalled at a gradient of 3e-6 after 150 steps), hence ADMM purification NONE (MO_DIAG requires OT),
MIN_PAIR_LIST_RADIUS -1 (the KS matrix must hold all pairs within the 6.2 A HFX range, see CP2K FAQ hfx_eps_warning).
Variants: default screening (benchmark EPS_SCHWARZ 1e-6, hence EPS_SCHWARZ_FORCES 1e-4), EPS_SCHWARZ_FORCES 1e-6
(force6), and EPS_SCHWARZ_FORCES 1e-10 as force reference (tightforce).
Usage: python3 make_inputs.py <benchmark input> <output folder>
"""
import pathlib, sys

BASES = {"dzvp_sr": ("DZVP-MOLOPT-SR-GTH", "admm-dzp"), "tzv2p": ("TZV2P-MOLOPT-GTH", "admm-tzp")}
RUNS = [("default", "master"), ("default", "pr"), ("force6", "master"), ("force6", "pr"),
        ("tightforce", "master"), ("tightforce", "pr")]
EPS_SCHWARZ_FORCES = {"force6": "1.0E-6", "tightforce": "1.0E-10"}

benchmark = pathlib.Path(sys.argv[1]).read_text()
out = pathlib.Path(sys.argv[2])
for name, (orb, aux) in BASES.items():
    text = (benchmark
            .replace("BASIS_SET_FILE_NAME HFX_BASIS", "BASIS_SET_FILE_NAME BASIS_MOLOPT")
            .replace("BASIS_SET_FILE_NAME BASIS_ADMM", "BASIS_SET_FILE_NAME BASIS_ADMM_UZH")
            .replace("POTENTIAL_FILE_NAME POTENTIAL", "POTENTIAL_FILE_NAME GTH_POTENTIALS")
            .replace("CUTOFF 280", "CUTOFF 400")
            .replace("ADMM_PURIFICATION_METHOD MO_DIAG", "ADMM_PURIFICATION_METHOD NONE")
            .replace("EPS_DEFAULT 1.0E-12", "EPS_DEFAULT 1.0E-12\n      MIN_PAIR_LIST_RADIUS -1")
            .replace("CUTOFF_RADIUS 2.0", "CUTOFF_RADIUS 6.2")
            .replace("EPS_SCF 3.0E-3", "EPS_SCF 1.0E-6\n      MAX_SCF 300")
            .replace("""      &OT ON
        MINIMIZER DIIS
        PRECONDITIONER FULL_SINGLE_INVERSE
        PRECOND_SOLVER INVERSE_UPDATE
      &END OT
""", """      &DIAGONALIZATION
      &END DIAGONALIZATION
      &MIXING
        METHOD BROYDEN_MIXING
        ALPHA 0.2
        BETA 0.5
      &END MIXING
""")
            .replace("MAX_MEMORY 20000", "MAX_MEMORY 5500")
            .replace("BASIS_SET ORB TZV2P-GTH", f"BASIS_SET ORB {orb}")
            .replace("BASIS_SET AUX_FIT cpFIT3\n      POTENTIAL GTH-PADE-q1",
                     f"BASIS_SET AUX_FIT {aux}-q1\n      POTENTIAL GTH-PBE-q1")
            .replace("BASIS_SET AUX_FIT cpFIT3\n      POTENTIAL GTH-PADE-q6",
                     f"BASIS_SET AUX_FIT {aux}-q6\n      POTENTIAL GTH-PBE-q6")
            .replace("&END FORCE_EVAL", "  &PRINT\n    &FORCES ON\n    &END FORCES\n  &END PRINT\n&END FORCE_EVAL"))
    for old in ("&OT", "cpFIT3", "PADE", "TZV2P-GTH", "CUTOFF_RADIUS 2.0", "EPS_SCF 3.0E-3"):
        assert old not in text, old
    for variant, code in RUNS:
        inp = text if variant == "default" else text.replace(
            "EPS_SCHWARZ 1.0E-6", f"EPS_SCHWARZ 1.0E-6\n          EPS_SCHWARZ_FORCES {EPS_SCHWARZ_FORCES[variant]}")
        d = out / f"h2o64_{name}_{variant}_{code}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "run.inp").write_text(inp)
        (d / "code").write_text(code + "\n")
