"""Inputs: four-centre HFX (PBE0, truncated Coulomb, Gamma) and RI-RS exact exchange (RI_RS_RPA,
RS_AO_RATIO 16) for the same cells and basis sets.

Usage: python3 make_inputs.py <outdir>
Creates <outdir>/<system>_<basis>_{4c,rirs}/run.inp
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# (BASIS_SET_FILE, POTENTIAL_FILE, H basis, O basis, H potential, O potential)
BASES = {
    "dzvp_sr": ("BASIS_MOLOPT", "GTH_POTENTIALS", "DZVP-MOLOPT-SR-GTH", "DZVP-MOLOPT-SR-GTH", "GTH-PBE-q1", "GTH-PBE-q6"),
    "tzvp": ("BASIS_MOLOPT", "GTH_POTENTIALS", "TZVP-MOLOPT-GTH", "TZVP-MOLOPT-GTH", "GTH-PBE-q1", "GTH-PBE-q6"),
    "tzv2p": ("BASIS_MOLOPT", "GTH_POTENTIALS", "TZV2P-MOLOPT-GTH", "TZV2P-MOLOPT-GTH", "GTH-PBE-q1", "GTH-PBE-q6"),
    "aug_dzvp": ("BASIS_AUG_MOLOPT_GTH", "GTH_POTENTIALS", "aug-DZVP-MOLOPT-GTH-tier-2", "aug-DZVP-MOLOPT-GTH-tier-2",
                 "GTH-PBE-q1", "GTH-PBE-q6"),
    "aug_tzvp": ("BASIS_AUG_MOLOPT_GTH", "GTH_POTENTIALS", "aug-TZVP-MOLOPT-GTH-tier-2", "aug-TZVP-MOLOPT-GTH-tier-2",
                 "GTH-PBE-q1", "GTH-PBE-q6"),
    "ccpvqz": ("BASIS_ccGTH", "POTENTIAL_GTH_HF", "cc-pVQZ-GTH-HF-q1", "cc-pVQZ-GTH-HF-q6", "GTH-HF-q1", "GTH-HF-q6"),
}

W1 = dict(cell="      ABC 4.0 4.0 4.0\n", rc=2.0, kmesh="4 4 4", coord="""      O   2.000000   2.000000   2.117000
      H   2.000000   2.757000   1.531000
      H   2.000000   1.243000   1.531000
""")

ICE = dict(cell="""      A     4.35594678     0.00000000     0.00000000
      B    -2.17797339     3.77236057     0.00000000
      C     0.00000000     0.00000000     7.09630262
""", rc=2.15, kmesh="4 4 4", coord="""      O       0.00000000     2.51808581     0.45665115
      O       2.17797339     1.25427476     4.00480246
      O       2.17797339     1.25919479    -0.42493179
      O       0.00000000     2.51316578     3.12321952
      H      -0.80722256     2.02312511     0.11255785
      H       0.80722256     2.02312511     0.11255785
      H       0.00000000     4.07201754    -0.11775500
      H       0.00000000     2.53305514     2.11610547
      H       2.17797339     1.23930543     5.66425678
      H       2.17797339    -0.29965697     3.43039631
      H       1.37075083     1.74923546     3.66070916
      H       2.98519595     1.74923546     3.66070916
""")

with open(os.path.join(HERE, "w32.xyzbody")) as f:
    W32 = dict(cell="      ABC 9.8528 9.8528 9.8528\n", rc=4.9, kmesh="2 2 2", coord=f.read())

SYSTEMS = {"w1": W1, "ice": ICE, "w32": W32}

# ice XI Gamma supercells for four-centre HFX: R_c = half the shortest supercell length minus 0.05 A,
# so that R_c matches the Born-von Karman cell of the k mesh n1 x n2 x n3
ICE_SUPERCELLS = {"ice221": ("2 2 1", 3.5), "ice332": ("3 3 2", 6.5), "ice442": ("4 4 2", 7.0)}
SUPERCELL_BASES = ("dzvp_sr", "tzv2p", "ccpvqz")


def supercell(sysd, mult, rc):
    return dict(cell=sysd["cell"] + f"      MULTIPLE_UNIT_CELL {mult}\n", rc=rc, kmesh="1 1 1",
                coord=sysd["coord"], topology=f"    &TOPOLOGY\n      MULTIPLE_UNIT_CELL {mult}\n    &END TOPOLOGY\n")


def subsys(sysd, b):
    bfile, pfile, bh, bo, ph, po = BASES[b]
    return f"""  &SUBSYS
    &CELL
{sysd['cell']}    &END CELL
    &COORD
{sysd['coord']}    &END COORD
{sysd.get('topology', '')}    &KIND H
      BASIS_SET {bh}
      POTENTIAL {ph}
    &END KIND
    &KIND O
      BASIS_SET {bo}
      POTENTIAL {po}
    &END KIND
  &END SUBSYS
"""


def input_four_center(name, sysd, b):
    bfile, pfile = BASES[b][:2]
    return f"""&GLOBAL
  PROJECT {name}
  RUN_TYPE ENERGY_FORCE
&END GLOBAL
&FORCE_EVAL
  STRESS_TENSOR ANALYTICAL
  &DFT
    BASIS_SET_FILE_NAME {bfile}
    POTENTIAL_FILE_NAME {pfile}
    &MGRID
      CUTOFF 600
      REL_CUTOFF 60
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-12
    &END QS
    &SCF
      EPS_SCF 1.0E-6
      MAX_SCF 60
      &OT
        MINIMIZER DIIS
        PRECONDITIONER FULL_ALL
      &END OT
      &PRINT
        &RESTART OFF
        &END RESTART
      &END PRINT
    &END SCF
    &XC
      &XC_FUNCTIONAL
        &PBE
          SCALE_X 0.75
          SCALE_C 1.0
        &END PBE
      &END XC_FUNCTIONAL
      &HF
        FRACTION 0.25
        &SCREENING
          EPS_SCHWARZ 1.0E-10
          SCREEN_ON_INITIAL_P F
        &END SCREENING
        &INTERACTION_POTENTIAL
          POTENTIAL_TYPE TRUNCATED
          CUTOFF_RADIUS {sysd['rc']}
          T_C_G_DATA t_c_g.dat
        &END INTERACTION_POTENTIAL
        &MEMORY
          MAX_MEMORY 1500
        &END MEMORY
      &END HF
    &END XC
  &END DFT
  &PRINT
    &STRESS_TENSOR ON
    &END STRESS_TENSOR
  &END PRINT
{subsys(sysd, b)}&END FORCE_EVAL
"""


def input_rirs(name, sysd, b):
    bfile, pfile = BASES[b][:2]
    return f"""&GLOBAL
  PROJECT {name}
  PRINT_LEVEL MEDIUM
  RUN_TYPE ENERGY_FORCE
&END GLOBAL
&FORCE_EVAL
  STRESS_TENSOR ANALYTICAL
  &DFT
    BASIS_SET_FILE_NAME {bfile}
    POTENTIAL_FILE_NAME {pfile}
    SORT_BASIS EXP
    &KPOINTS
      SCHEME MONKHORST-PACK {sysd['kmesh']}
      PARALLEL_GROUP_SIZE -1
    &END KPOINTS
    &MGRID
      CUTOFF 600
      REL_CUTOFF 60
    &END MGRID
    &QS
      METHOD GPW
      EPS_DEFAULT 1.0E-24
    &END QS
    &SCF
      ADDED_MOS -1
      EPS_EIGVAL 1.0E-11
      CHOLESKY OFF
      EPS_SCF 1.0E-05
      MAX_SCF 400
      &MIXING
        METHOD BROYDEN_MIXING
        ALPHA 0.2
        NBROYDEN 8
      &END MIXING
      &PRINT
        &RESTART OFF
        &END RESTART
      &END PRINT
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
      &WF_CORRELATION
        &RI_RS_RPA
          NUM_TIME_FREQ_POINTS 6
          REGULARIZATION_RI 1.0E-06
          &AUTO_RI
            RI_AO_RATIO 3
          &END AUTO_RI
          &RI_RS
            TIKHONOV 1.0E-6
            &GRID_OPTIMIZATION
              RS_AO_RATIO 16
            &END GRID_OPTIMIZATION
          &END RI_RS
        &END RI_RS_RPA
      &END WF_CORRELATION
    &END XC
  &END DFT
  &PRINT
    &STRESS_TENSOR ON
    &END STRESS_TENSOR
  &END PRINT
{subsys(sysd, b)}&END FORCE_EVAL
"""


def main():
    out = sys.argv[1]
    for s, sysd in SYSTEMS.items():
        for b in BASES:
            for kind, maker in (("4c", input_four_center), ("rirs", input_rirs)):
                name = f"{s}_{b}_{kind}"
                d = os.path.join(out, name)
                os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, "run.inp"), "w") as f:
                    f.write(maker(name, sysd, b))
    for s, (mult, rc) in ICE_SUPERCELLS.items():
        for b in SUPERCELL_BASES:
            name = f"{s}_{b}_4c"
            d = os.path.join(out, name)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "run.inp"), "w") as f:
                f.write(input_four_center(name, supercell(ICE, mult, rc), b))


if __name__ == "__main__":
    main()
