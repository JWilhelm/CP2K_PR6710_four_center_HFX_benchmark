# Benchmark calculations for CP2K pull request cp2k/cp2k#6710

Pull request cp2k/cp2k#6710 ("Lattice-summed Hermite integrals and derivatives for four-center HFX") is compared
with the current CP2K master. Two builds were used: the current CP2K master at commit `4dee75566` (the merge base
of the pull request) and the pull request at commit `b9f14e059`, whose source files are identical to the head
`11f21800e1` of the pull request. Both builds use the same toolchain (foss/2025b) and the same libraries and ran on
Noctua 2 (PC2 Paderborn, 128 cores per node), always with the same number of MPI ranks and threads for both builds.
In tests 01, 02, 03, 05 and 06 the two builds ran on the same node at the same time; in test 04 every run had a node of
its own. Every run folder contains the input (`run.inp`) and the CP2K output
(`run.out`); folder names ending in `_master` belong to the current CP2K master, those ending in `_pr` to the pull
request. In all tables "current master" means the current CP2K master `4dee75566` and "PR" the pull request.
Forces are given in Ha/bohr (1 Ha/bohr = 51422 meV/Å), stress in bar, times in seconds of wall time.

| folder | test |
|---|---|
| `01_regtest_forces_stress` | forces and stress of 10 regtest inputs whose references change |
| `02_h2o32_admm_single_point` | 32 H2O, PBE0 with ADMM, energy, forces and analytical stress tensor |
| `03_h2o64_H2O-hyb_benchmark` | CP2K benchmark H2O-hyb (64 H2O), energy and forces |
| `04_h2o64_rc_half_cell` | 64 H2O with the truncation radius equal to half the cell, energy and forces |
| `05_h2o32_admm_nve_md` | 32 H2O, PBE0 with ADMM, NVE molecular dynamics |
| `06_h2o32_admm_npt_md` | 32 H2O, PBE0 with ADMM, NPT molecular dynamics with the analytical stress tensor |

## 01_regtest_forces_stress

**Test.** Ten regtest inputs whose reference values change with the pull request were run as single
energy-and-force calculations (`RUN_TYPE ENERGY_FORCE`), once unchanged (regtest screening; the value of
`EPS_SCHWARZ_FORCES` of each input is in the tables, "default" = 100 x `EPS_SCHWARZ`) and once with `EPS_SCHWARZ_FORCES 1.0E-14` in every `&SCREENING` section as the
reference. The error of a build is its result with the regtest screening minus the result of the current CP2K
master with `EPS_SCHWARZ_FORCES 1.0E-14`. The force error is the largest absolute difference of a force component;
the stress error is the difference of one third of the trace of the stress tensor.

**Rerun.** `python3 make_inputs.py <cp2k>/tests/QS <folder>` writes the inputs (copies are in `inputs/`),
`sbatch farm.sbatch` runs all lines of `runs.txt` (30 runs at the same time, 4 MPI ranks each),
`python3 compare.py runs` writes `summary.json`.

Forces (Ha/bohr):

| regtest input | `EPS_SCHWARZ_FORCES` of the regtest | current master vs PR at 1e-14 | error current master | error PR |
|---|---|---|---|---|
| `admm-4/MD-1` | 1e-6 | 0 | 6.0e-08 | 3.2e-08 |
| `hfx-periodic/H2O-trunc-auto-md` | 1e-6 | 3.7e-14 | 3.8e-07 | 2.6e-06 |
| `mp2-admm-grad/H2O_grad_admm` | 1e-5 | 1.1e-13 | 1.0e-06 | 1.1e-04 |
| `mp2-grad-1/H2O_grad_gpw` | 1e-6 | 1.6e-13 | 8.2e-08 | 4.2e-05 |
| `ri-rpa-grad/RI_RPA_grad_MP2_H2O` | 1e-6 | 1.4e-13 | 2.4e-07 | 4.4e-05 |

`tddfpt-force-3/h2o_f23`: the forces of the two builds with the regtest screening differ by 7.8e-08 Ha/bohr (no comparison with the 1e-14 run).

Stress, one third of the trace (bar):

| regtest input | `EPS_SCHWARZ_FORCES` of the regtest | value at 1e-14 | error current master | error PR |
|---|---|---|---|---|
| `hfx-stress/ch4-admm` | 1e-6 | -71070.29 | -6.182 | -3.343 |
| `hfx-stress/h2o` | 1e-6 | 126297.52 | -0.015 | -0.024 |
| `mp2-lr-stress/CH_mp2_lr` | 1e-4 | -57814.13 | +2.091 | -66.110 |
| `ri-laplace-mp2-cubic-2/H2O_dh_stress` | default (1e-4) | -106029.66 | +1.084 | -9.649 |

The pull request is more accurate in `admm-4/MD-1` (forces) and `hfx-stress/ch4-admm` (stress) and less accurate in
the other inputs.

## 02_h2o32_admm_single_point

**Test.** 32 H2O (CP2K benchmark cell, 9.8528 Å), PBE0 with ADMM (`BASIS_PROJECTION`, no purification), truncated
Coulomb operator with R_c = 4.9 Å, `EPS_SCHWARZ 1.0E-10`, energy, forces and analytical stress tensor,
`MIN_PAIR_LIST_RADIUS -1`. Variant `default`: `EPS_SCHWARZ_FORCES` at its default of 100 x `EPS_SCHWARZ` = 1e-8.
Variant `tightforce`: `EPS_SCHWARZ_FORCES 1.0E-12`. Errors are relative to the `tightforce` run of the current CP2K
master. 8 MPI ranks x 4 threads per run, four runs on one node.

**Rerun.** The inputs are in the run folders (written with `make_admm_inputs.py`); `LIST=list_dzvp.txt sbatch -N 1 farm_admm.sbatch` (and
`list_tzv2p.txt`) runs them, `python3 admm_compare.py .` writes `admm_summary.json`.

| basis sets | `EPS_SCHWARZ_FORCES` | code | SCF steps | total (s) | `integrate_four_center` (s) | `derivatives_four_center` (s) | force error (Ha/bohr) | stress error (bar) |
|---|---|---|---|---|---|---|---|---|
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-8 | current master | 61 | 451.7 | 333.1 | 52.6 | 2.2e-08 | +7.6e-03 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-8 | PR | 61 | 435.5 | 337.4 | 33.8 | 1.4e-07 | -8.2e-03 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-12 | current master | 61 | 599.9 | 332.3 | 200.9 | reference | reference |
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-12 | PR | 61 | 497.6 | 336.4 | 99.5 | 1.0e-10 | +3.5e-06 |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-8 | current master | 87 | 1928.6 | 1341.9 | 124.8 | 3.2e-08 | -1.6e-02 |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-8 | PR | 87 | 1908.0 | 1367.1 | 79.4 | 1.7e-07 | -1.8e-02 |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-12 | current master | 87 | 2322.0 | 1344.4 | 517.4 | reference | reference |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-12 | PR | 87 | 2070.4 | 1362.0 | 252.2 | 1.0e-10 | +2.0e-06 |

With the stress tensor the derivative integrals are faster with the pull request (by 36 % at 1e-8, by about a factor
2 at 1e-12); the integrals in the SCF are 1-2 % slower.

## 03_h2o64_H2O-hyb_benchmark

**Test.** The CP2K benchmark `benchmarks/QS_single_node/H2O-hyb.inp`: 64 H2O, PBE0 with truncated Coulomb operator,
R_c = 2 Å, ADMM, basis TZV2P-GTH with auxiliary basis cpFIT3, `EPS_SCHWARZ 1.0E-6` (so `EPS_SCHWARZ_FORCES` is
1e-4), one energy and its forces. 16 MPI ranks x 4 threads per run, both runs on one node.

**Rerun.** `sbatch hyb.sbatch`.

| code | SCF steps | total energy (Ha) | total (s) | first SCF step, `init_scf_loop` (s) | `integrate_four_center` (s) | force part, `qs_forces` - `qs_energies` (s) |
|---|---|---|---|---|---|---|
| current master | 7 | -1106.378682990132 | 50.2 | 18.4 | 43.8 | 5.3 |
| PR | 7 | -1106.378682990133 | 51.7 | 20.3 | 45.5 | 5.1 |

## 04_h2o64_rc_half_cell

**Test.** The H2O-hyb input (64 H2O, cell 12.4 Å) with R_c = 6.2 Å (half the cell, 27 periodic image cells), PBE0
with ADMM (no purification), GTH-PBE potentials, diagonalisation with Broyden mixing, `EPS_SCHWARZ 1.0E-6`,
`MIN_PAIR_LIST_RADIUS -1`, energy and forces. Three values of `EPS_SCHWARZ_FORCES`: 1e-4 (`default`), 1e-6
(`force6`), 1e-10 (`tightforce`). The force error is relative to the current CP2K master with 1e-10. The timing
report lists only routines above 2 % of the run, so the force part is `qs_forces` - `qs_energies`. One node per run,
32 MPI ranks x 4 threads.

**Rerun.** `python3 make_inputs.py H2O-hyb_benchmark.inp .` writes the inputs, `sbatch run.sbatch` in a run folder runs it (the script reads the build, `master` or `pr`, from a
file `code` in that folder),
`python3 h2o64_compare.py .` writes `h2o64_summary.json`.

| basis sets | `EPS_SCHWARZ_FORCES` | code | SCF steps | total energy (Ha) | total (s) | `integrate_four_center` (s) | force part (s) | force error (Ha/bohr) |
|---|---|---|---|---|---|---|---|---|
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-4 | current master | 31 | -1101.4262453843 | 86.7 | 69.8 | 2.9 | 1.6e-03 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-4 | PR | 31 | -1101.4262453843 | 89.0 | 71.8 | 2.9 | 1.6e-03 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-6 | current master | 31 | -1101.4262453843 | 89.5 | 71.1 | 4.0 | 4.8e-05 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-6 | PR | 31 | -1101.4262453843 | 89.8 | 70.8 | 4.2 | 5.7e-05 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-10 | current master | 31 | -1101.4262453843 | 106.2 | 70.6 | 21.3 | reference |
| DZVP-MOLOPT-SR-GTH / admm-dzp | 1e-10 | PR | 31 | -1101.4262453843 | 108.4 | 71.7 | 22.0 | 6.3e-08 |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-4 | current master | 32 | -1101.8414672843 | 282.4 | 210.6 | 9.4 | 3.4e-03 |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-4 | PR | 32 | -1101.8414672843 | 291.6 | 219.7 | 9.4 | 3.4e-03 |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-6 | current master | 32 | -1101.8414672843 | 287.3 | 213.9 | 10.8 | 6.8e-05 |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-6 | PR | 32 | -1101.8414672843 | 290.0 | 216.0 | 11.2 | 8.2e-05 |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-10 | current master | 32 | -1101.8414672843 | 321.7 | 211.7 | 46.6 | reference |
| TZV2P-MOLOPT-GTH / admm-tzp | 1e-10 | PR | 32 | -1101.8414672843 | 326.4 | 215.5 | 48.0 | 1.2e-07 |

## 05_h2o32_admm_nve_md

**Test.** NVE MD of 32 H2O, three steps of 0.5 fs after the initial SCF, PBE0 with ADMM, R_c = 4.9 Å,
`EPS_SCHWARZ 1.0E-10`, `EPS_SCHWARZ_FORCES` at its default 1e-8, no stress tensor. 8 MPI ranks x 4 threads per run,
all four runs at the same time on one node. In the first SCF iteration of every MD step all four-centre integrals
are computed again; the remaining iterations reuse the stored integrals.

**Rerun.** `LIST=list.txt sbatch -N 1 farm_admm.sbatch`; the numbers below are in `md_timings.json`.

| basis sets | code | MD step | SCF iterations | first SCF iteration (s) | whole SCF (s) |
|---|---|---|---|---|---|
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 0 (initial SCF) | 61 | 65.0 | 399.0 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 1 | 6 | 60.9 | 88.2 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 2 | 6 | 61.8 | 92.3 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 3 | 5 | 61.5 | 83.6 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 0 (initial SCF) | 61 | 70.2 | 398.3 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 1 | 6 | 66.6 | 93.9 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 2 | 6 | 65.9 | 92.7 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 3 | 5 | 66.3 | 88.0 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 0 (initial SCF) | 87 | 191.0 | 1640.7 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 1 | 6 | 161.2 | 241.2 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 2 | 5 | 165.4 | 230.8 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 3 | 5 | 165.6 | 231.4 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 0 (initial SCF) | 87 | 205.0 | 1653.7 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 1 | 6 | 175.7 | 255.5 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 2 | 5 | 175.7 | 240.4 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 3 | 5 | 178.4 | 243.7 |

| basis sets | code | whole run (s) | `integrate_four_center` (s) | `derivatives_four_center`, 4 force evaluations (s) |
|---|---|---|---|---|
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 739.9 | 600.9 | 47.4 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 752.3 | 614.8 | 49.1 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 2520.2 | 1919.3 | 79.3 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 2582.4 | 1963.7 | 85.4 |

## 06_h2o32_admm_npt_md

**Test.** The MD of `05_h2o32_admm_nve_md` as NPT MD: ensemble `NPT_I`, 1 bar, barostat time constant 300 fs, CSVR
thermostat with time constant 100 fs, `STRESS_TENSOR ANALYTICAL`; three steps of 0.5 fs after the initial SCF, 32 H2O,
PBE0 with ADMM, R_c = 4.9 Å, `EPS_SCHWARZ 1.0E-10`, `EPS_SCHWARZ_FORCES` at its default 1e-8. 8 MPI ranks x 4 threads
per run, all four runs at the same time on one node.

**Rerun.** `LIST=list.txt sbatch -N 1 farm_admm.sbatch`; the numbers below are in `npt_timings.json`.

| basis sets | code | MD step | SCF iterations | first SCF iteration (s) | whole SCF (s) |
|---|---|---|---|---|---|
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 0 (initial SCF) | 61 | 65.0 | 393.4 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 1 | 6 | 61.5 | 88.9 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 2 | 5 | 61.2 | 83.5 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 3 | 5 | 61.1 | 83.4 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 0 (initial SCF) | 61 | 70.8 | 401.5 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 1 | 6 | 66.4 | 93.6 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 2 | 5 | 67.5 | 89.7 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 3 | 5 | 66.6 | 88.8 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 0 (initial SCF) | 87 | 192.2 | 1661.0 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 1 | 6 | 161.7 | 242.2 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 2 | 5 | 164.4 | 229.5 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 3 | 5 | 164.9 | 230.2 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 0 (initial SCF) | 87 | 207.6 | 1670.6 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 1 | 6 | 174.8 | 255.4 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 2 | 5 | 175.2 | 239.6 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 3 | 5 | 176.8 | 242.0 |

| basis sets | code | whole run (s) | `integrate_four_center` (s) | `derivatives_four_center`, 4 force and stress evaluations (s) | mean MD step: SCF + derivatives (s) |
|---|---|---|---|---|---|
| DZVP-MOLOPT-SR-GTH / admm-dzp | current master | 883.2 | 593.3 | 205.7 | 136.7 |
| DZVP-MOLOPT-SR-GTH / admm-dzp | PR | 835.5 | 614.6 | 129.7 | 123.1 |
| TZV2P-MOLOPT-GTH / admm-tzp | current master | 2898.6 | 1934.2 | 430.5 | 341.6 |
| TZV2P-MOLOPT-GTH / admm-tzp | PR | 2786.3 | 1975.7 | 268.9 | 312.9 |

With the stress tensor an MD step is 10 % (DZVP-MOLOPT-SR-GTH) and 8 % (TZV2P-MOLOPT-GTH) faster with the pull
request: the derivative integrals are 1.6 times faster, the integrals in the SCF about 8 % slower.
