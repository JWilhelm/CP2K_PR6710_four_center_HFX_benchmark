"""H2O-32 PBE0 with ADMM: four-centre HFX in the auxiliary basis, master vs PR cp2k/cp2k#6710.

Same cell, coordinates, truncated Coulomb (R_c 4.9 A) and settings as the w32 four-centre runs of
analysis/inputs/make_inputs.py, plus ADMM (basis projection, no purification, PBEX correction).
Variants: default screening (EPS_SCHWARZ 1e-10, EPS_SCHWARZ_FORCES default 1e-6) and
tightforce (EPS_SCHWARZ_FORCES 1e-12) as reference for forces and stress.
Usage: python3 make_admm_inputs.py <path to make_inputs.py dir> <outdir>
"""
import os, sys

sys.path.insert(0, sys.argv[1])
import make_inputs as mi

AUX = {"dzvp_sr": ("admm-dzp-q1", "admm-dzp-q6"), "tzv2p": ("admm-tzp-q1", "admm-tzp-q6")}
ADMM = """    &AUXILIARY_DENSITY_MATRIX_METHOD
      METHOD BASIS_PROJECTION
      ADMM_PURIFICATION_METHOD NONE
      EXCH_CORRECTION_FUNC PBEX
    &END AUXILIARY_DENSITY_MATRIX_METHOD
"""
for b, (aux_h, aux_o) in AUX.items():
    base = mi.input_four_center(f"w32_{b}_admm", mi.W32, b)
    base = base.replace("    POTENTIAL_FILE_NAME", "    BASIS_SET_FILE_NAME BASIS_ADMM_UZH\n    POTENTIAL_FILE_NAME", 1)
    base = base.replace("    &MGRID", ADMM + "    &MGRID", 1)
    base = base.replace("MAX_MEMORY 1500", "MAX_MEMORY 5000").replace("MAX_SCF 60", "MAX_SCF 150")
    # KS matrix must hold all pairs within the HFX range (CP2K FAQ hfx_eps_warning)
    base = base.replace("      EPS_DEFAULT 1.0E-12\n", "      EPS_DEFAULT 1.0E-12\n      MIN_PAIR_LIST_RADIUS -1\n", 1)
    assert "MIN_PAIR_LIST_RADIUS -1" in base
    bh, bo = mi.BASES[b][2:4]
    base = base.replace(f"BASIS_SET {bh}\n      POTENTIAL GTH-PBE-q1",
                        f"BASIS_SET {bh}\n      BASIS_SET AUX_FIT {aux_h}\n      POTENTIAL GTH-PBE-q1")
    base = base.replace(f"BASIS_SET {bo}\n      POTENTIAL GTH-PBE-q6",
                        f"BASIS_SET {bo}\n      BASIS_SET AUX_FIT {aux_o}\n      POTENTIAL GTH-PBE-q6")
    assert base.count("AUX_FIT") == 2
    for variant in ("default", "tightforce"):
        text = base
        if variant == "tightforce":
            text = text.replace("EPS_SCHWARZ 1.0E-10\n", "EPS_SCHWARZ 1.0E-10\n          EPS_SCHWARZ_FORCES 1.0E-12\n")
        text = text.replace("  &PRINT\n    &STRESS_TENSOR ON", "  &PRINT\n    &FORCES ON\n    &END FORCES\n    &STRESS_TENSOR ON")
        for code in ("master", "pr"):
            d = os.path.join(sys.argv[2], f"w32_{b}_admm_{variant}_{code}")
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "run.inp"), "w").write(text)
            print(d)
